"""写入默认管理员账号。"""

from sqlalchemy import select

from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models import User

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"


def seed_admin() -> None:
    db = SessionLocal()
    try:
        user = db.scalar(select(User).where(User.username == ADMIN_USERNAME))
        if user is not None:
            print("admin already exists, skip")
            return
        db.add(
            User(
                username=ADMIN_USERNAME,
                password_hash=hash_password(ADMIN_PASSWORD),
                role=1,
                status=0,
            )
        )
        db.commit()
        print(f"created admin: {ADMIN_USERNAME} / {ADMIN_PASSWORD}")
    finally:
        db.close()


if __name__ == "__main__":
    seed_admin()
