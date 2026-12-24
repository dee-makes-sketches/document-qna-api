from app.models.base import Base
from app.models.user import User
from app.models.document import Document
from app.models.document_page import DocumentPage

from app.main import app

from httpx import ASGITransport, AsyncClient

import pytest
import pytest_asyncio

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from app.core.config import settings
from app.db.database import get_db


@pytest_asyncio.fixture
async def test_engine():
    engine = create_async_engine(settings.test_database_url)
    yield engine
    await engine.dispose()

@pytest_asyncio.fixture
async def test_db(test_engine):
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all) #creates the table to work with in db. 

    TestSessionLocal = async_sessionmaker(
        test_engine,
        class_=AsyncSession,
        expire_on_commit=False
    )

    async with TestSessionLocal() as session:
        yield session

    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

@pytest_asyncio.fixture
async def override_get_db(test_engine, test_db):
    TestSessionLocal = async_sessionmaker(
        test_engine,
        class_=AsyncSession,
        expire_on_commit=False
    )

    async def _override_get_db():
        async with TestSessionLocal() as session:
            yield session

    app.dependency_overrides[get_db] = _override_get_db

    yield

    app.dependency_overrides.clear()

@pytest_asyncio.fixture
async def client(override_get_db):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        yield client