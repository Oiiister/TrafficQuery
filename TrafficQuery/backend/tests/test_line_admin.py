"""管理员线路管理、站序与线路导入测试。"""

import io

from openpyxl import Workbook
from sqlalchemy import select

from app.core.security import create_access_token
from app.models import Line, LineStation, Station, User
from app.modules.journey import repository as journey_repository


def _add_station(db, name: str, lat=30.5, lng=114.3) -> Station:
    station = Station(
        station_name=name,
        district="测试区",
        lat=lat,
        lng=lng,
        status=1,
    )
    db.add(station)
    db.flush()
    return station


def test_admin_line_crud_station_order_and_status(client, db, admin_headers):
    assert client.get("/admin/lines").status_code == 401

    created = client.post(
        "/admin/lines",
        headers=admin_headers,
        json={
            "line_name": "测试新线",
            "color": "#1677ff",
            "operator": "测试运营",
            "first_time": "06:00",
            "last_time": "23:00",
            "status": 1,
        },
    )
    assert created.status_code == 201
    line = created.json()
    line_id = line["line_id"]
    assert line["line_name"] == "测试新线"
    assert line["operator"] == "测试运营"

    duplicate = client.post(
        "/admin/lines",
        headers=admin_headers,
        json={"line_name": "测试新线"},
    )
    assert duplicate.status_code == 409

    a = _add_station(db, "站序甲")
    b = _add_station(db, "站序乙")
    c = _add_station(db, "站序丙")
    db.commit()
    ids = [a.station_id, b.station_id, c.station_id]

    saved = client.put(
        f"/admin/lines/{line_id}/stations",
        headers=admin_headers,
        json={"station_ids": ids},
    )
    assert saved.status_code == 200
    assert saved.json()["station_ids"] == ids

    order = client.get(
        f"/admin/lines/{line_id}/stations",
        headers=admin_headers,
    )
    assert order.status_code == 200
    assert order.json()["station_ids"] == ids

    db.rollback()
    rows = db.execute(
        select(
            LineStation.direction,
            LineStation.seq,
            LineStation.station_id,
        )
        .where(LineStation.line_id == line_id)
        .order_by(LineStation.direction, LineStation.seq)
    ).all()
    assert [row for row in rows if row[0] == 0] == [
        (0, 1, ids[0]),
        (0, 2, ids[1]),
        (0, 3, ids[2]),
    ]
    assert [row for row in rows if row[0] == 1] == [
        (1, 1, ids[2]),
        (1, 2, ids[1]),
        (1, 3, ids[0]),
    ]

    net = journey_repository.load_network(db)
    assert line_id in net.line_name

    updated = client.put(
        f"/admin/lines/{line_id}",
        headers=admin_headers,
        json={"operator": "新运营单位"},
    )
    assert updated.status_code == 200
    assert updated.json()["operator"] == "新运营单位"

    stopped = client.patch(
        f"/admin/lines/{line_id}/status",
        headers=admin_headers,
        json={"status": 0},
    )
    assert stopped.status_code == 200
    assert stopped.json()["status"] == 0

    db.rollback()
    assert line_id not in journey_repository.load_network(db).line_name

    deleted = client.delete(f"/admin/lines/{line_id}", headers=admin_headers)
    assert deleted.status_code == 200
    assert client.get(f"/admin/lines/{line_id}/stations", headers=admin_headers).status_code == 404


def test_admin_line_import_csv_and_validation(client, db, admin_headers):
    existing = _add_station(db, "已存在站")
    db.commit()
    existing_id = existing.station_id

    template = client.get("/admin/lines/import-template", headers=admin_headers)
    assert template.status_code == 200
    assert "line_name" in template.text

    csv_content = (
        "line_name,color,operator,first_time,last_time,status,seq,station_name,district,lat,lng\n"
        "导入线,#1677ff,导入运营,06:00,23:00,1,1,已存在站,旧区,30.1,114.1\n"
        "导入线,#1677ff,导入运营,06:00,23:00,1,2,新导入站1,新区,30.2,114.2\n"
        "导入线,#1677ff,导入运营,06:00,23:00,1,3,新导入站2,新区,30.3,114.3\n"
    ).encode("utf-8")
    imported = client.post(
        "/admin/lines/import",
        headers=admin_headers,
        files={"file": ("line.csv", csv_content, "text/csv")},
    )
    assert imported.status_code == 201
    result = imported.json()
    assert result["line_name"] == "导入线"
    assert result["station_count"] == 3
    assert result["created_station_count"] == 2
    assert result["reused_station_count"] == 1

    db.rollback()
    line = db.scalar(select(Line).where(Line.line_name == "导入线"))
    assert line is not None
    rows = db.execute(
        select(
            LineStation.direction,
            LineStation.seq,
            Station.station_id,
            Station.station_name,
        )
        .join(Station, Station.station_id == LineStation.station_id)
        .where(LineStation.line_id == line.line_id)
        .order_by(LineStation.direction, LineStation.seq)
    ).all()
    up = [row for row in rows if row[0] == 0]
    down = [row for row in rows if row[0] == 1]
    assert [row[3] for row in up] == ["已存在站", "新导入站1", "新导入站2"]
    assert [row[3] for row in down] == ["新导入站2", "新导入站1", "已存在站"]
    assert up[0][2] == existing_id

    duplicate = client.post(
        "/admin/lines/import",
        headers=admin_headers,
        files={"file": ("line.csv", csv_content, "text/csv")},
    )
    assert duplicate.status_code == 409

    bad_csv = (
        "line_name,color,operator,first_time,last_time,status,seq,station_name,district,lat,lng\n"
        "坏线路,#1677ff,,06:00,23:00,1,1,坏站1,新区,30.2,114.2\n"
        "坏线路,#1677ff,,06:00,23:00,1,3,坏站2,新区,30.3,114.3\n"
    ).encode("utf-8")
    bad = client.post(
        "/admin/lines/import",
        headers=admin_headers,
        files={"file": ("bad.csv", bad_csv, "text/csv")},
    )
    assert bad.status_code == 400
    db.rollback()
    assert db.scalar(select(Line).where(Line.line_name == "坏线路")) is None


def test_admin_line_import_xlsx(client, db, admin_headers):
    workbook = Workbook()
    sheet = workbook.active
    sheet.append(
        [
            "line_name",
            "color",
            "operator",
            "first_time",
            "last_time",
            "status",
            "seq",
            "station_name",
            "district",
            "lat",
            "lng",
        ]
    )
    sheet.append(["表格线路", "#1677ff", "运营", "06:00", "23:00", 1, 1, "表格站1", "新区", 30.2, 114.2])
    sheet.append(["表格线路", "#1677ff", "运营", "06:00", "23:00", 1, 2, "表格站2", "新区", 30.3, 114.3])
    buffer = io.BytesIO()
    workbook.save(buffer)

    response = client.post(
        "/admin/lines/import",
        headers=admin_headers,
        files={"file": ("line.xlsx", buffer.getvalue(), "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")},
    )
    assert response.status_code == 201
    assert response.json()["station_count"] == 2
    db.rollback()
    assert db.scalar(select(Line).where(Line.line_name == "表格线路")) is not None


def test_line_admin_requires_admin(client, db):
    normal = User(username="line_normal", password_hash="x", role=0, status=0)
    db.add(normal)
    db.commit()
    headers = {"Authorization": f"Bearer {create_access_token(normal.user_id, 0)}"}
    assert client.get("/admin/lines", headers=headers).status_code == 403
