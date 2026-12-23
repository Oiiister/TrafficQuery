"""数据概览响应模型。"""

from pydantic import BaseModel, Field


class LineStationStat(BaseModel):
    line_id: int
    line_name: str
    color: str | None = None
    station_count: int = 0


class QueryTrendItem(BaseModel):
    date: str
    count: int = 0


class DashboardOverviewOut(BaseModel):
    line_count: int = 0
    station_count: int = 0
    active_station_count: int = 0
    disabled_station_count: int = 0
    user_count: int = 0
    today_query_count: int = 0
    line_stations: list[LineStationStat] = Field(default_factory=list)
    query_trend: list[QueryTrendItem] = Field(default_factory=list)
