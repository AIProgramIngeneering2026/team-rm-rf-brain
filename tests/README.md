Тут находятся автотесты 
## ЗАПУСК ТЕСТОВ
```bash
pytest --cov=src --cov-report=term-missing
```

## Запуск Fake Stream API
```bash
uvicorn src.fake_stream_api:app --port 8001 --reload
```

## запуск через Docker Compose
```bash
docker compose up --build
```