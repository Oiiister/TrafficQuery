"""数据概览业务逻辑。"""

from datetime import date, timedelta

from sqlalchemy.orm import Session

from app.modules.stats import repository
from app.modules.stats.schema import (
    DashboardOverviewOut,
    LineStationStat,
    QueryTrendItem,
)


def get_overview(db: Session) -> DashboardOverviewOut:
    total_stations = repository.count_stations(db)
    active_stations = repository.count_stations_by_status(db, 1)

    trend_map: dict[str, int] = {}
    for day, count in repository.query_trend(db, days=7):
        key = day.isoformat() if hasattr(day, "isoformat") else str(day)
        trend_map[key] = count

    today = date.today()
    query_trend = [
        QueryTrendItem(
            date=(today - timedelta(days=offset)).isoformat(),
            count=trend_map.get((today - timedelta(days=offset)).isoformat(), 0),
        )
        for offset in range(6, -1, -1)
    ]

    return DashboardOverviewOut(
        line_count=repository.count_lines(db),
        station_count=total_stations,
        active_station_count=active_stations,
        disabled_station_count=total_stations - active_stations,
        user_count=repository.count_users(db),
        today_query_count=repository.count_today_queries(db),
        line_stations=[
            LineStationStat(
                line_id=line_id,
                line_name=line_name,
                color=color,
                station_count=count,
            )
            for line_id, line_name, color, count in repository.line_station_counts(db)
        ],
        query_trend=query_trend,
    )
