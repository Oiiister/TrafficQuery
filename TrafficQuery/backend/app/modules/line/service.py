"""线路查询服务：线路列表、线路详情（含站序与换乘标注）。"""

from sqlalchemy.orm import Session

from app.models import Line
from app.modules.line import repository
from app.modules.line.schema import (
    LineDetailOut,
    LineOut,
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
        first_time=line.first_time,
        last_time=line.last_time,
        status=line.status,
        station_count=len(rows),
        start_station=rows[0][3] if rows else None,
        end_station=rows[-1][3] if rows else None,
        preview=[row[3] for row in rows[:PREVIEW_SIZE]],
    )


def list_lines(db: Session, only_running: bool = False) -> list[LineOut]:
    lines = repository.list_lines(db)
    rows = repository.list_line_stations(db, direction=0)

    grouped: dict[int, list[tuple[int, int, int, str]]] = {}
    for row in rows:
        grouped.setdefault(row[0], []).append(row)

    result = [
        _to_out(line, grouped.get(line.line_id, []))
        for line in lines
        if not only_running or line.status == 1
    ]
    return result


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
    """整张线网（含站点坐标），供前端画地铁图。"""
    lines = repository.list_lines(db)
    rows = repository.list_station_points(db)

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
