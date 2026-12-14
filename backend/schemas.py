
import re

from pydantic import BaseModel, ConfigDict, Field, field_validator


class SubscriberCreate(BaseModel):
    full_name: str = Field(min_length=5, max_length=150)
    phone: str
    email: str | None = None
    address: str = Field(min_length=5, max_length=255)
    consent_given: bool
    telegram_user_id: int | None = Field(default=None, gt=0)

    @field_validator("full_name")
    @classmethod
    def validate_full_name(cls, value):
        value = " ".join(value.strip().split())

        pattern = r"^[А-Яа-яІіЇїЄєҐґA-Za-z]+(?:[-'’ʼ][А-Яа-яІіЇїЄєҐґA-Za-z]+)*(?:\s+[А-Яа-яІіЇїЄєҐґA-Za-z]+(?:[-'’ʼ][А-Яа-яІіЇїЄєҐґA-Za-z]+)*){1,2}$"

        if not re.fullmatch(pattern, value):
            raise ValueError(
                "Вкажіть коректне прізвище та ім'я"
            )

        return value

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value):
        value = value.strip()

        if not re.fullmatch(r"\+380\d{9}", value):
            raise ValueError(
                "Телефон повинен мати формат +380XXXXXXXXX"
            )

        return value

    @field_validator("email")
    @classmethod
    def validate_email(cls, value):
        if value is not None:
            value = value.strip()

            if value and not re.fullmatch(
                r"[^@\s]+@[^@\s]+\.[^@\s]+", value
            ):
                raise ValueError("Некоректна електронна пошта")

            return value or None

        return value

    @field_validator("address")
    @classmethod
    def validate_address(cls, value):
        value = " ".join(value.strip().split())

        if len(value) < 5:
            raise ValueError("Вкажіть повну адресу проживання")

        return value

    @field_validator("consent_given")
    @classmethod
    def validate_consent(cls, value):
        if not value:
            raise ValueError(
                "Необхідно надати згоду на обробку даних"
            )

        return value


class SubscriberResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    phone: str
    email: str | None
    address: str


class AccountLinkRequest(BaseModel):
    account_number: str = Field(min_length=6, max_length=30)
    phone: str
    telegram_user_id: int = Field(gt=0)

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value):
        value = value.strip()

        if not re.fullmatch(r"\+380\d{9}", value):
            raise ValueError("Некоректний номер телефону")

        return value



class AccountResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    account_number: str
    subscriber_id: int
    status: str
    balance: float
    tariff_name: str
    speed_mbps: int



class RegistrationRequestResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    subscriber_id: int | None
    request_type: str
    status: str
    comment: str | None

class ServiceRequestCreate(BaseModel):
    message: str = Field(min_length=5, max_length=2000)