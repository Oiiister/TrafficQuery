"""行程查询接口：起点终点查直达 / 换乘方案。"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.core.deps import bearer_scheme, get_current_user, get_db
from app.core.security import decode_access_token
from app.models import User
from app.modules.journey import service
from app.modules.journey.schema import HistoryOut, JourneyOut, JourneyQuery

router = APIRouter(prefix="/journey", tags=["行程查询"])


def _optional_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> int | None:
    """带了有效 token 就记下 user_id，没带也照常查询（匿名）。"""
    if credentials is None:
        return None
    try:
        user_id = int(decode_access_token(credentials.credentials)["sub"])
    except Exception:
        return None
    user = db.get(User, user_id)
    return user.user_id if user is not None else None


@router.get("/history", response_model=HistoryOut, summary="我的查询历史")
def history(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> HistoryOut:
    return service.list_history(db, current_user.user_id, limit=limit, offset=offset)


@router.post("/plan", response_model=JourneyOut, summary="路线查询（直达 / 换乘）")
def plan(
    query: JourneyQuery,
    db: Session = Depends(get_db),
    user_id: int | None = Depends(_optional_user),
) -> JourneyOut:
    try:
        return service.plan_journey(db, query, user_id=user_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))
