"""站点响应模型。"""

from pydantic import BaseModel, ConfigDict


class StationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    station_id: int
    station_name: str
    lines: list[str] = []
