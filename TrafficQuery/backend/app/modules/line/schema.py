"""线路与站序的响应模型及管理员请求模型。"""

from datetime import time
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class LineOut(BaseModel):
    """线路摘要：用于首页线路卡片、下拉选择。"""

    model_config = ConfigDict(from_attributes=True)

    line_id: int
    line_name: str
    color: str | None = None
    operator: str | None = None
    first_time: time | None = None
    last_time: time | None = None
    status: int = 1
    station_count: int = 0
    # 上行首末站，前端用「起点 ⇄ 终点」展示线路走向
    start_station: str | None = None
    end_station: str | None = None
    preview: list[str] = []


class LineListOut(BaseModel):
    total: int
    items: list[LineOut] = Field(default_factory=list)


class LineCreateIn(BaseModel):
    line_name: str = Field(min_length=1, max_length=50)
    color: str | None = Field(default=None, pattern=r"^#[0-9A-Fa-f]{6}$")
    operator: str | None = Field(default=None, max_length=50)
    first_time: time | None = None
    last_time: time | None = None
    status: Literal[0, 1] = 1


class LineUpdateIn(BaseModel):
    line_name: str | None = Field(default=None, min_length=1, max_length=50)
    color: str | None = Field(default=None, pattern=r"^#[0-9A-Fa-f]{6}$")
    operator: str | None = Field(default=None, max_length=50)
    first_time: time | None = None
    last_time: time | None = None
    status: Literal[0, 1] | None = None


class LineStatusIn(BaseModel):
    status: Literal[0, 1]


class LineStationsIn(BaseModel):
    station_ids: list[int] = Field(min_length=1)


class LineStationsOut(BaseModel):
    line_id: int
    station_ids: list[int] = Field(default_factory=list)


class LineImportOut(BaseModel):
    line_id: int
    line_name: str
    station_count: int
    created_station_count: int = 0
    reused_station_count: int = 0


class StationInLine(BaseModel):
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
