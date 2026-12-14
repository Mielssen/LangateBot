
from datetime import datetime, timedelta
from decimal import Decimal

from database.database import SessionLocal
from database.models import Subscriber, PersonalAccount, Payment


DEMO_SUBSCRIBERS = [
    {
        "full_name": "Іваненко Іван Іванович",
        "phone": "+380501111111",
        "email": "ivan@example.com",
        "address": "м. Чернівці, вул. Головна, 10",
        "account_number": "100000001",
        "balance": Decimal("250.50"),
        "status": "active",
        "tariff_name": "Оптимальний",
        "speed_mbps": 100
    },
    {
        "full_name": "Петренко Олена Сергіївна",
        "phone": "+380502222222",
        "email": "olena@example.com",
        "address": "м. Чернівці, вул. Руська, 20",
        "account_number": "100000002",
        "balance": Decimal("0.00"),
        "status": "active",
        "tariff_name": "Максимальний",
        "speed_mbps": 500
    },
    {
        "full_name": "Коваль Андрій Петрович",
        "phone": "+380503333333",
        "email": "andrii@example.com",
        "address": "м. Чернівці, вул. Героїв Майдану, 15",
        "account_number": "100000003",
        "balance": Decimal("-120.00"),
        "status": "active",
        "tariff_name": "Базовий",
        "speed_mbps": 50
    },
    {
        "full_name": "Мельник Марія Іванівна",
        "phone": "+380504444444",
        "email": "maria@example.com",
        "address": "м. Чернівці, вул. Комарова, 5",
        "account_number": "100000004",
        "balance": Decimal("75.00"),
        "status": "blocked",
        "tariff_name": "Оптимальний",
        "speed_mbps": 100
    },
    {
        "full_name": "Бондар Олег Васильович",
        "phone": "+380505555555",
        "email": "oleh@example.com",
        "address": "м. Чернівці, вул. Південно-Кільцева, 8",
        "account_number": "100000005",
        "balance": Decimal("500.00"),
        "status": "active",
        "tariff_name": "Максимальний",
        "speed_mbps": 500
    }
]


def seed_demo_data():
    db = SessionLocal()

    try:
        for data in DEMO_SUBSCRIBERS:
            subscriber = db.query(Subscriber).filter(
                Subscriber.phone == data["phone"]
            ).first()

            account_by_number = db.query(PersonalAccount).filter(
                PersonalAccount.account_number == data["account_number"]
            ).first()

            if account_by_number and (
                not subscriber
                or account_by_number.subscriber_id != subscriber.id
            ):
                print(
                    f"Пропущено {data['account_number']}: "
                    "номер рахунку вже належить іншому абоненту."
                )
                continue

            if not subscriber:
                subscriber = Subscriber(
                    full_name=data["full_name"],
                    phone=data["phone"],
                    email=data["email"],
                    address=data["address"],
                    consent_given=True
                )

                db.add(subscriber)
                db.flush()

            account = db.query(PersonalAccount).filter(
                PersonalAccount.subscriber_id == subscriber.id
            ).first()

            if account:
                account.balance = data["balance"]
                account.status = data["status"]
                account.tariff_name = data["tariff_name"]
                account.speed_mbps = data["speed_mbps"]
            else:
                account = PersonalAccount(
                    account_number=data["account_number"],
                    subscriber_id=subscriber.id,
                    balance=data["balance"],
                    status=data["status"],
                    tariff_name=data["tariff_name"],
                    speed_mbps=data["speed_mbps"]
                )

                db.add(account)
                db.flush()

            payment_exists = db.query(Payment).filter(
                Payment.account_id == account.id
            ).first()

            if not payment_exists:
                for days_ago, amount in [
                    (60, Decimal("200.00")),
                    (30, Decimal("200.00")),
                    (5, Decimal("200.00"))
                ]:
                    db.add(
                        Payment(
                            account_id=account.id,
                            amount=amount,
                            payment_date=datetime.utcnow() - timedelta(
                                days=days_ago
                            ),
                            status="completed",
                            description="Оплата послуг інтернету"
                        )
                    )

        db.commit()
        print("Тестові абоненти успішно перевірені та додані!")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_demo_data()
