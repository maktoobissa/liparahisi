FROM node:26-alpine AS frontend
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY index.html vite.config.js ./
COPY src ./src
COPY public ./public
RUN npm run build

FROM python:3.12-slim-bookworm AS runtime
WORKDIR /app
# Use a PostgreSQL 19 client so pg_dump/pg_restore can safely handle the
# PostgreSQL 19 local/production database without an older-client mismatch.
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl gnupg \
    && install -d /usr/share/keyrings \
    && curl -fsSL https://www.postgresql.org/media/keys/ACCC4CF8.asc | gpg --dearmor -o /usr/share/keyrings/postgresql.gpg \
    && echo "deb [signed-by=/usr/share/keyrings/postgresql.gpg] https://apt.postgresql.org/pub/repos/apt bookworm-pgdg main" > /etc/apt/sources.list.d/pgdg.list \
    && apt-get update \
    && apt-get install -y --no-install-recommends postgresql-client-19 \
    && rm -rf /var/lib/apt/lists/*
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY backend ./backend
COPY services ./services
COPY --from=frontend /app/dist ./dist
ENV APP_MODULE=backend.app:app
ENV DEMO_MODE=true
ENV DATABASE_POOL_MIN_SIZE=1
ENV DATABASE_POOL_MAX_SIZE=5
ENV DATABASE_POOL_TIMEOUT_SECONDS=10
ENV PG_DUMP_PATH=/usr/lib/postgresql/19/bin/pg_dump
ENV PG_RESTORE_PATH=/usr/lib/postgresql/19/bin/pg_restore
ENV REDIS_MAX_CONNECTIONS=10
ENV PORT=8000
EXPOSE 8000
CMD ["sh", "-c", "uvicorn ${APP_MODULE} --host 0.0.0.0 --port ${PORT}"]
