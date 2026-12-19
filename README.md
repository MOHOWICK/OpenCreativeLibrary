# OpenCreativeLibrary 📸

[![Version](https://img.shields.io/github/v/release/MOHOWICK/OpenCreativeLibrary?include_releases&label=version&color=blue)](https://github.com/MOHOWICK/OpenCreativeLibrary/releases)
[![html style: djLint](https://img.shields.io/badge/html%20style-djLint-blue.svg)](https://djlint.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python](https://img.shields.io/badge/python-3.13-blue.svg)](https://www.python.org/downloads/)
[![Django](https://img.shields.io/badge/django-6.1.3-green.svg)](https://www.djangoproject.com/)

> 📚 **Вся подробная документация (установка, настройка, обновление) находится в [Wiki проекта](https://github.com/MOHOWICK/OpenCreativeLibrary/wiki).**  
> Здесь вы найдёте ответы на все вопросы.

**OpenCreativeLibrary** — это локальная галерея и менеджер промптов для сгенерированных артов (_ComfyUI_). Умное хранение оригиналов и WebP-превью, быстрый поиск по промптам, тематические галереи, аналитика и встроенная база знаний. Ваш приватный self-hosted архив работ без облачных зависимостей.

---

## ✨ Основные возможности

- **Пакетная загрузка**: Загрузка артов пачками (_Alpine.js_) с прогресс-баром и автоматическим парсингом метаданных (_positive/negative промпты, seed, steps, CFG scale, модель_) прямо из PNG-файлов.
- **Оптимизация хранилища**: Конвертация в JPG для оригиналов и WebP для превью, шардирование файлов по папкам на основе **ULID** для мгновенной работы с тысячами картинок.
- **Тематические галереи**: Группировка артов в доски и подборки с настраиваемыми цветными бейджами.
- **Умный поиск и фильтрация**: Фильтрация по чекпоинтам и галереям, поиск по Positive и Negative промптам с поддержкой исключений (`-tag`).
- **Обзор и аналитика (Overview)**: Интерактивные кликабельные графики (_Chart.js_) по топ-моделям, активности загрузок, соотношению сторон и самым частым тегам с учётом стоп-листа.
- **База знаний**: Заметки с категориями и закреплёнными записями для хранения удачных комбинаций тегов, настроек и лайфхаков генераций.
- **Оформление**: Поддержка светлой и тёмной темы (_Bootstrap 5.3_).
- **Безопасность**: Защита медиафайлов и файлов базы данных через Nginx, заголовки безопасности и кастомные страницы ошибок.

## 🛠️ Технологии

- **Backend**: Python 3.13, Django (_single-user_)
- **Frontend**: Bootstrap 5.3, Alpine.js, Chart.js, Masonry.js, Font Awesome Free
- **База данных**: SQLite (_с включёнными WAL-режимом, mmap и файловым кешем_)
- **Обработка изображений**: Pillow
- **Инфраструктура**: Docker, Docker Compose, Nginx, Gunicorn (_gthread_)

## 📁 Структура проекта

```text
OpenCreativeLibrary/
├── .data/          # Локальное хранилище (БД, кеш и медиафайлы, в git не попадает)
├── apps/           # Исходный код Django-приложений
│   ├── library/    # Основное приложение (арты, галереи, заметки, обзор)
│   └── core/       # Ядро, настройки стоп-тегов и общие страницы (about)
├── config/         # Настройки Django и маршрутизация
├── nginx/          # Конфигурация Nginx и заголовки безопасности
├── static/         # CSS, JS (Chart.js, Vue-загрузчик), шрифты
├── templates/      # HTML-шаблоны
├── docker-compose.yml
├── Dockerfile
├── Makefile
├── manage.py
└── pyproject.toml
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
   После запуска приложение будет доступно по адресу `http://localhost`.

## 📄 Лицензия

Этот проект распространяется под лицензией MIT. Подробности в файле [LICENSE](https://github.com/MOHOWICK/OpenCreativeLibrary/blob/main/LICENSE).
