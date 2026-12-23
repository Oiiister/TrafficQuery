"""线路与站序的响应模型。"""

from datetime import time

from pydantic import BaseModel, ConfigDict


class LineOut(BaseModel):
    """线路摘要：用于首页线路卡片、下拉选择。"""

    model_config = ConfigDict(from_attributes=True)

    line_id: int
    line_name: str
    color: str | None = None
    first_time: time | None = None
    last_time: time | None = None
    status: int = 1
    station_count: int = 0
    # 上行首末站，前端用「起点 ⇄ 终点」展示线路走向
    start_station: str | None = None
    end_station: str | None = None
    preview: list[str] = []


class StationInLine(BaseModel):
    """线路内的一个站（按上行站序）。"""

    seq: int
    station_id: int
    station_name: str
    transfer_lines: list[str] = []


class LineDetailOut(LineOut):
    """线路详情：含完整上行站序。"""

    stations: list[StationInLine] = []


class MapStationOut(BaseModel):
    seq: int
    station_id: int
    station_name: str
    status: int = 1
    lat: float | None = None
    lng: float | None = None
    transfer: bool = False


class MapLineOut(BaseModel):
    line_id: int
    line_name: str
    color: str | None = None
    stations: list[MapStationOut] = []


class MapTransferOut(BaseModel):
    from_station_id: int
    to_station_id: int
    walk_minutes: int = 0
    type: int = 0


class NetworkOut(BaseModel):
    """给前端地铁图用的整张线网。"""

    lines: list[MapLineOut] = []
    transfers: list[MapTransferOut] = []
