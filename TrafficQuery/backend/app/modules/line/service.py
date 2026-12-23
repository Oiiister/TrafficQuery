"""线路查询与管理员维护服务。"""

from fastapi import HTTPException, status as http_status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Line, LineStation, Station
from app.modules.line import repository
from app.modules.line.importer import LineImportSpec
from app.modules.line.schema import (
    LineCreateIn,
    LineDetailOut,
    LineImportOut,
    LineListOut,
    LineOut,
    LineStationsOut,
    LineUpdateIn,
    MapLineOut,
    MapStationOut,
    MapTransferOut,
    NetworkOut,
    StationInLine,
)

PREVIEW_SIZE = 3


def _to_out(line: Line, rows: list[tuple[int, int, int, str]]) -> LineOut:
    return LineOut(
        line_id=line.line_id,
        line_name=line.line_name,
        color=line.color,
        operator=line.operator,
        first_time=line.first_time,
        last_time=line.last_time,
        status=line.status,
        station_count=len(rows),
        start_station=rows[0][3] if rows else None,
        end_station=rows[-1][3] if rows else None,
        preview=[row[3] for row in rows[:PREVIEW_SIZE]],
    )


def _get_line_or_404(db: Session, line_id: int) -> Line:
    line = repository.get_line(db, line_id)
    if line is None:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND, detail="线路不存在"
        )
    return line


def _ensure_line_name_unique(
    db: Session, line_name: str, exclude_line_id: int | None = None
) -> None:
    stmt = select(Line.line_id).where(Line.line_name == line_name)
    if exclude_line_id is not None:
        stmt = stmt.where(Line.line_id != exclude_line_id)
    if db.scalar(stmt.limit(1)) is not None:
        raise HTTPException(
            status_code=http_status.HTTP_409_CONFLICT, detail="线路名称已存在"
        )


def list_lines(db: Session, only_running: bool = False) -> list[LineOut]:
    lines = repository.list_lines(db)
    rows = repository.list_line_stations(db, direction=0)

    grouped: dict[int, list[tuple[int, int, int, str]]] = {}
    for row in rows:
        grouped.setdefault(row[0], []).append(row)

    return [
        _to_out(line, grouped.get(line.line_id, []))
        for line in lines
        if not only_running or line.status == 1
    ]


def get_line_detail(db: Session, line_id: int) -> LineDetailOut | None:
    line = repository.get_line(db, line_id)
    if line is None:
        return None

    rows = repository.list_line_stations(db, line_id=line_id, direction=0)
    names_map = repository.station_line_names(db, [row[2] for row in rows])

    stations = [
        StationInLine(
            seq=seq,
            station_id=station_id,
            station_name=station_name,
            transfer_lines=[n for n in names_map.get(station_id, []) if n != line.line_name],
        )
        for _, seq, station_id, station_name in rows
    ]

    base = _to_out(line, rows)
    return LineDetailOut(**base.model_dump(), stations=stations)


def get_network(db: Session) -> NetworkOut:
    """整张线网（含站点坐标），供前端画地图。停运线路不进入用户线网。"""
    lines = [line for line in repository.list_lines(db) if line.status == 1]
    active_line_ids = {line.line_id for line in lines}
    rows = [
        row
        for row in repository.list_station_points(db)
        if row[0] in active_line_ids
    ]

    line_count_by_station: dict[int, int] = {}
    for line_id, _seq, station_id, *_ in rows:
        line_count_by_station[station_id] = line_count_by_station.get(station_id, 0) + 1

    grouped: dict[int, list[MapStationOut]] = {}
    for line_id, seq, station_id, name, status, lat, lng in rows:
        grouped.setdefault(line_id, []).append(
            MapStationOut(
                seq=seq,
                station_id=station_id,
                station_name=name,
                status=status,
                lat=float(lat) if lat is not None else None,
                lng=float(lng) if lng is not None else None,
                transfer=line_count_by_station.get(station_id, 0) > 1,
            )
        )

    return NetworkOut(
        lines=[
            MapLineOut(
                line_id=line.line_id,
                line_name=line.line_name,
                color=line.color,
                stations=grouped.get(line.line_id, []),
            )
            for line in lines
        ],
        transfers=[
            MapTransferOut(
                from_station_id=from_id,
                to_station_id=to_id,
                walk_minutes=walk,
                type=kind,
            )
            for from_id, to_id, walk, kind in repository.list_transfers(db)
        ],
    )


# ---------------- 管理员线路维护 ----------------


def admin_list_lines(
    db: Session,
    *,
    keyword: str | None = None,
    status: int | None = None,
    page: int = 1,
    page_size: int = 10,
) -> LineListOut:
    filters = []
    if keyword and keyword.strip():
        filters.append(Line.line_name.like(f"%{keyword.strip()}%"))
    if status is not None:
        filters.append(Line.status == status)

    total = int(
        db.scalar(select(func.count()).select_from(Line).where(*filters)) or 0
    )
    lines = list(
        db.scalars(
            select(Line)
            .where(*filters)
            .order_by(Line.line_id)
            .offset((page - 1) * page_size)
            .limit(page_size)
        ).all()
    )

    rows = repository.list_line_stations(db, direction=0)
    grouped: dict[int, list[tuple[int, int, int, str]]] = {}
    for row in rows:
        grouped.setdefault(row[0], []).append(row)

    return LineListOut(
        total=total,
        items=[_to_out(line, grouped.get(line.line_id, [])) for line in lines],
    )


def _line_with_stations(db: Session, line: Line) -> LineOut:
    rows = repository.list_line_stations(db, line_id=line.line_id, direction=0)
    return _to_out(line, rows)


