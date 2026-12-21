-- =====================================================================
-- 02_seed.sql  线路 / 站点 / 站序种子数据（由分线路文件自动生成）
--
-- ★ 请勿手工修改本文件 ★
--   事实来源：sql/seed/line_*.sql
--   重新生成：python -m app.scripts.build_seed
--
-- 执行方式：mysql -u root -p < sql/02_seed.sql
--
-- 站点 ID 规则：station_id / line_station.id 全部由 AUTO_INCREMENT 生成，
--   不承载业务含义；业务唯一性由 station 表的 uq_station_name(站名) 保证。
--   同站换乘（如 宏图大道、街道口）靠站名自动合并为同一行。
-- =====================================================================
SET NAMES utf8mb4;
USE traffic_query;

-- ############ STEP 1 · 重置站序 ############
-- 要清理的线路号从各线路文件里自动提取，新增线路时无需改本脚本。
DELETE FROM line_station WHERE line_id IN (2, 8);
ALTER TABLE line_station AUTO_INCREMENT = 1;

-- ############ STEP 2 · line_02.sql（sql/seed/line_02.sql） ############

-- =====================================================================
-- seed/line_02.sql  2 号线：天河机场 ↔ 佛祖岭，38 站
-- 数据来源：高德地图 武汉市地铁站点数据，已人工核对
-- 本文件自包含：可单独执行；全量重建请走 sql/02_seed.sql（会重置自增）
-- =====================================================================

-- ---------- [线路] upsert（不删除 favorite 收藏） ----------
INSERT INTO line (line_id, line_name, color, operator, status, first_time, last_time) VALUES
  (2, '2号线', '#F17CB0', '武汉地铁', 1, '06:00:00', '23:30:00')
AS nv ON DUPLICATE KEY UPDATE
  line_name = nv.line_name, color = nv.color, operator = nv.operator,
  status = nv.status, first_time = nv.first_time, last_time = nv.last_time;

-- ---------- [站点] 38 个站名，共用站靠 uq_station_name 自动合并 ----------
-- 站名已存在时只刷新坐标，station_id 保持不变。
INSERT INTO station (station_name, lat, lng) VALUES
  ('天河机场', 30.770624, 114.216618),
  ('航空总部', 30.732481, 114.227261),
  ('宋家岗', 30.723137, 114.237299),
  ('巨龙大道', 30.711596, 114.253845),
  ('盘龙城', 30.700235, 114.259544),
  ('宏图大道', 30.670353, 114.277759),
  ('常青城', 30.658775, 114.255060),
  ('金银潭', 30.650412, 114.242807),
  ('常青花园', 30.640564, 114.242435),
  ('长港路', 30.627168, 114.246021),
  ('汉口火车站', 30.615485, 114.254961),
  ('范湖', 30.607717, 114.261086),
  ('王家墩东', 30.594245, 114.263288),
  ('青年路', 30.585762, 114.264757),
  ('中山公园', 30.581962, 114.272845),
  ('循礼门', 30.585234, 114.285992),
  ('江汉路', 30.579581, 114.292306),
  ('积玉桥', 30.561284, 114.308679),
  ('螃蟹岬', 30.553333, 114.317476),
  ('小龟山', 30.551108, 114.326520),
  ('洪山广场', 30.545298, 114.336354),
  ('中南路', 30.537528, 114.332959),
  ('宝通寺', 30.530349, 114.341206),
  ('街道口', 30.526597, 114.353503),
  ('广埠屯', 30.522437, 114.364207),
  ('虎泉', 30.512359, 114.370478),
  ('杨家湾', 30.505122, 114.382732),
  ('光谷广场', 30.506016, 114.398936),
  ('珞雄路', 30.506941, 114.404837),
  ('华中科技大学', 30.507410, 114.414237),
  ('光谷大道', 30.506535, 114.423817),
  ('佳园路', 30.500021, 114.430905),
  ('武汉东站', 30.486956, 114.431755),
  ('黄龙山路', 30.477465, 114.429936),
  ('金融港北', 30.461963, 114.420416),
  ('秀湖', 30.447747, 114.421034),
  ('藏龙东街', 30.437026, 114.429655),
  ('佛祖岭', 30.438671, 114.439777)
AS nv
ON DUPLICATE KEY UPDATE lat = nv.lat, lng = nv.lng;

