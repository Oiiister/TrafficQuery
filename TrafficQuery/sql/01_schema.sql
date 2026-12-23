-- 由 app/models 自动导出，请勿手工修改
-- 生成命令：python -m app.scripts.export_ddl
SET NAMES utf8mb4;

CREATE DATABASE IF NOT EXISTS traffic_query
    DEFAULT CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE traffic_query;

CREATE TABLE line (
	line_id INTEGER UNSIGNED NOT NULL COMMENT '线路编号' AUTO_INCREMENT, 
	line_name VARCHAR(50) NOT NULL COMMENT '线路名称，如 2号线', 
	color VARCHAR(7) COMMENT '线路颜色，如 #F17CB0', 
	operator VARCHAR(50) COMMENT '运营单位', 
	status TINYINT UNSIGNED NOT NULL COMMENT '0停运 1运营' DEFAULT 1, 
	first_time TIME COMMENT '首班时间', 
	last_time TIME COMMENT '末班时间', 
	PRIMARY KEY (line_id), 
	CONSTRAINT uq_line_name UNIQUE (line_name)
)CHARSET=utf8mb4 COMMENT='地铁线路表' COLLATE utf8mb4_unicode_ci;

CREATE TABLE station (
	station_id INTEGER UNSIGNED NOT NULL COMMENT '站点编号' AUTO_INCREMENT, 
	station_name VARCHAR(50) NOT NULL COMMENT '站名', 
	status TINYINT UNSIGNED NOT NULL COMMENT '0停用 1启用' DEFAULT 1, 
	district VARCHAR(30) COMMENT '所在区', 
	lat DECIMAL(9, 6) COMMENT '纬度', 
	lng DECIMAL(9, 6) COMMENT '经度', 
	parent_station_id INTEGER UNSIGNED COMMENT '父站（同站不同站台时使用）', 
	PRIMARY KEY (station_id), 
	CONSTRAINT uq_station_name UNIQUE (station_name), 
	FOREIGN KEY(parent_station_id) REFERENCES station (station_id) ON DELETE SET NULL
)CHARSET=utf8mb4 COMMENT='站点表' COLLATE utf8mb4_unicode_ci;

CREATE TABLE user (
	user_id INTEGER UNSIGNED NOT NULL COMMENT '用户编号' AUTO_INCREMENT, 
	username VARCHAR(50) NOT NULL COMMENT '登录名', 
	password_hash VARCHAR(100) NOT NULL COMMENT 'BCrypt 哈希', 
	`role` TINYINT UNSIGNED NOT NULL COMMENT '0普通用户 1管理员' DEFAULT 0, 
	phone VARCHAR(20) COMMENT '手机号', 
	status TINYINT UNSIGNED NOT NULL COMMENT '0正常 1禁用' DEFAULT 0, 
	created_at DATETIME NOT NULL COMMENT '注册时间' DEFAULT CURRENT_TIMESTAMP, 
	PRIMARY KEY (user_id), 
	CONSTRAINT uq_user_username UNIQUE (username)
)CHARSET=utf8mb4 COMMENT='用户表（普通用户与管理员）' COLLATE utf8mb4_unicode_ci;

CREATE TABLE favorite_plan (
	favorite_id INTEGER UNSIGNED NOT NULL COMMENT '收藏编号' AUTO_INCREMENT, 
	user_id INTEGER UNSIGNED NOT NULL COMMENT '用户', 
	from_station_id INTEGER UNSIGNED COMMENT '起点站（站点删除后置空）', 
	from_station_name VARCHAR(50) NOT NULL COMMENT '收藏时起点站名快照', 
	to_station_id INTEGER UNSIGNED COMMENT '终点站（站点删除后置空）', 
	to_station_name VARCHAR(50) NOT NULL COMMENT '收藏时终点站名快照', 
	plan_type VARCHAR(20) NOT NULL COMMENT '方案类型：直达 / 一次换乘 / 2次换乘…', 
	total_stops INTEGER UNSIGNED NOT NULL COMMENT '总站数' DEFAULT 0, 
	minutes INTEGER UNSIGNED NOT NULL COMMENT '预计分钟' DEFAULT 0, 
	transfers INTEGER UNSIGNED NOT NULL COMMENT '换乘次数' DEFAULT 0, 
	signature VARCHAR(255) NOT NULL COMMENT '方案指纹（线路与换乘站序列），用于去重', 
	plan_json TEXT NOT NULL COMMENT '方案分段快照（JSON 数组）', 
	created_at DATETIME NOT NULL COMMENT '收藏时间' DEFAULT CURRENT_TIMESTAMP, 
	PRIMARY KEY (favorite_id), 
	CONSTRAINT uq_favplan_user_sig UNIQUE (user_id, signature), 
	FOREIGN KEY(user_id) REFERENCES user (user_id) ON DELETE CASCADE, 
	CONSTRAINT fk_favplan_from_station FOREIGN KEY(from_station_id) REFERENCES station (station_id) ON DELETE SET NULL, 
	CONSTRAINT fk_favplan_to_station FOREIGN KEY(to_station_id) REFERENCES station (station_id) ON DELETE SET NULL
)CHARSET=utf8mb4 COMMENT='用户收藏方案表' COLLATE utf8mb4_unicode_ci;

