import pytest
import pytest_asyncio

from src.models import User
from tests.conftest import test_db, client
from tests.conftest import test_user
from src.utils import verify_password


@pytest.fixture
def sample_user():
    return {"username": "test1", "email": "test1@test.com", "password": "test"}


@pytest.mark.asyncio
async def test_create_user(test_db, client, sample_user):
    response = await client.post("/users", json=sample_user)
    assert response.status_code == 201
    assert response.json()["username"] == sample_user["username"]
    assert response.json()["email"] == sample_user["email"]
    assert "hashed_password" not in response.json()

    db_user = await test_db.get(User, response.json()["id"])
    assert db_user is not None
    assert db_user.username == sample_user["username"]
    assert db_user.email == sample_user["email"]


@pytest.mark.asyncio
async def test_get_all_users(test_db, client, test_user):
    response = await client.get("/users")
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["username"] == test_user.username
    assert response.json()[0]["email"] == test_user.email
    assert "hashed_password" not in response.json()[0]


@pytest.mark.asyncio
async def test_get_user_by_id(test_db, client, test_user):
    response = await client.get(f"/users/{test_user.id}")
    assert response.status_code == 200
    assert response.json()["username"] == test_user.username
    assert response.json()["email"] == test_user.email
    assert "hashed_password" not in response.json()


@pytest.mark.asyncio
async def test_get_user_not_found(client):
    response = await client.get("/users/9999")
    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"


@pytest.mark.asyncio
async def test_update_user(test_db, client, test_user):
    response = await client.put(
        f"/users/{test_user.id}", json={"username": "test2", "email": "test2@test.com"}
    )
    assert response.status_code == 200
    assert response.json()["username"] == "test2"
    assert response.json()["email"] == "test2@test.com"

    await test_db.refresh(test_user)
    assert test_user.username == "test2"
    assert test_user.email == "test2@test.com"


@pytest.mark.asyncio
async def test_update_user_not_found(client):
    response = await client.put(
        "/users/9999", json={"username": "test2", "email": "test2@test.com"}
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"


@pytest.mark.asyncio
async def test_delete_user(test_db, client, test_user):
    response = await client.delete(f"/users/{test_user.id}")
    assert response.status_code == 204
    content = response.content
    assert content == b"" or response.text in ("null", "")

    db_user = await test_db.get(User, test_user.id)
    assert db_user is None


@pytest.mark.asyncio
async def test_delete_user_not_found(client):
    response = await client.delete("/users/9999")
    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"


@pytest.mark.asyncio
async def test_verify_password(client, test_user):
    assert verify_password("test", test_user.hashed_password)
