-- =====================================================================
-- seed/line_08.sql  8 号线：金潭路 ↔ 军运村，26 站
-- 数据来源：高德地图 武汉市地铁站点数据，已人工核对
-- 本文件自包含：可单独执行；全量重建请走 sql/02_seed.sql（会重置自增）
-- =====================================================================
SET NAMES utf8mb4;
USE traffic_query;

-- ---------- [线路] upsert（不删除 favorite 收藏） ----------
INSERT INTO line (line_id, line_name, color, operator, status, first_time, last_time) VALUES
  (8, '8号线', '#99AFAD', '武汉地铁', 1, '06:00:00', '23:00:00')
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
