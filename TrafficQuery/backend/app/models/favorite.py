"""收藏模型：favorite 表（用户-线路联合主键）。"""

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, text
from sqlalchemy.dialects.mysql import INTEGER
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Favorite(Base):
    __tablename__ = "favorite"
    __table_args__ = {
        "mysql_charset": "utf8mb4",
        "mysql_collate": "utf8mb4_unicode_ci",
        "comment": "用户收藏线路表",
    }

    user_id: Mapped[int] = mapped_column(
        INTEGER(unsigned=True),
        ForeignKey("user.user_id", ondelete="CASCADE"),
        primary_key=True,
        comment="用户",
    )
    line_id: Mapped[int] = mapped_column(
        INTEGER(unsigned=True),
        ForeignKey("line.line_id", ondelete="CASCADE"),
        primary_key=True,
        comment="线路",
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=text("CURRENT_TIMESTAMP"), comment="收藏时间"
    )

    user: Mapped["User"] = relationship(back_populates="favorites")
    line: Mapped["Line"] = relationship(back_populates="favorites")
