"""数据概览接口。"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_db, require_admin
from app.modules.stats import service
from app.modules.stats.schema import DashboardOverviewOut

router = APIRouter(prefix="/admin/stats", tags=["数据概览"])


@router.get("/overview", response_model=DashboardOverviewOut, summary="管理后台数据概览")
def overview(
    db: Session = Depends(get_db),
    _admin=Depends(require_admin),
) -> DashboardOverviewOut:
    return service.get_overview(db)
