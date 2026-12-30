import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, URL, make_url
from sqlalchemy.orm import sessionmaker, DeclarativeBase

load_dotenv()

if os.getenv("DATABASE_URL"):
    DATABASE_URL = make_url(os.environ["DATABASE_URL"])

    if DATABASE_URL.drivername in ("postgres", "postgresql"):
        DATABASE_URL = DATABASE_URL.set(
            drivername="postgresql+psycopg"
        )
else:
    DATABASE_URL = URL.create(
        drivername="postgresql+psycopg",
        username=os.getenv("POSTGRES_USER", "loan_user"),
        password=os.environ["POSTGRES_PASSWORD"],
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=int(os.getenv("POSTGRES_PORT", "5433")),
        database=os.getenv("POSTGRES_DB", "loan_intelligence")
    )

engine = create_engine(DATABASE_URL, pool_pre_ping=True)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()