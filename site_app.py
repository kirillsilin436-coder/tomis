import os
import random
import sqlite3
import uuid
from pathlib import Path
from typing import Dict, List

from fastapi import FastAPI, File, Form, Request, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from main import (
    ask_ai,
    export_excel_data,
    extract_text,
    fill_template_smart,
    parse_topic_hours,
)


BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"
STATIC_DIR = BASE_DIR / "static"
TEMPLATES_HTML_DIR = BASE_DIR / "templates"
UPLOADS_DIR = BASE_DIR / "uploads"
EXPORTS_DIR = BASE_DIR / "EXPORTS"
DB_PATH = BASE_DIR / "tomis_memory.db"

ASSETS_DIR.mkdir(exist_ok=True)
UPLOADS_DIR.mkdir(exist_ok=True)
EXPORTS_DIR.mkdir(exist_ok=True)

LOGO_FILE = "logo.png"

app = FastAPI(title="T.O.M.i.S. Site")
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
app.mount("/assets", StaticFiles(directory=str(ASSETS_DIR)), name="assets")
templates = Jinja2Templates(directory=str(TEMPLATES_HTML_DIR))

# In-memory session storage for context/chat in local run.
STATE: Dict[str, Dict[str, object]] = {}


def _ensure_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS config (key TEXT PRIMARY KEY, val TEXT)")
    conn.commit()
    conn.close()


def _get_api_key() -> str:
    _ensure_db()
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT val FROM config WHERE key='api_key'")
    row = cur.fetchone()
    conn.close()
    return row[0] if row else ""


def _save_api_key(value: str) -> str:
    key = (value or "").strip()
    if not key.startswith("gsk_"):
        return "Ошибка: ключ должен начинаться с gsk_."
    _ensure_db()
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("INSERT OR REPLACE INTO config (key, val) VALUES ('api_key', ?)", (key,))
    conn.commit()
    conn.close()
    return "Ключ сохранен."


def _session(request: Request) -> str:
    sid = request.cookies.get("tomis_sid")
    if not sid:
        sid = str(uuid.uuid4())
    if sid not in STATE:
        STATE[sid] = {"context": "", "chat": []}
    return sid


def _chat_to_messages(chat: List[List[str]]) -> List[dict]:
    msgs = []
    for pair in chat:
        if len(pair) != 2:
            continue
        msgs.append({"role": "user", "content": pair[0]})
        msgs.append({"role": "assistant", "content": pair[1]})
    return msgs


def _generate_data(answer_text: str, mode_code: str):
    data = {}
    questions = []
    lec_idx = 1
    lab_idx = 1
    for line in answer_text.split("\n"):
        if ":::" not in line:
            continue
        try:
            k, v = line.split(":::", 1)
            key_upper = k.strip().upper()
            val = v.strip().strip('"').strip("'").strip("«").strip("»")
            if mode_code == "plan":
                if "[ЛЕКЦИЯ]" in key_upper:
                    topic, hours = parse_topic_hours(val)
                    data[f"[Л{lec_idx}]"] = topic
                    data[f"[ЧЛ{lec_idx}]"] = hours
                    lec_idx += 1
                elif "[ЛАБ]" in key_upper:
                    topic, hours = parse_topic_hours(val)
                    data[f"[ПР{lab_idx}]"] = topic
                    data[f"[ЧПР{lab_idx}]"] = hours
                    lab_idx += 1
                else:
                    data[k.strip()] = val.rstrip(".;,")
            else:
                if "[ВОПРОС]" in key_upper:
                    clean = val.strip().rstrip(".;,")
                    if clean:
                        questions.append(clean)
                else:
                    data[k.strip()] = val.rstrip(".;,")
        except Exception:
            continue
    if mode_code == "plan":
        for i in range(lec_idx, 40):
            data[f"[Л{i}]"] = ""
            data[f"[ЧЛ{i}]"] = ""
        for i in range(lab_idx, 40):
            data[f"[ПР{i}]"] = ""
            data[f"[ЧПР{i}]"] = ""
    else:
        random.shuffle(questions)
        for i in range(1, 101):
            data[f"[В{i}]"] = questions[(i - 1) % len(questions)] if questions else ""
    return data, questions


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    sid = _session(request)
    logo_exists = (ASSETS_DIR / LOGO_FILE).exists()
    response = templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "api_key_present": bool(_get_api_key()),
            "logo_file": LOGO_FILE,
            "logo_exists": logo_exists,
            "chat_count": len(STATE[sid]["chat"]),
        },
    )
    if "tomis_sid" not in request.cookies:
        response.set_cookie("tomis_sid", sid, httponly=True, samesite="lax")
    return response


@app.post("/api/key")
def api_key(value: str = Form(...)):
    return {"message": _save_api_key(value)}


@app.post("/api/load")
async def api_load(request: Request, file: UploadFile = File(...)):
    sid = _session(request)
    target = UPLOADS_DIR / file.filename
    with target.open("wb") as f:
        f.write(await file.read())
    text = extract_text(str(target))
    if text.startswith("ОШИБКА"):
        return JSONResponse({"ok": False, "message": text}, status_code=400)
    STATE[sid]["context"] = text
    STATE[sid]["chat"] = []
    return {"ok": True, "message": f"База загружена: {len(text)} символов"}


