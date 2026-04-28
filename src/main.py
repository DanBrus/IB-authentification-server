from __future__ import annotations

import os

import uvicorn

from auth_server_api import app


ENV_HOST = "AUTHSERVER_HOST"
ENV_PORT = "AUTHSERVER_PORT"


def main() -> None:
    host = os.environ.get(ENV_HOST, "0.0.0.0")
    port = int(os.environ.get(ENV_PORT, "8082"))

    uvicorn.run(
        app,
        host=host,
        port=port,
        reload=False,
        access_log=True,
    )


if __name__ == "__main__":
    main()
