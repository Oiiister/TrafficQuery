"""把 sql/seed/line_*.sql 拼接成可直接执行的 sql/02_seed.sql。

事实来源是 sql/seed/ 下的各线路文件；02_seed.sql 由本脚本生成，请勿手工修改。

生成命令：python -m app.scripts.build_seed
执行方式：mysql -u root -p < sql/02_seed.sql

拼接规则：
  1. 顶层步骤统一编号为 STEP 1 / STEP 2 ...，避免各线路文件自带的小标题撞号；
  2. 各线路文件里的 `SET NAMES` / `USE` 属于单独执行时才需要的语句，
     拼接时会去掉（头部已统一设置一次）；
  3. 线路文件内的段落标题统一写成 `[线路] / [站点] / [上行站序] / [下行站序]`。
"""

import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]
SEED_DIR = PROJECT_ROOT / "sql" / "seed"
OUTPUT = PROJECT_ROOT / "sql" / "02_seed.sql"

HEADER = """-- =====================================================================
-- 02_seed.sql  线路 / 站点 / 站序种子数据（由分线路文件自动生成）
--
-- ★ 请勿手工修改本文件 ★
--   事实来源：sql/seed/line_*.sql
--   重新生成：python -m app.scripts.build_seed
--
-- 执行方式：mysql -u root -p < sql/02_seed.sql
--
-- 站点 ID 规则：station_id / line_station.id 全部由 AUTO_INCREMENT 生成，
--   不承载业务含义；业务唯一性由 station 表的 uq_station_name(站名) 保证。
--   同站换乘（如 宏图大道、街道口）靠站名自动合并为同一行。
-- =====================================================================
SET NAMES utf8mb4;
USE traffic_query;
"""

RESET = """
-- ############ STEP 1 · 重置站序 ############
-- 要清理的线路号从各线路文件里自动提取，新增线路时无需改本脚本。
DELETE FROM line_station WHERE line_id IN ({ids});
ALTER TABLE line_station AUTO_INCREMENT = 1;
"""

# 从每个线路文件的 `INSERT INTO line ... VALUES (id, '...'` 中抓线路号
LINE_ID_RE = re.compile(r"INSERT\s+INTO\s+line\b.*?VALUES\s*\(\s*(\d+)", re.S | re.I)

RENUMBER = """
-- ############ STEP {n} · 压实 line_station.id 为 1..N 连续 ############
-- 为什么需要：innodb_autoinc_lock_mode = 2（MySQL 8 默认）下，
--   INSERT ... SELECT 属于「批量插入」，InnoDB 会一次预留一批自增值，
--   于是 id 会出现 1~38、64~101 这样的空洞。这里重建一次表把 id 压实。
-- 顺序依据：重建时按 uq_line_dir_seq(line_id, direction, seq) 扫描，
--   因此 id 恰好是「2号线上行 1~38、2号线下行 39~76、8号线上行 77~102…」。
ALTER TABLE line_station DROP PRIMARY KEY, DROP COLUMN id;
ALTER TABLE line_station
    ADD COLUMN id INTEGER UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY FIRST;
"""

FOOTER = """
-- ############ STEP {n} · 自检 ############
SELECT
    (SELECT COUNT(*) FROM line)         AS n_line,
    (SELECT COUNT(*) FROM station)      AS n_station,
    (SELECT COUNT(*) FROM line_station) AS n_line_station;

SELECT line_id, direction, COUNT(*) AS n, MIN(seq) AS first_seq, MAX(seq) AS last_seq
FROM line_station
GROUP BY line_id, direction
ORDER BY line_id, direction;

SELECT MIN(id) AS min_id, MAX(id) AS max_id, COUNT(*) AS n FROM line_station;
"""

# 单独执行线路文件时才需要；拼接进 02_seed.sql 时由头部统一设置
DROP_PREFIXES = ("SET NAMES", "USE TRAFFIC_QUERY")


def _strip_local_preamble(text: str) -> str:
    kept = [
        line
        for line in text.splitlines()
        if not line.strip().upper().startswith(DROP_PREFIXES)
    ]  # 比较用大写，故前缀也写成大写，避免大小写不一致漏删
    return "\n".join(kept).strip("\n")


def build(output: Path | None = None) -> None:
    out = output or OUTPUT
    files = sorted(SEED_DIR.glob("line_*.sql"))
    if not files:
        raise SystemExit(f"no seed file found in {SEED_DIR}")

    ids = []
    for path in files:
        m = LINE_ID_RE.search(path.read_text(encoding="utf-8"))
        if not m:
            raise SystemExit(f"cannot find line id in {path.name}")
        ids.append(int(m.group(1)))
    ids.sort()

    parts = [HEADER, RESET.format(ids=", ".join(str(i) for i in ids))]
    step = 2
    for path in files:
        parts.append(
            f"\n-- ############ STEP {step} · {path.name}"
            f"（{path.relative_to(PROJECT_ROOT)}） ############\n\n"
        )
        parts.append(_strip_local_preamble(path.read_text(encoding="utf-8")) + "\n")
        step += 1

    # 出站虚拟换乘等非线路数据：放在线路之后，各自一个 STEP
    for path in sorted(SEED_DIR.glob("transfer_*.sql")):
        parts.append(
            f"\n-- ############ STEP {step} · {path.name}"
            f"（{path.relative_to(PROJECT_ROOT)}） ############\n\n"
        )
        parts.append(_strip_local_preamble(path.read_text(encoding="utf-8")) + "\n")
        step += 1

    parts.append(RENUMBER.format(n=step))
    parts.append(FOOTER.format(n=step + 1))

    out.write_text("".join(parts), encoding="utf-8")
    print(
        f"built {out} from {len(files)} file(s): "
        f"{', '.join(p.name for p in files)}  "
        f"(线路 {ids}，共 {step + 1} 步)"
    )


if __name__ == "__main__":
    build()
