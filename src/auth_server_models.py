from __future__ import annotations

from pydantic import BaseModel


class LoginRequest(BaseModel):
    secret: str


class LoginResponse(BaseModel):
    token: str


class ConfirmRequest(BaseModel):
    token: str | None = None


class ConfirmResponse(BaseModel):
    authenticated: bool


class ErrorResponse(BaseModel):
    message: str
