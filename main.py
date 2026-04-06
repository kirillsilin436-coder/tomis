import sqlite3
import os
import fitz  
import docx  
from docx.shared import Pt 
import requests 
import openpyxl
import sys
import time
import random
import re

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

os.system('') 

# --- НОВАЯ ЦВЕТОВАЯ ПАЛИТРА (Академический стиль КарТУ) ---
C_CYAN = '\033[96m'    # Основной цвет (Университетский синий)
C_YELLOW = '\033[93m'  # Акцентный цвет (Золотой)
C_GREEN = '\033[92m'   # Успех
C_RED = '\033[91m'     # Ошибки
C_WHITE = '\033[97m'   # Текст
C_GREY = '\033[90m'    # Второстепенный текст
C_RESET = '\033[0m'    # Сброс

def draw_logo():
    print(f"{C_CYAN}")
    print("   ============================================================================")
    print(f"          НАО «КАРАГАНДИНСКИЙ ТЕХНИЧЕСКИЙ УНИВЕРСИТЕТ им. А. САГИНОВА»")
    print("   ============================================================================")
    print(f"      КАФЕДРА: {C_YELLOW}«Технологическое оборудование, машиностроение и стандартизация»{C_CYAN}")
    print("   ============================================================================")
    print(f"{C_YELLOW}")
    print("             ████████╗ ██████╗  ███╗   ███╗ ██╗ ███████╗")
    print("             ╚══██╔══╝██╔═══██╗ ████╗ ████║ ██║ ██╔════╝")
    print("                ██║   ██║   ██║ ██╔████╔██║ ██║ ███████╗")
    print("                ██║   ██║   ██║ ██║╚██╔╝██║ ██║ ╚════██║")
    print("                ██║   ╚██████╔╝ ██║ ╚═╝ ██║ ██║ ███████║")
    print("                ╚═╝    ╚═════╝  ╚═╝     ╚═╝ ╚═╝ ╚══════╝")
    print(f"{C_RESET}")

def loading_screen():
    os.system('cls' if os.name == 'nt' else 'clear')
    print(f"\n\n\n{C_CYAN}")
    for _ in range(4):
        hex_line = " ".join([f"{random.randint(0, 255):02X}" for _ in range(16)])
        print(f"   [KARTU_BOOT] 0x{random.randint(0x1000, 0x9FFF):04X} >> {hex_line}")
        time.sleep(0.04)
    os.system('cls' if os.name == 'nt' else 'clear')
    draw_logo()
    print(f"\n   {C_GREY}ИНИЦИАЛИЗАЦИЯ НЕЙРОСЕТИ КАФЕДРЫ (T.O.M.i.S. CORE v4.1)...{C_RESET}\n")
    modules = [
        ("Ядро T.O.M.i.S. (Strict AI)", 0.1), 
        ("Подсистема Кафедры (Plan Master)", 0.1), 
        ("Smart Cell Auto-Filler", 0.1), 
        ("Академический Интерфейс", 0.1)
    ]
    for mod, delay in modules:
        print(f"   {C_CYAN}[+]{C_RESET} Инициализация: {C_WHITE}{mod:<35}{C_RESET} {C_GREEN}[OK]{C_RESET}")
        time.sleep(delay)
    print(f"\n   {C_GREEN}[✓] СИСТЕМА ГОТОВА. ДОБРО ПОЖАЛОВАТЬ, КИРИЛЛ (G.H.O.S.T.){C_RESET}\n")
    time.sleep(0.5)

def show_help():
    print(f"\n   {C_YELLOW}МАНУАЛ СИСТЕМЫ T.O.M.i.S.:{C_RESET}")
    help_data = [
        ("1. КЛЮЧ", "Авторизация нейросети Groq."),
        ("2. БАЗА", "Загрузка силлабуса (PDF/DOCX) в защищенную память."),
        ("3. ЭКСПОРТ", "Вырезка расписания/данных из Excel-таблиц."),
        ("4. БЛАНКИ", "Прямое открытие шаблонов (Word) из списка."),
        ("5. ВОПРОС", "Диалог с ИИ. ИИ помнит историю! (Напиши 'clear' для сброса)."),
        ("6. ПЛАН", "Авто-генерация календарного плана (Заполнение готовых ячеек)."),
        ("7. ЭКЗАМЕН", "Генерация билетов (Берет из раздела СРС + Типографика)."),
        ("8. МЕНЮ", "Очистка терминала и вывод главного меню."),
        ("9. ИНФО", "Вывод этой справки на экран.")
    ]
    for cmd, desc in help_data:
        print(f"   {C_CYAN}{cmd:<12}{C_RESET} — {C_GREY}{desc}{C_RESET}")
    print()

