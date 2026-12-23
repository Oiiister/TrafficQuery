"""线路导入文件解析与校验。"""

import csv
import io
import re
from dataclasses import dataclass
from datetime import time
from pathlib import Path

from fastapi import HTTPException, status as http_status

REQUIRED_COLUMNS = (
    "line_name",
    "color",
    "operator",
    "first_time",
    "last_time",
    "status",
    "seq",
    "station_name",
    "district",
    "lat",
    "lng",
)
COLOR_RE = re.compile(r"^#[0-9a-fA-F]{6}$")


@dataclass
class StationImportRow:
    seq: int
    station_name: str
    district: str | None = None
    lat: float | None = None
    lng: float | None = None


@dataclass
class LineImportSpec:
    line_name: str
    color: str | None
    operator: str | None
    first_time: time | None
    last_time: time | None
    status: int
    stations: list[StationImportRow]


def _bad_request(detail: str) -> HTTPException:
    return HTTPException(
        status_code=http_status.HTTP_400_BAD_REQUEST,
        detail=detail,
    )


def _cell_text(value) -> str:
    if value is None:
        return ""
    if isinstance(value, time):
        return value.strftime("%H:%M")
    if hasattr(value, "strftime"):
        return value.strftime("%Y-%m-%d %H:%M:%S")
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value).strip()


def _read_csv(content: bytes) -> list[dict]:
    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError:
        try:
            text = content.decode("gbk")
        except UnicodeDecodeError as exc:
            raise _bad_request("CSV 文件编码无法识别，请使用 UTF-8 或 GBK") from exc
    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames:
        raise _bad_request("CSV 文件缺少表头")
    return [
        {str(key).strip(): _cell_text(value) for key, value in row.items() if key}
        for row in reader
        if any(_cell_text(value) for value in row.values())
    ]


def _read_xlsx(content: bytes) -> list[dict]:
    try:
        from openpyxl import load_workbook
    except ImportError as exc:  # pragma: no cover - 环境缺依赖时给出明确提示
        raise _bad_request("服务器未安装 openpyxl，暂时无法导入 xlsx，请使用 CSV") from exc

    workbook = load_workbook(io.BytesIO(content), read_only=True, data_only=True)
    sheet = workbook.active
    rows = list(sheet.iter_rows(values_only=True))
    if not rows:
        raise _bad_request("Excel 文件为空")

    headers = [_cell_text(value) for value in rows[0]]
    if not all(headers):
        raise _bad_request("Excel 第一行必须是完整的表头")
    result = []
    for values in rows[1:]:
        texts = [_cell_text(value) for value in values]
        if not any(texts):
            continue
        item = {}
        for index, header in enumerate(headers):
            item[header] = texts[index] if index < len(texts) else ""
        result.append(item)
    return result


def _read_rows(filename: str, content: bytes) -> list[dict]:
    suffix = Path(filename or "").suffix.lower()
    if suffix == ".csv":
        return _read_csv(content)
    if suffix == ".xlsx":
        return _read_xlsx(content)
    raise _bad_request("仅支持 .csv 或 .xlsx 文件")


def _parse_time(value: str, label: str, row_number: int) -> time | None:
    if not value.strip():
        return None
    for fmt in ("%H:%M", "%H:%M:%S"):
        try:
            return time.fromisoformat(value.strip() if fmt == "%H:%M" else value.strip())
        except ValueError:
            continue
    raise _bad_request(f"第 {row_number} 行：{label} 时间格式应为 HH:MM")


def _parse_optional_float(value: str, label: str, row_number: int) -> float | None:
    if not value.strip():
        return None
    try:
        number = float(value.strip())
    except ValueError as exc:
        raise _bad_request(f"第 {row_number} 行：{label} 必须是数字") from exc
    return number


def parse_line_import(filename: str, content: bytes) -> LineImportSpec:
    if not content:
        raise _bad_request("导入文件为空")

    rows = _read_rows(filename, content)
    if not rows:
        raise _bad_request("导入文件没有数据行")

    rows = [{str(k).strip(): _cell_text(v) for k, v in row.items()} for row in rows]
    missing = [column for column in REQUIRED_COLUMNS if column not in rows[0]]
    if missing:
        raise _bad_request(f"缺少必要列：{', '.join(missing)}")

    parsed = []
    line_names = set()
    seen_stations = set()
    for index, row in enumerate(rows, start=2):
        line_name = row.get("line_name", "").strip()
        station_name = row.get("station_name", "").strip()
        if not line_name:
            raise _bad_request(f"第 {index} 行：line_name 不能为空")
        if not station_name:
            raise _bad_request(f"第 {index} 行：station_name 不能为空")
        line_names.add(line_name)
        if station_name in seen_stations:
            raise _bad_request(f"第 {index} 行：站点“{station_name}”在同一文件中重复")
        seen_stations.add(station_name)

        try:
            seq = int(float(row.get("seq", "").strip()))
        except ValueError as exc:
            raise _bad_request(f"第 {index} 行：seq 必须是整数") from exc
        if seq <= 0:
            raise _bad_request(f"第 {index} 行：seq 必须从 1 开始")

        lat = _parse_optional_float(row.get("lat", ""), "lat", index)
        lng = _parse_optional_float(row.get("lng", ""), "lng", index)
        if lat is not None and not (-90 <= lat <= 90):
            raise _bad_request(f"第 {index} 行：lat 超出范围")
        if lng is not None and not (-180 <= lng <= 180):
            raise _bad_request(f"第 {index} 行：lng 超出范围")

        parsed.append((index, row, line_name, station_name, seq, lat, lng))

    if len(line_names) != 1:
        raise _bad_request("一次只能导入一条线路，line_name 必须保持一致")
    line_name = next(iter(line_names))

    # 线路属性在同一文件中必须保持一致。
    first_row = parsed[0][1]
    metadata = {}
    for column in ("color", "operator", "first_time", "last_time", "status"):
        values = {item[1].get(column, "").strip() for item in parsed}
        if len(values) != 1:
            raise _bad_request(f"同一线路的 {column} 必须保持一致")
        metadata[column] = next(iter(values))

    color = metadata["color"] or None
    if color is not None and not COLOR_RE.match(color):
        raise _bad_request("color 格式应为 #RRGGBB")
    first_time = _parse_time(metadata["first_time"], "first_time", parsed[0][0])
    last_time = _parse_time(metadata["last_time"], "last_time", parsed[0][0])
    try:
        line_status = int(metadata["status"] or "1")
    except ValueError as exc:
        raise _bad_request("status 只能是 0 或 1") from exc
    if line_status not in (0, 1):
        raise _bad_request("status 只能是 0 或 1")

    parsed.sort(key=lambda item: item[4])
    seqs = [item[4] for item in parsed]
    expected = list(range(1, len(parsed) + 1))
    if seqs != expected:
        raise _bad_request("seq 必须从 1 开始连续且不能重复")

    stations = [
        StationImportRow(
            seq=seq,
            station_name=station_name,
            district=row.get("district", "").strip() or None,
            lat=lat,
            lng=lng,
        )
        for _, row, _line, station_name, seq, lat, lng in parsed
    ]
    return LineImportSpec(
        line_name=line_name,
        color=color,
        operator=metadata["operator"] or None,
        first_time=first_time,
        last_time=last_time,
        status=line_status,
        stations=stations,
    )
