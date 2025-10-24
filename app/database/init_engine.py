from contextlib import asynccontextmanager
from sqlalchemy.ext.asyncio import AsyncSession
from app.config import CONFIG
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

async_engine = create_async_engine(CONFIG.DATABASE_URL, echo=False)

async_sessionmaker_obj = async_sessionmaker(
    async_engine,
    class_=AsyncSession,
    expire_on_commit=False
)

@asynccontextmanager
async def async_session(session: AsyncSession = None, database: str = "default"):
    if session is not None:
        yield session
    else:
        async with async_sessionmaker_obj() as new_session:
            yield new_session
