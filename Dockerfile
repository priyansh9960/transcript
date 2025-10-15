# syntax=docker/dockerfile:1
FROM python:3.11-slim

# Install system dependencies (ffmpeg required by Whisper)
RUN apt-get update \
    && apt-get install -y --no-install-recommends ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# Create app directory
WORKDIR /app

# Copy only requirements first for better caching
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create necessary folders at build/runtime
RUN mkdir -p uploads transcripts

# Expose Flask/Waitress port
EXPOSE 5000

# Default to production server via waitress
CMD ["waitress-serve", "--host=0.0.0.0", "--port=5000", "app:app"]
