"""管理员站点 CRUD、删除后网络刷新与历史快照测试。"""

import json

from sqlalchemy import select, text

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
from app.scripts.migrate_station_change_log import migrate as migrate_change_log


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


def test_network_exposes_station_status(db, client):
    line = _add_line(db)
    active = _add_station(db, "启用站", status=1)
    disabled = _add_station(db, "停用站", status=0)
    for seq, station in enumerate((active, disabled), start=1):
        db.add(
            LineStation(
                line_id=line.line_id,
                station_id=station.station_id,
                direction=0,
                seq=seq,
            )
        )
    db.commit()

    response = client.get("/lines/network")
    assert response.status_code == 200
    stations = response.json()["lines"][0]["stations"]
    assert {item["station_name"]: item["status"] for item in stations} == {
        "启用站": 1,
        "停用站": 0,
    }


def test_station_change_log_triggers(db, test_engine):
    migrate_change_log(test_engine)
    db.execute(text("DELETE FROM station_change_log"))
    db.commit()

    station = _add_station(db, "日志站", status=1)
    db.commit()
    station_id = station.station_id

    station.station_name = "日志站改名"
    db.commit()
    station.status = 0
    db.commit()
    station.status = 1
    db.commit()

    # 没有实际字段变化时，触发器不应重复写日志。
    db.execute(
        text("UPDATE station SET station_name = station_name WHERE station_id = :id"),
        {"id": station_id},
    )
    db.commit()

    db.delete(station)
    db.commit()

    rows = db.execute(
        text(
            "SELECT action, changed_fields, old_data, new_data "
            "FROM station_change_log ORDER BY log_id"
        )
    ).mappings().all()
    assert [row["action"] for row in rows] == [
        "INSERT",
        "UPDATE",
        "DISABLE",
        "ENABLE",
        "DELETE",
    ]
    assert rows[1]["changed_fields"] == "station_name"
    assert rows[2]["changed_fields"] == "status"
    assert rows[3]["changed_fields"] == "status"
    assert json.loads(rows[1]["old_data"])["station_name"] == "日志站"
    assert json.loads(rows[1]["new_data"])["station_name"] == "日志站改名"
    assert json.loads(rows[4]["old_data"])["station_name"] == "日志站改名"
    assert rows[4]["new_data"] is None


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