-- ---------- [上行站序] direction = 0 ----------
-- 站点 id 现查现用（JOIN 站名），不手写数字。
DELETE FROM line_station WHERE line_id = 2 AND direction = 0;
INSERT INTO line_station (line_id, station_id, direction, seq)
SELECT v.line_id, s.station_id, 0, v.seq
FROM (
          SELECT 2 AS line_id, '天河机场' AS station_name, 1 AS seq
  UNION ALL SELECT 2, '航空总部', 2
  UNION ALL SELECT 2, '宋家岗', 3
  UNION ALL SELECT 2, '巨龙大道', 4
  UNION ALL SELECT 2, '盘龙城', 5
  UNION ALL SELECT 2, '宏图大道', 6
  UNION ALL SELECT 2, '常青城', 7
  UNION ALL SELECT 2, '金银潭', 8
  UNION ALL SELECT 2, '常青花园', 9
  UNION ALL SELECT 2, '长港路', 10
  UNION ALL SELECT 2, '汉口火车站', 11
  UNION ALL SELECT 2, '范湖', 12
  UNION ALL SELECT 2, '王家墩东', 13
  UNION ALL SELECT 2, '青年路', 14
  UNION ALL SELECT 2, '中山公园', 15
  UNION ALL SELECT 2, '循礼门', 16
  UNION ALL SELECT 2, '江汉路', 17
  UNION ALL SELECT 2, '积玉桥', 18
  UNION ALL SELECT 2, '螃蟹岬', 19
  UNION ALL SELECT 2, '小龟山', 20
  UNION ALL SELECT 2, '洪山广场', 21
  UNION ALL SELECT 2, '中南路', 22
  UNION ALL SELECT 2, '宝通寺', 23
  UNION ALL SELECT 2, '街道口', 24
  UNION ALL SELECT 2, '广埠屯', 25
  UNION ALL SELECT 2, '虎泉', 26
  UNION ALL SELECT 2, '杨家湾', 27
  UNION ALL SELECT 2, '光谷广场', 28
  UNION ALL SELECT 2, '珞雄路', 29
  UNION ALL SELECT 2, '华中科技大学', 30
  UNION ALL SELECT 2, '光谷大道', 31
  UNION ALL SELECT 2, '佳园路', 32
  UNION ALL SELECT 2, '武汉东站', 33
  UNION ALL SELECT 2, '黄龙山路', 34
  UNION ALL SELECT 2, '金融港北', 35
  UNION ALL SELECT 2, '秀湖', 36
  UNION ALL SELECT 2, '藏龙东街', 37
  UNION ALL SELECT 2, '佛祖岭', 38
) AS v
JOIN station AS s ON s.station_name = v.station_name;

-- ---------- [下行站序] direction = 1，由本线上行自动反推 ----------
DELETE FROM line_station WHERE line_id = 2 AND direction = 1;
INSERT INTO line_station (line_id, station_id, direction, seq)
SELECT ls.line_id, ls.station_id, 1, cnt.n - ls.seq + 1
FROM line_station AS ls
JOIN (
        SELECT line_id, COUNT(*) AS n
        FROM line_station
        WHERE direction = 0
          AND line_id = 2
        GROUP BY line_id
     ) AS cnt ON cnt.line_id = ls.line_id
WHERE ls.direction = 0
  AND ls.line_id = 2;

-- ############ STEP 3 · line_08.sql（sql/seed/line_08.sql） ############

-- =====================================================================
-- seed/line_08.sql  8 号线：金潭路 ↔ 军运村，26 站
-- 数据来源：高德地图 武汉市地铁站点数据，已人工核对
-- 本文件自包含：可单独执行；全量重建请走 sql/02_seed.sql（会重置自增）
-- =====================================================================

-- ---------- [线路] upsert（不删除 favorite 收藏） ----------
INSERT INTO line (line_id, line_name, color, operator, status, first_time, last_time) VALUES
  (8, '8号线', '#00A0A0', '武汉地铁', 1, '06:00:00', '23:00:00')
AS nv ON DUPLICATE KEY UPDATE
  line_name = nv.line_name, color = nv.color, operator = nv.operator,
  status = nv.status, first_time = nv.first_time, last_time = nv.last_time;

-- ---------- [站点] 26 个站名，共用站靠 uq_station_name 自动合并 ----------
-- 站名已存在时只刷新坐标，station_id 保持不变。
INSERT INTO station (station_name, lat, lng) VALUES
  ('金潭路', 30.677200, 114.284040),
  ('宏图大道', 30.670353, 114.277759),
  ('塔子湖', 30.652594, 114.280364),
  ('中一路', 30.639903, 114.281162),
  ('竹叶山', 30.625318, 114.287104),
  ('赵家条', 30.617866, 114.297076),
  ('黄浦路', 30.608404, 114.308156),
  ('徐家棚', 30.588494, 114.332095),
  ('徐东', 30.587975, 114.346233),
  ('汪家墩', 30.585167, 114.350076),
  ('岳家嘴', 30.577109, 114.362010),
  ('梨园', 30.574832, 114.370081),
  ('省博湖北日报', 30.564871, 114.365294),
  ('中南医院', 30.556807, 114.357089),
  ('水果湖', 30.551863, 114.346346),
  ('洪山路', 30.545492, 114.343812),
  ('小洪山', 30.535610, 114.352367),
  ('街道口', 30.526597, 114.353503),
  ('马房山', 30.514069, 114.348079),
  ('文治街', 30.499990, 114.344226),
  ('文昌路', 30.492013, 114.329911),
  ('省农科院', 30.481799, 114.325808),
  ('马湖', 30.471754, 114.325040),
  ('野芷湖', 30.460928, 114.319502),
  ('黄家湖地铁小镇', 30.436741, 114.298049),
  ('军运村', 30.427348, 114.295024)
