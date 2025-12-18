# Stage 1: Builder to keep the final image small
FROM python:3.11-slim as builder
WORKDIR /app
COPY requirements.txt .
RUN pip install --user --no-cache-dir -r requirements.txt

# Stage 2: Final Runtime
FROM python:3.11-slim
WORKDIR /app

# Required Security Setting: UTC Timezone
ENV TZ=UTC
ENV PATH=/root/.local/bin:$PATH

# Install the cron service
RUN apt-get update && apt-get install -y cron && rm -rf /var/lib/apt/lists/*

# Copy your code and dependencies
COPY --from=builder /root/.local /root/.local
COPY . .

# Install the cron job into the system
COPY cron/2fa-cron /etc/cron.d/2fa-cron
RUN chmod 0644 /etc/cron.d/2fa-cron && crontab /etc/cron.d/2fa-cron

# Create folders for the Volumes (Persistent storage)
RUN mkdir -p /data /cron && chmod 755 /data /cron

EXPOSE 8080

# Start both the cron daemon and your API server
CMD ["sh", "-c", "cron && uvicorn app.main:app --host 0.0.0.0 --port 8080"]