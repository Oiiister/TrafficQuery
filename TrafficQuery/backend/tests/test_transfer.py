"""管理员换乘管理测试。"""

from app.models import Station
from app.modules.journey import repository as journey_repository


def _add_station(db, name: str, status: int = 1) -> Station:
    station = Station(station_name=name, status=status)
    db.add(station)
    db.flush()
    return station


def test_admin_transfer_crud_and_bidirectional_loading(client, db, admin_headers):
    assert client.get("/admin/transfers").status_code == 401

    from_station = _add_station(db, "换乘甲")
    to_station = _add_station(db, "换乘乙")
    disabled = _add_station(db, "停用换乘站", status=0)
    db.commit()
    from_id, to_id, disabled_id = (
        from_station.station_id,
        to_station.station_id,
        disabled.station_id,
    )

    created = client.post(
        "/admin/transfers",
        headers=admin_headers,
        json={
            "from_station_id": from_id,
            "to_station_id": to_id,
            "walk_minutes": 5,
            "type": 1,
        },
    )
    assert created.status_code == 201
    transfer = created.json()
    assert transfer["from_station_name"] == "换乘甲"
    assert transfer["to_station_name"] == "换乘乙"
    assert transfer["walk_minutes"] == 5
    transfer_id = transfer["transfer_id"]

    reverse_duplicate = client.post(
        "/admin/transfers",
        headers=admin_headers,
        json={
            "from_station_id": to_id,
            "to_station_id": from_id,
            "walk_minutes": 5,
            "type": 1,
        },
    )
    assert reverse_duplicate.status_code == 409

    self_transfer = client.post(
        "/admin/transfers",
        headers=admin_headers,
        json={
            "from_station_id": from_id,
            "to_station_id": from_id,
            "walk_minutes": 5,
            "type": 1,
        },
    )
    assert self_transfer.status_code == 400

    disabled_transfer = client.post(
        "/admin/transfers",
        headers=admin_headers,
        json={
            "from_station_id": from_id,
            "to_station_id": disabled_id,
            "walk_minutes": 5,
            "type": 1,
        },
    )
    assert disabled_transfer.status_code == 400

    listing = client.get(
        "/admin/transfers",
        headers=admin_headers,
        params={"keyword": "换乘甲"},
    )
    assert listing.status_code == 200
    assert listing.json()["total"] == 1
    assert listing.json()["items"][0]["transfer_id"] == transfer_id

    updated = client.put(
        f"/admin/transfers/{transfer_id}",
        headers=admin_headers,
        json={"walk_minutes": 8},
    )
    assert updated.status_code == 200
    assert updated.json()["walk_minutes"] == 8

    db.rollback()
    net = journey_repository.load_network(db)
    assert (to_id, 8) in net.walk_transfer[from_id]
    assert (from_id, 8) in net.walk_transfer[to_id]

    deleted = client.delete(
        f"/admin/transfers/{transfer_id}",
        headers=admin_headers,
    )
    assert deleted.status_code == 200

    db.rollback()
    net = journey_repository.load_network(db)
    assert not net.walk_transfer.get(from_id)
    assert not net.walk_transfer.get(to_id)
