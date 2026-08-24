# ==========================================
# Multi-Stage Dockerfile for Smart Resume Screener
# Stage 1: Build React Frontend (Vite)
# ==========================================
FROM node:20-alpine AS frontend-builder
WORKDIR /app/frontend

COPY frontend/package*.json ./
RUN npm ci --prefer-offline --no-audit || npm install --no-audit

COPY frontend/ ./
RUN npm run build

# ==========================================
# Stage 2: Production Python Backend (FastAPI)
# ==========================================
FROM python:3.11-slim AS runner
WORKDIR /app

# Install minimal OS dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install Python requirements
COPY backend/requirements.txt ./backend/
RUN pip install --no-cache-dir -r backend/requirements.txt

# Copy backend source & sample assets
COPY backend/ ./backend/
COPY samples/ ./samples/

# Copy compiled React frontend assets from Stage 1
COPY --from=frontend-builder /app/frontend/dist ./frontend/dist

# Render assigns a dynamic $PORT env variable (default to 8000 if not set)
ENV PORT=8000
EXPOSE 8000

# Start command with dynamic PORT binding
CMD ["sh", "-c", "uvicorn backend.main:app --host 0.0.0.0 --port ${PORT}"]
