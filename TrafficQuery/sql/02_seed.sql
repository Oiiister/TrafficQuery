-- =====================================================================
-- 02_seed.sql  线路 / 站点 / 站序 / 虚拟换乘种子数据（自动生成）
--
-- ★ 请勿手工修改本文件 ★
--   事实来源：sql/seed/line_XX.sql、seq_XX.sql、transfer_XX.sql
--   重新生成：python -m app.scripts.build_seed
--
-- 执行方式：mysql -u root -p < sql/02_seed.sql
--
-- 本脚本会【整体重建】线路、站点、站序与换乘，并清空 query_log，
--   因此仅用于初始化/重置开发库，不要在保留查询历史的环境执行。
-- =====================================================================
SET NAMES utf8mb4;
USE traffic_query;
SET @skip_station_change_log = 1;
SET @skip_change_log = 1;

-- ############ STEP 1 · 清空并重置自增 ############
-- query_log 通过外键引用 station（RESTRICT），必须先清，否则无法清空站点。
DELETE FROM transfer;
DELETE FROM query_log;
DELETE FROM line_station;
DELETE FROM station;
ALTER TABLE station AUTO_INCREMENT = 1;
ALTER TABLE line_station AUTO_INCREMENT = 1;
ALTER TABLE transfer AUTO_INCREMENT = 1;

-- ############ STEP 2 · line_02.sql（sql/seed/line_02.sql） ############

-- =====================================================================
-- seed/line_02.sql  2 号线：天河机场 ↔ 佛祖岭，38 站
-- 数据来源：高德地图 武汉市地铁站点数据，已人工核对
-- 本文件自包含：可单独执行；全量重建请走 sql/02_seed.sql（会重置自增）
-- =====================================================================

-- ---------- [线路] upsert（不删除 favorite 收藏） ----------
INSERT INTO line (line_id, line_name, color, operator, status, first_time, last_time) VALUES
  (2, '2号线', '#E99CC4', '武汉地铁', 1, '06:00:00', '23:30:00')
AS nv ON DUPLICATE KEY UPDATE
  line_name = nv.line_name, color = nv.color, operator = nv.operator,
  status = nv.status, first_time = nv.first_time, last_time = nv.last_time;

-- ---------- [站点] 38 个站名，共用站靠 uq_station_name 自动合并 ----------
-- 站名已存在时只刷新所在区与坐标，station_id 保持不变。
INSERT INTO station (station_name, district, lat, lng) VALUES
  ('天河机场', '黄陂区', 30.770624, 114.216618),
  ('航空总部', '黄陂区', 30.732481, 114.227261),
  ('宋家岗', '黄陂区', 30.723137, 114.237299),
  ('巨龙大道', '黄陂区', 30.711596, 114.253845),
  ('盘龙城', '黄陂区', 30.700235, 114.259544),
  ('宏图大道', '东西湖区', 30.670353, 114.277759),
  ('常青城', '东西湖区', 30.658775, 114.255060),
  ('金银潭', '东西湖区', 30.650412, 114.242807),
  ('常青花园', '东西湖区', 30.640564, 114.242435),
  ('长港路', '江汉区', 30.627168, 114.246021),
  ('汉口火车站', '江汉区', 30.615485, 114.254961),
  ('范湖', '江汉区', 30.607717, 114.261086),
  ('王家墩东', '江汉区', 30.594245, 114.263288),
  ('青年路', '江汉区', 30.585762, 114.264757),
  ('中山公园', '江汉区', 30.581962, 114.272845),
  ('循礼门', '江汉区', 30.585234, 114.285992),
  ('江汉路', '江汉区', 30.579581, 114.292306),
  ('积玉桥', '武昌区', 30.561284, 114.308679),
  ('螃蟹岬', '武昌区', 30.553333, 114.317476),
  ('小龟山', '武昌区', 30.551108, 114.326520),
  ('洪山广场', '武昌区', 30.545298, 114.336354),
  ('中南路', '武昌区', 30.537528, 114.332959),
  ('宝通寺', '武昌区', 30.530349, 114.341206),
  ('街道口', '洪山区', 30.526597, 114.353503),
  ('广埠屯', '洪山区', 30.522437, 114.364207),
  ('虎泉', '洪山区', 30.512359, 114.370478),
  ('杨家湾', '洪山区', 30.505122, 114.382732),
  ('光谷广场', '洪山区', 30.506016, 114.398936),
  ('珞雄路', '洪山区', 30.506941, 114.404837),
  ('华中科技大学', '洪山区', 30.507410, 114.414237),
  ('光谷大道', '洪山区', 30.506535, 114.423817),
  ('佳园路', '洪山区', 30.500021, 114.430905),
  ('武汉东站', '江夏区', 30.486956, 114.431755),
  ('黄龙山路', '江夏区', 30.477465, 114.429936),
  ('金融港北', '江夏区', 30.461963, 114.420416),
  ('秀湖', '江夏区', 30.447747, 114.421034),
  ('藏龙东街', '江夏区', 30.437026, 114.429655),
  ('佛祖岭', '江夏区', 30.438671, 114.439777)
