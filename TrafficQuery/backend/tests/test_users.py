"""管理员用户管理和密码修改测试。"""

from sqlalchemy import select

from app.core.security import create_access_token, hash_password, verify_password
from app.models import User


def _normal_user(db, username="normal_user", password="oldpass123"):
    user = User(
        username=username,
        password_hash=hash_password(password),
        role=0,
        status=0,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def test_admin_user_management_and_password_change(client, db, admin_headers):
    user = _normal_user(db)
    user_id = user.user_id
    admin = db.scalar(select(User).where(User.username == "test_admin"))

    listing = client.get("/admin/users", headers=admin_headers)
    assert listing.status_code == 200
    payload = listing.json()
    assert payload["total"] == 2
    assert all("password_hash" not in item for item in payload["items"])
    assert any(item["username"] == "normal_user" for item in payload["items"])

    filtered = client.get(
        "/admin/users",
        headers=admin_headers,
        params={"keyword": "normal", "status": 0, "role": 0},
    )
    assert filtered.status_code == 200
    assert filtered.json()["total"] == 1

    disabled = client.patch(
        f"/admin/users/{user_id}/status",
        headers=admin_headers,
        json={"status": 1},
    )
    assert disabled.status_code == 200
    assert disabled.json()["status"] == 1

    enabled = client.patch(
        f"/admin/users/{user_id}/status",
        headers=admin_headers,
        json={"status": 0},
    )
    assert enabled.status_code == 200
    assert enabled.json()["status"] == 0

    self_disable = client.patch(
        f"/admin/users/{admin.user_id}/status",
        headers=admin_headers,
        json={"status": 1},
    )
    assert self_disable.status_code == 400

    reset = client.post(
        f"/admin/users/{user_id}/reset-password",
        headers=admin_headers,
        json={"new_password": "resetpass456"},
    )
    assert reset.status_code == 200
    db.rollback()
    refreshed = db.get(User, user_id)
    assert verify_password("resetpass456", refreshed.password_hash)

    user_headers = {
        "Authorization": f"Bearer {create_access_token(user_id, 0)}"
    }
    wrong_current = client.post(
        "/users/me/password",
        headers=user_headers,
        json={"current_password": "wrongpass", "new_password": "newpass789"},
    )
    assert wrong_current.status_code == 400

    changed = client.post(
        "/users/me/password",
        headers=user_headers,
        json={"current_password": "resetpass456", "new_password": "newpass789"},
    )
    assert changed.status_code == 200
    db.rollback()
    refreshed = db.get(User, user_id)
    assert verify_password("newpass789", refreshed.password_hash)
