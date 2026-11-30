# FastAPI Microservices Project

Два микросервиса на FastAPI: ToDo-сервис и сервис сокращения URL.

## Структура проекта

```
├── todo_app/           # ToDo-сервис
│   ├── main.py
│   ├── requirements.txt
│   └── Dockerfile
├── shorturl_app/       # Сервис сокращения URL
│   ├── main.py
│   ├── requirements.txt
│   └── Dockerfile
└── README.md
```

## Локальный запуск (без Docker)

### ToDo-сервис

```bash
cd todo_app
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### Сервис сокращения URL

```bash
cd shorturl_app
pip install -r requirements.txt
uvicorn main:app --reload --port 8001
```

## Запуск через Docker

### Сборка образов

```bash
docker build -t todo-service:latest todo_app/
docker build -t shorturl-service:latest shorturl_app/
```

### Запуск контейнеров

```bash
docker run -d -p 8000:80 -v todo_data:/app/data todo-service:latest
docker run -d -p 8001:80 -v shorturl_data:/app/data shorturl-service:latest
```

## API Endpoints

### ToDo-сервис (порт 8000)

- `POST /items` — создание задачи
- `GET /items` — список всех задач
- `GET /items/{item_id}` — получение задачи по ID
- `PUT /items/{item_id}` — обновление задачи
- `DELETE /items/{item_id}` — удаление задачи

Документация: http://localhost:8000/docs

### Сервис сокращения URL (порт 8001)

- `POST /shorten` — создать короткую ссылку
- `GET /{short_id}` — перенаправление на полный URL
- `GET /stats/{short_id}` — информация о ссылке

Документация: http://localhost:8001/docs

## Примеры использования

### ToDo-сервис

Создание задачи:
```bash
curl -X POST http://localhost:8000/items \
  -H "Content-Type: application/json" \
  -d '{"title": "Купить продукты", "description": "Молоко, хлеб, яйца"}'
```

Получение списка:
```bash
curl http://localhost:8000/items
```

### Сервис сокращения URL

Создание короткой ссылки:
```bash
curl -X POST http://localhost:8001/shorten \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com/very/long/url"}'
```

Получение статистики:
```bash
curl http://localhost:8001/stats/ABC123
```
