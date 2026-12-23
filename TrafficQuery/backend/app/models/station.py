"""站点模型：station 表（含父子站自关联）。"""

from decimal import Decimal

from sqlalchemy import ForeignKey, String, UniqueConstraint, text
from sqlalchemy.dialects.mysql import DECIMAL, INTEGER, TINYINT
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Station(Base):
    __tablename__ = "station"
    __table_args__ = (
        UniqueConstraint("station_name", name="uq_station_name"),
        {
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_unicode_ci",
            "comment": "站点表",
        },
    )

    station_id: Mapped[int] = mapped_column(
        INTEGER(unsigned=True), primary_key=True, autoincrement=True, comment="站点编号"
    )
    station_name: Mapped[str] = mapped_column(
        String(50), nullable=False, comment="站名"
    )
    status: Mapped[int] = mapped_column(
        TINYINT(unsigned=True),
        nullable=False,
        default=1,
        server_default=text("1"),
        comment="0停用 1启用",
    )
    district: Mapped[str | None] = mapped_column(
        String(30), nullable=True, comment="所在区"
    )
    lat: Mapped[Decimal | None] = mapped_column(
        DECIMAL(9, 6), nullable=True, comment="纬度"
    )
    lng: Mapped[Decimal | None] = mapped_column(
        DECIMAL(9, 6), nullable=True, comment="经度"
    )
    parent_station_id: Mapped[int | None] = mapped_column(
        INTEGER(unsigned=True),
        ForeignKey("station.station_id", ondelete="SET NULL"),
        nullable=True,
        comment="父站（同站不同站台时使用）",
    )

    parent: Mapped["Station | None"] = relationship(
        "Station",
        remote_side="Station.station_id",
        back_populates="children",
    )
    children: Mapped[list["Station"]] = relationship(
        "Station", back_populates="parent"
    )
    line_stations: Mapped[list["LineStation"]] = relationship(
        back_populates="station"
    )
    transfers_from: Mapped[list["Transfer"]] = relationship(
        foreign_keys="Transfer.from_station_id", back_populates="from_station"
    )
    transfers_to: Mapped[list["Transfer"]] = relationship(
        foreign_keys="Transfer.to_station_id", back_populates="to_station"
    )
