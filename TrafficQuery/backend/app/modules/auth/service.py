"""认证逻辑：注册、登录。"""

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password, verify_password
from app.models import User
from app.modules.auth.schema import LoginIn, RegisterIn


def register(db: Session, data: RegisterIn) -> User:
    exists = db.scalar(select(User).where(User.username == data.username))
    if exists is not None:
        raise HTTPException(status_code=400, detail="用户名已存在")

    user = User(
        username=data.username,
        password_hash=hash_password(data.password),
        role=0,
        status=0,
        phone=data.phone,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def login(db: Session, data: LoginIn) -> tuple[str, User]:
    user = db.scalar(select(User).where(User.username == data.username))
    if user is None or not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=400, detail="用户名或密码错误")
    if user.status != 0:
        raise HTTPException(status_code=403, detail="账号已被禁用")

    token = create_access_token(user.user_id, user.role)
    return token, user
