"""站点请求与响应模型。"""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class StationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    station_id: int
    station_name: str
    status: int = 1
    district: str | None = None
    lat: float | None = None
    lng: float | None = None
    lines: list[str] = Field(default_factory=list)


class StationCreateIn(BaseModel):
    station_name: str = Field(min_length=1, max_length=50)
    district: str | None = Field(default=None, max_length=30)
    lat: float | None = Field(default=None, ge=-90, le=90)
    lng: float | None = Field(default=None, ge=-180, le=180)

    @field_validator("station_name")
    @classmethod
    def _strip_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("站名不能为空")
        return value

    @field_validator("district")
    @classmethod
    def _strip_district(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        return value or None


class StationUpdateIn(BaseModel):
    station_name: str | None = Field(default=None, min_length=1, max_length=50)
    district: str | None = Field(default=None, max_length=30)
    lat: float | None = Field(default=None, ge=-90, le=90)
    lng: float | None = Field(default=None, ge=-180, le=180)

    @field_validator("station_name")
    @classmethod
    def _strip_name(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        if not value:
            raise ValueError("站名不能为空")
        return value

    @field_validator("district")
    @classmethod
    def _strip_district(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        return value or None


class StationStatusIn(BaseModel):
    status: Literal[0, 1]
