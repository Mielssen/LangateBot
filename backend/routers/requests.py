from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import or_
from sqlalchemy.orm import Session

from database.database import get_db
from database.models import RegistrationRequest, TelegramLink
from backend.schemas import (
    RegistrationRequestResponse,
    ServiceRequestCreate
)

router = APIRouter(
    prefix="/api/requests",
    tags=["Заявки"]
)


@router.get("/telegram/{telegram_user_id}")
def get_telegram_requests(
    telegram_user_id: int,
    db: Session = Depends(get_db)
):
    link = db.query(TelegramLink).filter(
        TelegramLink.telegram_user_id == telegram_user_id
    ).first()

    conditions = [
        RegistrationRequest.telegram_user_id == telegram_user_id
    ]

    if link:
        conditions.append(
            RegistrationRequest.subscriber_id == link.subscriber_id
        )

    requests = db.query(RegistrationRequest).filter(
        or_(*conditions)
    ).order_by(
        RegistrationRequest.created_at.desc()
    ).all()

    return [
        {
            "id": request.id,
            "request_type": request.request_type,
            "status": request.status,
            "comment": request.comment,
            "details": request.details,
            "created_at": request.created_at.isoformat()
        }
        for request in requests
    ]


@router.post(
    "/telegram/{telegram_user_id}",
    status_code=201
)
def create_support_request(
    telegram_user_id: int,
    data: ServiceRequestCreate,
    db: Session = Depends(get_db)
):
    link = db.query(TelegramLink).filter(
        TelegramLink.telegram_user_id == telegram_user_id
    ).first()

    if not link:
        raise HTTPException(
            status_code=403,
            detail="Для створення звернення спочатку прив'яжіть особовий рахунок"
        )

    request = RegistrationRequest(
        subscriber_id=link.subscriber_id,
        telegram_user_id=telegram_user_id,
        request_type="support",
        status="pending",
        details={
            "message": data.message
        },
        comment="Звернення очікує опрацювання"
    )

    try:
        db.add(request)
        db.commit()
        db.refresh(request)

        return {
            "id": request.id,
            "request_type": request.request_type,
            "status": request.status,
            "message": "Звернення успішно створено"
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Не вдалося створити звернення"
        )


@router.get(
    "/{request_id}",
    response_model=RegistrationRequestResponse
)
def get_request(
    request_id: int,
    db: Session = Depends(get_db)
):
    request = db.query(RegistrationRequest).filter(
        RegistrationRequest.id == request_id
    ).first()

    if not request:
        raise HTTPException(
            status_code=404,
            detail="Заявку не знайдено"
        )

    return request