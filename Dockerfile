FROM python:3.11-slim

WORKDIR /code

# Install system certificates for MongoDB Atlas TLS/SSL (REQUIRED)
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    openssl && \
    update-ca-certificates && \
    rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY ./app ./app

# Render uses PORT environment variable
CMD uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}