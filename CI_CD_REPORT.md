# Отчёт по практическому заданию: CI/CD Пайплайн

* **Студент:** Разгоняев Максим
* **Репозиторий:** [github.com/razgonyaevm/personal-assistant](https://github.com/razgonyaevm/personal-assistant)
* **Платформа:** GitHub Actions
* **Сайт документации (Docusaurus):
  ** [razgonyaevm.github.io/personal-assistant](https://razgonyaevm.github.io/personal-assistant/)
* **Опубликованный релиз:** [v1.0.0 Releases](https://github.com/razgonyaevm/personal-assistant/releases/tag/v1.0.0)

---

## Сводная таблица выполнения требований

| №       | Раздел задания                          | Статус | Реализация и файлы                                                                                                             |
|---------|-----------------------------------------|:------:|--------------------------------------------------------------------------------------------------------------------------------|
| **1.1** | Сценарий сборки приложения              |   ✅    | Сборка Python wheel/sdist + сборка Docker-образа в `.github/workflows/ci.yml` (`job: build`)                                   |
| **1.2** | Использование артефактов сборки         |   ✅    | `actions/upload-artifact@v4` (сохранение `dist/` на 7 дней) и передача в деплой через `download-artifact@v4`                   |
| **1.3** | Структура пайплайна, steps и needs      |   ✅    | Чёткий граф зависимостей: `[lint, security, test] -> build -> deploy-environments`                                             |
| **1.4** | Использование env и секретов            |   ✅    | Predefined (`GITHUB_SHA`, `GITHUB_REF_NAME`, `GITHUB_RUN_NUMBER`) + Secrets (`TELEGRAM_BOT_TOKEN`, `TELEGRAM_ALLOWED_CHAT_ID`) |
| **2.1** | Деплой/заглушка dev/test/prod           |   ✅    | Джоба в `.github/workflows/reusable-deploy.yml` с отдельными GitHub Environments `dev`, `test`, `prod`                         |
| **2.2** | Сборка и деплой контейнера              |   ✅    | Сборка Docker-образа `docker/daemon.Dockerfile` и верификация запуска/healthcheck                                              |
| **3.1** | Нотификации в Telegram (Markdown)       |   ✅    | Composite action `.github/actions/telegram-notify` (статус, автор, ветка, коммит, ссылка на запуск)                            |
| **3.2** | Версия релиза и статус деплоя           |   ✅    | Отображение версии `1.0.${{ github.run_number }}` и статусов в Telegram и `$GITHUB_STEP_SUMMARY`                               |
| **4.1** | Шаблоны джоб (extends)                  |   ✅    | Шаблоны шагов через Composite Actions: `.github/actions/setup-python` и `telegram-notify`                                      |
| **4.2** | Несколько файлов пайплайна (include)    |   ✅    | Вызов `.github/workflows/reusable-deploy.yml` через `workflow_call` из `ci.yml`                                                |
| **4.4** | Matrix для сред деплоя                  |   ✅    | Стратегия `matrix: { environment: [dev, test, prod] }` с параллельным выполнением                                              |
| **5.1** | Линтер кода                             |   ✅    | `ruff check` + `ruff format --check` для строгого соответствия PEP8 и форматирования                                           |
| **5.2** | Unit-тесты на всех ветках, кроме master |   ✅    | `pytest -v --cov=assistant` с условием `if: github.ref_name != 'main' \|\| github.event_name == 'pull_request'`                |
| **5.3** | Code Quality на этапе PR/MR             |   ✅    | Генерация Markdown-таблицы покрытия в Summary + автоматический отчёт комментом в PR через `gh pr comment`                      |
| **6.1** | SAST-сканирование                       |   ✅    | Интеграция статического анализатора уязвимостей **Bandit** (`bandit -r src -ll -ii`)                                           |
| **6.2** | Secret Detection                        |   ✅    | Официальный action **Gitleaks** (`gitleaks/gitleaks-action@v2`) с аудитом истории коммитов                                     |
| **7.1** | Ограничения на имя ветки                |   ✅    | Условные запуски тестов и релизов (`github.ref_name != 'main'`, теги `v*`)                                                     |
| **7.2** | Фильтрация по изменённым файлам         |   ✅    | Триггеры `paths: ['src/**', 'tests/**', 'docker/**', 'pyproject.toml']`                                                        |
| **7.3** | Правила запуска по переменным           |   ✅    | Поддержка ручного триггера `workflow_dispatch` с флагом `force_deploy`                                                         |
| **7.4** | Scheduled pipelines                     |   ✅    | Крон-пайплайн `.github/workflows/scheduled-audit.yml` (`cron: "0 6 * * 1"`)                                                    |
| **8.1** | Теги релизов и Release Notes            |   ✅    | Триггер по пушу тега `v*` с автогенерацией списка коммитов                                                                     |
| **8.2** | Release Notes в интерфейсе GitHub       |   ✅    | Релиз `Release v1.0.0` на GitHub Releases с прикреплением `.whl` и `.tar.gz`                                                   |
| **8.3** | Документация на GitHub Pages            |   ✅    | Автоматический деплой сайта через `actions/deploy-pages@v4`                                                                    |
| **8.4** | Документация на Docusaurus              |   ✅    | Полноценный сайт документации в папке `docs-site/` на базе **Docusaurus 3**                                                    |
| **9.1** | Дополнительные интеграции (Бонус)       |   ✅    | **Trivy** (сканирование Docker-уязвимостей) + **Hadolint** (линтинг Dockerfile)                                                |
| **9.2** | Качество пайплайнов и чистота кода      |   ✅    | Модульная структура `.github/`, отсутствие хардкода секретов, 100% зелёные проверки                                            |

---

## Архитектура файлов CI/CD

```text
.github/
├── actions/
│   ├── setup-python/action.yml      # Шаблон установки Python с кешированием pip (п. 4.1)
│   └── telegram-notify/action.yml   # Шаблон Telegram-уведомлений в Markdown (п. 3.1)
└── workflows/
    ├── ci.yml                       # Основной CI/CD пайплайн (п. 1.1-1.4, 5.1-5.3, 6.1-6.2, 7.1-7.3, 9.1)
    ├── reusable-deploy.yml          # Reusable workflow матричного деплоя dev/test/prod (п. 2.1, 4.2, 4.4)
    ├── scheduled-audit.yml          # Регулярный cron-пайплайн аудита безопасности (п. 7.4)
    ├── release.yml                  # Автоматизация релизов по тегам v* (п. 8.1, 8.2)
    └── docs.yml                     # Билд и деплой Docusaurus на GitHub Pages (п. 8.3, 8.4)
```

## Подтверждающие артефакты

* **GitHub Actions Runs:
  ** [github.com/razgonyaevm/personal-assistant/actions](https://github.com/razgonyaevm/personal-assistant/actions)
* **Релизы и сгенерированный Changelog:
  ** [github.com/razgonyaevm/personal-assistant/releases](https://github.com/razgonyaevm/personal-assistant/releases)
* **Сайт документации Docusaurus на Pages:
  ** [razgonyaevm.github.io/personal-assistant/intro](https://razgonyaevm.github.io/personal-assistant/intro)