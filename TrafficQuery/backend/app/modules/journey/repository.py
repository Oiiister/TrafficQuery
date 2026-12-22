"""只读访问：把线路、站序、换乘数据一次性读出来，拼成算法要用的图结构。"""

from dataclasses import dataclass, field

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Line, LineStation, Station, Transfer


@dataclass
class Network:
    """内存中的地铁网络（节点 = 站点，边 = 同线相邻 / 换乘）。"""

    line_name: dict[int, str] = field(default_factory=dict)
    line_color: dict[int, str | None] = field(default_factory=dict)
    station_name: dict[int, str] = field(default_factory=dict)
    station_id_by_name: dict[str, int] = field(default_factory=dict)
    # 站点 -> 经过它的线路列表
    station_lines: dict[int, list[int]] = field(default_factory=dict)
    # (station_id, line_id) -> 同线相邻站列表（上行顺序，正反都可达）
    ride: dict[tuple[int, int], list[int]] = field(default_factory=dict)
    # 站点 -> [(出站换乘到的站点, 步行分钟)]
    walk_transfer: dict[int, list[tuple[int, int]]] = field(default_factory=dict)


def load_network(db: Session) -> Network:
    net = Network()

    for line in db.scalars(select(Line).order_by(Line.line_id)).all():
        net.line_name[line.line_id] = line.line_name
        net.line_color[line.line_id] = line.color

    for station in db.scalars(select(Station).order_by(Station.station_id)).all():
        net.station_name[station.station_id] = station.station_name
        net.station_id_by_name[station.station_name] = station.station_id

    # 只用上行站序建图：下行是它的镜像，相邻关系相同
    rows = db.execute(
        select(LineStation.line_id, LineStation.station_id)
        .where(LineStation.direction == 0)
        .order_by(LineStation.line_id, LineStation.seq)
    ).all()

    prev_line: int | None = None
    prev_station: int | None = None
    for line_id, station_id in rows:
        net.station_lines.setdefault(station_id, [])
        if line_id not in net.station_lines[station_id]:
            net.station_lines[station_id].append(line_id)

        net.ride.setdefault((station_id, line_id), [])
        if line_id == prev_line and prev_station is not None:
            net.ride[(prev_station, line_id)].append(station_id)
            net.ride[(station_id, line_id)].append(prev_station)
        prev_line, prev_station = line_id, station_id

    for tr in db.scalars(select(Transfer)).all():
        net.walk_transfer.setdefault(tr.from_station_id, []).append(
            (tr.to_station_id, tr.walk_minutes)
        )

    return net
