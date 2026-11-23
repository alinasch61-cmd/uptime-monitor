from datetime import UTC, datetime, timedelta
from typing import Any

import jwt
from fastapi.security import OAuth2PasswordBearer
from pwdlib import PasswordHash

from app.core.config import settings

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login", auto_error=False)

_password_hasher = PasswordHash.recommended()


class InvalidTokenError(Exception):
    pass


def get_password_hash(password: str) -> str:
    return _password_hasher.hash(password)


def verify_password_hash(plain_password: str, hashed_password: str) -> bool:
    return _password_hasher.verify(plain_password, hashed_password)


DUMMY_HASH = get_password_hash("fakepassword")
_JWT_ALGORITHM = "HS256"
_JWT_ISSUER = "uptime-monitor"
_JWT_AUDIENCE = "uptime-monitor"


def create_access_token(username: str) -> str:
    token_data = {
        "sub": username,
        "iss": _JWT_ISSUER,
        "aud": _JWT_AUDIENCE,
        "exp": datetime.now(tz=UTC)
        + timedelta(minutes=settings.access_token_expires_minutes),
    }

    return jwt.encode(token_data, settings.secret_key, algorithm=_JWT_ALGORITHM)


def decode_access_token(token: str) -> dict[str, Any]:
    try:
        decoded_token = jwt.decode(
            token,
            settings.secret_key,
            algorithms=[_JWT_ALGORITHM],
            issuer=_JWT_ISSUER,
            audience=_JWT_AUDIENCE,
            options={"require": ["exp", "iss", "aud"], "strict_aud": True},
        )
    except jwt.InvalidTokenError, TypeError, OverflowError:
        raise InvalidTokenError

    return decoded_token