AS nv
ON DUPLICATE KEY UPDATE district = nv.district, lat = nv.lat, lng = nv.lng;

-- ############ STEP 3 · line_04.sql（sql/seed/line_04.sql） ############

-- =====================================================================
-- seed/line_04.sql  4 号线：柏林 ↔ 武汉火车站，37 站
-- 数据来源：高德地图 武汉市地铁站点数据，已人工核对
-- 本文件自包含：可单独执行；全量重建请走 sql/02_seed.sql（会重置自增）
-- =====================================================================

-- ---------- [线路] upsert（不删除 favorite 收藏） ----------
INSERT INTO line (line_id, line_name, color, operator, status, first_time, last_time) VALUES
  (4, '4号线', '#B9D500', '武汉地铁', 1, '06:00:00', '23:00:00')
AS nv ON DUPLICATE KEY UPDATE
  line_name = nv.line_name, color = nv.color, operator = nv.operator,
  status = nv.status, first_time = nv.first_time, last_time = nv.last_time;

-- ---------- [站点] 37 个站名，共用站靠 uq_station_name 自动合并 ----------
-- 站名已存在时只刷新所在区与坐标，station_id 保持不变。
INSERT INTO station (station_name, district, lat, lng) VALUES
  ('柏林', '蔡甸区', 30.582229, 113.994891),
  ('新庙村', '蔡甸区', 30.579826, 114.009379),
  ('临嶂大道', '蔡甸区', 30.571790, 114.028590),
  ('蔡甸广场', '蔡甸区', 30.573054, 114.041735),
  ('凤凰路', '蔡甸区', 30.563412, 114.060324),
  ('新农', '蔡甸区', 30.560522, 114.074791),
  ('知音', '蔡甸区', 30.556845, 114.091765),
  ('集贤', '蔡甸区', 30.550087, 114.112285),
  ('新天', '蔡甸区', 30.552199, 114.126339),
  ('黄金口', '汉阳区', 30.564055, 114.145387),
  ('孟家铺', '汉阳区', 30.564990, 114.173901),
  ('永安堂', '汉阳区', 30.566446, 114.188919),
  ('玉龙路', '汉阳区', 30.564519, 114.201403),
  ('王家湾', '汉阳区', 30.562121, 114.210348),
  ('十里铺', '汉阳区', 30.560845, 114.219793),
  ('七里庙', '汉阳区', 30.556688, 114.231208),
  ('五里墩', '汉阳区', 30.553977, 114.241105),
  ('汉阳火车站', '汉阳区', 30.551732, 114.252849),
  ('钟家村', '汉阳区', 30.549283, 114.266158),
  ('拦江路', '汉阳区', 30.542917, 114.269012),
  ('复兴路', '武昌区', 30.534309, 114.301225),
  ('首义路', '武昌区', 30.533612, 114.308531),
  ('武昌火车站', '武昌区', 30.530624, 114.316449),
  ('梅苑小区', '武昌区', 30.530916, 114.326149),
  ('中南路', '武昌区', 30.537528, 114.332959),
  ('洪山广场', '武昌区', 30.545298, 114.336354),
  ('楚河汉街', '武昌区', 30.553848, 114.341415),
  ('青鱼嘴', '武昌区', 30.563720, 114.349884),
  ('东亭', '武昌区', 30.570267, 114.355809),
  ('岳家嘴', '洪山区', 30.577109, 114.362010),
  ('铁机路', '洪山区', 30.583897, 114.368895),
  ('罗家港', '洪山区', 30.592800, 114.371540),
  ('园林路', '洪山区', 30.600224, 114.378123),
  ('仁和路', '洪山区', 30.605179, 114.389090),
  ('工业四路', '洪山区', 30.607996, 114.405848),
  ('杨春湖', '洪山区', 30.605300, 114.416353),
  ('武汉火车站', '洪山区', 30.607375, 114.424376)
AS nv
ON DUPLICATE KEY UPDATE district = nv.district, lat = nv.lat, lng = nv.lng;

-- ############ STEP 4 · line_08.sql（sql/seed/line_08.sql） ############

-- =====================================================================
-- seed/line_08.sql  8 号线：金潭路 ↔ 军运村，26 站
-- 数据来源：高德地图 武汉市地铁站点数据，已人工核对
-- 本文件自包含：可单独执行；全量重建请走 sql/02_seed.sql（会重置自增）
-- =====================================================================

