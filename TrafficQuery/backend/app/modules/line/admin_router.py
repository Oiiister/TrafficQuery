"""管理员线路接口：CRUD、站序维护与整条线路导入。"""

from fastapi import APIRouter, Depends, File, Query, UploadFile, status
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.core.deps import get_db, require_admin
from app.models import User
from app.modules.line import service
from app.modules.line.importer import parse_line_import
from app.modules.line.schema import (
    LineCreateIn,
    LineImportOut,
    LineListOut,
    LineOut,
    LineStationsIn,
    LineStationsOut,
    LineStatusIn,
    LineUpdateIn,
)

admin_router = APIRouter(prefix="/admin/lines", tags=["线路管理"])

IMPORT_TEMPLATE = (
    "line_name,color,operator,first_time,last_time,status,seq,station_name,district,lat,lng\n"
    "示例线,#1677ff,武汉地铁,06:00,23:00,1,1,示例站1,江汉区,30.600000,114.300000\n"
    "示例线,#1677ff,武汉地铁,06:00,23:00,1,2,示例站2,武昌区,30.540000,114.330000\n"
)


@admin_router.get("", response_model=LineListOut, summary="管理员线路列表")
def admin_list_lines(
    keyword: str | None = Query(default=None, description="按线路名称搜索"),
    status: int | None = Query(default=None, ge=0, le=1, description="0停运 1运营"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
) -> LineListOut:
    return service.admin_list_lines(
        db,
        keyword=keyword,
        status=status,
        page=page,
        page_size=page_size,
    )


@admin_router.post(
    "",
    response_model=LineOut,
    status_code=status.HTTP_201_CREATED,
    summary="新增线路",
)
def admin_create_line(
    data: LineCreateIn,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
) -> LineOut:
    return service.create_line(db, data)


@admin_router.get("/import-template", summary="下载线路导入 CSV 模板")
def admin_import_template(_admin: User = Depends(require_admin)) -> Response:
    return Response(
        content="\ufeff" + IMPORT_TEMPLATE,
        media_type="text/csv; charset=utf-8",
        headers={
            "Content-Disposition": 'attachment; filename="line_import_template.csv"'
        },
    )


@admin_router.post(
    "/import",
    response_model=LineImportOut,
    status_code=status.HTTP_201_CREATED,
    summary="导入完整线路",
)
async def admin_import_line(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
) -> LineImportOut:
    content = await file.read()
    spec = parse_line_import(file.filename or "", content)
    return service.import_line(db, spec)


@admin_router.put("/{line_id}", response_model=LineOut, summary="编辑线路")
def admin_update_line(
    line_id: int,
    data: LineUpdateIn,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
) -> LineOut:
    return service.update_line(db, line_id, data)


@admin_router.patch("/{line_id}/status", response_model=LineOut, summary="停运或启用线路")
def admin_set_line_status(
    line_id: int,
    data: LineStatusIn,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
) -> LineOut:
    return service.set_line_status(db, line_id, data.status)


@admin_router.delete("/{line_id}", summary="删除线路")
def admin_delete_line(
    line_id: int,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
) -> dict:
    service.delete_line(db, line_id)
    return {"line_id": line_id, "deleted": True}


@admin_router.get(
    "/{line_id}/stations",
    response_model=LineStationsOut,
    summary="获取线路站序",
)
def admin_get_line_stations(
    line_id: int,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
) -> LineStationsOut:
    return service.get_line_station_ids(db, line_id)


@admin_router.put(
    "/{line_id}/stations",
    response_model=LineStationsOut,
    summary="保存线路站序",
)
def admin_save_line_stations(
    line_id: int,
    data: LineStationsIn,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
) -> LineStationsOut:
    return service.save_line_stations(db, line_id, data.station_ids)
