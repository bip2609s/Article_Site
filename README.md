# Blog Platform - Full Stack Application

Проект представляет собой полнофункциональную блог-платформу с фронтендом на Vue 3 и бэкендом на FastAPI.

## 🏗️ **Структура проекта:**

project/

├── backend/                 # FastAPI бэкенд

│   ├── app/                # Основное приложение

│   │   ├── models/         # Модели данных и схемы

│   │   ├── routers/        # API роутеры

│   │   ├── utils/          # Вспомогательные утилиты

│   │   ├── config.py       # Конфигурация приложения

│   │   └── main.py         # Точка входа

│   ├── static/             # Статические файлы

│   │   └── uploads/        # Загруженные изображения

│   ├── requirements.txt    # Зависимости Python

│   └── Dockerfile          # Docker конфигурация для бэкенда

├── frontend/               # Vue 3 фронтенд

│   ├── dist/               # Собранные файлы (после build)

│   ├── node_modules/       # Зависимости Node.js

│   ├── public/             # Публичные файлы

│   ├── src/                # Исходный код фронтенда

│   ├── package.json        # Зависимости и скрипты

│   ├── vite.config.js      # Конфигурация Vite

│   └── Dockerfile.nginx    # Docker для Nginx

├── nginx/                  # Конфигурация Nginx

├── nginx.conf              # Основной конфиг Nginx

├── docker-compose.yml      # Docker Compose конфигурация

├── .env                    # Переменные окружения

├── .env.example            # Пример переменных окружения

└── README.md               # Документация


# 🚀 **Быстрый запуск с Docker Compose**
  1. Подготовка переменных окружения
  - Создайте файл .env в корне проекта на основе примера:
  
  ```bash
  cp .env.example .env
  ```
  - Отредактируйте .env файл, указав необходимые настройки:
  ```
  env
  SECRET_KEY=your-super-secret-key-here
  REFRESH_SECRET_KEY=your-refresh-secret-key-here
  RECAPTCHA_SECRET_KEY=your-recaptcha-secret-key
  DATABASE_URL=postgresql://user:password@db:5432/blog_db
  
  VITE_API_BASE_URL=http://localhost:8000/api
  ```
  2. Запуск приложения
  bash
  docker-compose up -d
  Приложение будет доступно:
  
  Фронтенд: http://localhost:3000
  
  Бэкенд API: http://localhost:8000
  
  Документация API: http://localhost:8000/docs
  
  3. Остановка приложения
  bash
  docker-compose down


# 🛠️ **Ручная установка (для разработки)**
  Запуск бэкенда
  Перейдите в папку бэкенда:
  
  ```bash
  cd backend
  ```
  Создайте виртуальное окружение:
  
  ```bash
  python -m venv venv
  source venv/bin/activate  # Linux/Mac
  
  venv\Scripts\activate     # Windows
  ```
  Установите зависимости:
  
  ```bash
  pip install -r requirements.txt
  ```
  Создайте папку для загрузок:

  ```bash
  mkdir -p static/uploads
  ```

  Запустите сервер:
  
  ```bash
  uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
  Запуск фронтенда
  Перейдите в папку фронтенда:
  ```
  
  ```bash
  cd frontend
  ```

  Установите зависимости:
  
  ```bash
  npm install
  Запустите dev сервер:
  ```
  
  ```bash
  npm run dev
  ```

  Фронтенд будет доступен по http://localhost:5173

# ⚙️ **Конфигурация**
  - Переменные окружения (.env)

  - Обязательные переменные:
  
  - SECRET_KEY - Секретный ключ для JWT токенов
  
  - REFRESH_SECRET_KEY - Секретный ключ для refresh токенов
  
  - DATABASE_URL - URL для подключения к PostgreSQL
  
  - RECAPTCHA_SECRET_KEY - Ключ для Google reCAPTCHA
  
  - Опциональные переменные:
  
  - VITE_API_BASE_URL - Базовый URL API для фронтенда
  
  - База данных
  Приложение использует PostgreSQL. При запуске через Docker Compose база данных создается автоматически.
  
  Миграции выполняются автоматически при старте приложения.

# 📋 **Функциональность:**
  🔐 **Аутентификация**
  - Регистрация пользователей
  
  - Вход/выход из системы
  
  - JWT токены с refresh механизмом
  
  - Защита маршрутов
  
  📝 **Статьи**
  - Создание статей с текстом и изображениями
  
  - Просмотр статей
  
  - Поиск по заголовку и автору
  
  - Удаление статей (только автор)
  
  💬 **Комментарии**
  - Добавление комментариев к статьям
  
  - Просмотр комментариев
  
  - Удаление комментариев (только автор)
  
  🖼️ **Загрузка файлов**
  - Поддержка изображений (JPEG, PNG, GIF, WebP, SVG)
  
  - Автоматическое создание превью
  
  - Валидация размера и типа файлов
  
  🔒 **Безопасность**
  - reCAPTCHA v3 для защиты от ботов
  
  - Rate limiting (ограничение запросов)
  
  - Валидация входных данных
  
  - Защита от XSS и SQL инъекций


# 🐛 **Решение проблем**
- Common Issues

- Ошибки подключения к базе данных

- Проверьте, что PostgreSQL запущен

- Убедитесь в правильности DATABASE_URL

- Ошибки с загрузкой файлов

- Проверьте права на запись в папку static/uploads

- CORS ошибки

- Убедитесь, что фронтенд и бэкенд работают на правильных портах

Логирование
Логи доступны через Docker:

```bash
docker-compose logs backend
docker-compose logs frontend
docker-compose logs db
```


# 📚 **API Документация**
После запуска бэкенда доступна автоматическая документация:

Swagger UI: http://localhost:8000/docs

ReDoc: http://localhost:8000/redoc


