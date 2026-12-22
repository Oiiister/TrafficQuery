"""线路接口：线路列表与线路详情（站序）。"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.deps import get_db
from app.modules.line import service
from app.modules.line.schema import LineDetailOut, LineOut, NetworkOut

router = APIRouter(prefix="/lines", tags=["线路"])


@router.get("/network", response_model=NetworkOut, summary="整张线网（画图用）")
def get_network(db: Session = Depends(get_db)) -> NetworkOut:
    return service.get_network(db)


@router.get("", response_model=list[LineOut], summary="线路列表")
def list_lines(
    only_running: bool = Query(default=False, description="只看运营中的线路"),
    db: Session = Depends(get_db),
) -> list[LineOut]:
    return service.list_lines(db, only_running=only_running)


@router.get("/{line_id}", response_model=LineDetailOut, summary="线路详情（含上行站序）")
def get_line(line_id: int, db: Session = Depends(get_db)) -> LineDetailOut:
    detail = service.get_line_detail(db, line_id)
    if detail is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="线路不存在")
    return detail
