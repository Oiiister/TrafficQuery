"""创建用户/线路/换乘数据变更日志表及触发器（可重复执行）。

记录范围：
- user_change_log：新增、编辑、启用/禁用、重置密码、删除
- line_change_log：新增、编辑、启用/停运、删除
- line_station_change_log：线路站点分配、站序调整、删除
- transfer_change_log：新增、编辑、删除

触发器只记录数据本身的变化，不记录管理员身份；日志表不设置业务外键，
数据删除后仍保留快照。用户密码只记录是否变化，不记录 password_hash。

执行方式：
    python -m app.scripts.migrate_admin_change_logs
"""

from sqlalchemy.engine import Engine

from app.db.session import engine

USER_TABLE = "user_change_log"
LINE_TABLE = "line_change_log"
LINE_STATION_TABLE = "line_station_change_log"
TRANSFER_TABLE = "transfer_change_log"

CREATE_USER_TABLE_SQL = f"""
CREATE TABLE IF NOT EXISTS `{USER_TABLE}` (
    `log_id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '日志编号',
    `user_id` INT UNSIGNED NOT NULL COMMENT '用户编号快照',
    `username` VARCHAR(50) NOT NULL COMMENT '用户名快照',
    `action` VARCHAR(20) NOT NULL COMMENT 'INSERT/UPDATE/ENABLE/DISABLE/RESET_PASSWORD/DELETE',
    `old_data` JSON NULL COMMENT '变更前数据',
    `new_data` JSON NULL COMMENT '变更后数据',
    `changed_fields` VARCHAR(255) NULL COMMENT '发生变化的字段',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '变更时间',
    PRIMARY KEY (`log_id`),
    KEY `idx_user_change_log_user_time` (`user_id`, `created_at`),
    KEY `idx_user_change_log_action_time` (`action`, `created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户数据变更日志';
"""

CREATE_LINE_TABLE_SQL = f"""
CREATE TABLE IF NOT EXISTS `{LINE_TABLE}` (
    `log_id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '日志编号',
    `line_id` INT UNSIGNED NOT NULL COMMENT '线路编号快照',
    `line_name` VARCHAR(50) NOT NULL COMMENT '线路名称快照',
    `action` VARCHAR(16) NOT NULL COMMENT 'INSERT/UPDATE/ENABLE/DISABLE/DELETE',
    `old_data` JSON NULL COMMENT '变更前数据',
    `new_data` JSON NULL COMMENT '变更后数据',
    `changed_fields` VARCHAR(255) NULL COMMENT '发生变化的字段',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '变更时间',
    PRIMARY KEY (`log_id`),
    KEY `idx_line_change_log_line_time` (`line_id`, `created_at`),
    KEY `idx_line_change_log_action_time` (`action`, `created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='线路数据变更日志';
"""

CREATE_LINE_STATION_TABLE_SQL = f"""
CREATE TABLE IF NOT EXISTS `{LINE_STATION_TABLE}` (
    `log_id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '日志编号',
    `line_id` INT UNSIGNED NOT NULL COMMENT '线路编号快照',
    `station_id` INT UNSIGNED NOT NULL COMMENT '站点编号快照',
    `action` VARCHAR(16) NOT NULL COMMENT 'INSERT/UPDATE/DELETE',
    `old_data` JSON NULL COMMENT '变更前数据',
    `new_data` JSON NULL COMMENT '变更后数据',
    `changed_fields` VARCHAR(255) NULL COMMENT '发生变化的字段',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '变更时间',
    PRIMARY KEY (`log_id`),
    KEY `idx_line_station_change_log_line_time` (`line_id`, `created_at`),
    KEY `idx_line_station_change_log_station_time` (`station_id`, `created_at`),
    KEY `idx_line_station_change_log_action_time` (`action`, `created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='线路站点数据变更日志';
"""

