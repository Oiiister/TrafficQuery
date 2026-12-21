"""执行 sql/01_schema.sql，建库建表。"""

from pathlib import Path

import pymysql
from sqlalchemy.engine import make_url

from app.core.config import settings

SCHEMA_PATH = Path(__file__).resolve().parents[3] / "sql" / "01_schema.sql"


def apply_schema() -> None:
    url = make_url(settings.database_url)
    conn = pymysql.connect(
        host=url.host,
        port=url.port or 3306,
        user=url.username,
        password=url.password,
        charset="utf8mb4",
        client_flag=pymysql.constants.CLIENT.MULTI_STATEMENTS,
    )
    try:
        with conn.cursor() as cur:
            cur.execute(SCHEMA_PATH.read_text(encoding="utf-8"))
            while cur.nextset():
                pass
        conn.commit()
    finally:
        conn.close()
    print(f"schema applied: {SCHEMA_PATH}")


if __name__ == "__main__":
    apply_schema()
