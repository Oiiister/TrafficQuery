"""增量迁移：站点状态、历史/收藏站名快照与可删除站点外键。

脚本可重复执行。新建数据库直接使用 sql/01_schema.sql 即可，无需运行本脚本。
"""

from sqlalchemy import inspect, text

from app.db.session import engine

SNAPSHOT_COLUMNS = {
    "query_log": (
        ("from_station_name", "起点站名快照", "from_station_id"),
        ("to_station_name", "终点站名快照", "to_station_id"),
    ),
    "favorite_plan": (
        ("from_station_name", "起点站名快照", "from_station_id"),
        ("to_station_name", "终点站名快照", "to_station_id"),
    ),
}


def _column_names(table: str) -> set[str]:
    return {column["name"] for column in inspect(engine).get_columns(table)}


def _add_column_if_missing(table: str, column: str, ddl: str) -> None:
    if column in _column_names(table):
        return
    with engine.begin() as conn:
        conn.execute(text(f"ALTER TABLE `{table}` ADD COLUMN {ddl}"))
    print(f"added {table}.{column}")


def _backfill_snapshots(table: str) -> None:
    columns = _column_names(table)
    if {"from_station_name", "to_station_name"} <= columns:
        with engine.begin() as conn:
            conn.execute(
                text(
                    f"""
                    UPDATE `{table}` AS target
                    JOIN station AS from_station
                      ON from_station.station_id = target.from_station_id
                    JOIN station AS to_station
                      ON to_station.station_id = target.to_station_id
                    SET target.from_station_name = COALESCE(
                            NULLIF(target.from_station_name, ''), from_station.station_name
                        ),
                        target.to_station_name = COALESCE(
                            NULLIF(target.to_station_name, ''), to_station.station_name
                        )
                    WHERE target.from_station_id IS NOT NULL
                      AND target.to_station_id IS NOT NULL
                    """
                )
            )


def _ensure_set_null_fk(table: str, column: str, constraint_name: str) -> None:
    inspector = inspect(engine)
    matching = [
        fk
        for fk in inspector.get_foreign_keys(table)
        if fk.get("constrained_columns") == [column]
        and fk.get("referred_table") == "station"
    ]

    if any((fk.get("options") or {}).get("ondelete") == "SET NULL" for fk in matching):
        return

    with engine.begin() as conn:
        for fk in matching:
            name = fk.get("name")
            if name:
                conn.execute(text(f"ALTER TABLE `{table}` DROP FOREIGN KEY `{name}`"))
        conn.execute(
            text(
                f"""
                ALTER TABLE `{table}`
                ADD CONSTRAINT `{constraint_name}`
                FOREIGN KEY (`{column}`) REFERENCES station (`station_id`)
                ON DELETE SET NULL
                """
            )
        )
    print(f"updated {table}.{column} -> station ON DELETE SET NULL")


def migrate() -> None:
    _add_column_if_missing(
        "station",
        "status",
        "`status` TINYINT UNSIGNED NOT NULL DEFAULT 1 "
        "COMMENT '0停用 1启用' AFTER `station_name`",
    )

    for table, specs in SNAPSHOT_COLUMNS.items():
        for name, comment, after in specs:
            _add_column_if_missing(
                table,
                name,
                f"`{name}` VARCHAR(50) NULL COMMENT '{comment}' AFTER `{after}`",
            )

        _backfill_snapshots(table)

        columns = _column_names(table)
        with engine.begin() as conn:
            conn.execute(
                text(
                    f"""
                    ALTER TABLE `{table}`
                    MODIFY COLUMN `from_station_id` INTEGER UNSIGNED NULL
                        COMMENT '起点站（站点删除后置空）',
                    MODIFY COLUMN `to_station_id` INTEGER UNSIGNED NULL
                        COMMENT '终点站（站点删除后置空）',
                    MODIFY COLUMN `from_station_name` VARCHAR(50) NOT NULL
                        COMMENT '起点站名快照',
                    MODIFY COLUMN `to_station_name` VARCHAR(50) NOT NULL
                        COMMENT '终点站名快照'
                    """
                )
            )

        prefix = "fk_querylog" if table == "query_log" else "fk_favplan"
        _ensure_set_null_fk(table, "from_station_id", f"{prefix}_from_station")
        _ensure_set_null_fk(table, "to_station_id", f"{prefix}_to_station")

    print("station management migration complete")


if __name__ == "__main__":
    migrate()
