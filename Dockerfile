FROM python:3.12-slim

WORKDIR /app

# Устанавливаем зависимости системы (для psycopg2)
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Копируем зависимости
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем код
COPY . .

# Открываем порт
EXPOSE 8000

# Запускаем
CMD ["uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000"]