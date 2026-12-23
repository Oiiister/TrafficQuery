"""创建站点数据变更日志表及触发器（可重复执行）。

只记录 station 表的数据变化，不记录管理员身份：
- INSERT      新增站点
- UPDATE      修改站名、所在区、坐标等
- ENABLE      启用站点（status 0 -> 1）
- DISABLE     停用站点（status 1 -> 0）
- DELETE      删除站点

执行方式：
    python -m app.scripts.migrate_station_change_log
"""

from sqlalchemy.engine import Engine

from app.db.session import engine

TABLE_NAME = "station_change_log"

CREATE_TABLE_SQL = f"""
CREATE TABLE IF NOT EXISTS `{TABLE_NAME}` (
    `log_id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '日志编号',
    `station_id` INT UNSIGNED NOT NULL COMMENT '站点编号快照',
    `station_name` VARCHAR(50) NOT NULL COMMENT '站点名称快照',
    `action` VARCHAR(16) NOT NULL COMMENT 'INSERT/UPDATE/ENABLE/DISABLE/DELETE',
    `old_data` JSON NULL COMMENT '变更前数据',
    `new_data` JSON NULL COMMENT '变更后数据',
    `changed_fields` VARCHAR(255) NULL COMMENT '发生变化的字段',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '变更时间',
    PRIMARY KEY (`log_id`),
    KEY `idx_station_change_log_station_time` (`station_id`, `created_at`),
    KEY `idx_station_change_log_action_time` (`action`, `created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='站点数据变更日志';
"""

INSERT_TRIGGER = """
CREATE TRIGGER `trg_station_change_ai`
AFTER INSERT ON `station`
FOR EACH ROW
BEGIN
    IF COALESCE(@skip_station_change_log, 0) = 0 THEN
        INSERT INTO `station_change_log`
            (`station_id`, `station_name`, `action`, `old_data`, `new_data`, `changed_fields`)
        VALUES
            (
                NEW.station_id,
                NEW.station_name,
                'INSERT',
                NULL,
                JSON_OBJECT(
                    'station_name', NEW.station_name,
                    'status', NEW.status,
                    'district', NEW.district,
                    'lat', NEW.lat,
                    'lng', NEW.lng,
                    'parent_station_id', NEW.parent_station_id
                ),
                NULL
            );
    END IF;
END
"""

UPDATE_TRIGGER = """
CREATE TRIGGER `trg_station_change_au`
AFTER UPDATE ON `station`
FOR EACH ROW
BEGIN
    IF COALESCE(@skip_station_change_log, 0) = 0
       AND NOT (
           OLD.station_name <=> NEW.station_name
           AND OLD.status <=> NEW.status
           AND OLD.district <=> NEW.district
           AND OLD.lat <=> NEW.lat
           AND OLD.lng <=> NEW.lng
           AND OLD.parent_station_id <=> NEW.parent_station_id
       )
    THEN
        INSERT INTO `station_change_log`
            (`station_id`, `station_name`, `action`, `old_data`, `new_data`, `changed_fields`)
        VALUES
            (
                NEW.station_id,
                NEW.station_name,
                CASE
                    WHEN OLD.status = 1 AND NEW.status = 0 THEN 'DISABLE'
                    WHEN OLD.status = 0 AND NEW.status = 1 THEN 'ENABLE'
                    ELSE 'UPDATE'
                END,
                JSON_OBJECT(
                    'station_name', OLD.station_name,
                    'status', OLD.status,
                    'district', OLD.district,
                    'lat', OLD.lat,
                    'lng', OLD.lng,
                    'parent_station_id', OLD.parent_station_id
                ),
                JSON_OBJECT(
                    'station_name', NEW.station_name,
                    'status', NEW.status,
                    'district', NEW.district,
                    'lat', NEW.lat,
                    'lng', NEW.lng,
                    'parent_station_id', NEW.parent_station_id
                ),
                CONCAT_WS(
                    ', ',
                    IF(NOT (OLD.station_name <=> NEW.station_name), 'station_name', NULL),
                    IF(NOT (OLD.status <=> NEW.status), 'status', NULL),
                    IF(NOT (OLD.district <=> NEW.district), 'district', NULL),
                    IF(NOT (OLD.lat <=> NEW.lat), 'lat', NULL),
                    IF(NOT (OLD.lng <=> NEW.lng), 'lng', NULL),
                    IF(NOT (OLD.parent_station_id <=> NEW.parent_station_id), 'parent_station_id', NULL)
                )
            );
    END IF;
END
"""

DELETE_TRIGGER = """
CREATE TRIGGER `trg_station_change_ad`
AFTER DELETE ON `station`
FOR EACH ROW
BEGIN
    IF COALESCE(@skip_station_change_log, 0) = 0 THEN
        INSERT INTO `station_change_log`
            (`station_id`, `station_name`, `action`, `old_data`, `new_data`, `changed_fields`)
        VALUES
            (
                OLD.station_id,
                OLD.station_name,
                'DELETE',
                JSON_OBJECT(
                    'station_name', OLD.station_name,
                    'status', OLD.status,
                    'district', OLD.district,
                    'lat', OLD.lat,
                    'lng', OLD.lng,
                    'parent_station_id', OLD.parent_station_id
                ),
                NULL,
                NULL
            );
    END IF;
END
"""

TRIGGERS = {
    "trg_station_change_ai": INSERT_TRIGGER,
    "trg_station_change_au": UPDATE_TRIGGER,
    "trg_station_change_ad": DELETE_TRIGGER,
}


def migrate(target_engine: Engine = engine) -> None:
    with target_engine.begin() as conn:
        conn.exec_driver_sql(CREATE_TABLE_SQL)
        for name, ddl in TRIGGERS.items():
            conn.exec_driver_sql(f"DROP TRIGGER IF EXISTS `{name}`")
            conn.exec_driver_sql(ddl)
    print(f"station change log ready: {TABLE_NAME}, {len(TRIGGERS)} trigger(s)")


if __name__ == "__main__":
    migrate()
