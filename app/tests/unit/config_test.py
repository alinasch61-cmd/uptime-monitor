import pytest
from pydantic import ValidationError

from app.core.config import Settings


@pytest.fixture(autouse=True)
def settings_env(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("SECRET_KEY", "s" * 32)
    monkeypatch.setenv("ACCESS_TOKEN_EXPIRES_MINUTES", "30")


@pytest.mark.parametrize("length", [0, 1, 31])
def test_rejects_short_signing_keys(monkeypatch: pytest.MonkeyPatch, length: int):
    monkeypatch.setenv("SECRET_KEY", "s" * length)

    with pytest.raises(ValidationError) as exc_info:
        Settings()

    assert exc_info.value.errors()[0]["loc"] == ("secret_key",)


@pytest.mark.parametrize("length", [32, 64])
def test_accepts_valid_signing_keys(monkeypatch: pytest.MonkeyPatch, length: int):
    monkeypatch.setenv("SECRET_KEY", "s" * length)

    assert Settings().secret_key == "s" * length


@pytest.mark.parametrize("minutes", ["-1", "0", "61", "1.5", "invalid"])
def test_rejects_invalid_token_lifetimes(monkeypatch: pytest.MonkeyPatch, minutes: str):
    monkeypatch.setenv("ACCESS_TOKEN_EXPIRES_MINUTES", minutes)

    with pytest.raises(ValidationError) as exc_info:
        Settings()

    assert exc_info.value.errors()[0]["loc"] == ("access_token_expires_minutes",)


@pytest.mark.parametrize("minutes", [1, 30, 60])
def test_accepts_valid_token_lifetimes(monkeypatch: pytest.MonkeyPatch, minutes: int):
    monkeypatch.setenv("ACCESS_TOKEN_EXPIRES_MINUTES", str(minutes))

    assert Settings().access_token_expires_minutes == minutes