CREATE_TRANSFER_TABLE_SQL = f"""
CREATE TABLE IF NOT EXISTS `{TRANSFER_TABLE}` (
    `log_id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '日志编号',
    `transfer_id` INT UNSIGNED NOT NULL COMMENT '换乘编号快照',
    `from_station_id` INT UNSIGNED NOT NULL COMMENT '下车/起点站编号快照',
    `from_station_name` VARCHAR(50) NOT NULL DEFAULT '' COMMENT '下车/起点站名快照',
    `to_station_id` INT UNSIGNED NOT NULL COMMENT '上车/终点站编号快照',
    `to_station_name` VARCHAR(50) NOT NULL DEFAULT '' COMMENT '上车/终点站名快照',
    `action` VARCHAR(16) NOT NULL COMMENT 'INSERT/UPDATE/DELETE',
    `old_data` JSON NULL COMMENT '变更前数据',
    `new_data` JSON NULL COMMENT '变更后数据',
    `changed_fields` VARCHAR(255) NULL COMMENT '发生变化的字段',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '变更时间',
    PRIMARY KEY (`log_id`),
    KEY `idx_transfer_change_log_transfer_time` (`transfer_id`, `created_at`),
    KEY `idx_transfer_change_log_action_time` (`action`, `created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='换乘数据变更日志';
"""

USER_INSERT_TRIGGER = f"""
CREATE TRIGGER `trg_user_change_ai`
AFTER INSERT ON `user`
FOR EACH ROW
BEGIN
    IF COALESCE(@skip_change_log, 0) = 0 THEN
        INSERT INTO `{USER_TABLE}`
            (`user_id`, `username`, `action`, `old_data`, `new_data`, `changed_fields`)
        VALUES
            (
                NEW.user_id,
                NEW.username,
                'INSERT',
                NULL,
                JSON_OBJECT(
                    'username', NEW.username,
                    'role', NEW.`role`,
                    'phone', NEW.phone,
                    'status', NEW.status,
                    'created_at', NEW.created_at
                ),
                NULL
            );
    END IF;
END
"""

USER_UPDATE_TRIGGER = f"""
CREATE TRIGGER `trg_user_change_au`
AFTER UPDATE ON `user`
FOR EACH ROW
BEGIN
    IF COALESCE(@skip_change_log, 0) = 0
       AND NOT (
           OLD.username <=> NEW.username
           AND OLD.`role` <=> NEW.`role`
           AND OLD.phone <=> NEW.phone
           AND OLD.status <=> NEW.status
           AND OLD.password_hash <=> NEW.password_hash
       )
    THEN
        INSERT INTO `{USER_TABLE}`
            (`user_id`, `username`, `action`, `old_data`, `new_data`, `changed_fields`)
        VALUES
            (
                NEW.user_id,
                NEW.username,
                CASE
                    WHEN OLD.status = 0 AND NEW.status = 1 THEN 'DISABLE'
                    WHEN OLD.status = 1 AND NEW.status = 0 THEN 'ENABLE'
                    WHEN NOT (OLD.password_hash <=> NEW.password_hash)
                         AND OLD.username <=> NEW.username
                         AND OLD.`role` <=> NEW.`role`
                         AND OLD.phone <=> NEW.phone
                         AND OLD.status <=> NEW.status
                    THEN 'RESET_PASSWORD'
                    ELSE 'UPDATE'
                END,
                JSON_OBJECT(
                    'username', OLD.username,
                    'role', OLD.`role`,
                    'phone', OLD.phone,
                    'status', OLD.status,
                    'created_at', OLD.created_at
                ),
                JSON_OBJECT(
                    'username', NEW.username,
                    'role', NEW.`role`,
                    'phone', NEW.phone,
                    'status', NEW.status,
                    'created_at', NEW.created_at
                ),
                CONCAT_WS(
                    ', ',
                    IF(NOT (OLD.username <=> NEW.username), 'username', NULL),
                    IF(NOT (OLD.`role` <=> NEW.`role`), 'role', NULL),
                    IF(NOT (OLD.phone <=> NEW.phone), 'phone', NULL),
                    IF(NOT (OLD.status <=> NEW.status), 'status', NULL),
                    IF(NOT (OLD.password_hash <=> NEW.password_hash), 'password_hash', NULL)
                )
            );
    END IF;
END
"""

USER_DELETE_TRIGGER = f"""
CREATE TRIGGER `trg_user_change_ad`
AFTER DELETE ON `user`
FOR EACH ROW
BEGIN
    IF COALESCE(@skip_change_log, 0) = 0 THEN
        INSERT INTO `{USER_TABLE}`
            (`user_id`, `username`, `action`, `old_data`, `new_data`, `changed_fields`)
        VALUES
            (
                OLD.user_id,
                OLD.username,
                'DELETE',
                JSON_OBJECT(
                    'username', OLD.username,
                    'role', OLD.`role`,
                    'phone', OLD.phone,
                    'status', OLD.status,
                    'created_at', OLD.created_at
                ),
                NULL,
                NULL
            );
    END IF;
END
"""