def draw_interface(api_status, db_status):
    os.system('cls' if os.name == 'nt' else 'clear')
    draw_logo()
    # --- СТРОКА С ИМЕНЕМ АВТОРА ---
    print(f"   {C_WHITE}Кафедральный AI-ассистент v2.6{C_RESET}  |  {C_YELLOW}РАЗРАБОТАНО СТУДЕНТОМ: Силиным Кириллом {C_RESET}")
    print(f"   {C_GREY}────────────────────────────────────────────────────────────────────────────────────────{C_RESET}")
    print(f"   {C_CYAN}СИСТЕМНЫЙ СТАТУС:{C_RESET}   API CORE: {api_status}   |   DATA MEMORY: {db_status}")
    print(f"   {C_GREY}────────────────────────────────────────────────────────────────────────────────────────{C_RESET}")
    print(f"   {C_CYAN}[1]{C_RESET} {C_WHITE}КЛЮЧ{C_RESET}    {C_GREY}- Установить API-ключ ИИ{C_RESET}")
    print(f"   {C_CYAN}[2]{C_RESET} {C_WHITE}БАЗА{C_RESET}    {C_GREY}- Загрузить файл (PDF/Word/Excel) в память ИИ{C_RESET}")
    print(f"   {C_CYAN}[3]{C_RESET} {C_WHITE}ЭКСПОРТ{C_RESET} {C_GREY}- Вырезать расписание учителя/группы из Excel{C_RESET}")
    print(f"   {C_CYAN}[4]{C_RESET} {C_WHITE}БЛАНКИ{C_RESET}  {C_GREY}- Открыть готовый шаблон/форму{C_RESET}")
    print(f"   {C_CYAN}[5]{C_RESET} {C_WHITE}ВОПРОС{C_RESET}  {C_GREY}- Задать вопрос нейросети по файлу (С ИСТОРИЕЙ){C_RESET}")
    print(f"   {C_CYAN}[6]{C_RESET} {C_WHITE}ПЛАН{C_RESET}    {C_GREY}- Авто-генерация календарного плана в Word{C_RESET}")
    print(f"   {C_CYAN}[7]{C_RESET} {C_WHITE}ЭКЗАМЕН{C_RESET} {C_GREY}- Массовое создание билетов (вопросы из раздела СРС){C_RESET}")
    print(f"   {C_CYAN}[8]{C_RESET} {C_WHITE}МЕНЮ{C_RESET}    {C_GREY}- Очистка терминала и обновление интерфейса{C_RESET}")
    print(f"   {C_CYAN}[9]{C_RESET} {C_WHITE}ИНФО{C_RESET}    {C_GREY}- Вывод подробного системного мануала{C_RESET}")
    print(f"   {C_GREY}[0] ВЫХОД   - Закрыть систему{C_RESET}")
    print(f"   {C_GREY}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━{C_RESET}\n")

def parse_topic_hours(line):
    match = re.search(r'^(.*?)(?:[\-\–\—]\s*)(\d+)\s*(?:час|ч\.?|часа|часов)?\s*$', line, re.IGNORECASE)
    if match: return match.group(1).strip(), match.group(2).strip()
    match2 = re.search(r'^(.*?)\s+(\d+)\s*(?:час|ч\.?|часа|часов)\s*$', line, re.IGNORECASE)
    if match2: return match2.group(1).strip(), match2.group(2).strip()
    return line, ""

def fill_template_smart(template_path, output_path, data_dict):
    doc = docx.Document(template_path)
    clean_dict = {k.replace('*','').strip().lower(): str(v) for k, v in data_dict.items()}
    
    def process_p(p):
        full_text = p.text
        orig = full_text
        for k, v in clean_dict.items():
            k_cyr = k.replace('b','в')
            if k in full_text.lower() or k_cyr in full_text.lower():
                pattern = re.compile(re.escape(k), re.IGNORECASE)
                full_text = pattern.sub(str(v), full_text)
                
        if full_text != orig:
            full_text = re.sub(r'\s+\.', '.', full_text)
            full_text = full_text.replace('..', '.')
            full_text = re.sub(r' {2,}', ' ', full_text)
            
            p.text = full_text
            for run in p.runs:
                run.font.name = 'Times New Roman'
                run.font.size = Pt(14)
                
    for p in doc.paragraphs: process_p(p)
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for p in cell.paragraphs: process_p(p)
    doc.save(output_path)

