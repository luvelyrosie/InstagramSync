# Instagram Sync Service

Сервис для синхронизации контента из Instagram в локальную базу данных с возможностью управления комментариями через API.

## 📋 Описание проекта

Проект разработан в соответствии с тестовым заданием для Junior Backend Developer. Сервис позволяет:

- 📥 Синхронизировать посты из Instagram в локальную БД (с пагинацией)
- 📋 Получать список постов с курсорной пагинацией
- 💬 Отправлять комментарии к постам через Instagram API
- 🧪 Интеграционные тесты с мокированием API

## 🛠 Технологический стек

- **Backend**: Python 3.11 + Django 4.2 + Django REST Framework
- **База данных**: PostgreSQL 15
- **Контейнеризация**: Docker + Docker Compose
- **HTTP-клиент**: Requests
- **Тестирование**: Django TestCase + unittest.mock

## 🚀 Быстрый старт с Docker

### Предварительные требования

- Установите [Docker](https://docs.docker.com/get-docker/)
- Установите [Docker Compose](https://docs.docker.com/compose/install/)

### Получение Instagram Access Token

1. Перейдите на [Facebook Developers Portal](https://developers.facebook.com/)
2. Создайте приложение типа **Business**
3. В левом меню выберите **Instagram > API setup with Instagram business login**
4. Нажмите **Generate token** рядом с вашим Instagram аккаунтом
5. Скопируйте полученный токен

### Установка и запуск

```bash
# Клонируйте репозиторий
git clone https://github.com/luvelyrosie/InstagramSync.git
cd InstagramSync

# Настройте переменные окружения
cp .env.example .env

# Отредактируйте .env со своими данными
nano .env  # или используйте любой текстовый редактор
```

В файле `.env` укажите:

```env
DEBUG=True
SECRET_KEY=your-secret-key-here-change-this-in-production

# Database for LOCAL development
# Измените LOCAL_DB_PASSWORD на пароль от вашей локальной PostgreSQL
LOCAL_DB_NAME=instagram_sync
LOCAL_DB_USER=postgres
LOCAL_DB_PASSWORD=postgres123
LOCAL_DB_HOST=localhost
LOCAL_DB_PORT=5432

# Database for DOCKER
DOCKER_DB_NAME=instagram_sync
DOCKER_DB_USER=postgres
DOCKER_DB_PASSWORD=postgres123
DOCKER_DB_HOST=db
DOCKER_DB_PORT=5432

# Instagram API (получите в Facebook Developer portal)
INSTAGRAM_ACCESS_TOKEN=ваш-токен-сюда
INSTAGRAM_USER_ID=ваш-user-id-сюда
INSTAGRAM_API_VERSION=v25.0
```

### Запуск с Docker (одной командой)

```bash
docker-compose up --build
```

После запуска будут автоматически:
- ✅ Создана PostgreSQL база данных
- ✅ Применены все миграции
- ✅ Запущены тесты (32 теста)
- ✅ Запущен сервер на http://localhost:8000

### Остановка

```bash
docker-compose down
# Для полной очистки (удаление томов с данными)
docker-compose down -v
```

## 💻 Локальный запуск (без Docker)

### Создание виртуального окружения

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate  # Windows
```

### Установка зависимостей

```bash
pip install -r requirements.txt
```

### Настройка базы данных

Создайте базу данных PostgreSQL:

```bash
psql -U postgres
CREATE DATABASE instagram_sync;
\q
```

### Применение миграций

```bash
cd src
python manage.py migrate
```

### Запуск тестов

```bash
python manage.py test core.tests
```

### Запуск сервера

```bash
python manage.py runserver
```

Сервер будет доступен по адресу: http://localhost:8000

## 🌐 API Endpoints

### Синхронизация
```
POST /api/sync/
```
Синхронизирует все посты из Instagram в локальную БД.

### Список постов
```
GET /api/posts/
```
Возвращает список всех постов с курсорной пагинацией.

**Параметры:**
- `page_size` - количество постов на странице (по умолчанию 10)
- `cursor` - курсор для пагинации

### Детали поста
```
GET /api/posts/{id}/
```
Возвращает детальную информацию о посте с комментариями.

### Создание комментария
```
POST /api/posts/{id}/comment/
Content-Type: application/json

{
    "text": "Текст комментария"
}
```

## 🐳 Docker контейнеры

Проект запускает 2 контейнера:

- **db** - PostgreSQL 15 (порт 5432)
- **web** - Django приложение (порт 8000)

## 📁 Структура проекта

```
instagram-sync-service/
├── src/
│   ├── core/
│   │   ├── services/
│   │   │   ├── instagram_client.py
│   │   │   └── sync_service.py
│   │   ├── tests/
│   │   │   ├── test_instagram_client.py
│   │   │   ├── test_sync_service.py
│   │   │   ├── test_serializers.py
│   │   │   ├── test_views.py
│   │   │   ├── test_error_handling.py
│   │   │   └── test_integration.py
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   ├── urls.py
│   │   ├── exceptions.py
│   │   └── errors.py
│   └── instagram_sync/
│       ├── settings.py
│       └── urls.py
├── docker-compose.yml
├── Dockerfile
├── entrypoint.sh
├── requirements.txt
├── .env.example
├── .dockerignore
└── README.md
```

## 🔧 Полезные команды

### Docker

```bash
# Запуск проекта
docker-compose up --build

# Остановка проекта
docker-compose down

# Остановка с удалением данных БД
docker-compose down -v

# Просмотр логов
docker-compose logs -f

# Запуск тестов в контейнере
docker exec -it instagram_sync_web python src/manage.py test core.tests
```

### Локальная разработка

```bash
# Активация виртуального окружения
venv\Scripts\activate  # Windows
# или
source venv/bin/activate  # Linux/Mac

# Запуск тестов
cd src
python manage.py test

# Запуск конкретного теста
python manage.py test core.tests.test_views.TestCommentView

# Создание миграций
python manage.py makemigrations

# Применение миграций
python manage.py migrate

# Создание суперпользователя
python manage.py createsuperuser

# Запуск сервера
python manage.py runserver
```

## ✅ Тестирование

В проекте реализованы все требуемые тесты:

- **32 теста** во всех модулях
- **3 интеграционных теста** для комментариев (согласно заданию):
  - ✅ Успешное создание комментария (с мокированием API)
  - ✅ Ошибка при отсутствии поста в локальной БД
  - ✅ Ошибка при отсутствии поста в Instagram

## 📝 Примечания

- Instagram API требует валидный access token с правами `instagram_basic` и `instagram_manage_comments`
- В тестах все запросы к Instagram API мокируются (нет реальных HTTP-запросов)
- При первом запуске Docker скачивает базовые образы (единоразово)