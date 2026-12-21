-- =====================================================================
-- seed/line_04.sql  4 号线：柏林 ↔ 武汉火车站，37 站
-- 数据来源：高德地图 武汉市地铁站点数据，已人工核对
-- 本文件自包含：可单独执行；全量重建请走 sql/02_seed.sql（会重置自增）
-- =====================================================================
SET NAMES utf8mb4;
USE traffic_query;

-- ---------- [线路] upsert（不删除 favorite 收藏） ----------
INSERT INTO line (line_id, line_name, color, operator, status, first_time, last_time) VALUES
  (4, '4号线', '#B9D500', '武汉地铁', 1, '06:00:00', '23:00:00')
AS nv ON DUPLICATE KEY UPDATE
  line_name = nv.line_name, color = nv.color, operator = nv.operator,
  status = nv.status, first_time = nv.first_time, last_time = nv.last_time;

-- ---------- [站点] 37 个站名，共用站靠 uq_station_name 自动合并 ----------
-- 站名已存在时只刷新坐标，station_id 保持不变。
INSERT INTO station (station_name, lat, lng) VALUES
  ('柏林', 30.582229, 113.994891),
  ('新庙村', 30.579826, 114.009379),
  ('临嶂大道', 30.571790, 114.028590),
  ('蔡甸广场', 30.573054, 114.041735),
  ('凤凰路', 30.563412, 114.060324),
  ('新农', 30.560522, 114.074791),
  ('知音', 30.556845, 114.091765),
  ('集贤', 30.550087, 114.112285),
  ('新天', 30.552199, 114.126339),
  ('黄金口', 30.564055, 114.145387),
  ('孟家铺', 30.564990, 114.173901),
  ('永安堂', 30.566446, 114.188919),
  ('玉龙路', 30.564519, 114.201403),
  ('王家湾', 30.562121, 114.210348),
  ('十里铺', 30.560845, 114.219793),
  ('七里庙', 30.556688, 114.231208),
  ('五里墩', 30.553977, 114.241105),
  ('汉阳火车站', 30.551732, 114.252849),
  ('钟家村', 30.549283, 114.266158),
  ('拦江路', 30.542917, 114.269012),
  ('复兴路', 30.534309, 114.301225),
  ('首义路', 30.533612, 114.308531),
  ('武昌火车站', 30.530624, 114.316449),
  ('梅苑小区', 30.530916, 114.326149),
  ('中南路', 30.537528, 114.332959),
  ('洪山广场', 30.545298, 114.336354),
  ('楚河汉街', 30.553848, 114.341415),
  ('青鱼嘴', 30.563720, 114.349884),
  ('东亭', 30.570267, 114.355809),
  ('岳家嘴', 30.577109, 114.362010),
  ('铁机路', 30.583897, 114.368895),
  ('罗家港', 30.592800, 114.371540),
  ('园林路', 30.600224, 114.378123),
  ('仁和路', 30.605179, 114.389090),
  ('工业四路', 30.607996, 114.405848),
  ('杨春湖', 30.605300, 114.416353),
  ('武汉火车站', 30.607375, 114.424376)
AS nv
ON DUPLICATE KEY UPDATE lat = nv.lat, lng = nv.lng;

-- ---------- [上行站序] direction = 0 ----------
-- 站点 id 现查现用（JOIN 站名），不手写数字。
DELETE FROM line_station WHERE line_id = 4 AND direction = 0;
INSERT INTO line_station (line_id, station_id, direction, seq)
SELECT v.line_id, s.station_id, 0, v.seq
FROM (
          SELECT 4 AS line_id, '柏林' AS station_name, 1 AS seq
  UNION ALL SELECT 4, '新庙村', 2
  UNION ALL SELECT 4, '临嶂大道', 3
  UNION ALL SELECT 4, '蔡甸广场', 4
  UNION ALL SELECT 4, '凤凰路', 5
  UNION ALL SELECT 4, '新农', 6
  UNION ALL SELECT 4, '知音', 7
  UNION ALL SELECT 4, '集贤', 8
  UNION ALL SELECT 4, '新天', 9
  UNION ALL SELECT 4, '黄金口', 10
  UNION ALL SELECT 4, '孟家铺', 11
  UNION ALL SELECT 4, '永安堂', 12
  UNION ALL SELECT 4, '玉龙路', 13
  UNION ALL SELECT 4, '王家湾', 14
  UNION ALL SELECT 4, '十里铺', 15
  UNION ALL SELECT 4, '七里庙', 16
  UNION ALL SELECT 4, '五里墩', 17
  UNION ALL SELECT 4, '汉阳火车站', 18
  UNION ALL SELECT 4, '钟家村', 19
  UNION ALL SELECT 4, '拦江路', 20
  UNION ALL SELECT 4, '复兴路', 21
  UNION ALL SELECT 4, '首义路', 22
  UNION ALL SELECT 4, '武昌火车站', 23
  UNION ALL SELECT 4, '梅苑小区', 24
  UNION ALL SELECT 4, '中南路', 25
  UNION ALL SELECT 4, '洪山广场', 26
  UNION ALL SELECT 4, '楚河汉街', 27
  UNION ALL SELECT 4, '青鱼嘴', 28
  UNION ALL SELECT 4, '东亭', 29
  UNION ALL SELECT 4, '岳家嘴', 30
  UNION ALL SELECT 4, '铁机路', 31
  UNION ALL SELECT 4, '罗家港', 32
  UNION ALL SELECT 4, '园林路', 33
  UNION ALL SELECT 4, '仁和路', 34
  UNION ALL SELECT 4, '工业四路', 35
  UNION ALL SELECT 4, '杨春湖', 36
  UNION ALL SELECT 4, '武汉火车站', 37
) AS v
JOIN station AS s ON s.station_name = v.station_name;

-- ---------- [下行站序] direction = 1，由本线上行自动反推 ----------
DELETE FROM line_station WHERE line_id = 4 AND direction = 1;
INSERT INTO line_station (line_id, station_id, direction, seq)
SELECT ls.line_id, ls.station_id, 1, cnt.n - ls.seq + 1
FROM line_station AS ls
JOIN (
        SELECT line_id, COUNT(*) AS n
        FROM line_station
        WHERE direction = 0
          AND line_id = 4
        GROUP BY line_id
     ) AS cnt ON cnt.line_id = ls.line_id
WHERE ls.direction = 0
  AND ls.line_id = 4;
