-- =====================================================================
-- seed/seq_11.sql  11号线站序（上行 + 由上行反推的下行）
-- 依赖：line_xx.sql 已插入站点，且站点 id 已压实为 1..N
-- 因此这里只按“站名”JOIN，不出现任何写死的 station_id
-- =====================================================================
SET NAMES utf8mb4;
USE traffic_query;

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
