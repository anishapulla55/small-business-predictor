import pytest
from sqlalchemy.orm import Session

from backend.database import engine, get_db
from backend.main import app


@pytest.fixture
def test_db():
    with engine.connect() as connection:
        transaction = connection.begin()

        session = Session(
            bind=connection,
            join_transaction_mode="create_savepoint"
        )

        app.dependency_overrides[get_db] = lambda: session

        try:
            yield session
        finally:
            app.dependency_overrides.pop(get_db, None)
            session.close()
            transaction.rollback()