def extract_text(file_path):
    ext = os.path.splitext(file_path)[1].lower()
    try:
        if ext == '.pdf':
            doc = fitz.open(file_path)
            return "\n".join([page.get_text() for page in doc])
        elif ext in ['.docx', '.doc']:
            doc = docx.Document(file_path)
            return "\n".join([p.text for p in doc.paragraphs])
        elif ext in ['.xlsx', '.xlsm']:
            wb = openpyxl.load_workbook(file_path, data_only=True)
            chunks = []
            for sheet in wb.worksheets:
                chunks.append(f"[ЛИСТ]: {sheet.title}")
                for row in sheet.iter_rows(values_only=True):
                    row_text = " | ".join([str(cell) for cell in row if cell is not None and str(cell).strip()])
                    if row_text:
                        chunks.append(row_text)
            return "\n".join(chunks)
        return ""
    except Exception as e: return f"ОШИБКА ЧТЕНИЯ: {e}"

def export_excel_data(source_path, keyword, export_dir):
    try:
        wb_source = openpyxl.load_workbook(source_path, data_only=True)
        wb_new = openpyxl.Workbook()
        ws_new = wb_new.active
        found = 0
        for sheet in wb_source.worksheets:
            header = [c.value for c in sheet[1]]
            if found == 0: ws_new.append(header)
            for row in sheet.iter_rows(min_row=2, values_only=True):
                if keyword.lower() in " ".join([str(c) for c in row if c]).lower():
                    ws_new.append(row)
                    found += 1
        if found == 0: return "ОШИБКА", "Данные по запросу не найдены."
        path = os.path.join(export_dir, f"TOMIS_EXPORT_{int(time.time())}.xlsx")
        wb_new.save(path)
        return "УСПЕХ", path
    except Exception as e: return "ОШИБКА", str(e)

def ask_ai(api_key, context, question, chat_history=None, mode="strict", temp=0.0):
    if chat_history is None: chat_history = []
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    
    if mode == "strict":
        system_prompt = (
            "Ты — строгий аналитический ИИ системы T.O.M.i.S. "
            "Отвечай СТРОГО опираясь на текст ниже. ЗАПРЕЩЕНО использовать внешние знания. "
            "Если информации нет, отвечай: '[ОТКАЗ СИСТЕМЫ]: Информация отсутствует.'\n"
            f"ДАННЫЕ:\n{context[:15000]}"
        )
    else:
        system_prompt = f"Ты ИИ кафедры. Формат: [ТЕГ]:::Значение. Без лишних слов.\nДАННЫЕ:\n{context[:15000]}"

    messages = [{"role": "system", "content": system_prompt}]
    messages.extend(chat_history)
    messages.append({"role": "user", "content": question})

    data = {
        "model": "llama-3.3-70b-versatile",
        "messages": messages,
        "temperature": temp
    }
    try:
        r = requests.post(url, headers=headers, json=data, timeout=45)
        if r.status_code != 200:
            try:
                err_json = r.json()
                err_text = err_json.get("error", {}).get("message", "Неизвестная ошибка API")
            except Exception:
                err_text = r.text[:200] if r.text else "Неизвестная ошибка API"
            return f"Ошибка API: {err_text}"
        payload = r.json()
        return payload['choices'][0]['message']['content']
    except requests.exceptions.Timeout:
        return "Ошибка API: таймаут запроса."
    except requests.exceptions.RequestException as e:
        return f"Ошибка API: {e}"
    except Exception as e:
        return f"Ошибка API: {e}"

def print_tree(items, title):
    print(f"\n   {C_YELLOW}■ {title}:{C_RESET}")
    for i, f in enumerate(items):
        prefix = "└──" if i == len(items) - 1 else "├──"
        print(f"     {C_GREY}{prefix} {C_YELLOW}[{i+1}]{C_RESET} {f}")
    print()

