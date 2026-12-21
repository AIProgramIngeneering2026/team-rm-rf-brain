# Контракт Tool

Все инструменты (Tool) в Clip Forge реализуют единый интерфейс `ClipTool`.

## Интерфейс

```python
from abc import ABC, abstractmethod
from typing import Any

class ClipTool(ABC):
    @abstractmethod
    def execute(self, context: dict[str, Any]) -> "ToolResult":
        """Выполняет операцию над контекстом и возвращает результат или ошибку."""
        pass

class ToolResult:
    def __init__(self, success: bool, data: Any = None, error_code: str | None = None, error_message: str | None = None):
        self.success = success
        self.data = data
        self.error_code = error_code
        self.error_message = error_message
```

**Кто проверяет параметры:** параметры проверяет сам `Tool`. Если параметры неверные - `Tool` возвращает `ToolResult(success=False, error_code="invalid_params", error_message="...")`, при этом указывает поле, в котором ошибка.

**Ошибки Tool:**
* `invalid_params` - неверные параметры (нет поля, неверный тип).
* `tool_failed` - внутренняя ошибка выполнения (например, не удалось обработать данные).
* `unknown_operation` - операция не найдена в Registry (это ошибка Registry, а не Tool).

## Реализации

### 1. ChatSpikeDetectorTool
**Что получает:** `context` с ключами `chat_df` (pandas DataFrame с колонками `time`, `message`) и `sensitivity` (число, по умолчанию 2.0).
**Что возвращает:** `ToolResult(success=True, data={"peaks": [...]})`, где `peaks` — список словарей `{time: int, density: float}`.

**Ошибки:**
* Если `chat_df` пуст или отсутствует - `invalid_params` с указанием поля `chat_df`.
* Если `sensitivity` не число или вне диапазона - `invalid_params` с указанием поля `sensitivity`.

### 2. AspectRatioCropTool
**Что получает:** `context` с ключами `width (int)`, `height (int)`, `format (str, например 9:16)`.
**Что возвращает:** `ToolResult(success=True, data={"crop": {"x": 0, "y": 0, "w": 1080, "h": 1920}})`.

**Ошибки:**
* Если `width` или `height` не положительные числа - `invalid_params` с указанием поля.
* Если `format` не поддерживается - `invalid_params` с указанием поля format.
