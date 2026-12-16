"""从 ORM 模型导出 MySQL DDL 到 sql/01_schema.sql。"""

from pathlib import Path

from sqlalchemy.dialects import mysql
from sqlalchemy.schema import CreateIndex, CreateTable

import app.models  # noqa: F401  确保模型注册
from app.db.base import Base

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_PATH = PROJECT_ROOT / "sql" / "01_schema.sql"

HEADER = """-- 由 app/models 自动导出，请勿手工修改
-- 生成命令：python -m app.scripts.export_ddl
SET NAMES utf8mb4;

CREATE DATABASE IF NOT EXISTS traffic_query
    DEFAULT CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE traffic_query;
"""


def export(path: str | Path | None = None) -> None:
    out = Path(path) if path else DEFAULT_PATH
    dialect = mysql.dialect()
    parts = [HEADER]

    for table in Base.metadata.sorted_tables:
        ddl = str(CreateTable(table).compile(dialect=dialect)).strip()
        parts.append(ddl + ";")
        parts.append("")

    for table in Base.metadata.sorted_tables:
        for index in sorted(table.indexes, key=lambda i: i.name or ""):
            ddl = str(CreateIndex(index).compile(dialect=dialect)).strip()
            parts.append(ddl + ";")
            parts.append("")

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(parts), encoding="utf-8")
    print(f"exported {len(Base.metadata.sorted_tables)} tables -> {out}")


if __name__ == "__main__":
    export()
