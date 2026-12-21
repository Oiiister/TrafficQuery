"""线路查询服务：线路列表、线路详情（含站序与换乘标注）。"""

from sqlalchemy.orm import Session

from app.models import Line
from app.modules.line import repository
from app.modules.line.schema import LineDetailOut, LineOut, StationInLine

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
