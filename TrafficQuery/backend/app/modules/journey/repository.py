"""只读访问：把线路、站序、换乘数据一次性读出来，拼成算法要用的图结构。"""

from dataclasses import dataclass, field

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Line, LineStation, QueryLog, Station, Transfer


@dataclass
class Network:
    """内存中的地铁网络（节点 = 站点，边 = 同线相邻 / 换乘）。"""

    line_name: dict[int, str] = field(default_factory=dict)
    line_color: dict[int, str | None] = field(default_factory=dict)
    station_name: dict[int, str] = field(default_factory=dict)
    station_id_by_name: dict[str, int] = field(default_factory=dict)
    # 停用站点仍保留在 ride 图中，可作为起终点或经过，但不能中途换乘
    disabled_stations: set[int] = field(default_factory=set)
    # 站点 -> 经过它的线路列表
    station_lines: dict[int, list[int]] = field(default_factory=dict)
    # (station_id, line_id) -> 同线相邻站列表（上行顺序，正反都可达）
    ride: dict[tuple[int, int], list[int]] = field(default_factory=dict)
    # 站点 -> [(出站换乘到的站点, 步行分钟)]
    walk_transfer: dict[int, list[tuple[int, int]]] = field(default_factory=dict)


def load_network(db: Session) -> Network:
    net = Network()

    for line in db.scalars(
        select(Line).where(Line.status == 1).order_by(Line.line_id)
    ).all():
        net.line_name[line.line_id] = line.line_name
        net.line_color[line.line_id] = line.color

    for station in db.scalars(select(Station).order_by(Station.station_id)).all():
        net.station_name[station.station_id] = station.station_name
        net.station_id_by_name[station.station_name] = station.station_id
        if station.status == 0:
            net.disabled_stations.add(station.station_id)

    # 只用上行站序建图：下行是它的镜像，相邻关系相同
    active_line_ids = set(net.line_name)
    rows = db.execute(
        select(LineStation.line_id, LineStation.station_id)
        .where(
            LineStation.direction == 0,
            LineStation.line_id.in_(active_line_ids),
        )
        .order_by(LineStation.line_id, LineStation.seq)
    ).all()

    prev_line: int | None = None
    prev_station: int | None = None
    #记录某站有哪些线路经过，例如station_lines[中南路]==[2,4]
    for line_id, station_id in rows:
        net.station_lines.setdefault(station_id, [])
        if line_id not in net.station_lines[station_id]:
            net.station_lines[station_id].append(line_id)
    #记录（站，线）的同线相邻站，且双向连边
        net.ride.setdefault((station_id, line_id), [])
        if line_id == prev_line and prev_station is not None:
            net.ride[(prev_station, line_id)].append(station_id)
            net.ride[(station_id, line_id)].append(prev_station)
        prev_line, prev_station = line_id, station_id


    for tr in db.scalars(select(Transfer)).all():
        # 管理端只存一条换乘关系，查询时按双向边加载，避免要求用户录入两次。
        forward = net.walk_transfer.setdefault(tr.from_station_id, [])
        reverse = net.walk_transfer.setdefault(tr.to_station_id, [])
        if (tr.to_station_id, tr.walk_minutes) not in forward:
            forward.append((tr.to_station_id, tr.walk_minutes))
        if (tr.from_station_id, tr.walk_minutes) not in reverse:
            reverse.append((tr.from_station_id, tr.walk_minutes))

    return net


def list_history(
    db: Session, user_id: int, limit: int = 20, offset: int = 0
) -> list[tuple]:
    """某用户的查询历史；站名直接读取快照，不依赖当前站点表。"""
    stmt = (
        select(
            QueryLog.query_id,
            QueryLog.from_station_id,
            QueryLog.to_station_id,
            QueryLog.from_station_name,
            QueryLog.to_station_name,
            QueryLog.result_count,
            QueryLog.query_time,
        )
        .where(QueryLog.user_id == user_id)
        .order_by(QueryLog.query_time.desc(), QueryLog.query_id.desc())
        .limit(limit)
        .offset(offset)
    )
    return [tuple(row) for row in db.execute(stmt).all()]


def count_history(db: Session, user_id: int) -> int:
    stmt = select(func.count()).select_from(QueryLog).where(QueryLog.user_id == user_id)
    return int(db.scalar(stmt) or 0)