-- ---------- [线路] upsert（不删除 favorite 收藏） ----------
INSERT INTO line (line_id, line_name, color, operator, status, first_time, last_time) VALUES
  (8, '8号线', '#99AFAD', '武汉地铁', 1, '06:00:00', '23:00:00')
AS nv ON DUPLICATE KEY UPDATE
  line_name = nv.line_name, color = nv.color, operator = nv.operator,
  status = nv.status, first_time = nv.first_time, last_time = nv.last_time;

-- ---------- [站点] 26 个站名，共用站靠 uq_station_name 自动合并 ----------
-- 站名已存在时只刷新所在区与坐标，station_id 保持不变。
INSERT INTO station (station_name, district, lat, lng) VALUES
  ('金潭路', '东西湖区', 30.677200, 114.284040),
  ('宏图大道', '东西湖区', 30.670353, 114.277759),
  ('塔子湖', '江岸区', 30.652594, 114.280364),
  ('中一路', '江岸区', 30.639903, 114.281162),
  ('竹叶山', '江岸区', 30.625318, 114.287104),
  ('赵家条', '江岸区', 30.617866, 114.297076),
  ('黄浦路', '江岸区', 30.608404, 114.308156),
  ('徐家棚', '武昌区', 30.588494, 114.332095),
  ('徐东', '洪山区', 30.587975, 114.346233),
  ('汪家墩', '洪山区', 30.585167, 114.350076),
  ('岳家嘴', '洪山区', 30.577109, 114.362010),
  ('梨园', '武昌区', 30.574832, 114.370081),
  ('省博湖北日报', '武昌区', 30.564871, 114.365294),
  ('中南医院', '武昌区', 30.556807, 114.357089),
  ('水果湖', '武昌区', 30.551863, 114.346346),
  ('洪山路', '武昌区', 30.545492, 114.343812),
  ('小洪山', '武昌区', 30.535610, 114.352367),
  ('街道口', '洪山区', 30.526597, 114.353503),
  ('马房山', '洪山区', 30.514069, 114.348079),
  ('文治街', '洪山区', 30.499990, 114.344226),
  ('文昌路', '洪山区', 30.492013, 114.329911),
  ('省农科院', '洪山区', 30.481799, 114.325808),
  ('马湖', '洪山区', 30.471754, 114.325040),
  ('野芷湖', '洪山区', 30.460928, 114.319502),
  ('黄家湖地铁小镇', '江夏区', 30.436741, 114.298049),
  ('军运村', '江夏区', 30.427348, 114.295024)
AS nv
ON DUPLICATE KEY UPDATE district = nv.district, lat = nv.lat, lng = nv.lng;

-- ############ STEP 5 · line_11.sql（sql/seed/line_11.sql） ############

-- =====================================================================
-- seed/line_11.sql  11 号线：江安路 ↔ 葛店南站，23 站
-- 数据来源：高德地图 武汉市地铁站点数据，已人工核对
-- 本文件自包含：可单独执行；全量重建请走 sql/02_seed.sql（会重置自增）
-- =====================================================================

-- ---------- [线路] upsert（不删除 favorite 收藏） ----------
INSERT INTO line (line_id, line_name, color, operator, status, first_time, last_time) VALUES
  (11, '11号线', '#FDD302', '武汉地铁', 1, '06:00:00', '23:00:00')
AS nv ON DUPLICATE KEY UPDATE
  line_name = nv.line_name, color = nv.color, operator = nv.operator,
  status = nv.status, first_time = nv.first_time, last_time = nv.last_time;

-- ---------- [站点] 23 个站名，共用站靠 uq_station_name 自动合并 ----------
-- 站名已存在时只刷新所在区与坐标，station_id 保持不变。
INSERT INTO station (station_name, district, lat, lng) VALUES
  ('江安路', '武昌区', 30.518833, 114.293411),
  ('紫阳湖', '武昌区', 30.527940, 114.301175),
  ('武昌站东广场', '武昌区', 30.528977, 114.322240),
  ('丁字桥', '武昌区', 30.521467, 114.330930),
  ('马房山', '洪山区', 30.514069, 114.348079),
  ('虎泉', '洪山区', 30.512359, 114.370478),
  ('武汉体育学院', '洪山区', 30.516978, 114.379460),
  ('光谷广场', '洪山区', 30.506016, 114.398936),
  ('关山大道', '洪山区', 30.497038, 114.413429),
  ('武汉东站', '江夏区', 30.486956, 114.431755),
  ('湖口', '江夏区', 30.487938, 114.448734),
  ('光谷同济医院', '洪山区', 30.485267, 114.466409),
  ('光谷生物园', '洪山区', 30.487610, 114.481231),
  ('光谷四路', '洪山区', 30.489155, 114.492018),
  ('光谷五路', '洪山区', 30.485101, 114.502876),
  ('光谷六路', '洪山区', 30.485028, 114.512862),
  ('豹澥', '洪山区', 30.488736, 114.522905),
  ('光谷七路', '江夏区', 30.488447, 114.534098),
  ('长岭山', '江夏区', 30.487628, 114.563156),
  ('未来一路', '江夏区', 30.484577, 114.585145),
  ('未来三路', '洪山区', 30.486450, 114.605998),
  ('左岭', '洪山区', 30.488119, 114.620662),
  ('葛店南站', '华容区', 30.489320, 114.660675)
