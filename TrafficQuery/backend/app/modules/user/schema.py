"""用户请求与响应模型。"""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_id: int
    username: str
    role: int
    status: int
    phone: str | None = None
    created_at: datetime


class UserListOut(BaseModel):
    total: int
    items: list[UserOut] = Field(default_factory=list)


class UserStatusIn(BaseModel):
    status: Literal[0, 1]


class PasswordChangeIn(BaseModel):
    current_password: str = Field(min_length=1, max_length=72)
    new_password: str = Field(min_length=6, max_length=72)


class AdminPasswordResetIn(BaseModel):
    new_password: str = Field(min_length=6, max_length=72)
