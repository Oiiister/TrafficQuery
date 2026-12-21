-- =====================================================================
-- seed/seq_08.sql  8号线站序（上行 + 由上行反推的下行）
-- 依赖：line_xx.sql 已插入站点，且站点 id 已压实为 1..N
-- 因此这里只按“站名”JOIN，不出现任何写死的 station_id
-- =====================================================================
SET NAMES utf8mb4;
USE traffic_query;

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