AS nv
ON DUPLICATE KEY UPDATE lat = nv.lat, lng = nv.lng;

-- ---------- [上行站序] direction = 0 ----------
-- 站点 id 现查现用（JOIN 站名），不手写数字。
DELETE FROM line_station WHERE line_id = 8 AND direction = 0;
INSERT INTO line_station (line_id, station_id, direction, seq)
SELECT v.line_id, s.station_id, 0, v.seq
FROM (
          SELECT 8 AS line_id, '金潭路' AS station_name, 1 AS seq
  UNION ALL SELECT 8, '宏图大道', 2
  UNION ALL SELECT 8, '塔子湖', 3
  UNION ALL SELECT 8, '中一路', 4
  UNION ALL SELECT 8, '竹叶山', 5
  UNION ALL SELECT 8, '赵家条', 6
  UNION ALL SELECT 8, '黄浦路', 7
  UNION ALL SELECT 8, '徐家棚', 8
  UNION ALL SELECT 8, '徐东', 9
  UNION ALL SELECT 8, '汪家墩', 10
  UNION ALL SELECT 8, '岳家嘴', 11
  UNION ALL SELECT 8, '梨园', 12
  UNION ALL SELECT 8, '省博湖北日报', 13
  UNION ALL SELECT 8, '中南医院', 14
  UNION ALL SELECT 8, '水果湖', 15
  UNION ALL SELECT 8, '洪山路', 16
  UNION ALL SELECT 8, '小洪山', 17
  UNION ALL SELECT 8, '街道口', 18
  UNION ALL SELECT 8, '马房山', 19
  UNION ALL SELECT 8, '文治街', 20
  UNION ALL SELECT 8, '文昌路', 21
  UNION ALL SELECT 8, '省农科院', 22
  UNION ALL SELECT 8, '马湖', 23
  UNION ALL SELECT 8, '野芷湖', 24
  UNION ALL SELECT 8, '黄家湖地铁小镇', 25
  UNION ALL SELECT 8, '军运村', 26
) AS v
JOIN station AS s ON s.station_name = v.station_name;

-- ---------- [下行站序] direction = 1，由本线上行自动反推 ----------
DELETE FROM line_station WHERE line_id = 8 AND direction = 1;
INSERT INTO line_station (line_id, station_id, direction, seq)
SELECT ls.line_id, ls.station_id, 1, cnt.n - ls.seq + 1
FROM line_station AS ls
JOIN (
        SELECT line_id, COUNT(*) AS n
        FROM line_station
        WHERE direction = 0
          AND line_id = 8
        GROUP BY line_id
     ) AS cnt ON cnt.line_id = ls.line_id
WHERE ls.direction = 0
  AND ls.line_id = 8;

-- ############ STEP 4 · 压实 line_station.id 为 1..N 连续 ############
-- 为什么需要：innodb_autoinc_lock_mode = 2（MySQL 8 默认）下，
--   INSERT ... SELECT 属于「批量插入」，InnoDB 会一次预留一批自增值，
--   于是 id 会出现 1~38、64~101 这样的空洞。这里重建一次表把 id 压实。
-- 顺序依据：重建时按 uq_line_dir_seq(line_id, direction, seq) 扫描，
--   因此 id 恰好是「2号线上行 1~38、2号线下行 39~76、8号线上行 77~102…」。
ALTER TABLE line_station DROP PRIMARY KEY, DROP COLUMN id;
ALTER TABLE line_station
    ADD COLUMN id INTEGER UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY FIRST;

-- ############ STEP 5 · 自检 ############
SELECT
    (SELECT COUNT(*) FROM line)         AS n_line,
    (SELECT COUNT(*) FROM station)      AS n_station,
    (SELECT COUNT(*) FROM line_station) AS n_line_station;

SELECT line_id, direction, COUNT(*) AS n, MIN(seq) AS first_seq, MAX(seq) AS last_seq
FROM line_station
GROUP BY line_id, direction
ORDER BY line_id, direction;

SELECT MIN(id) AS min_id, MAX(id) AS max_id, COUNT(*) AS n FROM line_station;
