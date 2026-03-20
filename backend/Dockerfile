# ── Stage 1: builder – install dependencies into a venv ──────────────────────
FROM python:3.12-alpine AS builder

WORKDIR /build

RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt


# ── Stage 2: runtime – lean image, non-root user ──────────────────────────────
FROM python:3.12-alpine

WORKDIR /app

# wget is used by the Docker healthcheck
RUN apk add --no-cache wget

# Copy the pre-built venv from the builder stage
COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Copy application source
COPY app.py .

# Create a non-root user and hand over ownership
RUN addgroup -S appgroup && adduser -S appuser -G appgroup \
    && chown -R appuser:appgroup /app

USER appuser

EXPOSE 5000

CMD ["python", "app.py"]