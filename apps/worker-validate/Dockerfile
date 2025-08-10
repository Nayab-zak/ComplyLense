# syntax=docker/dockerfile:1
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
RUN apt-get update && apt-get install -y --no-install-recommends     build-essential curl ca-certificates && rm -rf /var/lib/apt/lists/*



WORKDIR /app
# Copy service code and shared-schemas from root context
COPY apps/worker-validate /app
COPY packages/shared-schemas /app/packages/shared-schemas

# Install shared package and service requirements
RUN pip install --no-cache-dir -e packages/shared-schemas

# Service-specific install
RUN pip install --no-cache-dir -r REQUIREMENTS.txt

EXPOSE 8080
CMD [ "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080" ]
