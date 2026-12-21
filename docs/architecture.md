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
