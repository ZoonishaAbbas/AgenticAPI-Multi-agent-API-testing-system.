
import pytest_asyncio

from sqlalchemy.ext.asyncio import (
    create_async_engine,
    async_sessionmaker,
    AsyncSession
)

from app.main import app
from app.database.base import Base
from app.database.session import get_db
from app.database.models import APIProject, TestRun


@pytest_asyncio.fixture(autouse=True)
async def isolate_test_database(tmp_path):
    test_db_path = tmp_path / "test_database.db"

    test_engine = create_async_engine(
        f"sqlite+aiosqlite:///{test_db_path}"
    )

    TestSessionLocal = async_sessionmaker(
        bind=test_engine,
        class_=AsyncSession,
        expire_on_commit=False
    )

    async with test_engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    async def override_get_db():
        async with TestSessionLocal() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db

    yield

    app.dependency_overrides.clear()
    await test_engine.dispose()
