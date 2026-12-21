-- =====================================================================
-- seed/seq_02.sql  2号线站序（上行 + 由上行反推的下行）
-- 依赖：line_xx.sql 已插入站点，且站点 id 已压实为 1..N
-- 因此这里只按“站名”JOIN，不出现任何写死的 station_id
-- =====================================================================
SET NAMES utf8mb4;
USE traffic_query;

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
