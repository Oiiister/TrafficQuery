"""用户请求与响应模型。"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_id: int
    username: str
    role: int
    status: int
    phone: str | None = None
    created_at: datetime
