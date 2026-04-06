@echo off
title TOMIS Elite University AI
chcp 65001 >nul

echo ======================================================
echo   TOMIS ELITE UNIVERSITY AI - SMART START
echo ======================================================
echo [1/3] Проверка Python...
python --version >nul 2>&1
if errorlevel 1 (
  echo [ERROR] Python не найден в PATH.
  echo Установите Python 3.10+ и добавьте в PATH.
  pause
  exit /b 1
)

echo [2/3] Проверка библиотек...
python -c "import fastapi,uvicorn,jinja2,multipart,requests,fitz,docx,openpyxl" >nul 2>&1
if errorlevel 1 (
  echo [INFO] Устанавливаю зависимости...
  python -m pip install -r requirements.txt
  if errorlevel 1 (
    echo [ERROR] Не удалось установить зависимости.
    pause
    exit /b 1
  )
)

echo [3/3] Запуск сайта...
echo Пытаюсь порт 8000...
python -m uvicorn site_app:app --host 0.0.0.0 --port 8000
if errorlevel 1 (
  echo [WARN] Порт 8000 занят. Пытаюсь порт 8001...
  echo Откройте: http://127.0.0.1:8001
  python -m uvicorn site_app:app --host 0.0.0.0 --port 8001
)
pause
