from src.models import User
from tests.conftest import test_db, client, sample_user, test_user
from sqlalchemy import select
from src.utils import send_verification_mail

async def test_registration(test_db, client, sample_user, mocker):
    mock_send_email = mocker.patch("src.router.send_verification_mail")
    response = await client.post("/register", json=sample_user)
    assert response.status_code == 200
    assert (
        response.json()["message"]
        == "User registered, please verify your account, email sent"
    )
    email = sample_user["email"]
    mock_send_email.assert_called_once_with(email)

    result = await test_db.execute(
        select(User).where(User.username == sample_user["username"])
    )
    db_user = result.scalar_one_or_none()
    assert db_user is not None
    assert db_user.username == sample_user["username"]
    assert db_user.email == sample_user["email"]
    assert db_user.is_verified is not True


async def test_verification_mail(sample_user):
    email=sample_user['email']
    assert await send_verification_mail(email) is None