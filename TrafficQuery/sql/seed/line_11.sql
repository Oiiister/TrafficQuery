-- =====================================================================
-- seed/line_11.sql  11 号线：江安路 ↔ 葛店南站，23 站
-- 数据来源：高德地图 武汉市地铁站点数据，已人工核对
-- 本文件自包含：可单独执行；全量重建请走 sql/02_seed.sql（会重置自增）
-- =====================================================================
SET NAMES utf8mb4;
USE traffic_query;

-- ---------- [线路] upsert（不删除 favorite 收藏） ----------
INSERT INTO line (line_id, line_name, color, operator, status, first_time, last_time) VALUES
  (11, '11号线', '#FDD302', '武汉地铁', 1, '06:00:00', '23:00:00')
AS nv ON DUPLICATE KEY UPDATE
  line_name = nv.line_name, color = nv.color, operator = nv.operator,
  status = nv.status, first_time = nv.first_time, last_time = nv.last_time;

-- ---------- [站点] 23 个站名，共用站靠 uq_station_name 自动合并 ----------
-- 站名已存在时只刷新坐标，station_id 保持不变。
INSERT INTO station (station_name, lat, lng) VALUES
  ('江安路', 30.518833, 114.293411),
  ('紫阳湖', 30.527940, 114.301175),
  ('武昌站东广场', 30.528977, 114.322240),
  ('丁字桥', 30.521467, 114.330930),
  ('马房山', 30.514069, 114.348079),
  ('虎泉', 30.512359, 114.370478),
  ('武汉体育学院', 30.516978, 114.379460),
  ('光谷广场', 30.506016, 114.398936),
  ('关山大道', 30.497038, 114.413429),
  ('武汉东站', 30.486956, 114.431755),
  ('湖口', 30.487938, 114.448734),
  ('光谷同济医院', 30.485267, 114.466409),
  ('光谷生物园', 30.487610, 114.481231),
  ('光谷四路', 30.489155, 114.492018),
  ('光谷五路', 30.485101, 114.502876),
  ('光谷六路', 30.485028, 114.512862),
  ('豹澥', 30.488736, 114.522905),
  ('光谷七路', 30.488447, 114.534098),
  ('长岭山', 30.487628, 114.563156),
  ('未来一路', 30.484577, 114.585145),
  ('未来三路', 30.486450, 114.605998),
  ('左岭', 30.488119, 114.620662),
  ('葛店南站', 30.489320, 114.660675)
AS nv
ON DUPLICATE KEY UPDATE lat = nv.lat, lng = nv.lng;

-- ---------- [上行站序] direction = 0 ----------
-- 站点 id 现查现用（JOIN 站名），不手写数字。
DELETE FROM line_station WHERE line_id = 11 AND direction = 0;
INSERT INTO line_station (line_id, station_id, direction, seq)
SELECT v.line_id, s.station_id, 0, v.seq
FROM (
          SELECT 11 AS line_id, '江安路' AS station_name, 1 AS seq
  UNION ALL SELECT 11, '紫阳湖', 2
  UNION ALL SELECT 11, '武昌站东广场', 3
  UNION ALL SELECT 11, '丁字桥', 4
  UNION ALL SELECT 11, '马房山', 5
  UNION ALL SELECT 11, '虎泉', 6
  UNION ALL SELECT 11, '武汉体育学院', 7
  UNION ALL SELECT 11, '光谷广场', 8
  UNION ALL SELECT 11, '关山大道', 9
  UNION ALL SELECT 11, '武汉东站', 10
  UNION ALL SELECT 11, '湖口', 11
  UNION ALL SELECT 11, '光谷同济医院', 12
  UNION ALL SELECT 11, '光谷生物园', 13
  UNION ALL SELECT 11, '光谷四路', 14
  UNION ALL SELECT 11, '光谷五路', 15
  UNION ALL SELECT 11, '光谷六路', 16
  UNION ALL SELECT 11, '豹澥', 17
  UNION ALL SELECT 11, '光谷七路', 18
  UNION ALL SELECT 11, '长岭山', 19
  UNION ALL SELECT 11, '未来一路', 20
  UNION ALL SELECT 11, '未来三路', 21
  UNION ALL SELECT 11, '左岭', 22
  UNION ALL SELECT 11, '葛店南站', 23
) AS v
JOIN station AS s ON s.station_name = v.station_name;

-- ---------- [下行站序] direction = 1，由本线上行自动反推 ----------
DELETE FROM line_station WHERE line_id = 11 AND direction = 1;
INSERT INTO line_station (line_id, station_id, direction, seq)
SELECT ls.line_id, ls.station_id, 1, cnt.n - ls.seq + 1
FROM line_station AS ls
JOIN (
        SELECT line_id, COUNT(*) AS n
        FROM line_station
        WHERE direction = 0
          AND line_id = 11
        GROUP BY line_id
     ) AS cnt ON cnt.line_id = ls.line_id
WHERE ls.direction = 0
  AND ls.line_id = 11;
