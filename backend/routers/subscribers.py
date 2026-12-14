from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database.database import get_db
from backend.schemas import SubscriberCreate, SubscriberResponse
from backend.services.subscriber_service import (
    register_subscriber,
    get_subscriber
)

router = APIRouter(
    prefix="/api/subscribers",
    tags=["Абоненти"]
)


@router.post("", response_model=SubscriberResponse, status_code=201)
def create_subscriber(
    data: SubscriberCreate,
    db: Session = Depends(get_db)
):
    try:
        subscriber = register_subscriber(db, data)
        return subscriber

    except ValueError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error)
        )


@router.get("/{subscriber_id}", response_model=SubscriberResponse)
def read_subscriber(
    subscriber_id: int,
    db: Session = Depends(get_db)
):
    subscriber = get_subscriber(db, subscriber_id)

    if not subscriber:
        raise HTTPException(
            status_code=404,
            detail="Абонента не знайдено"
        )

    return subscriber
