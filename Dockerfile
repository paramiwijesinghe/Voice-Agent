FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Install system build dependencies if needed for audio codecs/packages
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --upgrade pip \
    && pip install -r requirements.txt

COPY . .

RUN mkdir -p /app/recordings /app/reports

# Expose web server port (used when AGENT_MODE=basic)
EXPOSE 8000

# Unified entrypoint: starts basic web server or LiveKit agent worker based on AGENT_MODE in .env
CMD ["python", "main.py"]