def main():
    loading_screen()
    
    base_p = os.path.dirname(os.path.abspath(sys.argv[0]))
    db_path = os.path.join(base_p, "tomis_memory.db")
    t_dir = os.path.join(base_p, "TEMPLATES")
    e_dir = os.path.join(base_p, "EXPORTS")
    os.makedirs(t_dir, exist_ok=True); os.makedirs(e_dir, exist_ok=True)
    
    conn = sqlite3.connect(db_path); cur = conn.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS config (key TEXT PRIMARY KEY, val TEXT)"); conn.commit()
    doc_ctx = ""
    chat_history = []

    cur.execute("SELECT val FROM config WHERE key='api_key'"); res = cur.fetchone()
    api_key = res[0] if res else None
    api_status = f"{C_GREEN}УСТАНОВЛЕН{C_RESET}" if api_key else f"{C_RED}ОТСУТСТВУЕТ{C_RESET}"
    db_status = f"{C_GREEN}ГОТОВА{C_RESET}" if doc_ctx else f"{C_RED}ПУСТО{C_RESET}"
    draw_interface(api_status, db_status)

    while True:
        cmd = input(f"   {C_YELLOW}ВЫБОР КОМАНДЫ >{C_RESET} ").strip()
        
        cur.execute("SELECT val FROM config WHERE key='api_key'"); res = cur.fetchone()
        api_key = res[0] if res else None
        
        if cmd == '0': 
            break
            
        elif cmd == '8': 
            api_status = f"{C_GREEN}УСТАНОВЛЕН{C_RESET}" if api_key else f"{C_RED}ОТСУТСТВУЕТ{C_RESET}"
            db_status = f"{C_GREEN}ГОТОВА{C_RESET}" if doc_ctx else f"{C_RED}ПУСТО{C_RESET}"
            draw_interface(api_status, db_status)
            
        elif cmd == '9': 
            show_help()
            
        elif cmd == '1':
            k = input(f"   {C_GREY}► Введите ключ:{C_RESET} ").strip()
            if "gsk_" in k:
                cur.execute("INSERT OR REPLACE INTO config (key, val) VALUES ('api_key', ?)", (k,))
                conn.commit()
                print(f"   {C_GREEN}[✓] Ключ успешно сохранен в базе.{C_RESET}\n")
            else:
                print(f"   {C_RED}[!] Ошибка: Неверный формат ключа (должен начинаться с gsk_).{C_RESET}\n")
                
        elif cmd == '2':
            f = input(f"   {C_GREY}► Перетащите файл силлабуса:{C_RESET} ").strip('"').strip("'")
            if os.path.exists(f):
                print(f"   {C_CYAN}[+] Чтение данных...{C_RESET}")
                doc_ctx = extract_text(f)
                if "ОШИБКА" in doc_ctx:
                    print(f"   {C_RED}[!] {doc_ctx}{C_RESET}\n")
                    doc_ctx = ""
                else:
                    chat_history = [] 
                    print(f"   {C_GREEN}[+] База загружена. Память диалога очищена.{C_RESET}\n")
            else:
                print(f"   {C_RED}[!] Файл не найден. Проверьте путь.{C_RESET}\n")
                
        elif cmd == '3':
            files = [f for f in os.listdir(e_dir) if f.endswith(('.xlsx', '.xlsm'))]
            if files:
                print_tree(files, "Таблицы EXCEL")
                idx = input(f"   {C_GREY}► Номер файла:{C_RESET} ")
                if idx.isdigit() and 1 <= int(idx) <= len(files):
                    kw = input(f"   {C_GREY}► Кого/что ищем?:{C_RESET} ").strip()
                    print(f"   {C_CYAN}[+] Вырезка данных...{C_RESET}")
                    s, r_p = export_excel_data(os.path.join(e_dir, files[int(idx)-1]), kw, e_dir)
                    if s == "УСПЕХ": 
                        os.startfile(r_p)
                        print(f"   {C_GREEN}[✓] Таблица успешно сформирована и открыта.{C_RESET}\n")
                    else: 
                        print(f"   {C_RED}[!] {r_p}{C_RESET}\n")
            else:
                print(f"   {C_RED}[!] В папке EXPORTS нет Excel файлов.{C_RESET}\n")
                    
        elif cmd == '4':
            templates = [f for f in os.listdir(t_dir) if f.endswith(('.docx', '.doc'))]
            if not templates: print(f"   {C_RED}[!] Папка TEMPLATES пуста.{C_RESET}\n")
            else:
                print_tree(templates, "Доступные БЛАНКИ")
                idx = input(f"   {C_GREY}► Номер бланка для открытия:{C_RESET} ")
                if idx.isdigit() and 1 <= int(idx) <= len(templates):
                    print(f"   {C_GREEN}[+] Запуск Word...{C_RESET}\n")
                    os.startfile(os.path.join(t_dir, templates[int(idx)-1]))
            
        elif cmd == '5':
            if api_key and doc_ctx:
                msg_count = len(chat_history) // 2
                print(f"   {C_GREY}* В памяти сохранено диалогов: {msg_count}. Напиши 'clear' для сброса.{C_RESET}")
                
                q = input(f"   {C_CYAN}► Вопрос к ИИ:{C_RESET} ").strip()
                if q.lower() == 'clear' or q.lower() == 'очистить':
                    chat_history = []
                    print(f"   {C_GREEN}[✓] Память диалога очищена.{C_RESET}\n")
                elif q:
                    print(f"   {C_CYAN}[+] Анализирую данные...{C_RESET}")
                    ans = ask_ai(api_key, doc_ctx, q, chat_history, mode="strict", temp=0.0)
                    
                    print(f"\n   {C_CYAN}━━━━━━━━━━━━━━━━ ОТВЕТ T.O.M.i.S. ━━━━━━━━━━━━━━━━{C_RESET}")
                    print(f"   {C_WHITE}{ans}{C_RESET}")
                    print(f"   {C_CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━{C_RESET}\n")
                    
                    if "Ошибка API" not in ans:
                        chat_history.append({"role": "user", "content": q})
                        chat_history.append({"role": "assistant", "content": ans})
            else:
                print(f"   {C_RED}[!] Проверьте ключ (1) и файл (2).{C_RESET}\n")
                
        elif cmd in ['6', '7']:
            if not api_key or not doc_ctx:
                print(f"   {C_RED}[!] ОТКАЗ СИСТЕМЫ: Сначала загрузите КЛЮЧ [1] и БАЗУ [2].{C_RESET}\n")
            else:
                templates = [f for f in os.listdir(t_dir) if f.endswith(('.docx', '.doc'))]
                if not templates:
                    print(f"   {C_RED}[!] ОТКАЗ СИСТЕМЫ: В папке TEMPLATES нет шаблонов!{C_RESET}\n")
                else:
                    print_tree(templates, "Шаблоны для генерации")
                    t_idx = input(f"   {C_GREY}► Выберите шаблон (номер):{C_RESET} ")
                    
                    if t_idx.isdigit() and 1 <= int(t_idx) <= len(templates):
                        sel_t = os.path.join(t_dir, templates[int(t_idx)-1])
                        
                        if sel_t.endswith('.doc'):
                            print(f"   {C_RED}[!] ТЕХНИЧЕСКИЙ ОТКАЗ: Старый формат .doc (97-2003) не поддерживается.{C_RESET}")
                            print(f"   {C_YELLOW}Пожалуйста, пересохраните ваш шаблон, выбрав тип 'Документ Word' (.docx).{C_RESET}\n")
                            continue
                            
                        if cmd == '6':
                            task = (
                                "Изучи силлабус. Извлеки данные для календарного плана. "
                                "ВЫДАВАЙ СТРОГО ПО ШАБЛОНУ, КАЖДЫЙ ТЕГ С НОВОЙ СТРОКИ:\n"
                                "[ДИСЦИПЛИНА]::: Название дисциплины\n"
                                "[ГРУППЫ]::: Группы\n"
                                "[СЕМЕСТР]::: Семестр и год\n"
                                "[ЧАСЫ_ЛЕК]::: Общее кол-во часов лекций (только цифра)\n"
                                "[ЧАСЫ_ЛАБ]::: Общее кол-во часов лаб. работ (только цифра)\n"
                                "[ЛЕКЦИЯ]::: Тема лекции - X часов (Пиши этот тег для каждой лекции отдельно)\n"
                                "[ЛАБ]::: Тема лабораторной/практики - X часов (Пиши этот тег для каждой отдельно)"
                            )
                            fname = f"План_ГОТОВЫЙ_{random.randint(10,99)}.docx"; ai_t = 0.2
                        else:
                            task = (
                                "Найди в тексте 'Контрольные вопросы для СРС' и выпиши минимум 90 вопросов. "
                                "ВЫДАВАЙ СТРОГО ПО ЭТОМУ ШАБЛОНУ. КАЖДЫЙ ТЕГ С НОВОЙ СТРОКИ БЕЗ ИСКЛЮЧЕНИЙ:\n"
                                "[КАФЕДРА]::: текст\n"
                                "[Дисциплина]::: текст\n"
                                "[ШИФР]::: текст\n"
                                "[СПЕЦ]::: текст\n"
                                "[ЗАВ]::: текст\n"
                                "[ПРЕП]::: текст\n"
                                "[ВОПРОС]::: Текст вопроса 1\n"
                                "[ВОПРОС]::: Текст вопроса 2\n"
                                "СТРОГО БЕЗ КАВЫЧЕК. СТРОГО БЕЗ ЦИФР В НАЧАЛЕ ВОПРОСА."
                            )
                            fname = f"Билеты_ГОТОВЫЕ_{random.randint(10,99)}.docx"; ai_t = 0.6
                        
                        print(f"   {C_CYAN}[+] Синтез документа (может занять до 30 сек)...{C_RESET}")
                        ans = ask_ai(api_key, doc_ctx, task, [], mode="format", temp=ai_t)
                        
                        if "Ошибка API" in ans or "Error" in ans:
                            print(f"   {C_RED}[!] ОШИБКА СЕТИ: Нейросеть не ответила. Проверьте интернет.{C_RESET}\n")
                        else:
                            d_d = {}; qs = []
                            lec_idx = 1; lab_idx = 1
                            
                            for l in ans.split('\n'):
                                if ':::' in l:
                                    try:
                                        k, v = l.split(':::', 1)
                                        k_upper = k.strip().upper()
                                        
                                        val = v.strip().strip('"').strip("'").strip('«').strip('»')
                                        if cmd == '7': val = val.replace('\n', ' ')
                                        
                                        if cmd == '6':
                                            if '[ЛЕКЦИЯ]' in k_upper:
                                                topic, hours = parse_topic_hours(val)
                                                d_d[f'[Л{lec_idx}]'] = topic
                                                d_d[f'[ЧЛ{lec_idx}]'] = hours
                                                lec_idx += 1
                                            elif '[ЛАБ]' in k_upper:
                                                topic, hours = parse_topic_hours(val)
                                                d_d[f'[ПР{lab_idx}]'] = topic
                                                d_d[f'[ЧПР{lab_idx}]'] = hours
                                                lab_idx += 1
                                            else:
                                                d_d[k.strip()] = val.rstrip('.;,')
                                                
                                        elif cmd == '7':
                                            if '[ВОПРОС]' in k_upper:
                                                val = re.sub(r'^\d+[\.\)]\s*', '', val)
                                                val = val.strip().capitalize().rstrip('.;,')
                                                if val: qs.append(val)
                                            else: 
                                                val = val.rstrip('.;,')
                                                d_d[k.strip()] = val
                                    except:
                                        pass
                            
                            if cmd == '6':
                                for i in range(lec_idx, 40):
                                    d_d[f'[Л{i}]'] = ''
                                    d_d[f'[ЧЛ{i}]'] = ''
                                for i in range(lab_idx, 40):
                                    d_d[f'[ПР{i}]'] = ''
                                    d_d[f'[ЧПР{i}]'] = ''
                            
                            if cmd == '7' and not qs:
                                print(f"   {C_RED}[!] СБОЙ ГЕНЕРАЦИИ: ИИ нарушил формат вывода. Нажмите 7 еще раз.{C_RESET}\n")
                                continue

                            if cmd == '7' and qs:
                                random.shuffle(qs)
                                for i in range(1, 101):
                                    d_d[f'[В{i}]'] = qs[(i-1) % len(qs)]
                            
                            out_p = os.path.join(e_dir, fname)
                            try:
                                fill_template_smart(sel_t, out_p, d_d)
                                print(f"   {C_GREEN}[✓] Документ успешно синтезирован и сохранен в EXPORTS!{C_RESET}\n")
                                os.startfile(out_p)
                            except Exception as e:
                                print(f"   {C_RED}[!] КРИТИЧЕСКАЯ ОШИБКА WORD: {e}{C_RESET}\n")
                    else:
                        print(f"   {C_RED}[!] ОШИБКА ВВОДА: Неверный номер шаблона.{C_RESET}\n")
        else:
            print(f"   {C_RED}[!] Неизвестная команда.{C_RESET}\n")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n\033[91m[!] КРИТИЧЕСКИЙ СБОЙ СИСТЕМЫ: {e}\033[0m")
        input("\nНажмите Enter, чтобы закрыть окно...")