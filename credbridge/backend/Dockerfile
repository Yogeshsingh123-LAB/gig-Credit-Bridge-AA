FROM python:3.11-slim

WORKDIR /app

# Prevent Python from writing .pyc files & buffer stdout/stderr
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app:/app/credbridge:/app/credbridge/backend

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy backend requirements and install dependencies
COPY backend/requirements.txt /app/credbridge/backend/requirements.txt
RUN pip install --no-cache-dir -r /app/credbridge/backend/requirements.txt

# Copy backend & intelligence modules
COPY backend /app/credbridge/backend
COPY intelligence /app/credbridge/intelligence

WORKDIR /app/credbridge/backend

EXPOSE 8001

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8001"]
