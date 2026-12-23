"""收藏方案（换乘方案快照）的请求与响应模型。"""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class PlanSegmentIn(BaseModel):
    kind: Literal["ride", "transfer"]
    line_id: int | None = None
    line_name: str | None = None
    color: str | None = None
    from_station: str = ""
    to_station: str = ""
    stops: int = 0
    walk_minutes: int = 0
    same_station: bool | None = None


class FavoritePlanIn(BaseModel):
    """前端把 /journey/plan 返回的某条方案原样提交过来。"""

    from_station_id: int
    to_station_id: int
    type: str = Field(max_length=20)
    total_stops: int = Field(ge=0)
    minutes: int = Field(ge=0)
    transfers: int = Field(ge=0)
    segments: list[PlanSegmentIn] = []


class FavoritePlanOut(BaseModel):
    favorite_id: int
    from_station_id: int | None = None
    to_station_id: int | None = None
    from_station: str
    to_station: str
    type: str
    total_stops: int
    minutes: int
    transfers: int
    segments: list[PlanSegmentIn] = []
    created_at: datetime
