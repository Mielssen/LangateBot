
from database.database import Base, engine
from database import models


def init_database():
    Base.metadata.create_all(bind=engine)
    print("Таблиці бази даних успішно створені!")


if __name__ == "__main__":
    init_database()
