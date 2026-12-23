"""用户业务：管理员用户管理与密码维护。"""

from fastapi import HTTPException, status as http_status
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password
from app.models import User


def _get_user(db: Session, user_id: int) -> User:
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND, detail="用户不存在"
        )
    return user


def _update_password(db: Session, user: User, new_password: str) -> None:
    """统一写入新密码哈希，供本人修改和管理员重置共用。"""
    user.password_hash = hash_password(new_password)
    db.commit()
    db.refresh(user)


def admin_list_users(
    db: Session,
    *,
    keyword: str | None = None,
    status: int | None = None,
    role: int | None = None,
    page: int = 1,
    page_size: int = 10,
) -> tuple[int, list[User]]:
    filters = []
    if keyword and keyword.strip():
        kw = f"%{keyword.strip()}%"
        filters.append(or_(User.username.like(kw), User.phone.like(kw)))
    if status is not None:
        filters.append(User.status == status)
    if role is not None:
        filters.append(User.role == role)

    total = db.scalar(
        select(func.count()).select_from(User).where(*filters)
    ) or 0
    users = list(
        db.scalars(
            select(User)
            .where(*filters)
            .order_by(User.user_id)
            .offset((page - 1) * page_size)
            .limit(page_size)
        ).all()
    )
    return total, users


def set_user_status(
    db: Session,
    current_admin: User,
    user_id: int,
    status: int,
) -> User:
    user = _get_user(db, user_id)

    if user.user_id == current_admin.user_id and status == 1:
        raise HTTPException(
            status_code=http_status.HTTP_400_BAD_REQUEST,
            detail="不能禁用当前登录的管理员账号",
        )

    if user.role == 1 and status == 1:
        other_active_admins = db.scalar(
            select(func.count())
            .select_from(User)
            .where(
                User.role == 1,
                User.status == 0,
                User.user_id != user.user_id,
            )
        ) or 0
        if other_active_admins == 0:
            raise HTTPException(
                status_code=http_status.HTTP_400_BAD_REQUEST,
                detail="系统至少需要保留一个可用管理员",
            )

    user.status = status
    db.commit()
    db.refresh(user)
    return user


def change_own_password(
    db: Session,
    user: User,
    current_password: str,
    new_password: str,
) -> None:
    if not verify_password(current_password, user.password_hash):
        raise HTTPException(
            status_code=http_status.HTTP_400_BAD_REQUEST,
            detail="当前密码不正确",
        )
    if current_password == new_password:
        raise HTTPException(
            status_code=http_status.HTTP_400_BAD_REQUEST,
            detail="新密码不能与当前密码相同",
        )
    _update_password(db, user, new_password)


def admin_reset_password(db: Session, user_id: int, new_password: str) -> User:
    user = _get_user(db, user_id)
    _update_password(db, user, new_password)
    return user
