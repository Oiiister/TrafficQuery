"""认证接口：注册、登录、当前用户。"""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db
from app.models import User
from app.modules.auth import service
from app.modules.auth.schema import LoginIn, RegisterIn, TokenOut
from app.modules.user.schema import UserOut

router = APIRouter(prefix="/auth", tags=["认证"])


@router.post(
    "/register",
    response_model=UserOut,
    status_code=status.HTTP_201_CREATED,
    summary="用户注册",
)
def register(data: RegisterIn, db: Session = Depends(get_db)) -> User:
    return service.register(db, data)


@router.post("/login", response_model=TokenOut, summary="用户登录")
def login(data: LoginIn, db: Session = Depends(get_db)) -> TokenOut:
    token, user = service.login(db, data)
    return TokenOut(access_token=token, user=UserOut.model_validate(user))


@router.get("/me", response_model=UserOut, summary="当前登录用户")
def me(current_user: User = Depends(get_current_user)) -> User:
    return current_user
