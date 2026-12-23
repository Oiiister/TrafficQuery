"""管理员站点 CRUD、删除后网络刷新与历史快照测试。"""

from sqlalchemy import select

from app.models import (
    FavoritePlan,
    Line,
    LineStation,
    QueryLog,
    Station,
    Transfer,
    User,
)
from app.modules.journey import repository


def _add_station(db, name: str, status: int = 1) -> Station:
    row = Station(station_name=name, status=status)
    db.add(row)
    db.flush()
    return row


def _add_line(db, name: str = "测试线") -> Line:
    row = Line(line_name=name, color="#1677ff", status=1)
    db.add(row)
    db.flush()
    return row


def test_admin_station_crud_and_status(client, admin_headers):
    assert client.get("/admin/stations").status_code == 401

    created = client.post(
        "/admin/stations",
        headers=admin_headers,
        json={
            "station_name": "后台新增站",
            "district": "测试区",
            "lat": 30.123456,
            "lng": 114.123456,
        },
    )
    assert created.status_code == 201
    station = created.json()
    assert station["status"] == 1

    duplicate = client.post(
        "/admin/stations",
        headers=admin_headers,
        json={"station_name": "后台新增站"},
    )
    assert duplicate.status_code == 409

    renamed = client.put(
        f"/admin/stations/{station['station_id']}",
        headers=admin_headers,
        json={"station_name": "后台改名站", "district": "新区"},
    )
    assert renamed.status_code == 200
    assert renamed.json()["station_id"] == station["station_id"]
    assert renamed.json()["station_name"] == "后台改名站"

    disabled = client.patch(
        f"/admin/stations/{station['station_id']}/status",
        headers=admin_headers,
        json={"status": 0},
    )
    assert disabled.status_code == 200
    assert disabled.json()["status"] == 0

    enabled = client.patch(
        f"/admin/stations/{station['station_id']}/status",
        headers=admin_headers,
        json={"status": 1},
    )
    assert enabled.status_code == 200
    assert enabled.json()["status"] == 1

    deleted = client.delete(
        f"/admin/stations/{station['station_id']}", headers=admin_headers
    )
    assert deleted.status_code == 200
    assert client.get("/stations").json() == []


def test_delete_station_refreshes_line_and_keeps_snapshots(
    db, client, admin_headers
):
    admin = db.scalar(select(User).where(User.username == "test_admin"))
    a = _add_station(db, "一站")
    b = _add_station(db, "二站")
    c = _add_station(db, "三站")
    a_id, b_id, c_id = a.station_id, b.station_id, c.station_id
    line = _add_line(db)

    for seq, station in enumerate((a, b, c), start=1):
        db.add(
            LineStation(
                line_id=line.line_id,
                station_id=station.station_id,
                direction=0,
                seq=seq,
            )
        )
    db.add(
        Transfer(
            from_station_id=b.station_id,
            to_station_id=a.station_id,
            walk_minutes=5,
            type=1,
        )
    )
    db.add(
        QueryLog(
            user_id=admin.user_id,
            from_station_id=b.station_id,
            to_station_id=a.station_id,
            from_station_name=b.station_name,
            to_station_name=a.station_name,
            result_count=1,
        )
    )
    db.add(
        FavoritePlan(
            user_id=admin.user_id,
            from_station_id=b.station_id,
            to_station_id=a.station_id,
            from_station_name=b.station_name,
            to_station_name=a.station_name,
            plan_type="直达",
            total_stops=1,
            minutes=2,
            transfers=0,
            signature="delete-station-snapshot-test",
            plan_json="[]",
        )
    )
    db.commit()

    deleted = client.delete(
        f"/admin/stations/{b_id}", headers=admin_headers
    )
    assert deleted.status_code == 200

    db.expire_all()
    assert db.get(Station, b_id) is None
    assert db.scalar(
        select(LineStation).where(LineStation.station_id == b_id)
    ) is None
    assert db.scalar(
        select(Transfer).where(Transfer.from_station_id == b_id)
    ) is None

    history = db.scalar(select(QueryLog).where(QueryLog.user_id == admin.user_id))
    assert history.from_station_id is None
    assert history.from_station_name == "二站"
    assert history.to_station_name == "一站"

    favorite = db.scalar(
        select(FavoritePlan).where(FavoritePlan.user_id == admin.user_id)
    )
    assert favorite.from_station_id is None
    assert favorite.from_station_name == "二站"

    history_response = client.get("/journey/history", headers=admin_headers)
    assert history_response.status_code == 200
    assert history_response.json()["items"][0]["from_station"] == "二站"
    assert history_response.json()["items"][0]["from_station_id"] is None

    favorite_response = client.get("/favorites/plans", headers=admin_headers)
    assert favorite_response.status_code == 200
    assert favorite_response.json()[0]["from_station"] == "二站"
    assert favorite_response.json()[0]["from_station_id"] is None

    net = repository.load_network(db)
    assert c_id in net.ride[(a_id, line.line_id)]
    assert a_id in net.ride[(c_id, line.line_id)]
