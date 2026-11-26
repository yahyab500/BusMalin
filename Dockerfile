# Image de production : une seule application qui sert l'API ET l'interface.

# Étape 1 : construire l'interface React (fichiers statiques dans frontend/dist)
FROM node:22-alpine AS frontend
WORKDIR /app/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

# Étape 2 : l'API Python, qui sert aussi les fichiers construits à l'étape 1
FROM python:3.13-slim
WORKDIR /app
COPY backend/requirements.txt backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt
COPY backend/ backend/
COPY data/ data/
COPY --from=frontend /app/frontend/dist frontend/dist

WORKDIR /app/backend
ENV BUSMALIN_DB=/app/data/busmalin.db
EXPOSE 8000
# Les hébergeurs (Render, Railway…) indiquent le port dans la variable PORT
CMD ["sh", "-c", "uvicorn app.api.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