def create_line(db: Session, data: LineCreateIn) -> LineOut:
    line_name = data.line_name.strip()
    _ensure_line_name_unique(db, line_name)
    line = Line(
        line_name=line_name,
        color=data.color,
        operator=data.operator,
        first_time=data.first_time,
        last_time=data.last_time,
        status=data.status,
    )
    db.add(line)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=http_status.HTTP_409_CONFLICT, detail="线路名称已存在"
        ) from exc
    db.refresh(line)
    return _to_out(line, [])


def update_line(db: Session, line_id: int, data: LineUpdateIn) -> LineOut:
    line = _get_line_or_404(db, line_id)
    changes = data.model_dump(exclude_unset=True)
    if changes.get("line_name") is not None:
        line_name = changes["line_name"].strip()
        if not line_name:
            raise HTTPException(
                status_code=http_status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="线路名称不能为空",
            )
        _ensure_line_name_unique(db, line_name, exclude_line_id=line_id)
        changes["line_name"] = line_name

    for field, value in changes.items():
        setattr(line, field, value)

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=http_status.HTTP_409_CONFLICT, detail="线路名称已存在"
        ) from exc
    db.refresh(line)
    return _line_with_stations(db, line)


def set_line_status(db: Session, line_id: int, status: int) -> LineOut:
    line = _get_line_or_404(db, line_id)
    line.status = status
    db.commit()
    db.refresh(line)
    return _line_with_stations(db, line)


def delete_line(db: Session, line_id: int) -> None:
    line = _get_line_or_404(db, line_id)
    db.delete(line)
    db.commit()


def get_line_station_ids(db: Session, line_id: int) -> LineStationsOut:
    _get_line_or_404(db, line_id)
    rows = db.execute(
        select(LineStation.station_id)
        .where(
            LineStation.line_id == line_id,
            LineStation.direction == 0,
        )
        .order_by(LineStation.seq)
    ).all()
    return LineStationsOut(
        line_id=line_id,
        station_ids=[row[0] for row in rows],
    )


def save_line_stations(
    db: Session,
    line_id: int,
    station_ids: list[int],
) -> LineStationsOut:
    _get_line_or_404(db, line_id)
    if not station_ids:
        raise HTTPException(
            status_code=http_status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="线路至少需要一个站点",
        )
    if len(station_ids) != len(set(station_ids)):
        raise HTTPException(
            status_code=http_status.HTTP_400_BAD_REQUEST,
            detail="同一线路不能包含重复站点",
        )

    stations = list(
        db.scalars(select(Station).where(Station.station_id.in_(station_ids))).all()
    )
    found_ids = {station.station_id for station in stations}
    missing = [sid for sid in station_ids if sid not in found_ids]
    if missing:
        raise HTTPException(
            status_code=http_status.HTTP_400_BAD_REQUEST,
            detail=f"站点不存在：{', '.join(map(str, missing))}",
        )

    db.query(LineStation).filter(LineStation.line_id == line_id).delete(
        synchronize_session=False
    )
    for seq, station_id in enumerate(station_ids, start=1):
        db.add(
            LineStation(
                line_id=line_id,
                station_id=station_id,
                direction=0,
                seq=seq,
            )
        )
    for seq, station_id in enumerate(reversed(station_ids), start=1):
        db.add(
            LineStation(
                line_id=line_id,
                station_id=station_id,
                direction=1,
                seq=seq,
            )
        )
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=http_status.HTTP_409_CONFLICT,
            detail="站序数据冲突，请检查站点是否重复",
        ) from exc
    return LineStationsOut(line_id=line_id, station_ids=station_ids)


def import_line(db: Session, spec: LineImportSpec) -> LineImportOut:
    _ensure_line_name_unique(db, spec.line_name)

    existing_by_name = {
        station.station_name: station
        for station in db.scalars(
            select(Station).where(
                Station.station_name.in_(
                    [item.station_name for item in spec.stations]
                )
            )
        ).all()
    }

    line = Line(
        line_name=spec.line_name,
        color=spec.color,
        operator=spec.operator,
        first_time=spec.first_time,
        last_time=spec.last_time,
        status=spec.status,
    )
    db.add(line)
    db.flush()

    station_ids: list[int] = []
    created_count = 0
    reused_count = 0
    try:
        for item in spec.stations:
            station = existing_by_name.get(item.station_name)
            if station is None:
                if item.lat is None or item.lng is None:
                    raise HTTPException(
                        status_code=http_status.HTTP_400_BAD_REQUEST,
                        detail=f"新站点“{item.station_name}”必须填写 lat 和 lng",
                    )
                station = Station(
                    station_name=item.station_name,
                    district=item.district,
                    lat=item.lat,
                    lng=item.lng,
                    status=1,
                )
                db.add(station)
                db.flush()
                existing_by_name[item.station_name] = station
                created_count += 1
            else:
                reused_count += 1
            station_ids.append(station.station_id)

        for seq, station_id in enumerate(station_ids, start=1):
            db.add(
                LineStation(
                    line_id=line.line_id,
                    station_id=station_id,
                    direction=0,
                    seq=seq,
                )
            )
        for seq, station_id in enumerate(reversed(station_ids), start=1):
            db.add(
                LineStation(
                    line_id=line.line_id,
                    station_id=station_id,
                    direction=1,
                    seq=seq,
                )
            )
        db.commit()
    except HTTPException:
        db.rollback()
        raise
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=http_status.HTTP_409_CONFLICT,
            detail="线路名或站序数据冲突",
        ) from exc

    db.refresh(line)
    return LineImportOut(
        line_id=line.line_id,
        line_name=line.line_name,
        station_count=len(station_ids),
        created_station_count=created_count,
        reused_station_count=reused_count,
    )