@app.post("/api/ask")
def api_ask(request: Request, question: str = Form(...)):
    sid = _session(request)
    context = str(STATE[sid].get("context", ""))
    if not context.strip():
        return JSONResponse({"ok": False, "message": "Сначала загрузите базовый файл."}, status_code=400)
    api_key = _get_api_key()
    if not api_key:
        return JSONResponse({"ok": False, "message": "Сначала сохраните API ключ."}, status_code=400)

    chat = STATE[sid].get("chat", [])
    history = _chat_to_messages(chat) if isinstance(chat, list) else []
    answer = ask_ai(api_key, context, question, chat_history=history, mode="strict", temp=0.0)
    if "Ошибка API" in answer:
        return JSONResponse({"ok": False, "message": answer}, status_code=502)

    updated = chat + [[question, answer]]
    STATE[sid]["chat"] = updated
    return {"ok": True, "answer": answer, "chat": updated}


@app.post("/api/clear")
def api_clear(request: Request):
    sid = _session(request)
    STATE[sid]["chat"] = []
    return {"ok": True, "message": "Диалог очищен"}


@app.post("/api/export")
async def api_export(file: UploadFile = File(...), keyword: str = Form(...)):
    if not keyword.strip():
        return JSONResponse({"ok": False, "message": "Введите ключевое слово"}, status_code=400)
    src = UPLOADS_DIR / file.filename
    with src.open("wb") as f:
        f.write(await file.read())
    status, result = export_excel_data(str(src), keyword.strip(), str(EXPORTS_DIR))
    if status != "УСПЕХ":
        return JSONResponse({"ok": False, "message": result}, status_code=400)
    return {"ok": True, "message": f"Экспорт готов: {Path(result).name}"}


@app.post("/api/generate")
async def api_generate(
    request: Request,
    mode: str = Form(...),
    template: UploadFile = File(...),
):
    sid = _session(request)
    context = str(STATE[sid].get("context", ""))
    if not context.strip():
        return JSONResponse({"ok": False, "message": "Сначала загрузите базовый файл."}, status_code=400)
    api_key = _get_api_key()
    if not api_key:
        return JSONResponse({"ok": False, "message": "Сначала сохраните API ключ."}, status_code=400)

    t_path = UPLOADS_DIR / template.filename
    with t_path.open("wb") as f:
        f.write(await template.read())
    if t_path.suffix.lower() != ".docx":
        return JSONResponse({"ok": False, "message": "Поддерживается только .docx"}, status_code=400)

    if mode == "plan":
        task = (
            "Изучи силлабус. Извлеки данные для календарного плана. "
            "ВЫДАВАЙ СТРОГО ПО ШАБЛОНУ, КАЖДЫЙ ТЕГ С НОВОЙ СТРОКИ:\n"
            "[ДИСЦИПЛИНА]::: Название дисциплины\n"
            "[ГРУППЫ]::: Группы\n"
            "[СЕМЕСТР]::: Семестр и год\n"
            "[ЧАСЫ_ЛЕК]::: Общее кол-во часов лекций (только цифра)\n"
            "[ЧАСЫ_ЛАБ]::: Общее кол-во часов лаб. работ (только цифра)\n"
            "[ЛЕКЦИЯ]::: Тема лекции - X часов\n"
            "[ЛАБ]::: Тема лабораторной/практики - X часов"
        )
        temp = 0.2
        out_name = f"План_SITE_{random.randint(10, 99)}.docx"
        mode_code = "plan"
    else:
        task = (
            "Найди в тексте 'Контрольные вопросы для СРС' и выпиши минимум 90 вопросов. "
            "ВЫДАВАЙ СТРОГО ПО ЭТОМУ ШАБЛОНУ. КАЖДЫЙ ТЕГ С НОВОЙ СТРОКИ:\n"
            "[КАФЕДРА]::: текст\n"
            "[Дисциплина]::: текст\n"
            "[ШИФР]::: текст\n"
            "[СПЕЦ]::: текст\n"
            "[ЗАВ]::: текст\n"
            "[ПРЕП]::: текст\n"
            "[ВОПРОС]::: Текст вопроса"
        )
        temp = 0.6
        out_name = f"Билеты_SITE_{random.randint(10, 99)}.docx"
        mode_code = "exam"

    answer = ask_ai(api_key, context, task, chat_history=[], mode="format", temp=temp)
    if "Ошибка API" in answer:
        return JSONResponse({"ok": False, "message": answer}, status_code=502)

    data, questions = _generate_data(answer, mode_code)
    if mode_code == "exam" and not questions:
        return JSONResponse({"ok": False, "message": "ИИ вернул ответ в неверном формате. Повторите."}, status_code=400)

    out_path = EXPORTS_DIR / out_name
    fill_template_smart(str(t_path), str(out_path), data)
    return {"ok": True, "message": f"Готово: {out_name}"}

