"""只读访问：线路与站序。"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Line, LineStation, Station


def list_lines(db: Session) -> list[Line]:
    return list(db.scalars(select(Line).order_by(Line.line_id)).all())


def get_line(db: Session, line_id: int) -> Line | None:
    return db.get(Line, line_id)


def list_line_stations(
    db: Session, line_id: int | None = None, direction: int = 0
) -> list[tuple[int, int, int, str]]:
    """返回 (line_id, seq, station_id, station_name)，按线路与站序排序。"""
    stmt = (
        select(
            LineStation.line_id,
            LineStation.seq,
            Station.station_id,
            Station.station_name,
        )
        .join(Station, Station.station_id == LineStation.station_id)
        .where(LineStation.direction == direction)
        .order_by(LineStation.line_id, LineStation.seq)
    )
    if line_id is not None:
        stmt = stmt.where(LineStation.line_id == line_id)
    return [tuple(row) for row in db.execute(stmt).all()]


def station_line_names(db: Session, station_ids: list[int]) -> dict[int, list[str]]:
    """站点 -> 所属线路名列表（用于标注换乘站）。"""
    if not station_ids:
        return {}
    # 注意：MySQL 的 DISTINCT 要求 ORDER BY 的列必须出现在 SELECT 中，
    # 因此这里显式选出 line_id 并把 DISTINCT 交给 Python 处理。
    stmt = (
        select(LineStation.station_id, Line.line_id, Line.line_name)
        .join(Line, Line.line_id == LineStation.line_id)
        .where(LineStation.station_id.in_(station_ids))
        .order_by(LineStation.station_id, Line.line_id)
    )
    result: dict[int, list[str]] = {}
    for station_id, _line_id, line_name in db.execute(stmt).all():
        names = result.setdefault(station_id, [])
        if line_name not in names:
            names.append(line_name)
    return result


def list_station_points(db: Session, direction: int = 0) -> list[tuple]:
    """线路站序 + 坐标：返回 (line_id, seq, station_id, station_name, status, lat, lng)。"""
    from app.models import Station

    stmt = (
        select(
            LineStation.line_id,
            LineStation.seq,
            Station.station_id,
            Station.station_name,
            Station.status,
            Station.lat,
            Station.lng,
        )
        .join(Station, Station.station_id == LineStation.station_id)
        .where(LineStation.direction == direction)
        .order_by(LineStation.line_id, LineStation.seq)
    )
    return [tuple(row) for row in db.execute(stmt).all()]


def list_transfers(db: Session) -> list[tuple]:
    from app.models import Transfer

    rows = db.execute(
        select(Transfer.from_station_id, Transfer.to_station_id, Transfer.walk_minutes, Transfer.type)
    ).all()
    return [tuple(r) for r in rows]
