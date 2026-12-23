"""数据概览统计查询。"""

from datetime import date, datetime, time, timedelta

from sqlalchemy import and_, func, select
from sqlalchemy.orm import Session

from app.models import Line, LineStation, QueryLog, Station, User


def count_lines(db: Session) -> int:
    return db.scalar(select(func.count()).select_from(Line)) or 0


def count_stations(db: Session) -> int:
    return db.scalar(select(func.count()).select_from(Station)) or 0


def count_stations_by_status(db: Session, status: int) -> int:
    return (
        db.scalar(
            select(func.count()).select_from(Station).where(Station.status == status)
        )
        or 0
    )


def count_users(db: Session) -> int:
    return db.scalar(select(func.count()).select_from(User)) or 0


def count_today_queries(db: Session) -> int:
    start = datetime.combine(date.today(), time.min)
    end = start + timedelta(days=1)
    return (
        db.scalar(
            select(func.count())
            .select_from(QueryLog)
            .where(QueryLog.query_time >= start, QueryLog.query_time < end)
        )
        or 0
    )


def line_station_counts(db: Session) -> list[tuple]:
    stmt = (
        select(
            Line.line_id,
            Line.line_name,
            Line.color,
            func.count(LineStation.id),
        )
        .outerjoin(
            LineStation,
            and_(
                LineStation.line_id == Line.line_id,
                LineStation.direction == 0,
            ),
        )
        .group_by(Line.line_id, Line.line_name, Line.color)
        .order_by(Line.line_id)
    )
    return [tuple(row) for row in db.execute(stmt).all()]


def query_trend(db: Session, days: int = 7) -> list[tuple]:
    start_date = date.today() - timedelta(days=days - 1)
    start = datetime.combine(start_date, time.min)
    day_expr = func.date(QueryLog.query_time)
    stmt = (
        select(day_expr, func.count())
        .where(QueryLog.query_time >= start)
        .group_by(day_expr)
        .order_by(day_expr)
    )
    return [tuple(row) for row in db.execute(stmt).all()]
