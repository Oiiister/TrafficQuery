"""站点查询与管理员维护服务。"""

from fastapi import HTTPException, status as http_status
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import LineStation, Station, Transfer
from app.modules.line import repository as line_repo
from app.modules.station.schema import StationCreateIn, StationUpdateIn


def _serialize_station(station: Station, lines: list[str]) -> dict:
    return {
        "station_id": station.station_id,
        "station_name": station.station_name,
        "status": station.status,
        "district": station.district,
        "lat": station.lat,
        "lng": station.lng,
        "lines": lines,
    }


def _list_stations(
    db: Session,
    keyword: str | None = None,
    status: int | None = None,
) -> list[dict]:
    stmt = select(Station).order_by(Station.station_id)
    if keyword:
        stmt = stmt.where(Station.station_name.like(f"%{keyword.strip()}%"))
    if status is not None:
        stmt = stmt.where(Station.status == status)

    stations = list(db.scalars(stmt).all())
    if not stations:
        return []

    names_map = line_repo.station_line_names(db, [s.station_id for s in stations])
    return [_serialize_station(s, names_map.get(s.station_id, [])) for s in stations]


def list_stations(db: Session, keyword: str | None = None) -> list[dict]:
    """用户端站点列表；停用站仍会返回，可作为查询起终点。"""
    return _list_stations(db, keyword=keyword)


def admin_list_stations(
    db: Session,
    keyword: str | None = None,
    status: int | None = None,
) -> list[dict]:
    return _list_stations(db, keyword=keyword, status=status)


def _get_station(db: Session, station_id: int) -> Station:
    station = db.get(Station, station_id)
    if station is None:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND, detail="站点不存在"
        )
    return station


def _ensure_name_unique(
    db: Session, station_name: str, exclude_station_id: int | None = None
) -> None:
    stmt = select(Station.station_id).where(Station.station_name == station_name)
    if exclude_station_id is not None:
        stmt = stmt.where(Station.station_id != exclude_station_id)
    if db.scalar(stmt.limit(1)) is not None:
        raise HTTPException(
            status_code=http_status.HTTP_409_CONFLICT, detail="站名已存在"
        )


def create_station(db: Session, data: StationCreateIn) -> dict:
    _ensure_name_unique(db, data.station_name)
    station = Station(
        station_name=data.station_name,
        district=data.district,
        lat=data.lat,
        lng=data.lng,
        status=1,
    )
    db.add(station)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=http_status.HTTP_409_CONFLICT, detail="站名已存在"
        ) from exc
    db.refresh(station)
    return _serialize_station(station, [])


def update_station(db: Session, station_id: int, data: StationUpdateIn) -> dict:
    station = _get_station(db, station_id)
    changes = data.model_dump(exclude_unset=True)
    if "station_name" in changes:
        if changes["station_name"] is None:
            raise HTTPException(
                status_code=http_status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="站名不能为空",
            )
        _ensure_name_unique(db, changes["station_name"], exclude_station_id=station_id)

    for field, value in changes.items():
        setattr(station, field, value)

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=http_status.HTTP_409_CONFLICT, detail="站名已存在"
        ) from exc
    db.refresh(station)

    lines_map = line_repo.station_line_names(db, [station_id])
    return _serialize_station(station, lines_map.get(station_id, []))


def set_station_status(db: Session, station_id: int, status: int) -> dict:
    station = _get_station(db, station_id)
    station.status = status
    db.commit()
    db.refresh(station)

    lines_map = line_repo.station_line_names(db, [station_id])
    return _serialize_station(station, lines_map.get(station_id, []))


def delete_station(db: Session, station_id: int) -> None:
    """物理删除站点，并清理线路站序和换乘关系。

    query_log / favorite_plan 中的站点外键使用 ON DELETE SET NULL；
    站名和方案快照仍保留，因此删除站点不会破坏历史展示。
    """
    station = _get_station(db, station_id)
    try:
        transfers = db.scalars(
            select(Transfer).where(
                or_(
                    Transfer.from_station_id == station_id,
                    Transfer.to_station_id == station_id,
                )
            )
        ).all()
        for transfer in transfers:
            db.delete(transfer)

        line_stations = db.scalars(
            select(LineStation).where(LineStation.station_id == station_id)
        ).all()
        for line_station in line_stations:
            db.delete(line_station)

        db.delete(station)
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=http_status.HTTP_409_CONFLICT,
            detail="站点仍被其他当前业务数据引用，无法删除",
        ) from exc
