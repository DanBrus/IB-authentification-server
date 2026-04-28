from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from secrets import token_urlsafe
from threading import Lock


EXPECTED_SECRET = "192.168.0.110"
TOKEN_TTL = timedelta(minutes=30)


@dataclass(slots=True)
class TokenRecord:
    expires_at: datetime


class AuthenticationError(Exception):
    pass


class AuthService:
    def __init__(self) -> None:
        self._tokens: dict[str, TokenRecord] = {}
        self._lock = Lock()

    def login(self, secret: str) -> str:
        if secret != EXPECTED_SECRET:
            raise AuthenticationError("Неверный секретный код.")

        token = token_urlsafe(32)
        with self._lock:
            self._purge_expired_locked()
            self._tokens[token] = TokenRecord(expires_at=self._next_expiration())
        return token

    def confirm(self, token: str) -> bool:
        if not token:
            return False

        with self._lock:
            self._purge_expired_locked()
            record = self._tokens.get(token)
            if record is None:
                return False

            if record.expires_at <= self._now():
                self._tokens.pop(token, None)
                return False

            record.expires_at = self._next_expiration()
            return True

    def _purge_expired_locked(self) -> None:
        now = self._now()
        expired_tokens = [
            token for token, record in self._tokens.items()
            if record.expires_at <= now
        ]
        for token in expired_tokens:
            self._tokens.pop(token, None)

    @staticmethod
    def _now() -> datetime:
        return datetime.now(timezone.utc)

    def _next_expiration(self) -> datetime:
        return self._now() + TOKEN_TTL
