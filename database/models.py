
from datetime import datetime

from sqlalchemy import (
    BigInteger,
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    JSON,
    Numeric,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.database import Base


class Subscriber(Base):
    __tablename__ = "subscribers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    full_name: Mapped[str] = mapped_column(String(150), nullable=False)
    phone: Mapped[str] = mapped_column(String(20), nullable=False, unique=True)
    email: Mapped[str | None] = mapped_column(String(150), nullable=True)
    address: Mapped[str] = mapped_column(String(255), nullable=False)
    consent_given: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow
    )

    account: Mapped["PersonalAccount | None"] = relationship(
        back_populates="subscriber",
        uselist=False
    )

    telegram_link: Mapped["TelegramLink | None"] = relationship(
        back_populates="subscriber",
        uselist=False
    )

    requests: Mapped[list["RegistrationRequest"]] = relationship(
        back_populates="subscriber"
    )


class PersonalAccount(Base):
    __tablename__ = "personal_accounts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    account_number: Mapped[str] = mapped_column(
        String(30), unique=True, nullable=False
    )
    subscriber_id: Mapped[int] = mapped_column(
        ForeignKey("subscribers.id"), unique=True, nullable=False
    )
    status: Mapped[str] = mapped_column(
        String(30), default="active"
    )
    balance: Mapped[float] = mapped_column(
        Numeric(10, 2), default=0.0
    )
    tariff_name: Mapped[str] = mapped_column(
        String(100), default="Базовий"
    )
    speed_mbps: Mapped[int] = mapped_column(
        Integer, default=100
    )

    subscriber: Mapped["Subscriber"] = relationship(
        back_populates="account"
    )


class TelegramLink(Base):
    __tablename__ = "telegram_links"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    telegram_user_id: Mapped[int] = mapped_column(
        BigInteger, unique=True, nullable=False
    )
    subscriber_id: Mapped[int] = mapped_column(
        ForeignKey("subscribers.id"), unique=True, nullable=False
    )
    linked_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow
    )

    subscriber: Mapped["Subscriber"] = relationship(
        back_populates="telegram_link"
    )


class RegistrationRequest(Base):
    __tablename__ = "registration_requests"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    subscriber_id: Mapped[int | None] = mapped_column(
        ForeignKey("subscribers.id"), nullable=True
    )
    telegram_user_id: Mapped[int | None] = mapped_column(
        BigInteger, nullable=True, index=True
    )
    request_type: Mapped[str] = mapped_column(
        String(50), nullable=False
    )
    status: Mapped[str] = mapped_column(
        String(30), default="pending"
    )
    details: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    comment: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow
    )

    subscriber: Mapped["Subscriber | None"] = relationship(
        back_populates="requests"
    )


class Payment(Base):
    __tablename__ = "payments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    account_id: Mapped[int] = mapped_column(
        ForeignKey("personal_accounts.id"), nullable=False, index=True
    )
    amount: Mapped[float] = mapped_column(
        Numeric(10, 2), nullable=False
    )
    payment_date: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow
    )
    status: Mapped[str] = mapped_column(
        String(30), default="completed"
    )
    description: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )
