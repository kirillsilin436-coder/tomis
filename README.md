# TOMIS Elite University AI

Элитная чистая сборка университетского AI-ассистента.

## Запуск в один клик
Запускайте только `START.bat`.

Этот файл сам:
- проверяет Python;
- доустанавливает зависимости при необходимости;
- запускает сайт на `http://127.0.0.1:8000`.

## Доступ с телефона
1. ПК и телефон должны быть в одной Wi-Fi сети.
2. Узнайте IP ПК (`ipconfig`).
3. Откройте: `http://<IP_ПК>:8000`.

## Что внутри
- `assets/logo.png` - логотип кафедры.
- `templates/` + `static/` - дизайн и интерфейс сайта.
- `TEMPLATES/` - DOCX-шаблоны для генерации.
- `EXPORTS/` - готовые документы и Excel-вырезки.
- `uploads/` - временные загруженные файлы.

## Подготовка к GitHub
В папке проекта выполните:

```bash
git init
git add .
git commit -m "Release TOMIS Elite University AI"
git branch -M main
git remote add origin https://github.com/<your-username>/<your-repo>.git
git push -u origin main
```
