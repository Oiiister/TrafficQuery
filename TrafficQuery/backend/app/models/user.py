"""用户模型：user 表（普通用户与管理员共表）。"""

from datetime import datetime

from sqlalchemy import DateTime, String, UniqueConstraint, text
from sqlalchemy.dialects.mysql import INTEGER, TINYINT
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class User(Base):
    __tablename__ = "user"
    __table_args__ = (
        UniqueConstraint("username", name="uq_user_username"),
        {
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_unicode_ci",
            "comment": "用户表（普通用户与管理员）",
        },
    )

    user_id: Mapped[int] = mapped_column(
        INTEGER(unsigned=True), primary_key=True, autoincrement=True, comment="用户编号"
    )
    username: Mapped[str] = mapped_column(
        String(50), nullable=False, comment="登录名"
    )
    password_hash: Mapped[str] = mapped_column(
        String(100), nullable=False, comment="BCrypt 哈希"
    )
    role: Mapped[int] = mapped_column(
        TINYINT(unsigned=True),
        nullable=False,
        default=0,
        server_default=text("0"),
        comment="0普通用户 1管理员",
    )
    phone: Mapped[str | None] = mapped_column(String(20), nullable=True, comment="手机号")
    status: Mapped[int] = mapped_column(
        TINYINT(unsigned=True),
        nullable=False,
        default=0,
        server_default=text("0"),
        comment="0正常 1禁用",
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=text("CURRENT_TIMESTAMP"), comment="注册时间"
    )

    query_logs: Mapped[list["QueryLog"]] = relationship(back_populates="user")
    favorite_plans: Mapped[list["FavoritePlan"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