AS nv
ON DUPLICATE KEY UPDATE district = nv.district, lat = nv.lat, lng = nv.lng;

-- ############ STEP 6 · 压实 station.station_id 为 1..N ############
-- 为什么需要：INSERT ... ON DUPLICATE KEY UPDATE 会让 InnoDB 预留整块自增值，
--   重跑几次后新线路的 id 就会从 701 这种号码开始。
--
-- 做法：整表重建（此时 line_station / transfer / query_log 都已被清空，
--   不会丢引用）。DROP TABLE 需要临时关闭外键检查，因为子表仍注册着外键。
-- ROW_NUMBER 按原 station_id 排序 → id 顺序与录入顺序（线路顺序）一致。
SET FOREIGN_KEY_CHECKS = 0;

CREATE TABLE station_new LIKE station;
INSERT INTO station_new (station_id, station_name, district, lat, lng, parent_station_id)
SELECT ROW_NUMBER() OVER (ORDER BY station_id), station_name, district, lat, lng, parent_station_id
FROM station;
DROP TABLE station;
RENAME TABLE station_new TO station;
ALTER TABLE station ADD CONSTRAINT fk_station_parent
    FOREIGN KEY (parent_station_id) REFERENCES station (station_id) ON DELETE SET NULL;

SET FOREIGN_KEY_CHECKS = 1;

-- ############ STEP 7 · seq_02.sql（sql/seed/seq_02.sql） ############

-- =====================================================================
-- seed/seq_02.sql  2号线站序（上行 + 由上行反推的下行）
-- 依赖：line_xx.sql 已插入站点，且站点 id 已压实为 1..N
-- 因此这里只按“站名”JOIN，不出现任何写死的 station_id
-- =====================================================================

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

-- ############ STEP 8 · seq_04.sql（sql/seed/seq_04.sql） ############

-- =====================================================================
-- seed/seq_04.sql  4号线站序（上行 + 由上行反推的下行）
-- 依赖：line_xx.sql 已插入站点，且站点 id 已压实为 1..N
-- 因此这里只按“站名”JOIN，不出现任何写死的 station_id
-- =====================================================================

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

-- ############ STEP 9 · seq_08.sql（sql/seed/seq_08.sql） ############

-- =====================================================================
-- seed/seq_08.sql  8号线站序（上行 + 由上行反推的下行）
-- 依赖：line_xx.sql 已插入站点，且站点 id 已压实为 1..N
-- 因此这里只按“站名”JOIN，不出现任何写死的 station_id
-- =====================================================================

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

-- ############ STEP 10 · seq_11.sql（sql/seed/seq_11.sql） ############

-- =====================================================================
-- seed/seq_11.sql  11号线站序（上行 + 由上行反推的下行）
-- 依赖：line_xx.sql 已插入站点，且站点 id 已压实为 1..N
-- 因此这里只按“站名”JOIN，不出现任何写死的 station_id
-- =====================================================================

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

-- ############ STEP 11 · 压实 line_station.id 为 1..N ############
-- 顺序依据 uq_line_dir_seq(line_id, direction, seq)，
--   因此 id 恰好是「2号线上行 1~38、2号线下行 39~76、4号线上行 77~113…」
ALTER TABLE line_station DROP PRIMARY KEY, DROP COLUMN id;
ALTER TABLE line_station
    ADD COLUMN id INTEGER UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY FIRST;

SET @skip_station_change_log = 0;
SET @skip_change_log = 0;

-- ############ STEP 12 · 自检 ############
SELECT
    (SELECT COUNT(*) FROM line)         AS n_line,
    (SELECT COUNT(*) FROM station)      AS n_station,
    (SELECT COUNT(*) FROM line_station) AS n_line_station,
    (SELECT COUNT(*) FROM transfer)     AS n_transfer;

SELECT MIN(station_id) AS st_min, MAX(station_id) AS st_max, COUNT(*) AS st_n FROM station;

SELECT line_id, direction, COUNT(*) AS n, MIN(seq) AS first_seq, MAX(seq) AS last_seq
FROM line_station
GROUP BY line_id, direction
ORDER BY line_id, direction;

SELECT MIN(id) AS min_id, MAX(id) AS max_id, COUNT(*) AS n FROM line_station;
