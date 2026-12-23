"""换乘管理：出站虚拟换乘的列表、新增、修改与删除。"""

from fastapi import HTTPException, status as http_status
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, aliased

from app.models import Station, Transfer
from app.modules.transfer.schema import TransferCreateIn, TransferOut, TransferUpdateIn


def _get_transfer(db: Session, transfer_id: int) -> Transfer:
    transfer = db.get(Transfer, transfer_id)
    if transfer is None:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND, detail="换乘关系不存在"
        )
    return transfer


def _get_station(db: Session, station_id: int) -> Station:
    station = db.get(Station, station_id)
    if station is None:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND, detail="站点不存在"
        )
    return station


def _ensure_pair_available(
    db: Session,
    from_station_id: int,
    to_station_id: int,
) -> None:
    existing = db.scalar(
        select(Transfer.transfer_id).where(
            or_(
                (Transfer.from_station_id == from_station_id)
                & (Transfer.to_station_id == to_station_id),
                (Transfer.from_station_id == to_station_id)
                & (Transfer.to_station_id == from_station_id),
            )
        )
    )
    if existing is not None:
        raise HTTPException(
            status_code=http_status.HTTP_409_CONFLICT,
            detail="这两个站点之间已存在换乘关系",
        )


def _serialize(row: tuple) -> TransferOut:
    transfer, from_name, to_name = row
    return TransferOut(
        transfer_id=transfer.transfer_id,
        from_station_id=transfer.from_station_id,
        from_station_name=from_name,
        to_station_id=transfer.to_station_id,
        to_station_name=to_name,
        walk_minutes=transfer.walk_minutes,
        type=transfer.type,
    )


def _serialize_one(db: Session, transfer: Transfer) -> TransferOut:
    from_station = _get_station(db, transfer.from_station_id)
    to_station = _get_station(db, transfer.to_station_id)
    return TransferOut(
        transfer_id=transfer.transfer_id,
        from_station_id=transfer.from_station_id,
        from_station_name=from_station.station_name,
        to_station_id=transfer.to_station_id,
        to_station_name=to_station.station_name,
        walk_minutes=transfer.walk_minutes,
        type=transfer.type,
    )


def admin_list_transfers(
    db: Session,
    *,
    keyword: str | None = None,
    page: int = 1,
    page_size: int = 10,
) -> tuple[int, list[TransferOut]]:
    from_station = aliased(Station)
    to_station = aliased(Station)
    filters = []
    if keyword and keyword.strip():
        kw = f"%{keyword.strip()}%"
        filters.append(
            or_(
                from_station.station_name.like(kw),
                to_station.station_name.like(kw),
            )
        )

    count_stmt = (
        select(func.count())
        .select_from(Transfer)
        .join(from_station, from_station.station_id == Transfer.from_station_id)
        .join(to_station, to_station.station_id == Transfer.to_station_id)
        .where(*filters)
    )
    total = int(db.scalar(count_stmt) or 0)

    stmt = (
        select(Transfer, from_station.station_name, to_station.station_name)
        .join(from_station, from_station.station_id == Transfer.from_station_id)
        .join(to_station, to_station.station_id == Transfer.to_station_id)
        .where(*filters)
        .order_by(Transfer.transfer_id)
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    rows = db.execute(stmt).all()
    return total, [_serialize(tuple(row)) for row in rows]


def create_transfer(db: Session, data: TransferCreateIn) -> TransferOut:
    if data.from_station_id == data.to_station_id:
        raise HTTPException(
            status_code=http_status.HTTP_400_BAD_REQUEST,
            detail="换乘的两个站点不能相同",
        )

    from_station = _get_station(db, data.from_station_id)
    to_station = _get_station(db, data.to_station_id)
    if from_station.status != 1 or to_station.status != 1:
        raise HTTPException(
            status_code=http_status.HTTP_400_BAD_REQUEST,
            detail="停用站点不能设置换乘关系",
        )

    _ensure_pair_available(db, data.from_station_id, data.to_station_id)

    transfer = Transfer(
        from_station_id=data.from_station_id,
        to_station_id=data.to_station_id,
        walk_minutes=data.walk_minutes,
        type=1,
    )
    db.add(transfer)
    db.commit()
    db.refresh(transfer)
    return _serialize_one(db, transfer)


def update_transfer(
    db: Session,
    transfer_id: int,
    data: TransferUpdateIn,
) -> TransferOut:
    transfer = _get_transfer(db, transfer_id)
    transfer.walk_minutes = data.walk_minutes
    db.commit()
    db.refresh(transfer)
    return _serialize_one(db, transfer)


def delete_transfer(db: Session, transfer_id: int) -> None:
    transfer = _get_transfer(db, transfer_id)
    db.delete(transfer)
    db.commit()
