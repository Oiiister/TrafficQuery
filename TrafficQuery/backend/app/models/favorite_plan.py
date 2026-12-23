"""收藏方案模型：favorite_plan 表（保存用户收藏的一条换乘方案的快照）。"""

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, String, Text, UniqueConstraint, text
from sqlalchemy.dialects.mysql import INTEGER
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class FavoritePlan(Base):
    __tablename__ = "favorite_plan"
    __table_args__ = (
        UniqueConstraint("user_id", "signature", name="uq_favplan_user_sig"),
        Index("idx_favplan_user", "user_id"),
        {
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_unicode_ci",
            "comment": "用户收藏方案表",
        },
    )

    favorite_id: Mapped[int] = mapped_column(
        INTEGER(unsigned=True), primary_key=True, autoincrement=True, comment="收藏编号"
    )
    user_id: Mapped[int] = mapped_column(
        INTEGER(unsigned=True),
        ForeignKey("user.user_id", ondelete="CASCADE"),
        nullable=False,
        comment="用户",
    )
    from_station_id: Mapped[int | None] = mapped_column(
        INTEGER(unsigned=True),
        ForeignKey(
            "station.station_id",
            name="fk_favplan_from_station",
            ondelete="SET NULL",
        ),
        nullable=True,
        comment="起点站（站点删除后置空）",
    )
    from_station_name: Mapped[str] = mapped_column(
        String(50), nullable=False, comment="收藏时起点站名快照"
    )
    to_station_id: Mapped[int | None] = mapped_column(
        INTEGER(unsigned=True),
        ForeignKey(
            "station.station_id",
            name="fk_favplan_to_station",
            ondelete="SET NULL",
        ),
        nullable=True,
        comment="终点站（站点删除后置空）",
    )
    to_station_name: Mapped[str] = mapped_column(
        String(50), nullable=False, comment="收藏时终点站名快照"
    )
    plan_type: Mapped[str] = mapped_column(
        String(20), nullable=False, comment="方案类型：直达 / 一次换乘 / 2次换乘…"
    )
    total_stops: Mapped[int] = mapped_column(
        INTEGER(unsigned=True), nullable=False, server_default=text("0"), comment="总站数"
    )
    minutes: Mapped[int] = mapped_column(
        INTEGER(unsigned=True), nullable=False, server_default=text("0"), comment="预计分钟"
    )
    transfers: Mapped[int] = mapped_column(
        INTEGER(unsigned=True), nullable=False, server_default=text("0"), comment="换乘次数"
    )
    signature: Mapped[str] = mapped_column(
        String(255), nullable=False, comment="方案指纹（线路与换乘站序列），用于去重"
    )
    plan_json: Mapped[str] = mapped_column(
        Text, nullable=False, comment="方案分段快照（JSON 数组）"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=text("CURRENT_TIMESTAMP"), comment="收藏时间"
    )

    user: Mapped["User"] = relationship(back_populates="favorite_plans")
    from_station: Mapped["Station | None"] = relationship(foreign_keys=[from_station_id])
    to_station: Mapped["Station | None"] = relationship(foreign_keys=[to_station_id])
