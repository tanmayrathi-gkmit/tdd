from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import declarative_base, sessionmaker
from src.settings import settings

engine = create_async_engine(
    settings.DATABASE_URL,
    echo=True,  # Logs all SQL queries
)

AsyncSessionLocal = sessionmaker(
    bind=engine, class_=AsyncSession, expire_on_commit=False
)

Base = declarative_base()


# FastAPI Dependency for getting the async DB session
async def get_db():  # pragma: no cover
    async with AsyncSessionLocal() as session:
        yield session
