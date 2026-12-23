"""查询记录模型：query_log 表（起点、终点、结果数）。"""

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, String, text
from sqlalchemy.dialects.mysql import INTEGER
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class QueryLog(Base):
    __tablename__ = "query_log"
    __table_args__ = (
        Index("idx_query_time", "query_time"),
        Index("idx_query_from", "from_station_id"),
        Index("idx_query_to", "to_station_id"),
        {
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_unicode_ci",
            "comment": "查询记录表",
        },
    )

    query_id: Mapped[int] = mapped_column(
        INTEGER(unsigned=True), primary_key=True, autoincrement=True, comment="查询编号"
    )
    user_id: Mapped[int | None] = mapped_column(
        INTEGER(unsigned=True),
        ForeignKey("user.user_id", ondelete="SET NULL"),
        nullable=True,
        comment="用户，可空（匿名查询）",
    )
    from_station_id: Mapped[int | None] = mapped_column(
        INTEGER(unsigned=True),
        ForeignKey(
            "station.station_id",
            name="fk_querylog_from_station",
            ondelete="SET NULL",
        ),
        nullable=True,
        comment="起点站（站点删除后置空）",
    )
    from_station_name: Mapped[str] = mapped_column(
        String(50), nullable=False, comment="查询时起点站名快照"
    )
    to_station_id: Mapped[int | None] = mapped_column(
        INTEGER(unsigned=True),
        ForeignKey(
            "station.station_id",
            name="fk_querylog_to_station",
            ondelete="SET NULL",
        ),
        nullable=True,
        comment="终点站（站点删除后置空）",
    )
    to_station_name: Mapped[str] = mapped_column(
        String(50), nullable=False, comment="查询时终点站名快照"
    )
    result_count: Mapped[int] = mapped_column(
        INTEGER(unsigned=True),
        nullable=False,
        default=0,
        server_default=text("0"),
        comment="返回方案数",
    )
    query_time: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=text("CURRENT_TIMESTAMP"), comment="查询时间"
    )

    user: Mapped["User | None"] = relationship(back_populates="query_logs")
    from_station: Mapped["Station | None"] = relationship(
        foreign_keys=[from_station_id]
    )
    to_station: Mapped["Station | None"] = relationship(foreign_keys=[to_station_id])
