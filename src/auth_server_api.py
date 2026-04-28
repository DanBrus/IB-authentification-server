from __future__ import annotations

from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from auth_server_models import ConfirmRequest, ConfirmResponse, LoginRequest, LoginResponse
from auth_service import AuthenticationError, AuthService


app = FastAPI(title="Authentication Server", version="0.1")
service = AuthService()

origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _extract_bearer_token(authorization: str | None) -> str | None:
    if authorization is None:
        return None

    scheme, _, credentials = authorization.partition(" ")
    if scheme.lower() != "bearer":
        return None

    token = credentials.strip()
    return token or None


@app.post("/login", response_model=LoginResponse)
def login(payload: LoginRequest) -> LoginResponse:
    try:
        token = service.login(payload.secret.strip())
    except AuthenticationError as exc:
        raise HTTPException(status_code=401, detail=str(exc)) from exc

    return LoginResponse(token=token)


@app.post("/confirm", response_model=ConfirmResponse)
def confirm(
    payload: ConfirmRequest,
    authorization: str | None = Header(default=None),
) -> ConfirmResponse:
    header_token = _extract_bearer_token(authorization)
    body_token = payload.token.strip() if isinstance(payload.token, str) else None

    token = header_token or body_token
    if not token:
        raise HTTPException(status_code=401, detail="Токен не передан.")

    if header_token and body_token and header_token != body_token:
        raise HTTPException(status_code=401, detail="Переданы разные токены.")

    if not service.confirm(token):
        raise HTTPException(status_code=401, detail="Токен недействителен или истек.")

    return ConfirmResponse(authenticated=True)
