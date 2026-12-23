"""把 sql/seed/ 下的分线路文件拼接成可直接执行的 sql/02_seed.sql。

目录约定（事实来源都在 sql/seed/）：
    line_XX.sql          某条线路的「线路信息 + 站点」（不含站序）
    seq_XX.sql           某条线路的「上行站序 + 由上行反推的下行站序」
    transfer_XX.sql      出站虚拟换乘（人工维护的少量数据）

拼接顺序（目的：让 station 与 line_station 的自增 id 每次都从 1 连续）：
    STEP 1  清空并重置自增
    STEP 2+ 依次执行 line_XX.sql（只插线路和站点）
    STEP n  压实 station.station_id 为 1..N
    STEP n+ 依次执行 seq_XX.sql（此时才按站名 JOIN 生成站序）
    STEP m  执行 transfer_XX.sql
    STEP m+1 压实 line_station.id 为 1..N
    STEP m+2 自检

生成命令：python -m app.scripts.build_seed
执行方式：mysql -u root -p < sql/02_seed.sql
"""

import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]
SEED_DIR = PROJECT_ROOT / "sql" / "seed"
OUTPUT = PROJECT_ROOT / "sql" / "02_seed.sql"

HEADER = """-- =====================================================================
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
"""

RESET = """
-- ############ STEP 1 · 清空并重置自增 ############
-- query_log 通过外键引用 station（RESTRICT），必须先清，否则无法清空站点。
DELETE FROM transfer;
DELETE FROM query_log;
DELETE FROM line_station;
DELETE FROM station;
ALTER TABLE station AUTO_INCREMENT = 1;
ALTER TABLE line_station AUTO_INCREMENT = 1;
ALTER TABLE transfer AUTO_INCREMENT = 1;
"""

COMPACT_STATION = """
-- ############ STEP {n} · 压实 station.station_id 为 1..N ############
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
"""

COMPACT_LINE_STATION = """
-- ############ STEP {n} · 压实 line_station.id 为 1..N ############
-- 顺序依据 uq_line_dir_seq(line_id, direction, seq)，
--   因此 id 恰好是「2号线上行 1~38、2号线下行 39~76、4号线上行 77~113…」
ALTER TABLE line_station DROP PRIMARY KEY, DROP COLUMN id;
ALTER TABLE line_station
    ADD COLUMN id INTEGER UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY FIRST;
"""

FOOTER = """
SET @skip_station_change_log = 0;
SET @skip_change_log = 0;

-- ############ STEP {n} · 自检 ############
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
"""

# 单独执行线路文件时才需要；拼接进 02_seed.sql 时由头部统一设置
DROP_PREFIXES = ("SET NAMES", "USE TRAFFIC_QUERY")
LINE_ID_RE = re.compile(r"INSERT\s+INTO\s+line\b.*?VALUES\s*\(\s*(\d+)", re.S | re.I)


def _strip_local_preamble(text: str) -> str:
    kept = [
        line
        for line in text.splitlines()
        if not line.strip().upper().startswith(DROP_PREFIXES)
    ]
    return "\n".join(kept).strip("\n")


def _step(title: str, n: int) -> str:
    return f"\n-- ############ STEP {n} · {title} ############\n\n"


def build(output: Path | None = None) -> None:
    out = output or OUTPUT
    line_files = sorted(SEED_DIR.glob("line_*.sql"))
    if not line_files:
        raise SystemExit(f"no seed file found in {SEED_DIR}")

    ids = []
    for path in line_files:
        m = LINE_ID_RE.search(path.read_text(encoding="utf-8"))
        if not m:
            raise SystemExit(f"cannot find line id in {path.name}")
        ids.append(int(m.group(1)))
    ids.sort()

    parts = [HEADER, RESET]
    step = 2

    for path in line_files:
        parts.append(_step(f"{path.name}（{path.relative_to(PROJECT_ROOT)}）", step))
        parts.append(_strip_local_preamble(path.read_text(encoding="utf-8")) + "\n")
        step += 1

    parts.append(COMPACT_STATION.format(n=step))
    step += 1

    for path in sorted(SEED_DIR.glob("seq_*.sql")):
        parts.append(_step(f"{path.name}（{path.relative_to(PROJECT_ROOT)}）", step))
        parts.append(_strip_local_preamble(path.read_text(encoding="utf-8")) + "\n")
        step += 1

    for path in sorted(SEED_DIR.glob("transfer_*.sql")):
        parts.append(_step(f"{path.name}（{path.relative_to(PROJECT_ROOT)}）", step))
        parts.append(_strip_local_preamble(path.read_text(encoding="utf-8")) + "\n")
        step += 1

    parts.append(COMPACT_LINE_STATION.format(n=step))
    step += 1
    parts.append(FOOTER.format(n=step))

    out.write_text("".join(parts), encoding="utf-8")
    print(f"built {out} from {len(line_files)} line file(s)，线路 {ids}，共 {step} 步")


if __name__ == "__main__":
    build()