CREATE TABLE line_station (
	id INTEGER UNSIGNED NOT NULL COMMENT '自增主键' AUTO_INCREMENT, 
	line_id INTEGER UNSIGNED NOT NULL COMMENT '线路', 
	station_id INTEGER UNSIGNED NOT NULL COMMENT '站点', 
	direction TINYINT UNSIGNED NOT NULL COMMENT '0上行 1下行', 
	seq INTEGER UNSIGNED NOT NULL COMMENT '站序，从 1 开始', 
	PRIMARY KEY (id), 
	CONSTRAINT uq_line_dir_seq UNIQUE (line_id, direction, seq), 
	CONSTRAINT uq_line_dir_station UNIQUE (line_id, direction, station_id), 
	FOREIGN KEY(line_id) REFERENCES line (line_id) ON DELETE CASCADE, 
	FOREIGN KEY(station_id) REFERENCES station (station_id) ON DELETE RESTRICT
)CHARSET=utf8mb4 COMMENT='线路站点表（站序）' COLLATE utf8mb4_unicode_ci;

CREATE TABLE query_log (
	query_id INTEGER UNSIGNED NOT NULL COMMENT '查询编号' AUTO_INCREMENT, 
	user_id INTEGER UNSIGNED COMMENT '用户，可空（匿名查询）', 
	from_station_id INTEGER UNSIGNED COMMENT '起点站（站点删除后置空）', 
	from_station_name VARCHAR(50) NOT NULL COMMENT '查询时起点站名快照', 
	to_station_id INTEGER UNSIGNED COMMENT '终点站（站点删除后置空）', 
	to_station_name VARCHAR(50) NOT NULL COMMENT '查询时终点站名快照', 
	result_count INTEGER UNSIGNED NOT NULL COMMENT '返回方案数' DEFAULT 0, 
	query_time DATETIME NOT NULL COMMENT '查询时间' DEFAULT CURRENT_TIMESTAMP, 
	PRIMARY KEY (query_id), 
	FOREIGN KEY(user_id) REFERENCES user (user_id) ON DELETE SET NULL, 
	CONSTRAINT fk_querylog_from_station FOREIGN KEY(from_station_id) REFERENCES station (station_id) ON DELETE SET NULL, 
	CONSTRAINT fk_querylog_to_station FOREIGN KEY(to_station_id) REFERENCES station (station_id) ON DELETE SET NULL
)CHARSET=utf8mb4 COMMENT='查询记录表' COLLATE utf8mb4_unicode_ci;

CREATE TABLE transfer (
	transfer_id INTEGER UNSIGNED NOT NULL COMMENT '换乘编号' AUTO_INCREMENT, 
	from_station_id INTEGER UNSIGNED NOT NULL COMMENT '下车/起点站', 
	to_station_id INTEGER UNSIGNED NOT NULL COMMENT '上车/终点站', 
	walk_minutes INTEGER UNSIGNED NOT NULL COMMENT '步行分钟，同站为 0' DEFAULT 0, 
	type TINYINT UNSIGNED NOT NULL COMMENT '0同站换乘 1出站虚拟换乘' DEFAULT 0, 
	PRIMARY KEY (transfer_id), 
	CONSTRAINT uq_transfer_pair UNIQUE (from_station_id, to_station_id), 
	CONSTRAINT ck_transfer_not_self CHECK (from_station_id <> to_station_id), 
	FOREIGN KEY(from_station_id) REFERENCES station (station_id) ON DELETE RESTRICT, 
	FOREIGN KEY(to_station_id) REFERENCES station (station_id) ON DELETE RESTRICT
)CHARSET=utf8mb4 COMMENT='换乘关系表' COLLATE utf8mb4_unicode_ci;

CREATE INDEX idx_favplan_user ON favorite_plan (user_id);

CREATE INDEX idx_ls_station ON line_station (station_id);

CREATE INDEX idx_query_from ON query_log (from_station_id);

CREATE INDEX idx_query_time ON query_log (query_time);

CREATE INDEX idx_query_to ON query_log (to_station_id);

CREATE INDEX idx_transfer_to ON transfer (to_station_id);
