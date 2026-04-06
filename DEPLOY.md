# Deploy Guide

## Важно про GitHub Pages
`GitHub Pages` поддерживает только статические сайты.  
`TOMIS Elite University AI` использует `FastAPI`, поэтому для онлайн-работы бэкенда нужен серверный хостинг.

## Вариант 1: Render (рекомендуется)
1. Создайте репозиторий на GitHub и загрузите проект.
2. Откройте [Render](https://render.com/) и создайте `Web Service`.
3. Подключите репозиторий.
4. Render автоматически подхватит:
   - `requirements.txt`
   - `Procfile`
   - `runtime.txt`
5. После деплоя получите публичную ссылку вида `https://your-app.onrender.com`.

## Вариант 2: Railway
1. Создайте новый проект на [Railway](https://railway.app/).
2. Подключите GitHub репозиторий.
3. Start command:
   - `uvicorn site_app:app --host 0.0.0.0 --port $PORT`

## Локальный запуск
- Windows: `START.bat`
- Linux/macOS:
  - `pip install -r requirements.txt`
  - `uvicorn site_app:app --host 0.0.0.0 --port 8000`
