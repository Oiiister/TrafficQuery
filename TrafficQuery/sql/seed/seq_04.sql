-- =====================================================================
-- seed/seq_04.sql  4号线站序（上行 + 由上行反推的下行）
-- 依赖：line_xx.sql 已插入站点，且站点 id 已压实为 1..N
-- 因此这里只按“站名”JOIN，不出现任何写死的 station_id
-- =====================================================================
SET NAMES utf8mb4;
USE traffic_query;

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
