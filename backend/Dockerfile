FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
RUN chmod +x start.sh
RUN SECRET_KEY=build-placeholder DB_NAME=x DB_USER=x DB_PASSWORD=x DB_HOST=x DB_PORT=5432 \
    ACCESS_TOKEN_LIFETIME_MINUTES=5 REFRESH_TOKEN_LIFETIME_DAYS=7 \
    python manage.py collectstatic --noinput

EXPOSE 8000
CMD ["./start.sh"]