LINE_INSERT_TRIGGER = f"""
CREATE TRIGGER `trg_line_change_ai`
AFTER INSERT ON `line`
FOR EACH ROW
BEGIN
    IF COALESCE(@skip_change_log, 0) = 0 THEN
        INSERT INTO `{LINE_TABLE}`
            (`line_id`, `line_name`, `action`, `old_data`, `new_data`, `changed_fields`)
        VALUES
            (
                NEW.line_id,
                NEW.line_name,
                'INSERT',
                NULL,
                JSON_OBJECT(
                    'line_name', NEW.line_name,
                    'color', NEW.color,
                    'operator', NEW.operator,
                    'status', NEW.status,
                    'first_time', NEW.first_time,
                    'last_time', NEW.last_time
                ),
                NULL
            );
    END IF;
END
"""

LINE_UPDATE_TRIGGER = f"""
CREATE TRIGGER `trg_line_change_au`
AFTER UPDATE ON `line`
FOR EACH ROW
BEGIN
    IF COALESCE(@skip_change_log, 0) = 0
       AND NOT (
           OLD.line_name <=> NEW.line_name
           AND OLD.color <=> NEW.color
           AND OLD.operator <=> NEW.operator
           AND OLD.status <=> NEW.status
           AND OLD.first_time <=> NEW.first_time
           AND OLD.last_time <=> NEW.last_time
       )
    THEN
        INSERT INTO `{LINE_TABLE}`
            (`line_id`, `line_name`, `action`, `old_data`, `new_data`, `changed_fields`)
        VALUES
            (
                NEW.line_id,
                NEW.line_name,
                CASE
                    WHEN OLD.status = 1 AND NEW.status = 0 THEN 'DISABLE'
                    WHEN OLD.status = 0 AND NEW.status = 1 THEN 'ENABLE'
                    ELSE 'UPDATE'
                END,
                JSON_OBJECT(
                    'line_name', OLD.line_name,
                    'color', OLD.color,
                    'operator', OLD.operator,
                    'status', OLD.status,
                    'first_time', OLD.first_time,
                    'last_time', OLD.last_time
                ),
                JSON_OBJECT(
                    'line_name', NEW.line_name,
                    'color', NEW.color,
                    'operator', NEW.operator,
                    'status', NEW.status,
                    'first_time', NEW.first_time,
                    'last_time', NEW.last_time
                ),
                CONCAT_WS(
                    ', ',
                    IF(NOT (OLD.line_name <=> NEW.line_name), 'line_name', NULL),
                    IF(NOT (OLD.color <=> NEW.color), 'color', NULL),
                    IF(NOT (OLD.operator <=> NEW.operator), 'operator', NULL),
                    IF(NOT (OLD.status <=> NEW.status), 'status', NULL),
                    IF(NOT (OLD.first_time <=> NEW.first_time), 'first_time', NULL),
                    IF(NOT (OLD.last_time <=> NEW.last_time), 'last_time', NULL)
                )
            );
    END IF;
END
"""

LINE_DELETE_TRIGGER = f"""
CREATE TRIGGER `trg_line_change_ad`
AFTER DELETE ON `line`
FOR EACH ROW
BEGIN
    IF COALESCE(@skip_change_log, 0) = 0 THEN
        INSERT INTO `{LINE_TABLE}`
            (`line_id`, `line_name`, `action`, `old_data`, `new_data`, `changed_fields`)
        VALUES
            (
                OLD.line_id,
                OLD.line_name,
                'DELETE',
                JSON_OBJECT(
                    'line_name', OLD.line_name,
                    'color', OLD.color,
                    'operator', OLD.operator,
                    'status', OLD.status,
                    'first_time', OLD.first_time,
                    'last_time', OLD.last_time
                ),
                NULL,
                NULL
            );
    END IF;
END
"""

LINE_STATION_INSERT_TRIGGER = f"""
CREATE TRIGGER `trg_line_station_change_ai`
AFTER INSERT ON `line_station`
FOR EACH ROW
BEGIN
    IF COALESCE(@skip_change_log, 0) = 0 THEN
        INSERT INTO `{LINE_STATION_TABLE}`
            (`line_id`, `station_id`, `action`, `old_data`, `new_data`, `changed_fields`)
        VALUES
            (
                NEW.line_id,
                NEW.station_id,
                'INSERT',
                NULL,
                JSON_OBJECT(
                    'line_id', NEW.line_id,
                    'station_id', NEW.station_id,
                    'direction', NEW.direction,
                    'seq', NEW.seq
                ),
                NULL
            );
    END IF;
END
"""

