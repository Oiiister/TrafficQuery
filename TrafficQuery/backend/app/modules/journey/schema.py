"""行程查询的请求与响应模型。"""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, model_validator


class JourneyQuery(BaseModel):
    """起点终点可以传 id，也可以传站名（二选一）。"""

    from_station_id: int | None = None
    to_station_id: int | None = None
    from_station: str | None = None
    to_station: str | None = None

    # 不传 = 不做筛选，返回全部可行方案
    max_transfers: int | None = Field(
        default=None, ge=0, le=6, description="最多换乘次数，None=不限"
    )
    sort_by: Literal["minutes", "stops", "transfers"] = Field(
        default="minutes", description="排序依据：总时间 / 总站数 / 换乘次数"
    )
    limit: int | None = Field(
        default=None, ge=1, le=50, description="最多返回几个方案，None=全部"
    )

    @model_validator(mode="after")
    def _check_endpoints(self) -> "JourneyQuery":
        has_from = self.from_station_id is not None or self.from_station
        has_to = self.to_station_id is not None or self.to_station
        if not (has_from and has_to):
            raise ValueError("必须同时提供起点与终点（id 或站名）")
        return self


class SegmentOut(BaseModel):
    """一段行程：乘车段 或 换乘段。"""

    kind: Literal["ride", "transfer"]
    line_id: int | None = None
    line_name: str | None = None
    color: str | None = None
    from_station: str = ""
    to_station: str = ""
    from_station_id: int | None = None
    to_station_id: int | None = None
    # 乘车段的完整站点序列（含起终点），前端画地图高亮时直接用
    station_ids: list[int] = []
    stops: int = 0
    walk_minutes: int = 0
    # 换乘段专用：True=同站换乘，False=出站虚拟换乘
    same_station: bool | None = None


class PlanOut(BaseModel):
    type: str
    total_stops: int
    minutes: int
    transfers: int
    segments: list[SegmentOut] = []


class JourneyOut(BaseModel):
    from_station: str
    to_station: str
    from_station_id: int
    to_station_id: int
    plans: list[PlanOut] = []


class HistoryItemOut(BaseModel):
    """一条查询历史。"""

    query_id: int
    from_station_id: int | None = None
    to_station_id: int | None = None
    from_station: str
    to_station: str
    result_count: int
    query_time: datetime


class HistoryOut(BaseModel):
    total: int
    items: list[HistoryItemOut] = []
