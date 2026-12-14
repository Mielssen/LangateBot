from sqlalchemy.orm import Session

from database.models import RegistrationRequest
from backend.schemas import SubscriberCreate


def create_connection_request(db: Session, data: SubscriberCreate):
    request = RegistrationRequest(
        subscriber_id=None,
        telegram_user_id=data.telegram_user_id,
        request_type="connection",
        status="pending",
        details={
            "full_name": data.full_name,
            "phone": data.phone,
            "email": data.email,
            "address": data.address,
            "consent_given": data.consent_given
        },
        comment="Заявка на підключення очікує опрацювання"
    )

    db.add(request)
    db.commit()
    db.refresh(request)

    return request


def get_subscriber(db: Session, subscriber_id: int):
    from database.models import Subscriber

    return db.query(Subscriber).filter(
        Subscriber.id == subscriber_id
    ).first()