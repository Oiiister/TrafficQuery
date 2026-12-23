"""管理后台数据概览测试。"""

from datetime import date, datetime, time, timedelta

from app.core.security import create_access_token
from app.models import Line, LineStation, QueryLog, Station, User


def test_admin_overview_statistics(client, db, admin_headers):
    assert client.get("/admin/stats/overview").status_code == 401

    line = Line(line_name="统计线", color="#1677ff", status=1)
    db.add(line)
    db.flush()
    active = Station(station_name="统计启用站", status=1)
    disabled = Station(station_name="统计停用站", status=0)
    db.add_all([active, disabled])
    db.flush()
    db.add_all(
        [
            LineStation(line_id=line.line_id, station_id=active.station_id, direction=0, seq=1),
            LineStation(line_id=line.line_id, station_id=disabled.station_id, direction=0, seq=2),
        ]
    )
    normal = User(
        username="统计普通用户",
        password_hash="not-used",
        role=0,
        status=0,
    )
    db.add(normal)
    db.flush()

    today_noon = datetime.combine(date.today(), time(12, 0))
    db.add_all(
        [
            QueryLog(
                user_id=normal.user_id,
                from_station_id=active.station_id,
                to_station_id=disabled.station_id,
                from_station_name=active.station_name,
                to_station_name=disabled.station_name,
                result_count=1,
                query_time=today_noon,
            ),
            QueryLog(
                user_id=normal.user_id,
                from_station_id=active.station_id,
                to_station_id=disabled.station_id,
                from_station_name=active.station_name,
                to_station_name=disabled.station_name,
                result_count=1,
                query_time=today_noon - timedelta(days=1),
            ),
        ]
    )
    db.commit()

    response = client.get("/admin/stats/overview", headers=admin_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["line_count"] == 1
    assert data["station_count"] == 2
    assert data["active_station_count"] == 1
    assert data["disabled_station_count"] == 1
    assert data["user_count"] == 2
    assert data["today_query_count"] == 1
    assert data["line_stations"] == [
        {
            "line_id": line.line_id,
            "line_name": "统计线",
            "color": "#1677ff",
            "station_count": 2,
        }
    ]
    assert len(data["query_trend"]) == 7
    assert data["query_trend"][-1]["count"] == 1
    assert data["query_trend"][-2]["count"] == 1

    normal_headers = {
        "Authorization": f"Bearer {create_access_token(normal.user_id, normal.role)}"
    }
    assert client.get("/admin/stats/overview", headers=normal_headers).status_code == 403
