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
* Пользователь - монтажер, который отправляет ссылку на VOD и получает JSON-манифест.
* Clip Forge - наша система, принимает запросы, анализирует чат и возвращает таймкоды.
* Внешний API стримов - источник логов чата (в MVP - fake-stream-api).
* Стрелки - вызовы по сети (HTTP).

## 2. Компоненты системы (C4 Level 2)

```mermaid
flowchart TD
    subgraph Clients["Клиенты"]
        direction LR
        Web["Web UI"]
        TG["Telegram Bot Adapter"]
    end

    HTTP["HTTP API and Auth Layer"]
    App["Application Use Cases"]
    Worker["Background Runner / Scheduler"]
    Domain["Domain Model (VodClipJob, Rules)"]
    RepoPort["Repository Port"]
    CalPort["Calendar Gateway Port"]
    NotifPort["Notification Port"]
    PgRepo["PostgreSQL Repository + Outbox"]
    CalAdapter["Calendar HTTP Adapter"]
    NotifAdapter["Notification Sender"]
    StreamAdapter["Stream API Adapter"]

    Web -->|"HTTP JSON"| HTTP
    TG -->|"вызов сценариев"| App
    HTTP -->|"вызов сценариев"| App
    Worker -->|"вызов сценариев"| App

    App -->|"использует"| Domain
    App -.->|"зависит от интерфейса"| RepoPort
    App -.->|"зависит от интерфейса"| CalPort
    App -.->|"зависит от интерфейса"| NotifPort
    App -.->|"зависит от интерфейса"| StreamAdapter

    RepoPort -.->|"реализует"| PgRepo
    CalPort -.->|"реализует"| CalAdapter
    NotifPort -.->|"реализует"| NotifAdapter

    PgRepo -->|"SQL"| DB[("PostgreSQL")]
    CalAdapter -->|"HTTPS / OAuth2"| ExtCal[("Внешний календарь")]
    NotifAdapter -->|"SMTP / Bot API"| ExtNotif[("Email / Telegram API")]
    StreamAdapter -->|"HTTPS"| ExtStream[("Внешний API стримов")]

    classDef client fill:#e1f5fe,stroke:#01579b,stroke-width:2px,color:#000000;
    classDef core fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#000000;
    classDef adapter fill:#fff3e0,stroke:#e65100,stroke-width:2px,color:#000000;
    classDef ext fill:#f3e5f5,stroke:#4a148c,stroke-width:2px,color:#000000;

    class Web,TG client;
    class HTTP,App,Worker,Domain core;
    class RepoPort,CalPort,NotifPort,PgRepo,CalAdapter,NotifAdapter,StreamAdapter adapter;
    class DB,ExtCal,ExtNotif,ExtStream ext;
```

**Стрелки:**
* Сплошные - вызовы в рантайме (HTTP, импорт функций).
* Пунктирные - зависимости кода на интерфейсы (Dependency Inversion).

**Ответственность и скрываемые детали:**
* HTTP API & Auth Layer - принимает запросы, проверяет авторизацию. Скрывает веб-фреймворк (FastAPI).
* Telegram Bot Adapter - обрабатывает команды бота. Скрывает протокол Telegram Bot API.
* Application Use Cases - координирует сценарии (создание слота, запись, отмена). Скрывает порядок оркестрации.
* Domain Model - хранит бизнес-правила (слоты, записи, лимит 2 в неделю). Не зависит от БД, Telegram или HTTP.
* PostgreSQL Repository + Outbox - сохраняет изменения и события в outbox. Скрывает SQL и схему таблиц.
* Stream API Adapter - получает лог чата по ссылке на VOD. Скрывает URL, токены и формат JSON провайдера.
* Calendar HTTP Adapter - синхронизирует слоты/записи с календарем. Скрывает формат Google/Outlook.
* Notification Sender - отправляет уведомления. Скрывает SMTP-конфигурацию и детали API мессенджеров.
* Background Runner / Scheduler - запускает фоновые задачи по расписанию. Скрывает расписание и логику повторов.

## 3. Диаграмма состояний Job

```mermaid
stateDiagram-v2
    [*] --> created : create
    created --> processing : start
    processing --> done : finish
    processing --> failed : fail
    created --> cancelled : cancel
    processing --> cancelled : cancel
    done --> [*]
    failed --> [*]
    cancelled --> [*]
```

**Разрешённые переходы:**
* `create` → `created`
* `start` → `processing`
* `finish` → `done`
* `fail` → `faile`
* `cancel` → `cancelled` (из `created` или `processing`)

**Запрещённые переходы и реакция системы:**
* `done` → `processing` - `InvalidTransitionError` (409 Conflict).
* `failed` → `processing` - `InvalidTransitionError` (409 Conflict).
* `cancelled` → `done` - `InvalidTransitionError` (409 Conflict).
* Любой переход из терминального состояния (`done`, `failed`, `cancelled`) — ошибка 409.
