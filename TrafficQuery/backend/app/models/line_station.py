"""线路站点模型：line_station 表（方向、站序、联合唯一约束）。"""

from sqlalchemy import ForeignKey, Index, UniqueConstraint
from sqlalchemy.dialects.mysql import INTEGER, TINYINT
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class LineStation(Base):
    __tablename__ = "line_station"
    __table_args__ = (
        UniqueConstraint("line_id", "direction", "seq", name="uq_line_dir_seq"),
        UniqueConstraint(
            "line_id", "direction", "station_id", name="uq_line_dir_station"
        ),
        Index("idx_ls_station", "station_id"),
        {
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_unicode_ci",
            "comment": "线路站点表（站序）",
        },
    )

    id: Mapped[int] = mapped_column(
        INTEGER(unsigned=True), primary_key=True, autoincrement=True, comment="自增主键"
    )
    line_id: Mapped[int] = mapped_column(
        INTEGER(unsigned=True),
        ForeignKey("line.line_id", ondelete="CASCADE"),
        nullable=False,
        comment="线路",
    )
    station_id: Mapped[int] = mapped_column(
        INTEGER(unsigned=True),
        ForeignKey("station.station_id", ondelete="RESTRICT"),
        nullable=False,
        comment="站点",
    )
    direction: Mapped[int] = mapped_column(
        TINYINT(unsigned=True), nullable=False, comment="0上行 1下行"
    )
    seq: Mapped[int] = mapped_column(
        INTEGER(unsigned=True), nullable=False, comment="站序，从 1 开始"
    )

    line: Mapped["Line"] = relationship(back_populates="line_stations")
    station: Mapped["Station"] = relationship(back_populates="line_stations")
