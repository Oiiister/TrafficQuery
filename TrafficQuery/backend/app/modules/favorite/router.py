"""收藏接口：收藏方案、我的收藏方案、取消收藏。"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db
from app.models import User
from app.modules.favorite import service
from app.modules.favorite.schema import FavoritePlanIn, FavoritePlanOut

router = APIRouter(prefix="/favorites", tags=["收藏"])


@router.get("/plans", response_model=list[FavoritePlanOut], summary="我收藏的方案")
def list_plans(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[FavoritePlanOut]:
    return service.list_plans(db, current_user.user_id)


@router.post("/plans", response_model=FavoritePlanOut, summary="收藏一条方案")
def add_plan(
    payload: FavoritePlanIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> FavoritePlanOut:
    try:
        return service.add_plan(db, current_user.user_id, payload)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))


@router.delete("/plans/{favorite_id}", summary="取消收藏方案")
def remove_plan(
    favorite_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict:
    ok = service.remove_plan(db, current_user.user_id, favorite_id)
    if not ok:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="收藏不存在")
    return {"favorite_id": favorite_id, "favorited": False}