LINE_STATION_UPDATE_TRIGGER = f"""
CREATE TRIGGER `trg_line_station_change_au`
AFTER UPDATE ON `line_station`
FOR EACH ROW
BEGIN
    IF COALESCE(@skip_change_log, 0) = 0
       AND NOT (
           OLD.line_id <=> NEW.line_id
           AND OLD.station_id <=> NEW.station_id
           AND OLD.direction <=> NEW.direction
           AND OLD.seq <=> NEW.seq
       )
    THEN
        INSERT INTO `{LINE_STATION_TABLE}`
            (`line_id`, `station_id`, `action`, `old_data`, `new_data`, `changed_fields`)
        VALUES
            (
                NEW.line_id,
                NEW.station_id,
                'UPDATE',
                JSON_OBJECT(
                    'line_id', OLD.line_id,
                    'station_id', OLD.station_id,
                    'direction', OLD.direction,
                    'seq', OLD.seq
                ),
                JSON_OBJECT(
                    'line_id', NEW.line_id,
                    'station_id', NEW.station_id,
                    'direction', NEW.direction,
                    'seq', NEW.seq
                ),
                CONCAT_WS(
                    ', ',
                    IF(NOT (OLD.line_id <=> NEW.line_id), 'line_id', NULL),
                    IF(NOT (OLD.station_id <=> NEW.station_id), 'station_id', NULL),
                    IF(NOT (OLD.direction <=> NEW.direction), 'direction', NULL),
                    IF(NOT (OLD.seq <=> NEW.seq), 'seq', NULL)
                )
            );
    END IF;
END
"""

LINE_STATION_DELETE_TRIGGER = f"""
CREATE TRIGGER `trg_line_station_change_ad`
AFTER DELETE ON `line_station`
FOR EACH ROW
BEGIN
    IF COALESCE(@skip_change_log, 0) = 0 THEN
        INSERT INTO `{LINE_STATION_TABLE}`
            (`line_id`, `station_id`, `action`, `old_data`, `new_data`, `changed_fields`)
        VALUES
            (
                OLD.line_id,
                OLD.station_id,
                'DELETE',
                JSON_OBJECT(
                    'line_id', OLD.line_id,
                    'station_id', OLD.station_id,
                    'direction', OLD.direction,
                    'seq', OLD.seq
                ),
                NULL,
                NULL
            );
    END IF;
END
"""

TRANSFER_INSERT_TRIGGER = f"""
CREATE TRIGGER `trg_transfer_change_ai`
AFTER INSERT ON `transfer`
FOR EACH ROW
BEGIN
    IF COALESCE(@skip_change_log, 0) = 0 THEN
        INSERT INTO `{TRANSFER_TABLE}`
            (`transfer_id`, `from_station_id`, `from_station_name`,
             `to_station_id`, `to_station_name`, `action`, `old_data`, `new_data`, `changed_fields`)
        VALUES
            (
                NEW.transfer_id,
                NEW.from_station_id,
                COALESCE((SELECT s.station_name FROM station s WHERE s.station_id = NEW.from_station_id), ''),
                NEW.to_station_id,
                COALESCE((SELECT s.station_name FROM station s WHERE s.station_id = NEW.to_station_id), ''),
                'INSERT',
                NULL,
                JSON_OBJECT(
                    'from_station_id', NEW.from_station_id,
                    'to_station_id', NEW.to_station_id,
                    'walk_minutes', NEW.walk_minutes,
                    'type', NEW.`type`
                ),
                NULL
            );
    END IF;
END
"""

