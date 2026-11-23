from datetime import UTC, datetime, timedelta
from typing import Any

import jwt
import pytest

from app.core.config import settings
from app.core.security import (
    InvalidTokenError,
    create_access_token,
    decode_access_token,
)

TEST_SECRET_KEY = "test-signing-key-with-at-least-32-characters"


@pytest.fixture(autouse=True)
def token_settings(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(settings, "secret_key", TEST_SECRET_KEY)
    monkeypatch.setattr(settings, "access_token_expires_minutes", 30)


@pytest.fixture
def token_payload() -> dict[str, Any]:
    return {
        "sub": "test-user",
        "exp": int((datetime.now(UTC) + timedelta(minutes=5)).timestamp()),
        "iss": "uptime-monitor",
        "aud": "uptime-monitor",
    }


def test_created_token_contains_required_claims():
    before = int(datetime.now(UTC).timestamp())
    token = create_access_token("test-user")
    after = int(datetime.now(UTC).timestamp())

    payload = jwt.decode(
        token,
        TEST_SECRET_KEY,
        algorithms=["HS256"],
        issuer="uptime-monitor",
        audience="uptime-monitor",
        options={"require": ["exp", "iss", "aud"], "strict_aud": True},
    )

    assert payload["sub"] == "test-user"
    assert payload["iss"] == "uptime-monitor"
    assert payload["aud"] == "uptime-monitor"
    assert before + 30 * 60 <= payload["exp"] <= after + 30 * 60


def test_decode_accepts_valid_token(token_payload: dict[str, Any]):
    token = jwt.encode(token_payload, TEST_SECRET_KEY, algorithm="HS256")

    assert decode_access_token(token) == token_payload


@pytest.mark.parametrize("claim", ["exp", "iss", "aud"])
def test_decode_rejects_missing_required_claim(
    token_payload: dict[str, Any], claim: str
):
    del token_payload[claim]
    token = jwt.encode(token_payload, TEST_SECRET_KEY, algorithm="HS256")

    with pytest.raises(InvalidTokenError):
        decode_access_token(token)


@pytest.mark.parametrize(
    ("claim", "value"),
    [
        pytest.param("exp", 0, id="expired"),
        pytest.param("exp", None, id="null-expiration"),
        pytest.param("exp", "invalid", id="invalid-expiration"),
        pytest.param("exp", [], id="array-expiration"),
        pytest.param("exp", {}, id="object-expiration"),
        pytest.param("exp", float("inf"), id="infinite-expiration"),
        pytest.param("iss", "another-service", id="wrong-issuer"),
        pytest.param("aud", "another-service", id="wrong-audience"),
        pytest.param("aud", None, id="null-audience"),
        pytest.param("aud", [], id="empty-audience"),
        pytest.param("aud", ["uptime-monitor"], id="array-audience"),
        pytest.param(
            "aud", ["uptime-monitor", "another-service"], id="multiple-audiences"
        ),
    ],
)
def test_decode_rejects_invalid_claim(
    token_payload: dict[str, Any], claim: str, value: Any
):
    token_payload[claim] = value
    token = jwt.encode(token_payload, TEST_SECRET_KEY, algorithm="HS256")

    with pytest.raises(InvalidTokenError):
        decode_access_token(token)
