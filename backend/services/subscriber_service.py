from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from database.models import (
    Subscriber,
    PersonalAccount,
    RegistrationRequest
)
from backend.schemas import SubscriberCreate


def register_subscriber(db: Session, data: SubscriberCreate):
    existing = db.query(Subscriber).filter(
        (Subscriber.phone == data.phone)
    ).first()

    if existing:
        raise ValueError("Абонент з таким номером телефону вже існує")

    subscriber = Subscriber(
        full_name=data.full_name,
        phone=data.phone,
        email=data.email,
        address=data.address,
        consent_given=data.consent_given
    )

    try:
        db.add(subscriber)
        db.flush()

        account = PersonalAccount(
            account_number=f"100{subscriber.id:06d}",
            subscriber_id=subscriber.id,
            status="active",
            balance=0.0
        )

        request = RegistrationRequest(
            subscriber_id=subscriber.id,
            request_type="registration",
            status="completed",
            comment="Абонента успішно зареєстровано в тестовій системі"
        )

        db.add_all([account, request])
        db.commit()
        db.refresh(subscriber)

        return subscriber

    except IntegrityError:
        db.rollback()
        raise ValueError("Не вдалося створити запис абонента")

    except Exception:
        db.rollback()
        raise


def get_subscriber(db: Session, subscriber_id: int):
    return db.query(Subscriber).filter(
        Subscriber.id == subscriber_id
    ).first()