TRANSFER_UPDATE_TRIGGER = f"""
CREATE TRIGGER `trg_transfer_change_au`
AFTER UPDATE ON `transfer`
FOR EACH ROW
BEGIN
    IF COALESCE(@skip_change_log, 0) = 0
       AND NOT (
           OLD.from_station_id <=> NEW.from_station_id
           AND OLD.to_station_id <=> NEW.to_station_id
           AND OLD.walk_minutes <=> NEW.walk_minutes
           AND OLD.`type` <=> NEW.`type`
       )
    THEN
        INSERT INTO `{TRANSFER_TABLE}`
            (`transfer_id`, `from_station_id`, `from_station_name`,
             `to_station_id`, `to_station_name`, `action`, `old_data`, `new_data`, `changed_fields`)
        VALUES
            (
                NEW.transfer_id,
                NEW.from_station_id,
                COALESCE((SELECT s.station_name FROM station s WHERE s.station_id = NEW.from_station_id), ''),
                NEW.to_station_id,
                COALESCE((SELECT s.station_name FROM station s WHERE s.station_id = NEW.to_station_id), ''),
                'UPDATE',
                JSON_OBJECT(
                    'from_station_id', OLD.from_station_id,
                    'to_station_id', OLD.to_station_id,
                    'walk_minutes', OLD.walk_minutes,
                    'type', OLD.`type`
                ),
                JSON_OBJECT(
                    'from_station_id', NEW.from_station_id,
                    'to_station_id', NEW.to_station_id,
                    'walk_minutes', NEW.walk_minutes,
                    'type', NEW.`type`
                ),
                CONCAT_WS(
                    ', ',
                    IF(NOT (OLD.from_station_id <=> NEW.from_station_id), 'from_station_id', NULL),
                    IF(NOT (OLD.to_station_id <=> NEW.to_station_id), 'to_station_id', NULL),
                    IF(NOT (OLD.walk_minutes <=> NEW.walk_minutes), 'walk_minutes', NULL),
                    IF(NOT (OLD.`type` <=> NEW.`type`), 'type', NULL)
                )
            );
    END IF;
END
"""

TRANSFER_DELETE_TRIGGER = f"""
CREATE TRIGGER `trg_transfer_change_ad`
AFTER DELETE ON `transfer`
FOR EACH ROW
BEGIN
    IF COALESCE(@skip_change_log, 0) = 0 THEN
        INSERT INTO `{TRANSFER_TABLE}`
            (`transfer_id`, `from_station_id`, `from_station_name`,
             `to_station_id`, `to_station_name`, `action`, `old_data`, `new_data`, `changed_fields`)
        VALUES
            (
                OLD.transfer_id,
                OLD.from_station_id,
                COALESCE((SELECT s.station_name FROM station s WHERE s.station_id = OLD.from_station_id), ''),
                OLD.to_station_id,
                COALESCE((SELECT s.station_name FROM station s WHERE s.station_id = OLD.to_station_id), ''),
                'DELETE',
                JSON_OBJECT(
                    'from_station_id', OLD.from_station_id,
                    'to_station_id', OLD.to_station_id,
                    'walk_minutes', OLD.walk_minutes,
                    'type', OLD.`type`
                ),
                NULL,
                NULL
            );
    END IF;
END
"""

TABLES = (
    CREATE_USER_TABLE_SQL,
    CREATE_LINE_TABLE_SQL,
    CREATE_LINE_STATION_TABLE_SQL,
    CREATE_TRANSFER_TABLE_SQL,
)

TRIGGERS = {
    "trg_user_change_ai": USER_INSERT_TRIGGER,
    "trg_user_change_au": USER_UPDATE_TRIGGER,
    "trg_user_change_ad": USER_DELETE_TRIGGER,
    "trg_line_change_ai": LINE_INSERT_TRIGGER,
    "trg_line_change_au": LINE_UPDATE_TRIGGER,
    "trg_line_change_ad": LINE_DELETE_TRIGGER,
    "trg_line_station_change_ai": LINE_STATION_INSERT_TRIGGER,
    "trg_line_station_change_au": LINE_STATION_UPDATE_TRIGGER,
    "trg_line_station_change_ad": LINE_STATION_DELETE_TRIGGER,
    "trg_transfer_change_ai": TRANSFER_INSERT_TRIGGER,
    "trg_transfer_change_au": TRANSFER_UPDATE_TRIGGER,
    "trg_transfer_change_ad": TRANSFER_DELETE_TRIGGER,
}


def migrate(target_engine: Engine = engine) -> None:
    with target_engine.begin() as conn:
        for ddl in TABLES:
            conn.exec_driver_sql(ddl)
        for name, ddl in TRIGGERS.items():
            conn.exec_driver_sql(f"DROP TRIGGER IF EXISTS `{name}`")
            conn.exec_driver_sql(ddl)
    print(
        "admin change logs ready: "
        f"{USER_TABLE}, {LINE_TABLE}, {LINE_STATION_TABLE}, {TRANSFER_TABLE}; "
        f"{len(TRIGGERS)} trigger(s)"
    )


if __name__ == "__main__":
    migrate()
