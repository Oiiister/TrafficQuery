"""行程查询编排：取图 → 规划 → 组装分段 → 写查询记录。"""

from sqlalchemy.orm import Session

from app.models import QueryLog
from app.modules.journey import planner, repository
from app.modules.journey.schema import (
    HistoryItemOut,
    HistoryOut,
    JourneyOut,
    JourneyQuery,
    PlanOut,
    SegmentOut,
)

# 不筛选时最多返回多少条方案（防止线路变多后方案爆炸）
ALL_PLANS_CAP = 50


def _type_label(transfers: int) -> str:
    if transfers == 0:
        return "直达"
    if transfers == 1:
        return "一次换乘"
    return f"{transfers}次换乘"


def _build_segments(net: repository.Network, steps: list[planner.Step]) -> list[SegmentOut]:
    """把逐步的边合并成：一段乘车 + 一段换乘 + 一段乘车 …"""
    segments: list[SegmentOut] = []

    i = 0
    while i < len(steps):
        step = steps[i]
        if step.kind == "ride":
            # 合并同一条线路上连续的乘车步
            j = i
            stops = 0
            while j < len(steps) and steps[j].kind == "ride" and steps[j].line_id == step.line_id:
                stops += steps[j].stops
                j += 1
            station_ids = [steps[i].from_station] + [steps[k].to_station for k in range(i, j)]
            segments.append(
                SegmentOut(
                    kind="ride",
                    line_id=step.line_id,
                    line_name=net.line_name.get(step.line_id),
                    color=net.line_color.get(step.line_id),
                    from_station=net.station_name.get(step.from_station, ""),
                    to_station=net.station_name.get(steps[j - 1].to_station, ""),
                    from_station_id=step.from_station,
                    to_station_id=steps[j - 1].to_station,
                    station_ids=station_ids,
                    stops=stops,
                )
            )
            i = j
        else:
            same = step.kind == "transfer_same"
            segments.append(
                SegmentOut(
                    kind="transfer",
                    line_id=step.line_id,
                    line_name=net.line_name.get(step.line_id),
                    color=net.line_color.get(step.line_id),
                    from_station=net.station_name.get(step.from_station, ""),
                    to_station=net.station_name.get(step.to_station, ""),
                    from_station_id=step.from_station,
                    to_station_id=step.to_station,
                    walk_minutes=step.walk_minutes or planner.SAME_STATION_TRANSFER_MINUTES,
                    same_station=same,
                )
            )
            i += 1

    return segments


def _repeats_line(steps: list[planner.Step]) -> bool:
    """线路被“下车后又换回来”（2号线→11号线→2号线）视为绕路，默认不展示。"""
    used: set[int] = set()
    last_line = None
    for step in steps:
        if step.kind != "ride":
            last_line = None
            continue
        if step.line_id == last_line:
            continue
        if step.line_id in used:
            return True
        used.add(step.line_id)
        last_line = step.line_id
    return False


def _resolve_station(net: repository.Network, station_id: int | None, name: str | None) -> int | None:
    if station_id is not None:
        return station_id if station_id in net.station_name else None
    if name:
        return net.station_id_by_name.get(name.strip())
    return None


def plan_journey(
    db: Session, query: JourneyQuery, user_id: int | None = None
) -> JourneyOut:
    net = repository.load_network(db)

    from_id = _resolve_station(net, query.from_station_id, query.from_station)
    to_id = _resolve_station(net, query.to_station_id, query.to_station)
    if from_id is None or to_id is None:
        raise ValueError("起点或终点不存在")

    # 用户没筛选时：换乘次数不设限（最多换 L-1 次），方案数全给（内部留一个安全上限）
    max_transfers = query.max_transfers
    if max_transfers is None:
        max_transfers = max(len(net.line_name) - 1, 0)
    search_limit = query.limit or ALL_PLANS_CAP

    raw_plans = planner.search(
        net,
        from_id,
        to_id,
        max_transfers=max_transfers,
        limit=search_limit,
    )

    # 过滤“同一条线坐了两次”的绕路方案；若过滤后为空则保留原结果
    filtered = [p for p in raw_plans if not _repeats_line(p.steps)]
    if filtered:
        raw_plans = filtered

    key_map = {
        "minutes": lambda p: (p.minutes, p.stops, p.transfers),
        "stops": lambda p: (p.stops, p.transfers, p.minutes),
        "transfers": lambda p: (p.transfers, p.minutes, p.stops),
    }
    raw_plans.sort(key=key_map[query.sort_by])

    plans = [
        PlanOut(
            type=_type_label(p.transfers),
            total_stops=p.stops,
            minutes=p.minutes,
            transfers=p.transfers,
            segments=_build_segments(net, p.steps),
        )
        for p in raw_plans
    ]

    # 记录查询历史（匿名也可记录，user_id 可空）
    db.add(
        QueryLog(
            user_id=user_id,
            from_station_id=from_id,
            to_station_id=to_id,
            from_station_name=net.station_name.get(from_id, ""),
            to_station_name=net.station_name.get(to_id, ""),
            result_count=len(plans),
        )
    )
    db.commit()

    return JourneyOut(
        from_station=net.station_name.get(from_id, ""),
        to_station=net.station_name.get(to_id, ""),
        from_station_id=from_id,
        to_station_id=to_id,
        plans=plans,
    )


def list_history(db: Session, user_id: int, limit: int = 20, offset: int = 0) -> HistoryOut:
    """当前用户的查询历史，按时间倒序分页。"""
    rows = repository.list_history(db, user_id, limit=limit, offset=offset)
    total = repository.count_history(db, user_id)
    items = [
        HistoryItemOut(
            query_id=qid,
            from_station_id=from_id,
            to_station_id=to_id,
            from_station=from_name,
            to_station=to_name,
            result_count=count,
            query_time=when,
        )
        for qid, from_id, to_id, from_name, to_name, count, when in rows
    ]
    return HistoryOut(total=total, items=items)
