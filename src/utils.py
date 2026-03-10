import bcrypt
import hashlib


def hash_password(password: str) -> str:
    # Hash with SHA-256 first to avoid bcrypt 72-byte limit
    sha256 = hashlib.sha256(password.encode("utf-8")).digest()
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(sha256, salt)
    return hashed.decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    sha256 = hashlib.sha256(plain_password.encode("utf-8")).digest()
    return bcrypt.checkpw(sha256, hashed_password.encode("utf-8"))


async def send_verification_mail(email: str) -> None:
    return None
