"""换乘模型：transfer 表（站对、步行分钟、类型）。"""

from sqlalchemy import CheckConstraint, ForeignKey, Index, UniqueConstraint, text
from sqlalchemy.dialects.mysql import INTEGER, TINYINT
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Transfer(Base):
    __tablename__ = "transfer"
    __table_args__ = (
        UniqueConstraint("from_station_id", "to_station_id", name="uq_transfer_pair"),
        CheckConstraint("from_station_id <> to_station_id", name="ck_transfer_not_self"),
        Index("idx_transfer_to", "to_station_id"),
        {
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_unicode_ci",
            "comment": "换乘关系表",
        },
    )

    transfer_id: Mapped[int] = mapped_column(
        INTEGER(unsigned=True), primary_key=True, autoincrement=True, comment="换乘编号"
    )
    from_station_id: Mapped[int] = mapped_column(
        INTEGER(unsigned=True),
        ForeignKey("station.station_id", ondelete="RESTRICT"),
        nullable=False,
        comment="下车/起点站",
    )
    to_station_id: Mapped[int] = mapped_column(
        INTEGER(unsigned=True),
        ForeignKey("station.station_id", ondelete="RESTRICT"),
        nullable=False,
        comment="上车/终点站",
    )
    walk_minutes: Mapped[int] = mapped_column(
        INTEGER(unsigned=True),
        nullable=False,
        default=0,
        server_default=text("0"),
        comment="步行分钟，同站为 0",
    )
    type: Mapped[int] = mapped_column(
        TINYINT(unsigned=True),
        nullable=False,
        default=0,
        server_default=text("0"),
        comment="0同站换乘 1出站虚拟换乘",
    )

    from_station: Mapped["Station"] = relationship(
        foreign_keys=[from_station_id], back_populates="transfers_from"
    )
    to_station: Mapped["Station"] = relationship(
        foreign_keys=[to_station_id], back_populates="transfers_to"
    )
