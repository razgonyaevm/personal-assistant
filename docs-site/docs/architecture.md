# Архитектура системы

Система построена на модульной архитектуре с единым центром состояния:

1. **LiteLLM Gateway (`http://litellm:4000`)**: единая точка всех вызовов моделей (Gemini 3.5 Flash, Gemini Flash-Lite, Gemini Embeddings).
2. **Daemon Core (`http://daemon:8080`)**: бэкенд на FastAPI, управляющий очередью задач (`TaskQueue`), долгосрочной памятью (`MemoryStore`) и циклом агента (`AgentLoop`).
3. **Песочница (`assistant-sandbox`)**: Docker-контейнер для исполнения кода и shell-скриптов.
4. **Интерфейсы**:
   - Терминальный клиент на `rich` и `prompt_toolkit`.
   - Telegram-бот на `aiogram 3` с поддержкой голосовых сообщений и файлов.