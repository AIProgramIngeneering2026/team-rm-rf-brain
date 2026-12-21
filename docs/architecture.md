# Архитектура Clip Forge

## 1. Контекст системы (C4 Level 1)

```mermaid
flowchart LR
    User["Пользователь (монтажер)"]
    Bot["Telegram-бот / внешний клиент"]
    System["Clip Forge"]
    StreamAPI["Внешний API стримов (логи чата)"]
    CalendarAPI["Внешний календарь (на будущее)"]

    User -->|"HTTP API: создать Job, узнать статус"| System
    Bot -->|"HTTP API"| System
    System -->|"HTTP: получить лог чата"| StreamAPI
    System -.->|"HTTP (позже): синхронизация"| CalendarAPI
```
Пояснения:
* Пользователь — монтажер, который отправляет ссылку на VOD и получает JSON-манифест.
* Clip Forge — наша система, принимает запросы, анализирует чат и возвращает таймкоды.
* Внешний API стримов — источник логов чата (в MVP — fake-stream-api).
* Стрелки — вызовы по сети (HTTP).
