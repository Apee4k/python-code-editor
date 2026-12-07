#!/bin/bash
set -e

# Ждем базу данных
echo "Waiting for PostgreSQL..."
while ! nc -z db 5432; do
  sleep 0.1
done
echo "PostgreSQL started"

# Инициализация базы данных
flask db init 2>/dev/null || true
flask db migrate -m "init" 2>/dev/null || true
flask db upgrade

# Запуск приложения
exec gunicorn --bind 0.0.0.0:5000 run:app