# TOMIS Elite University AI

Премиальный университетский AI-ассистент для кафедры: чат по учебным материалам, генерация DOCX-документов и Excel-вырезки в одном веб-интерфейсе.

![TOMIS Logo](assets/logo.png)
![TOMIS Preview](assets/preview.png)

## Возможности
- Диалог с ИИ по загруженному `PDF / DOCX / XLSX`.
- Генерация календарного плана по `DOCX` шаблону.
- Генерация экзаменационных билетов.
- Excel-вырезка по ключевому слову/группе/ФИО.
- Адаптивный интерфейс для ПК и телефона.

## Быстрый старт (Windows)
Запускайте только `START.bat`.

Скрипт автоматически:
1. проверяет Python;
2. проверяет и при необходимости ставит зависимости;
3. запускает сервер (`8000`, если занят - `8001`).

После старта откройте:
- `http://127.0.0.1:8000`  
или  
- `http://127.0.0.1:8001`

## С телефона
1. ПК и телефон должны быть в одной Wi-Fi сети.
2. Узнайте IP ПК командой `ipconfig`.
3. Откройте `http://<IP_ПК>:8000` (или `:8001`).

## Структура проекта
- `site_app.py` - веб-бэкенд (`FastAPI`).
- `templates/index.html` - основная страница.
- `static/style.css` - стили интерфейса.
- `assets/logo.png` - логотип кафедры.
- `main.py` - основное AI-ядро и бизнес-логика.
- `START.bat` - запуск в один клик.
- `requirements.txt` - зависимости.
- `.github/workflows/ci.yml` - автоматическая CI-проверка.

## Публикация на GitHub
```bash
git init
git add .
git commit -m "Release TOMIS Elite University AI"
git branch -M main
git remote add origin https://github.com/<your-username>/<your-repo>.git
git push -u origin main
```

## Онлайн-деплой
Для публикации как живого веб-сервиса используйте Render/Railway.  
Инструкция: `DEPLOY.md`.

## Важно
`GitHub Pages` не запускает Python/FastAPI-приложения.  
Для `Pages` можно выложить только статическую landing-страницу, а сам AI-сервис - на Render/Railway.
