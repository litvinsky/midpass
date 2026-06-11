FROM python:3.11-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DB_PATH=/app/data/db.sqlite3

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN mkdir -p /app/data && python manage.py migrate --noinput

EXPOSE 8000

CMD ["gunicorn", "midpass.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "2"]
