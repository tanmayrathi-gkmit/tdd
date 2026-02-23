import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from src.main import app
from src.database import get_db, Base
from src.models import Note

SQLALCHEMY_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

engine = create_async_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(
    class_=AsyncSession, autocommit=False, autoflush=False, bind=engine
)


@pytest_asyncio.fixture
async def test_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    db = TestingSessionLocal()
    yield db

    await db.close()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def client(test_db):
    async def override_get_db():
        yield test_db

    app.dependency_overrides[get_db] = override_get_db

    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        yield ac

    app.dependency_overrides.clear()


@pytest.fixture
def sample_note():
    return {
        "title": "My First Note",
        "content": "This is the content of my first note.",
    }


@pytest.mark.asyncio
async def test_create_note(client, sample_note, test_db):
    """Test POST /notes/"""
    response = await client.post("/notes/", json=sample_note)

    assert response.status_code == 201
    data = response.json()
    assert data["title"] == sample_note["title"]
    assert "id" in data

    db_note = await test_db.get(Note, data["id"])
    assert db_note is not None
    assert db_note.title == sample_note["title"]


@pytest.mark.asyncio
async def test_get_all_notes(client, sample_note, test_db):
    """Test GET /notes/"""
    note1 = Note(title=sample_note["title"], content=sample_note["content"])
    note2 = Note(title="Second note", content="...")
    test_db.add_all([note1, note2])
    await test_db.flush()

    response = await client.get("/notes/")
    assert response.status_code == 200

    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 2


@pytest.mark.asyncio
async def test_get_note_by_id(client, sample_note, test_db):
    """Test GET /notes/{note_id}"""
    note = Note(title=sample_note["title"], content=sample_note["content"])
    test_db.add(note)
    await test_db.flush()
    await test_db.refresh(note)

    get_resp = await client.get(f"/notes/{note.id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["id"] == note.id
    assert get_resp.json()["title"] == sample_note["title"]

    not_found_resp = await client.get("/notes/999")
    assert not_found_resp.status_code == 404


@pytest.mark.asyncio
async def test_update_note(client, sample_note, test_db):
    """Test PUT /notes/{note_id}"""
    note = Note(title=sample_note["title"], content=sample_note["content"])
    test_db.add(note)
    await test_db.flush()
    await test_db.refresh(note)

    updated_data = {"title": "Updated Title", "content": "Updated content."}
    update_resp = await client.put(f"/notes/{note.id}", json=updated_data)

    assert update_resp.status_code == 200
    assert update_resp.json()["title"] == "Updated Title"

    await test_db.refresh(note)
    assert note.title == "Updated Title"

    not_found_resp = await client.put("/notes/999", json=updated_data)
    assert not_found_resp.status_code == 404


@pytest.mark.asyncio
async def test_delete_note(client, sample_note, test_db):
    """Test DELETE /notes/{note_id}"""
    note = Note(title=sample_note["title"], content=sample_note["content"])
    test_db.add(note)
    await test_db.flush()
    await test_db.refresh(note)

    delete_resp = await client.delete(f"/notes/{note.id}")
    assert delete_resp.status_code == 204
    assert delete_resp.content == b""

    db_note = await test_db.get(Note, note.id)
    assert db_note is None

    not_found_resp = await client.delete("/notes/999")
    assert not_found_resp.status_code == 404
