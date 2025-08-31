## FastAPI Wikipedia Parser

Приложение на FastAPI, которое:
- Принимает одну ссылку на Википедию, достаёт заголовок статьи, записывает в Postgres и возвращает JSON.
- Принимает несколько ссылок (POST), делает то же самое пакетно.
- Возвращает все сохранённые записи из базы.

### Установка

```bash
# 1. Клонируйте репозиторий
git clone <your-repo-url>
cd wikipedia-parsing

# 2. Переключитесь на новую ветку для разработки
git checkout -b feature/your-feature-name

# 3. Запустите автоматическую настройку
./scripts/setup_venv.sh

# 4. Активируйте окружение
source $(poetry env info --path)/bin/activate

**Примечание:** Убедитесь, что у вас установлен Python 3.12. Если нет, используйте `poetry env use python3.12` перед `poetry install`.

### Стек
- FastAPI, Uvicorn
- SQLAlchemy 2.x
- Postgres (через psycopg2-binary)
- Requests + BeautifulSoup4 / httpx (async)
- Docker, docker-compose
- Poetry для управления зависимостями и виртуальными окружениями

### Эндпоинты

#### Основные эндпоинты
- `GET /parse?url=...`
  - Параметры: `url` — ссылка на статью Википедии
  - Действие: скачивает страницу, парсит `<title>`, удаляет суффикс `- Wikipedia`, сохраняет запись (id, title, url, duration_seconds, created_at)
  - Ответ: JSON одной записи

- `POST /parse-batch`
  - Тело: `{ "urls": ["https://...", "https://..."] }`
  - Действие: для каждой ссылки выполняет как в одиночном запросе, пишет успешные в БД; используется асинхронная загрузка `httpx` с параллелизмом
  - Ответ: `{ "results": [...], "errors": [...] }`, где results — сохранённые записи

- `GET /articles`
  - Действие: возвращает все записи из БД
  - Ответ: массив JSON записей

#### Эндпоинты для скачивания JSON файлов
- `GET /parse/download?url=...`
  - Параметры: `url` — ссылка на статью Википедии
  - Действие: аналогично `/parse`, но возвращает JSON файл для скачивания
  - Ответ: JSON файл с именем `article_YYYYMMDD_HHMMSS.json`

- `POST /parse-batch/download`
  - Тело: `{ "urls": ["https://...", "https://..."] }`
  - Действие: аналогично `/parse-batch`, но возвращает JSON файл для скачивания
  - Ответ: JSON файл с именем `batch_articles_YYYYMMDD_HHMMSS.json`

- `GET /articles/download`
  - Действие: возвращает все записи из БД в виде JSON файла для скачивания
  - Ответ: JSON файл с именем `all_articles_YYYYMMDD_HHMMSS.json`

### Запуск в Docker

#### С Makefile (рекомендуется)
```bash
# Показать все доступные команды
make help

# Собрать и запустить
make build
make up
make run # если в .env POSTGRES_HOST=localhost
                    #  POSTGRES_PORT=5433

# Просмотр логов
make logs
make logs-app    # только приложение
make logs-db     # только база данных

# Остановка
make down

# Очистка (удаляет все контейнеры, образы и volumes)
make clean
```

### Примеры запросов (curl)

#### Основные эндпоинты
- Одна ссылка:
```bash
curl "http://localhost:8000/parse?url=https://en.wikipedia.org/wiki/FastAPI"
```
- Несколько ссылок:
```bash
curl -X POST "http://localhost:8000/parse-batch" \
  -H "Content-Type: application/json" \
  -d '{"urls":["https://en.wikipedia.org/wiki/FastAPI","https://en.wikipedia.org/wiki/Python_(programming_language)"]}'
```
- Все записи:
```bash
curl "http://localhost:8000/articles"
```

#### Скачивание JSON файлов
- Скачать одну статью:
```bash
curl -O -J "http://localhost:8000/parse/download?url=https://en.wikipedia.org/wiki/FastAPI"
```
- Скачать пакетные результаты:
```bash
curl -X POST "http://localhost:8000/parse-batch/download" \
  -H "Content-Type: application/json" \
  -d '{"urls":["https://en.wikipedia.org/wiki/FastAPI","https://en.wikipedia.org/wiki/Python_(programming_language)"]}' \
  -O -J
```
- Скачать все статьи:
```bash
curl -O -J "http://localhost:8000/articles/download"
```

### Замечания
- `.env` управляет подключением к БД.
- Пакетная ручка использует асинхронную загрузку `httpx`, что ускоряет обработку многих ссылок.
- Примечание:** Флаги `-O -J` в curl автоматически сохраняют файл с именем из заголовка `Content-Disposition`.

### Тестирование

#### Запуск тестов
```bash
# Запуск всех тестов
make test

# Запуск тестов с покрытием
make test-cov

# Установка зависимостей для разработки
make install-dev
```
- Запуск тестов с покрытием
- Цель покрытия: 90%+, фактическое покрытие: около 95%.
- Почему SQLite в тестах: юнит-тесты должны быть быстрыми и изолированными от внешних сервисов. Мы используем in-memory SQLite и переопределяем зависимость `get_db` на тестовую сессию. Это ускоряет тесты и упрощает их выполнение в любом окружении.
- Почему моки HTTP: запросы к Википедии нестабильны/медленны и могут «флапать» тесты. Мы мокируем `requests.get` и `httpx.AsyncClient.get`, чтобы детерминированно проверять парсинг заголовка и логику обработки ошибок.
