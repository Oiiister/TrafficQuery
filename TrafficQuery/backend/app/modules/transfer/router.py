"""换乘管理接口。"""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from app.core.deps import get_db, require_admin
from app.models import User
from app.modules.transfer import service
from app.modules.transfer.schema import (
    TransferCreateIn,
    TransferListOut,
    TransferOut,
    TransferUpdateIn,
)

admin_router = APIRouter(prefix="/admin/transfers", tags=["换乘管理"])


@admin_router.get("", response_model=TransferListOut, summary="管理员换乘列表")
def admin_list_transfers(
    keyword: str | None = Query(default=None, description="按站点名称搜索"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
) -> TransferListOut:
    total, items = service.admin_list_transfers(
        db, keyword=keyword, page=page, page_size=page_size
    )
    return TransferListOut(total=total, items=items)


@admin_router.post(
    "",
    response_model=TransferOut,
    status_code=status.HTTP_201_CREATED,
    summary="新增出站虚拟换乘",
)
def admin_create_transfer(
    data: TransferCreateIn,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
) -> TransferOut:
    return service.create_transfer(db, data)


@admin_router.put("/{transfer_id}", response_model=TransferOut, summary="修改换乘步行分钟")
def admin_update_transfer(
    transfer_id: int,
    data: TransferUpdateIn,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
) -> TransferOut:
    return service.update_transfer(db, transfer_id, data)


@admin_router.delete("/{transfer_id}", summary="删除换乘关系")
def admin_delete_transfer(
    transfer_id: int,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
) -> dict:
    service.delete_transfer(db, transfer_id)
    return {"transfer_id": transfer_id, "deleted": True}
