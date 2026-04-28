FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src \
    AUTHSERVER_HOST=0.0.0.0 \
    AUTHSERVER_PORT=8082

WORKDIR /app

RUN pip install --no-cache-dir fastapi uvicorn

COPY src ./src

RUN useradd -m appuser \
    && chown -R appuser:appuser /app

USER appuser

EXPOSE 8082

CMD ["python", "src/main.py"]
