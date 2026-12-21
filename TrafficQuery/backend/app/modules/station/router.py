"""站点接口：全量站点（用于下拉选择与站点管理）。"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.deps import get_db
from app.modules.station import service
from app.modules.station.schema import StationOut

router = APIRouter(prefix="/stations", tags=["站点"])


@router.get("", response_model=list[StationOut], summary="站点列表")
def list_stations(
    keyword: str | None = Query(default=None, description="按站名模糊搜索"),
    db: Session = Depends(get_db),
) -> list[dict]:
    return service.list_stations(db, keyword=keyword)
