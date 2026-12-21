-- =====================================================================
-- seed/transfer_virtual.sql  出站虚拟换乘（唯一需要人工维护的换乘数据）
--
-- 同站换乘不写在这里：一个站名只有一行 station，靠共用的 station_id 自动识别。
-- 这里只登记“站名不同、需要出站步行”的换乘，且双向各存一条
-- （transfer 表是单向记录，只有存了两条才双向可达）。
-- =====================================================================
SET NAMES utf8mb4;
USE traffic_query;

DELETE FROM transfer;

-- 复兴路（4/5 号线）↔ 紫阳湖（11 号线）：出站步行约 8 分钟
INSERT INTO transfer (from_station_id, to_station_id, walk_minutes, type)
SELECT a.station_id, b.station_id, 8, 1
  FROM station AS a
  JOIN station AS b
 WHERE a.station_name = '复兴路'
   AND b.station_name = '紫阳湖';

INSERT INTO transfer (from_station_id, to_station_id, walk_minutes, type)
SELECT a.station_id, b.station_id, 8, 1
  FROM station AS a
  JOIN station AS b
 WHERE a.station_name = '紫阳湖'
   AND b.station_name = '复兴路';
