"""用户接口：个人密码修改与管理员用户管理。"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db, require_admin
from app.models import User
from app.modules.user import service
from app.modules.user.schema import (
    AdminPasswordResetIn,
    PasswordChangeIn,
    UserListOut,
    UserOut,
    UserStatusIn,
)

router = APIRouter(prefix="/users", tags=["用户"])
admin_router = APIRouter(prefix="/admin/users", tags=["用户管理"])


@router.post("/me/password", summary="当前用户修改密码")
def change_my_password(
    data: PasswordChangeIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict:
    service.change_own_password(
        db,
        current_user,
        data.current_password,
        data.new_password,
    )
    return {"changed": True}


@admin_router.get("", response_model=UserListOut, summary="管理员用户列表")
def admin_list_users(
    keyword: str | None = Query(default=None, description="按用户名或手机号搜索"),
    status: int | None = Query(default=None, ge=0, le=1, description="0正常 1禁用"),
    role: int | None = Query(default=None, ge=0, le=1, description="0普通用户 1管理员"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
) -> UserListOut:
    total, users = service.admin_list_users(
        db,
        keyword=keyword,
        status=status,
        role=role,
        page=page,
        page_size=page_size,
    )
    return UserListOut(
        total=total,
        items=[UserOut.model_validate(user) for user in users],
    )


@admin_router.patch("/{user_id}/status", response_model=UserOut, summary="启用或禁用用户")
def admin_set_user_status(
    user_id: int,
    data: UserStatusIn,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
) -> User:
    return service.set_user_status(db, admin, user_id, data.status)


@admin_router.post("/{user_id}/reset-password", summary="管理员重置用户密码")
def admin_reset_password(
    user_id: int,
    data: AdminPasswordResetIn,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
) -> dict:
    service.admin_reset_password(db, user_id, data.new_password)
    return {"user_id": user_id, "reset": True}
