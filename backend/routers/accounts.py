
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database.database import get_db
from database.models import (
    Subscriber,
    PersonalAccount,
    TelegramLink,
    Payment
)
from backend.schemas import AccountLinkRequest, AccountResponse

router = APIRouter(
    prefix="/api/accounts",
    tags=["Особові рахунки"]
)


@router.post("/link")
def link_telegram_account(
    data: AccountLinkRequest,
    db: Session = Depends(get_db)
):
    account = db.query(PersonalAccount).filter(
        PersonalAccount.account_number == data.account_number
    ).first()

    if not account:
        raise HTTPException(
            status_code=404,
            detail="Особовий рахунок не знайдено"
        )

    subscriber = db.query(Subscriber).filter(
        Subscriber.id == account.subscriber_id,
        Subscriber.phone == data.phone
    ).first()

    if not subscriber:
        raise HTTPException(
            status_code=403,
            detail="Дані абонента не збігаються"
        )

    existing_telegram = db.query(TelegramLink).filter(
        TelegramLink.telegram_user_id == data.telegram_user_id
    ).first()

    existing_subscriber = db.query(TelegramLink).filter(
        TelegramLink.subscriber_id == subscriber.id
    ).first()

    if existing_telegram or existing_subscriber:
        raise HTTPException(
            status_code=409,
            detail="Telegram або особовий рахунок вже прив'язаний"
        )

    link = TelegramLink(
        telegram_user_id=data.telegram_user_id,
        subscriber_id=subscriber.id
    )

    db.add(link)
    db.commit()

    return {
        "message": "Telegram успішно прив'язано до особового рахунку",
        "subscriber_id": subscriber.id,
        "account_number": account.account_number
    }


@router.get("/telegram/{telegram_user_id}")
def get_telegram_account(
    telegram_user_id: int,
    db: Session = Depends(get_db)
):
    link = db.query(TelegramLink).filter(
        TelegramLink.telegram_user_id == telegram_user_id
    ).first()

    if not link:
        raise HTTPException(
            status_code=404,
            detail="Telegram не прив'язаний до особового рахунку"
        )

    account = db.query(PersonalAccount).filter(
        PersonalAccount.subscriber_id == link.subscriber_id
    ).first()

    subscriber = db.query(Subscriber).filter(
        Subscriber.id == link.subscriber_id
    ).first()

    if not account or not subscriber:
        raise HTTPException(
            status_code=404,
            detail="Дані особового рахунку не знайдено"
        )

    return {
        "full_name": subscriber.full_name,
        "phone": subscriber.phone,
        "address": subscriber.address,
        "account_number": account.account_number,
        "balance": float(account.balance),
        "status": account.status,
        "tariff_name": account.tariff_name,
        "speed_mbps": account.speed_mbps
    }


@router.get(
    "/telegram/{telegram_user_id}/payments"
)
def get_telegram_payments(
    telegram_user_id: int,
    db: Session = Depends(get_db)
):
    link = db.query(TelegramLink).filter(
        TelegramLink.telegram_user_id == telegram_user_id
    ).first()

    if not link:
        raise HTTPException(
            status_code=404,
            detail="Telegram не прив'язаний до особового рахунку"
        )

    account = db.query(PersonalAccount).filter(
        PersonalAccount.subscriber_id == link.subscriber_id
    ).first()

    if not account:
        raise HTTPException(
            status_code=404,
            detail="Особовий рахунок не знайдено"
        )

    payments = db.query(Payment).filter(
        Payment.account_id == account.id
    ).order_by(
        Payment.payment_date.desc()
    ).all()

    return [
        {
            "id": payment.id,
            "amount": float(payment.amount),
            "payment_date": payment.payment_date.isoformat(),
            "status": payment.status,
            "description": payment.description
        }
        for payment in payments
    ]


@router.get(
    "/{account_number}",
    response_model=AccountResponse
)
def get_account(
    account_number: str,
    db: Session = Depends(get_db)
):
    account = db.query(PersonalAccount).filter(
        PersonalAccount.account_number == account_number
    ).first()

    if not account:
        raise HTTPException(
            status_code=404,
            detail="Особовий рахунок не знайдено"
        )

    return account
