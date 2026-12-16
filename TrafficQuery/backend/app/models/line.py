"""线路模型：line 表。"""

from datetime import time

from sqlalchemy import String, Time, UniqueConstraint, text
from sqlalchemy.dialects.mysql import INTEGER, TINYINT
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Line(Base):
    __tablename__ = "line"
    __table_args__ = (
        UniqueConstraint("line_name", name="uq_line_name"),
        {
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_unicode_ci",
            "comment": "地铁线路表",
        },
    )

    line_id: Mapped[int] = mapped_column(
        INTEGER(unsigned=True), primary_key=True, autoincrement=True, comment="线路编号"
    )
    line_name: Mapped[str] = mapped_column(
        String(50), nullable=False, comment="线路名称，如 2号线"
    )
    color: Mapped[str | None] = mapped_column(
        String(7), nullable=True, comment="线路颜色，如 #F17CB0"
    )
    operator: Mapped[str | None] = mapped_column(
        String(50), nullable=True, comment="运营单位"
    )
    status: Mapped[int] = mapped_column(
        TINYINT(unsigned=True),
        nullable=False,
        default=1,
        server_default=text("1"),
        comment="0停运 1运营",
    )
    first_time: Mapped[time | None] = mapped_column(Time, nullable=True, comment="首班时间")
    last_time: Mapped[time | None] = mapped_column(Time, nullable=True, comment="末班时间")

    line_stations: Mapped[list["LineStation"]] = relationship(
        back_populates="line", cascade="all, delete-orphan"
    )
    favorites: Mapped[list["Favorite"]] = relationship(
        back_populates="line", cascade="all, delete-orphan"
    )
