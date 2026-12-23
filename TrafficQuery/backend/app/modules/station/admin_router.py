"""管理员站点接口：新增、编辑、停用/启用与删除。"""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.deps import get_db, require_admin
from app.modules.station import service
from app.modules.station.schema import (
    StationCreateIn,
    StationOut,
    StationStatusIn,
    StationUpdateIn,
)

router = APIRouter(
    prefix="/admin/stations",
    tags=["站点管理"],
    dependencies=[Depends(require_admin)],
)


@router.get("", response_model=list[StationOut], summary="管理员站点列表")
def list_stations(
    keyword: str | None = Query(default=None, description="按站名模糊搜索"),
    station_status: int | None = Query(
        default=None, ge=0, le=1, alias="status", description="0停用 1启用"
    ),
    db: Session = Depends(get_db),
) -> list[dict]:
    return service.admin_list_stations(db, keyword=keyword, status=station_status)


@router.post(
    "",
    response_model=StationOut,
    status_code=status.HTTP_201_CREATED,
    summary="新增站点",
)
def create_station(data: StationCreateIn, db: Session = Depends(get_db)) -> dict:
    return service.create_station(db, data)


@router.put("/{station_id}", response_model=StationOut, summary="编辑站点")
def update_station(
    station_id: int, data: StationUpdateIn, db: Session = Depends(get_db)
) -> dict:
    return service.update_station(db, station_id, data)


@router.patch("/{station_id}/status", response_model=StationOut, summary="停用或启用站点")
def set_status(
    station_id: int, data: StationStatusIn, db: Session = Depends(get_db)
) -> dict:
    return service.set_station_status(db, station_id, data.status)


@router.delete("/{station_id}", summary="删除站点")
def delete_station(station_id: int, db: Session = Depends(get_db)) -> dict:
    service.delete_station(db, station_id)
    return {"station_id": station_id, "deleted": True}
