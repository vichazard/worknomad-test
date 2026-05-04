FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY shared /app/shared
COPY services/auth-service /app/services/auth-service

RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir /app/shared /app/services/auth-service

EXPOSE 8001

CMD ["uvicorn", "auth_service.main:app", "--host", "0.0.0.0", "--port", "8001"]
