FROM python:3.11-slim

WORKDIR /app

COPY backend/requirements.txt ./backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt

COPY backend/ ./backend/
COPY frontend/ ./frontend/

WORKDIR /app/backend

ENV FLASK_DEBUG=false
ENV HOST=0.0.0.0
ENV PORT=8000

EXPOSE 8000

CMD gunicorn wsgi:app --bind 0.0.0.0:${PORT} --workers 2 --timeout 120
