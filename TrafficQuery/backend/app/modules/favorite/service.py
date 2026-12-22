"""收藏方案业务：保存方案快照、列出我的收藏、取消收藏。"""

import hashlib
import json

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import FavoritePlan, Station
from app.modules.favorite.schema import FavoritePlanIn, FavoritePlanOut, PlanSegmentIn


def _signature(segments: list[PlanSegmentIn]) -> str:
    """方案指纹：把“乘车段/换乘段”的线路与站点序列拼起来再做 md5，用于去重。"""
    parts: list[str] = []
    for seg in segments:
        if seg.kind == "ride":
            parts.append(f"L{seg.line_id}:{seg.from_station}>{seg.to_station}")
        else:
            parts.append(f"T:{seg.from_station}>{seg.to_station}")
    raw = "|".join(parts)
    return hashlib.md5(raw.encode("utf-8")).hexdigest()


def _to_out(row: FavoritePlan, names: dict[int, str]) -> FavoritePlanOut:
    segments = [PlanSegmentIn(**item) for item in json.loads(row.plan_json or "[]")]
    return FavoritePlanOut(
        favorite_id=row.favorite_id,
        from_station_id=row.from_station_id,
        to_station_id=row.to_station_id,
        from_station=names.get(row.from_station_id, ""),
        to_station=names.get(row.to_station_id, ""),
        type=row.plan_type,
        total_stops=row.total_stops,
        minutes=row.minutes,
        transfers=row.transfers,
        segments=segments,
        created_at=row.created_at,
    )


def _station_names(db: Session, ids: set[int]) -> dict[int, str]:
    if not ids:
        return {}
    rows = db.execute(
        select(Station.station_id, Station.station_name).where(Station.station_id.in_(ids))
    ).all()
    return {sid: name for sid, name in rows}


def list_plans(db: Session, user_id: int) -> list[FavoritePlanOut]:
    rows = list(
        db.scalars(
            select(FavoritePlan)
            .where(FavoritePlan.user_id == user_id)
            .order_by(FavoritePlan.created_at.desc(), FavoritePlan.favorite_id.desc())
        ).all()
    )
    ids = {r.from_station_id for r in rows} | {r.to_station_id for r in rows}
    names = _station_names(db, ids)
    return [_to_out(r, names) for r in rows]


def add_plan(db: Session, user_id: int, payload: FavoritePlanIn) -> FavoritePlanOut:
    """收藏一条方案；同一条方案重复收藏时返回已有记录（幂等）。"""
    stations = _station_names(db, {payload.from_station_id, payload.to_station_id})
    if payload.from_station_id not in stations or payload.to_station_id not in stations:
        raise ValueError("起点或终点不存在")

    signature = _signature(payload.segments)
    existing = db.scalar(
        select(FavoritePlan).where(
            FavoritePlan.user_id == user_id, FavoritePlan.signature == signature
        )
    )
    if existing is not None:
        return _to_out(existing, stations)

    row = FavoritePlan(
        user_id=user_id,
        from_station_id=payload.from_station_id,
        to_station_id=payload.to_station_id,
        plan_type=payload.type,
        total_stops=payload.total_stops,
        minutes=payload.minutes,
        transfers=payload.transfers,
        signature=signature,
        plan_json=json.dumps([s.model_dump() for s in payload.segments], ensure_ascii=False),
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return _to_out(row, stations)


def remove_plan(db: Session, user_id: int, favorite_id: int) -> bool:
    row = db.get(FavoritePlan, favorite_id)
    if row is None or row.user_id != user_id:
        return False
    db.delete(row)
    db.commit()
    return True
