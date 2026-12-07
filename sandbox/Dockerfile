FROM python:3.14.5-slim

WORKDIR /app

# Устанавливаем только необходимое
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY sandbox_server.py .

EXPOSE 8000

# Запускаем через gunicorn для стабильности
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "sandbox_server:app"]