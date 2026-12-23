from app.database.base import Base
from app.database.session import engine

# Import models so SQLAlchemy registers their tables.
from app.database import models  # noqa: F401


async def init_db():
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)