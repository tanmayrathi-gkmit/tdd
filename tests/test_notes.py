import pytest

from src.models import Note
from tests.conftest import test_db, client, test_user


@pytest.fixture
def sample_note(test_user):
    return {
        "title": "My First Note",
        "content": "This is the content of my first note.",
        "user_id": test_user.id,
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
    note1 = Note(
        title=sample_note["title"],
        content=sample_note["content"],
        user_id=sample_note["user_id"],
    )
    note2 = Note(title="Second note", content="...", user_id=sample_note["user_id"])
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
    note = Note(
        title=sample_note["title"],
        content=sample_note["content"],
        user_id=sample_note["user_id"],
    )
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
    note = Note(
        title=sample_note["title"],
        content=sample_note["content"],
        user_id=sample_note["user_id"],
    )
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
    note = Note(
        title=sample_note["title"],
        content=sample_note["content"],
        user_id=sample_note["user_id"],
    )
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
