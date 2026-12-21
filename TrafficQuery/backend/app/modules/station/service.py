"""站点查询服务。"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Station
from app.modules.line import repository as line_repo


def list_stations(db: Session, keyword: str | None = None) -> list[dict]:
    stmt = select(Station).order_by(Station.station_id)
    if keyword:
        stmt = stmt.where(Station.station_name.like(f"%{keyword}%"))
    stations = list(db.scalars(stmt).all())
    if not stations:
        return []

    names_map = line_repo.station_line_names(db, [s.station_id for s in stations])
    return [
        {
            "station_id": s.station_id,
            "station_name": s.station_name,
            "lines": names_map.get(s.station_id, []),
        }
        for s in stations
    ]
