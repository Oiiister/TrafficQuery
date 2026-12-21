"""认证请求与响应模型。"""

from pydantic import BaseModel, Field

from app.modules.user.schema import UserOut


class RegisterIn(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=6, max_length=72)
    phone: str | None = Field(default=None, max_length=20)


class LoginIn(BaseModel):
    username: str
    password: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut
