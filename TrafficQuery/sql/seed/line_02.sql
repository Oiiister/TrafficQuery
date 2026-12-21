-- =====================================================================
-- seed/line_02.sql  2 号线：天河机场 ↔ 佛祖岭，38 站
-- 数据来源：高德地图 武汉市地铁站点数据，已人工核对
-- 本文件自包含：可单独执行；全量重建请走 sql/02_seed.sql（会重置自增）
-- =====================================================================
SET NAMES utf8mb4;
USE traffic_query;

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
