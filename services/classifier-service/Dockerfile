FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY services/classifier-service /app/services/classifier-service

RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir /app/services/classifier-service

EXPOSE 8003

CMD ["uvicorn", "classifier_service.main:app", "--host", "0.0.0.0", "--port", "8003"]
