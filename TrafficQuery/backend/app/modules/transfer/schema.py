"""换乘请求与响应模型。"""

from typing import Literal

from pydantic import BaseModel, Field


class TransferOut(BaseModel):
    transfer_id: int
    from_station_id: int
    from_station_name: str
    to_station_id: int
    to_station_name: str
    walk_minutes: int
    type: int = 1


class TransferListOut(BaseModel):
    total: int
    items: list[TransferOut] = Field(default_factory=list)


class TransferCreateIn(BaseModel):
    from_station_id: int = Field(gt=0)
    to_station_id: int = Field(gt=0)
    walk_minutes: int = Field(default=5, ge=1, le=30)
    # 同站换乘由站点共线关系自动识别，管理端只维护出站虚拟换乘。
    type: Literal[1] = 1


class TransferUpdateIn(BaseModel):
    walk_minutes: int = Field(ge=1, le=30)
