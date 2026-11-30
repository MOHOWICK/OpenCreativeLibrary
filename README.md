# OpenCreativeLibrary 📸
[![Version](https://img.shields.io/github/v/release/MOHOWICK/OpenCreativeLibrary?include_prereleases&label=version&color=blue)](https://github.com/MOHOWICK/OpenCreativeLibrary/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python](https://img.shields.io/badge/python-3.13-blue.svg)](https://www.python.org/downloads/)
[![Django](https://img.shields.io/badge/django-6.1.3-green.svg)](https://www.djangoproject.com/)

> 📚 **Вся подробная документация (установка, настройка, обновление) находится в [Wiki проекта](https://github.com/MOHOWICK/OpenCreativeLibrary/wiki).**  
> Здесь вы найдёте ответы на все вопросы.

**OpenCreativeLibrary** — это локальная галерея и менеджер промптов для сгенерированных артов (*ComfyUI / Stable Diffusion / Flux*). Умное хранение оригиналов и WebP-превью, быстрый поиск по промптам, тематические галереи, аналитика и встроенная база знаний. Ваш приватный self-hosted архив работ без облачных зависимостей.

---

## ✨ Основные возможности
* **Пакетная загрузка**: Загрузка артов пачками (*Vue 3*) с прогресс-баром и автоматическим парсингом метаданных (*positive/negative промпты, seed, steps, CFG scale, модель*) прямо из PNG-файлов.
* **Оптимизация хранилища**: Конвертация в JPG для оригиналов и WebP для превью, шардирование файлов по папкам на основе **ULID** для мгновенной работы с тысячами картинок.
* **Тематические галереи**: Группировка артов в доски и подборки с настраиваемыми цветными бейджами.
* **Умный поиск и фильтрация**: Фильтрация по чекпоинтам и галереям, поиск по Positive и Negative промптам с поддержкой исключений (`-tag`).
* **Обзор и аналитика (Overview)**: Интерактивные кликабельные графики (*Chart.js*) по топ-моделям, активности загрузок, соотношению сторон и самым частым тегам с учётом пользовательского стоп-листа.
* **База знаний**: Заметки с категориями и закреплёнными записями для хранения удачных комбинаций тегов, настроек и лайфхаков генераций.
* **Локализация и темы**: Полная поддержка русского и английского языков (*i18n*), а также светлой и тёмной темы оформления (*Bootstrap 5.3*).
* **Безопасность**: Полная изоляция данных между пользователями, защита медиафайлов через Nginx и кастомные страницы ошибок.

## 🛠️ Технологии
* **Backend**: Python 3.13, Django
* **Frontend**: Bootstrap 5.3, Vue 3, Chart.js, Font Awesome
* **База данных**: SQLite (*с включёнными WAL-режимом, mmap и файловым кешем*)
* **Обработка изображений**: Pillow
* **Инфраструктура**: Docker, Docker Compose, Nginx, Gunicorn (*gthread*)

## 📁 Структура проекта
```text
OpenCreativeLibrary/
├── .data/          # Локальное хранилище (БД, кеш и медиафайлы, в git не попадает)
├── apps/           # Исходный код Django-приложений
│   ├── accounts/   # Пользователи, авторизация, настройки стоп-тегов
│   ├── library/    # Основное приложение (арты, галереи, заметки, обзор)
│   └── core/       # Ядро и общие страницы (обзор, about)
├── config/         # Настройки Django и маршрутизация
├── locale/         # Файлы локализации (i18n)
├── nginx/          # Конфигурация Nginx и заголовки безопасности
├── static/         # CSS, JS (Chart.js, Vue-загрузчик), шрифты
├── templates/      # HTML-шаблоны
├── docker-compose.yml
├── Dockerfile
├── Makefile
└── manage.py
```

## 🚀 Быстрый старт (Docker)
1. Склонируйте репозиторий и создайте файл окружения:
   ```bash
   git clone https://github.com/MOHOWICK/OpenCreativeLibrary.git
   cd OpenCreativeLibrary
   cp .env.example .env
   ```
2. Запустите контейнеры:
   ```bash
   docker compose up -d --build
   ```
3. Создайте аккаунт администратора:
   ```bash
   docker compose exec web python manage.py createsuperuser
   ```
После запуска приложение будет доступно по адресу `http://localhost`.

## 📄 Лицензия
Этот проект распространяется под лицензией MIT. Подробности в файле [LICENSE](https://github.com/MOHOWICK/OpenCreativeLibrary/blob/main/LICENSE).
