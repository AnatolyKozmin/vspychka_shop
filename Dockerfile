# Сборка фронта
FROM node:20-alpine AS frontend
WORKDIR /app/frontend
COPY frontend/package.json frontend/package-lock.json* ./
RUN npm ci 2>/dev/null || npm install
COPY frontend/ ./
RUN npm run build

# Финальный образ: бэкенд + статика фронта
FROM python:3.12-slim
WORKDIR /app

# Бэкенд
COPY backend/requirements.txt backend/
RUN pip install --no-cache-dir -r backend/requirements.txt
COPY backend/ ./backend/

# Статика фронта (из предыдущего этапа)
COPY --from=frontend /app/frontend/dist ./dist

# База и загрузки монтируются с хоста или копируются при деплое
ENV PYTHONUNBUFFERED=1
EXPOSE 8005

WORKDIR /app/backend
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8005"]
