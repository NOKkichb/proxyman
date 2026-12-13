import argparse
import ctypes
import json
import os
import random
import re
import shutil
import socket
import ssl
import struct
import subprocess
import sys
import tempfile
import time
import urllib.request
import winreg
from concurrent.futures import ThreadPoolExecutor, as_completed

# ================= НАСТРОЙКИ РЕПОЗИТОРИЯ И ВЕРСИИ =================
CURRENT_VERSION = "1.0.5"
GITHUB_REPO = "NOKkichb/proxyman"
EXE_ASSET_NAME = "proxyman.exe"
# =================================================================

INSTALL_DIR = os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), "ProxyMan")
INSTALLED_EXE = os.path.join(INSTALL_DIR, EXE_ASSET_NAME)
ALIAS_CMD = os.path.join(INSTALL_DIR, "pm.cmd")
CONFIG_FILE = os.path.join(INSTALL_DIR, "proxyman_config.json")
STATE_FILE = os.path.join(INSTALL_DIR, "proxyman_state.json")
PID_FILE = os.path.join(INSTALL_DIR, "proxyman.pid")
FORCE_RESCAN_FILE = os.path.join(INSTALL_DIR, "force_rescan.flag")
GUIDE_FILE = os.path.join(INSTALL_DIR, "GUIDE.txt")
DEFAULT_OUTPUT = os.path.join(INSTALL_DIR, "proxies.txt")

DEFAULT_CHECK_INTERVAL = 60
MIN_CHECK_INTERVAL = 10
DEFAULT_SCRAPE_MINUTES = 20
MIN_SCRAPE_MINUTES = 1
TCP_TIMEOUT = 0.8
TIMEOUT = 4.0
MAX_WORKERS = 350
MAX_CANDIDATES = 25000
DEFAULT_LIMIT = 100

PROXY_REGEX = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}:\d{2,5}\b")
IPV4_REGEX = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
USER_AGENT = "curl/8.4.0"
SSL_CTX = ssl.create_default_context()

TEXTS = {
    "ru": {
        "installed": "[+] Установлено в: {path}",
        "guide_saved": "[+] Гайд сохранен в: {path}",
        "restart_cmd": "[+] Перезапустите консоль, чтобы команды 'proxyman' и 'pm' работали везде.",
        "copy_err": "[!] Не удалось скопировать в AppData: {err}",
        "already_running": "[!] Служба уже запущена в фоне.\n[*] Консоль можно закрыть — программа продолжит работать в фоне.",
        "started": "[+] Запущено в фоне (PID: {pid}). Файл записи: {out}\n[*] Консоль можно закрыть — программа продолжит работать в фоне.",
        "stopped": "[+] Фоновый процесс остановлен.",
        "not_running": "[!] Фоновый процесс не был запущен.",
        "rescan_sent": "[+] Запущено полное пересканирование всех баз! Новые прокси появятся в файле через 15-25 секунд.\n[*] Консоль можно закрыть — программа продолжит работать в фоне.",
        "limit_updated": "[+] Лимит лучших прокси изменен: топ-{lim} самых быстрых (0 = без лимита).",
        "check_updated": "[+] Интервал отсеивания нерабочих (check) изменен: каждые {sec} сек.",
        "interval_updated": "[+] Интервал полного пересбора всех баз (interval) изменен: каждые {mins} мин.",
        "out_updated": "[*] Путь сохранения обновлен: {out}",
        "lang_updated": "[+] Язык интерфейса изменен на Русский.",
        "status_run": "РАБОТАЕТ (PID: {pid})",
        "status_stop": "ОСТАНОВЛЕН",
        "scan_now": "идёт отборка ({stage})...",
        "scan_none": "ещё не завершён",
        "ago": "{val} назад{stats}",
        "status_line": (
            "Статус: {state} | Версия: {ver} | Аптайм: {uptime} | Последний скан: {last_scan}\n"
            "Прокси: {cnt} (лимит: {lim}) | Чек: {sec}с | Сбор баз: {mins}м | Файл: {out}"
        ),
        "upd_check": "[*] Проверка обновлений в {repo}...",
        "upd_err": "[!] Ошибка проверки GitHub Releases: {err}",
        "upd_actual": "[+] Установлена актуальная версия ({ver}).",
        "upd_no_asset": "[!] В релизе v{tag} не найден файл {asset}.",
        "upd_only_exe": "[!] Доступна новая версия v{tag}, но автозамена работает только для .exe.",
        "upd_dl": "[*] Скачивание версии v{tag}...",
        "upd_dl_err": "[!] Не удалось скачать обновление: {err}",
        "upd_done": "[+] Обновление до v{tag} завершено!",
        "uninst_start": "[*] Остановка службы, очистка PATH и удаление из AppData...",
        "uninst_done": "[+] Программа и все её файлы успешно удалены.",
        "guide": """=========================================================
              PROXYMAN — КРАТКИЙ ГАЙД ПО РАБОТЕ
=========================================================

Программа установлена в AppData и добавлена в системный PATH.
Перезапустите консоль (cmd / PowerShell), чтобы команды
'proxyman' и короткий алиас 'pm' работали из любой папки.

ОСНОВНЫЕ КОМАНДЫ (можно писать 'pm' вместо 'proxyman'):
  pm / proxyman                - запустить сбор и проверку в фоне
  pm rescan                    - принудительно заново собрать и проверить все базы
  pm test                      - диагностика: проверить 15 случайных прокси в консоль
  pm limit 100                 - оставлять топ-N самых быстрых прокси (0 = все)
  pm check 30                  - интервал отсеивания нерабочих (в секундах):
                                 как часто проверять живой список и удалять
                                 умершие прокси (мин. 10с, по умолчанию 60с)
  pm interval 15               - интервал полного пересбора баз (в минутах):
                                 раз в сколько минут скачивать и сканировать
                                 все источники заново (мин. 1м, по умолчанию 20м)
  pm -o "D:\\proxies.txt"       - указать свой путь к файлу и запустить
  pm status                    - показать статус, аптайм, таймеры и кол-во прокси
  pm guide                     - вывести эту памятку в консоль
  pm lang en                   - сменить язык (ru / en)
  pm off                       - остановить фоновый процесс
  pm update                    - скачать новую версию с GitHub
  pm uninstall                 - полностью удалить программу и все файлы

ФАЙЛ С ПРОКСИ ПО УМОЛЧАНИЮ:
  %LOCALAPPDATA%\\ProxyMan\\proxies.txt
=========================================================""",
    },
    "en": {
        "installed": "[+] Installed to: {path}",
        "guide_saved": "[+] Guide saved to: {path}",
        "restart_cmd": "[+] Restart your terminal so 'proxyman' and 'pm' commands work from any folder.",
        "copy_err": "[!] Failed to copy to AppData: {err}",
        "already_running": "[!] Background service is already running.\n[*] You can close this terminal — the service will keep running in the background.",
        "started": "[+] Started in background (PID: {pid}). Output file: {out}\n[*] You can close this terminal — the service will keep running in the background.",
        "stopped": "[+] Background process stopped.",
        "not_running": "[!] Background process was not running.",
        "rescan_sent": "[+] Full rescan triggered! Fresh proxies will appear in the file within 15-25 seconds.\n[*] You can close this terminal — the service will keep running in the background.",
        "limit_updated": "[+] Best proxies limit updated: top-{lim} fastest (0 = unlimited).",
        "check_updated": "[+] Dead-proxy cleanup interval (check) updated: every {sec}s.",
        "interval_updated": "[+] Full source re-scrape interval (interval) updated: every {mins} min.",
        "out_updated": "[*] Output path updated: {out}",
        "lang_updated": "[+] Interface language changed to English.",
        "status_run": "RUNNING (PID: {pid})",
        "status_stop": "STOPPED",
        "scan_now": "scanning ({stage})...",
        "scan_none": "not finished yet",
        "ago": "{val} ago{stats}",
        "status_line": (
            "Status: {state} | Version: {ver} | Uptime: {uptime} | Last scan: {last_scan}\n"
            "Proxies: {cnt} (limit: {lim}) | Check: {sec}s | Full scan: {mins}m | File: {out}"
        ),
        "upd_check": "[*] Checking for updates in {repo}...",
        "upd_err": "[!] Failed to check GitHub Releases: {err}",
        "upd_actual": "[+] You are on the latest version ({ver}).",
        "upd_no_asset": "[!] Asset {asset} not found in release v{tag}.",
        "upd_only_exe": "[!] New version v{tag} is available, but auto-replace works only for compiled .exe.",
        "upd_dl": "[*] Downloading version v{tag}...",
        "upd_dl_err": "[!] Failed to download update: {err}",
        "upd_done": "[+] Updated to v{tag} successfully!",
        "uninst_start": "[*] Stopping service, cleaning PATH, and removing from AppData...",
        "uninst_done": "[+] Application and all its files have been removed.",
        "guide": """=========================================================
               PROXYMAN — QUICK START GUIDE
=========================================================

The app is installed in AppData and added to your user PATH.
Restart your terminal (cmd / PowerShell) to use 'proxyman' or
the short alias 'pm' from any directory.

MAIN COMMANDS (you can use 'pm' instead of 'proxyman'):
  pm / proxyman                - start scraping & checking in background
  pm rescan                    - force full re-scrape and check of all lists now
  pm test                      - diagnostics: test 15 random proxies in console
  pm limit 100                 - keep top-N fastest proxies (0 = all)
  pm check 30                  - dead-proxy cleanup interval (in seconds):
                                 how often to test active proxies and drop
                                 dead ones (min. 10s, default 60s)
  pm interval 15               - full source re-scrape interval (in minutes):
                                 how often to download and scan all proxy
                                 sources from scratch (min. 1m, default 20m)
  pm -o "D:\\proxies.txt"       - set custom output path and start
  pm status                    - show service status, uptime, timers, and count
  pm guide                     - display this guide in console
  pm lang ru                   - switch language (ru / en)
  pm off                       - stop background process
  pm update                    - download latest release from GitHub
  pm uninstall                 - completely remove app and all files

DEFAULT OUTPUT FILE:
  %LOCALAPPDATA%\\ProxyMan\\proxies.txt
=========================================================""",
    },
}

def load_config() -> dict:
    os.makedirs(INSTALL_DIR, exist_ok=True)
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {
        "output": DEFAULT_OUTPUT,
        "limit": DEFAULT_LIMIT,
        "check_interval": DEFAULT_CHECK_INTERVAL,
        "scrape_minutes": DEFAULT_SCRAPE_MINUTES,
    }

def save_config(cfg: dict):
    os.makedirs(INSTALL_DIR, exist_ok=True)
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)

def load_state() -> dict:
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {}

def save_state(state: dict):
    os.makedirs(INSTALL_DIR, exist_ok=True)
    tmp = f"{STATE_FILE}.tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(state, f)
        os.replace(tmp, STATE_FILE)
    except Exception:
        pass

def format_duration(seconds: float, lang: str) -> str:
    sec = max(0, int(seconds))
    h, rem = divmod(sec, 3600)
    m, s = divmod(rem, 60)
    if lang == "ru":
        if h > 0:
            return f"{h}ч {m}м {s}с"
        if m > 0:
            return f"{m}м {s}с"
        return f"{s}с"
    if h > 0:
        return f"{h}h {m}m {s}s"
    if m > 0:
        return f"{m}m {s}s"
    return f"{s}s"
def get_lang(cfg: dict | None = None) -> str:
    if cfg is None:
        cfg = load_config()
    if cfg.get("lang") in ("ru", "en"):
        return cfg["lang"]

    print("Select language / Выберите язык:")
    print("  1 - Русский (RU)")
    print("  2 - English (EN)")
    choice = input("Enter 1 or 2: ").strip().lower()
    lang = "en" if choice in ("2", "en", "english") else "ru"
    cfg["lang"] = lang
    save_config(cfg)
    return lang

def t(key: str, lang: str | None = None, **kwargs) -> str:
    active_lang = lang or get_lang()
    template = TEXTS.get(active_lang, TEXTS["ru"]).get(key, key)
    return template.format(**kwargs) if kwargs else template

def create_local_guide(lang: str):
    os.makedirs(INSTALL_DIR, exist_ok=True)
    with open(GUIDE_FILE, "w", encoding="utf-8") as f:
        f.write(TEXTS[lang]["guide"])

def create_pm_alias():
    os.makedirs(INSTALL_DIR, exist_ok=True)
    if getattr(sys, "frozen", False):
        cmd_body = '@echo off\r\n"%~dp0proxyman.exe" %*\r\nexit /b %errorlevel%\r\n'
    else:
        script_path = os.path.abspath(__file__)
        cmd_body = f'@echo off\r\n"{sys.executable}" "{script_path}" %*\r\nexit /b %errorlevel%\r\n'
    try:
        with open(ALIAS_CMD, "w", encoding="cp866") as f:
            f.write(cmd_body)
    except Exception:
        pass

def _clean_pyinstaller_env() -> dict:
    env = os.environ.copy()
    for key in ("_MEIPASS", "_MEIPASS2", "PYI_BOOTLOADER_PID"):
        env.pop(key, None)
    env["PYINSTALLER_RESET_ENVIRONMENT"] = "1"
    return env

def _spawn_hidden_cmd(bat_path: str):
    CREATE_NO_WINDOW = 0x08000000
    CREATE_NEW_PROCESS_GROUP = 0x00000200
    si = subprocess.STARTUPINFO()
    si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    si.wShowWindow = 0
    subprocess.Popen(
        ["cmd.exe", "/c", bat_path],
        creationflags=CREATE_NO_WINDOW | CREATE_NEW_PROCESS_GROUP,
        startupinfo=si,
        env=_clean_pyinstaller_env(),
        close_fds=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        stdin=subprocess.DEVNULL,
    )

def _spawn_daemon_proc(cmd: list[str]) -> subprocess.Popen:
    DETACHED_PROCESS = 0x00000008
    CREATE_NEW_PROCESS_GROUP = 0x00000200
    si = subprocess.STARTUPINFO()
    si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    si.wShowWindow = 0
    return subprocess.Popen(
        cmd,
        creationflags=DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP,
        startupinfo=si,
        env=_clean_pyinstaller_env(),
        close_fds=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        stdin=subprocess.DEVNULL,
    )

def add_to_user_path(directory: str):
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Environment", 0, winreg.KEY_READ | winreg.KEY_WRITE)
        try:
            current_path, reg_type = winreg.QueryValueEx(key, "Path")
        except FileNotFoundError:
            current_path, reg_type = "", winreg.REG_EXPAND_SZ

        paths = [p.strip() for p in current_path.split(";") if p.strip()]
        if not any(p.lower() == directory.lower() for p in paths):
            paths.append(directory)
            winreg.SetValueEx(key, "Path", 0, reg_type, ";".join(paths))
            ctypes.windll.user32.SendMessageTimeoutW(0xFFFF, 0x001A, 0, "Environment", 0x0002, 1000, None)
        winreg.CloseKey(key)
    except Exception:
        pass

def remove_from_user_path(directory: str):
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Environment", 0, winreg.KEY_READ | winreg.KEY_WRITE)
        current_path, reg_type = winreg.QueryValueEx(key, "Path")
        paths = [p.strip() for p in current_path.split(";") if p.strip() and p.strip().lower() != directory.lower()]
        winreg.SetValueEx(key, "Path", 0, reg_type, ";".join(paths))
        winreg.CloseKey(key)
        ctypes.windll.user32.SendMessageTimeoutW(0xFFFF, 0x001A, 0, "Environment", 0x0002, 1000, None)
    except Exception:
        pass
def is_double_clicked() -> bool:
    if not getattr(sys, "frozen", False):
        return False

    class PROCESSENTRY32W(ctypes.Structure):
        _fields_ = [
            ("dwSize", ctypes.c_ulong),
            ("cntUsage", ctypes.c_ulong),
            ("th32ProcessID", ctypes.c_ulong),
            ("th32DefaultHeapID", ctypes.POINTER(ctypes.c_ulong)),
            ("th32ModuleID", ctypes.c_ulong),
            ("cntThreads", ctypes.c_ulong),
            ("th32ParentProcessID", ctypes.c_ulong),
            ("pcPriClassBase", ctypes.c_long),
            ("dwFlags", ctypes.c_ulong),
            ("szExeFile", ctypes.c_wchar * 260),
        ]

    kernel32 = ctypes.windll.kernel32
    snap = kernel32.CreateToolhelp32Snapshot(0x00000002, 0)
    if snap == -1:
        return False

    procs = {}
    entry = PROCESSENTRY32W()
    entry.dwSize = ctypes.sizeof(PROCESSENTRY32W)
    if kernel32.Process32FirstW(snap, ctypes.byref(entry)):
        while True:
            procs[entry.th32ProcessID] = (entry.th32ParentProcessID, entry.szExeFile.lower())
            if not kernel32.Process32NextW(snap, ctypes.byref(entry)):
                break
    kernel32.CloseHandle(snap)

    pid = os.getpid()
    for _ in range(4):
        if pid not in procs:
            break
        ppid, name = procs[pid]
        if name != EXE_ASSET_NAME.lower():
            return name == "explorer.exe"
        pid = ppid
    return False

def is_pid_running(pid: int) -> bool:
    if pid <= 0:
        return False
    handle = ctypes.windll.kernel32.OpenProcess(0x1000, False, pid)
    if handle:
        exit_code = ctypes.c_ulong()
        ctypes.windll.kernel32.GetExitCodeProcess(handle, ctypes.byref(exit_code))
        ctypes.windll.kernel32.CloseHandle(handle)
        return exit_code.value == 259
    return False

def get_running_pid() -> int | None:
    if not os.path.exists(PID_FILE):
        return None
    try:
        with open(PID_FILE, "r", encoding="utf-8") as f:
            pid = int(f.read().strip())
        if is_pid_running(pid):
            return pid
        os.remove(PID_FILE)
    except Exception:
        pass
    return None

def stop_daemon() -> bool:
    pid = get_running_pid()
    if not pid:
        return False
    try:
        subprocess.run(["taskkill", "/F", "/PID", str(pid)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for fp in (PID_FILE, STATE_FILE):
            if os.path.exists(fp):
                os.remove(fp)
        return True
    except Exception:
        return False

def ensure_installed_in_appdata(lang: str) -> bool:
    os.makedirs(INSTALL_DIR, exist_ok=True)
    add_to_user_path(INSTALL_DIR)
    create_local_guide(lang)
    create_pm_alias()

    if getattr(sys, "frozen", False):
        current_exe = os.path.abspath(sys.executable)
        target_exe = os.path.abspath(INSTALLED_EXE)
        if current_exe.lower() != target_exe.lower():
            try:
                stop_daemon()
                shutil.copy2(current_exe, target_exe)
                print(t("installed", lang, path=target_exe))
                print(t("guide_saved", lang, path=GUIDE_FILE))
                print(t("restart_cmd", lang))
                print("\n" + TEXTS[lang]["guide"])
                if lang == "ru":
                    print("\n[!] Установка завершена! Фоновый сбор еще НЕ запущен.")
                    print("[!] Откройте консоль (cmd / PowerShell) и введите 'pm' или 'proxyman' для старта.")
                else:
                    print("\n[!] Installation complete! Background scraping has NOT started yet.")
                    print("[!] Open your terminal (cmd / PowerShell) and run 'pm' or 'proxyman' to start.")
                return True
            except Exception as e:
                print(t("copy_err", lang, err=e))
    return False

def start_daemon(lang: str):
    if get_running_pid():
        print(t("already_running", lang))
        return

    if getattr(sys, "frozen", False):
        exe_to_run = INSTALLED_EXE if os.path.exists(INSTALLED_EXE) else sys.executable
        cmd = [exe_to_run, "--daemon"]
    else:
        pythonw = shutil.which("pythonw") or sys.executable
        cmd = [pythonw, os.path.abspath(__file__), "--daemon"]

    proc = _spawn_daemon_proc(cmd)
    os.makedirs(INSTALL_DIR, exist_ok=True)
    with open(PID_FILE, "w", encoding="utf-8") as f:
        f.write(str(proc.pid))
    save_state({"started_at": time.time(), "last_scan_end": 0.0, "scanning": True, "stage": "1/2"})
    cfg = load_config()
    print(t("started", lang, pid=proc.pid, out=cfg["output"]))

GH_RAW = "https://" + "raw." + "githubusercontent.com"
JSDELIVR = "https://" + "cdn." + "jsdelivr.net" + "/gh"
PS_API = "https://" + "api." + "proxyscrape.com" + "/v2/?request=displayproxies"

SOURCES = {
    "http": [
        f"{JSDELIVR}/proxifly/free-proxy-list@main/proxies/protocols/http/data.txt",
        f"{GH_RAW}/monosans/proxy-list/main/proxies/http.txt",
        f"{GH_RAW}/vakhov/fresh-proxy-list/master/http.txt",
        f"{GH_RAW}/elliottophellia/proxylist/master/results/http/global/http_checked.txt",
        f"{GH_RAW}/prxchk/proxy-list/main/http.txt",
        f"{GH_RAW}/zloi-user/hideip.me/master/http.txt",
        f"{PS_API}&protocol=http&timeout=3000&country=all&ssl=all&anonymity=all",
    ],
    "socks4": [
        f"{JSDELIVR}/proxifly/free-proxy-list@main/proxies/protocols/socks4/data.txt",
        f"{GH_RAW}/monosans/proxy-list/main/proxies/socks4.txt",
        f"{GH_RAW}/vakhov/fresh-proxy-list/master/socks4.txt",
        f"{GH_RAW}/elliottophellia/proxylist/master/results/socks4/global/socks4_checked.txt",
        f"{GH_RAW}/prxchk/proxy-list/main/socks4.txt",
        f"{PS_API}&protocol=socks4&timeout=3000&country=all",
    ],
    "socks5": [
        f"{JSDELIVR}/proxifly/free-proxy-list@main/proxies/protocols/socks5/data.txt",
        f"{GH_RAW}/monosans/proxy-list/main/proxies/socks5.txt",
        f"{GH_RAW}/vakhov/fresh-proxy-list/master/socks5.txt",
        f"{GH_RAW}/elliottophellia/proxylist/master/results/socks5/global/socks5_checked.txt",
        f"{GH_RAW}/prxchk/proxy-list/main/socks5.txt",
        f"{PS_API}&protocol=socks5&timeout=3000&country=all",
    ],
}
def _build_check_targets() -> list[tuple[str, str]]:
    h1 = "ip-api." + "com"
    h2 = "ifconfig." + "me"
    h3 = "ident." + "me"
    return [
        (h1, "/line/?fields=query"),
        (h2, "/ip"),
        (h3, "/"),
    ]

def get_real_ip() -> str:
    for host, path in _build_check_targets():
        try:
            url = "http://" + host + path
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=5) as resp:
                txt = resp.read().decode("utf-8", errors="ignore").strip()
                m = IPV4_REGEX.search(txt)
                if m:
                    return m.group(0)
        except Exception:
            continue
    return ""

def _fetch_single_source(proto: str, url: str) -> list[str]:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=8) as resp:
            if resp.status == 200:
                text = resp.read().decode("utf-8", errors="ignore")
                return [f"{proto}://{m}" for m in PROXY_REGEX.findall(text)]
    except Exception:
        pass
    return []

def fetch_all_candidates() -> set[str]:
    candidates: set[str] = set()
    tasks = [(proto, url) for proto, urls in SOURCES.items() for url in urls]
    with ThreadPoolExecutor(max_workers=16) as pool:
        futures = [pool.submit(_fetch_single_source, p, u) for p, u in tasks]
        for fut in as_completed(futures):
            candidates.update(fut.result())
    if len(candidates) > MAX_CANDIDATES:
        candidates = set(random.sample(list(candidates), MAX_CANDIDATES))
    return candidates

def _tcp_ping(proxy_url: str) -> str | None:
    _, addr = proxy_url.split("://", 1)
    host, port_str = addr.split(":", 1)
    port = int(port_str)
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(TCP_TIMEOUT)
    try:
        sock.connect((host, port))
        return proxy_url
    except Exception:
        return None
    finally:
        try:
            sock.close()
        except Exception:
            pass

def _recv_http_response(sock: socket.socket) -> str:
    chunks = []
    total = 0
    while True:
        data = sock.recv(4096)
        if not data:
            break
        chunks.append(data)
        total += len(data)
        if total > 8192:
            break
    return b"".join(chunks).decode("utf-8", errors="ignore")

def _extract_valid_proxy_ip(raw_resp: str, real_ip: str) -> str | None:
    first_line = raw_resp.splitlines()[0] if raw_resp else ""
    if " 200" not in first_line:
        return None
    sep = "\r\n\r\n" if "\r\n\r\n" in raw_resp else ("\n\n" if "\n\n" in raw_resp else "")
    if not sep:
        return None
    body = raw_resp.split(sep, 1)[1]
    m = IPV4_REGEX.search(body)
    if not m:
        return None
    found_ip = m.group(0)
    if real_ip and (found_ip == real_ip or real_ip in raw_resp):
        return None
    return found_ip

def _try_http_connect_tls(host: str, port: int, target_host: str, target_path: str, real_ip: str) -> bool:
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(TIMEOUT)
    tls_sock = None
    try:
        sock.connect((host, port))
        connect_req = (
            f"CONNECT {target_host}:443 HTTP/1.1\r\n"
            f"Host: {target_host}:443\r\n"
            f"User-Agent: {USER_AGENT}\r\n\r\n"
        ).encode("ascii")
        sock.sendall(connect_req)
        hdrs = b""
        while b"\r\n\r\n" not in hdrs and len(hdrs) < 4096:
            ch = sock.recv(512)
            if not ch:
                break
            hdrs += ch
        if b" 200" not in hdrs.split(b"\r\n", 1)[0]:
            return False
        tls_sock = SSL_CTX.wrap_socket(sock, server_hostname=target_host)
        req = f"GET {target_path} HTTP/1.1\r\nHost: {target_host}\r\nUser-Agent: {USER_AGENT}\r\nConnection: close\r\n\r\n".encode("ascii")
        tls_sock.sendall(req)
        raw_resp = _recv_http_response(tls_sock)
        return _extract_valid_proxy_ip(raw_resp, real_ip) is not None
    except Exception:
        return False
    finally:
        for s in (tls_sock, sock):
            if s:
                try:
                    s.close()
                except Exception:
                    pass

def check_single_proxy(proxy_url: str, real_ip: str) -> tuple[float, str] | None:
    proto, addr = proxy_url.split("://", 1)
    host, port_str = addr.split(":", 1)
    port = int(port_str)
    targets = _build_check_targets()
    target_host, target_path = targets[port % len(targets)]

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(TIMEOUT)
    try:
        t0 = time.perf_counter()
        sock.connect((host, port))

        if proto == "http":
            http_req = (
                f"GET http://{target_host}{target_path} HTTP/1.1\r\n"
                f"Host: {target_host}\r\n"
                f"User-Agent: {USER_AGENT}\r\n"
                f"Connection: close\r\n\r\n"
            ).encode("ascii")
            sock.sendall(http_req)
            raw_resp = _recv_http_response(sock)
            if _extract_valid_proxy_ip(raw_resp, real_ip):
                return (round(time.perf_counter() - t0, 3), proxy_url)
            sock.close()
            if _try_http_connect_tls(host, port, "ifconfig." + "me", "/ip", real_ip):
                return (round(time.perf_counter() - t0, 3), proxy_url)
            return None

        elif proto == "socks4":
            target_ip = socket.gethostbyname(target_host)
            pkt = b"\x04\x01" + struct.pack("!H", 80) + socket.inet_aton(target_ip) + b"\x00"
            sock.sendall(pkt)
            rep = sock.recv(8)
            if len(rep) < 8 or rep[1] != 0x5A:
                return None
            http_req = (
                f"GET {target_path} HTTP/1.1\r\n"
                f"Host: {target_host}\r\n"
                f"User-Agent: {USER_AGENT}\r\n"
                f"Connection: close\r\n\r\n"
            ).encode("ascii")
            sock.sendall(http_req)
            raw_resp = _recv_http_response(sock)

        elif proto == "socks5":
            sock.sendall(b"\x05\x01\x00")
            auth = sock.recv(2)
            if len(auth) < 2 or auth != b"\x05\x00":
                return None
            domain_bytes = target_host.encode("ascii")
            req_pkt = b"\x05\x01\x00\x03" + bytes([len(domain_bytes)]) + domain_bytes + struct.pack("!H", 80)
            sock.sendall(req_pkt)
            rep = sock.recv(10)
            if len(rep) < 4 or rep[1] != 0x00:
                return None
            http_req = (
                f"GET {target_path} HTTP/1.1\r\n"
                f"Host: {target_host}\r\n"
                f"User-Agent: {USER_AGENT}\r\n"
                f"Connection: close\r\n\r\n"
            ).encode("ascii")
            sock.sendall(http_req)
            raw_resp = _recv_http_response(sock)
        else:
            return None

        if not _extract_valid_proxy_ip(raw_resp, real_ip):
            return None

        latency = round(time.perf_counter() - t0, 3)
        return (latency, proxy_url)
    except Exception:
        return None
    finally:
        try:
            sock.close()
        except Exception:
            pass

def save_proxies(proxies: list[str], output_path: str):
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    tmp = f"{output_path}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write("\n".join(proxies))
    os.replace(tmp, output_path)
def verify_pool_live(candidates: set[str], real_ip: str, output_path: str, is_full_scan: bool) -> list[str]:
    if not candidates:
        return []
    cfg = load_config()
    limit = cfg.get("limit", DEFAULT_LIMIT)

    if is_full_scan:
        st = load_state()
        st["stage"] = f"1/2 TCP ({len(candidates)})"
        save_state(st)

        alive_tcp: list[str] = []
        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
            futures = [pool.submit(_tcp_ping, p) for p in candidates]
            for fut in as_completed(futures):
                res = fut.result()
                if res:
                    alive_tcp.append(res)
        stage2_targets = alive_tcp
    else:
        stage2_targets = list(candidates)

    if not stage2_targets:
        save_proxies([], output_path)
        if is_full_scan:
            st = load_state()
            st["last_stats"] = f" (TCP: 0/{len(candidates)})"
            save_state(st)
        return []

    if is_full_scan:
        st = load_state()
        st["stage"] = f"2/2 HTTP ({len(stage2_targets)})"
        save_state(st)

    valid_scored: list[tuple[float, str]] = []
    first_flushed = False
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        futures = [pool.submit(check_single_proxy, p, real_ip) for p in stage2_targets]
        for fut in as_completed(futures):
            if os.path.exists(FORCE_RESCAN_FILE) and not is_full_scan:
                for pending in futures:
                    pending.cancel()
                break
            res = fut.result()
            if res:
                valid_scored.append(res)
                if is_full_scan and not first_flushed and len(valid_scored) >= 15:
                    first_flushed = True
                    early = sorted(valid_scored, key=lambda x: x[0])
                    if limit > 0:
                        early = early[:limit]
                    save_proxies([x[1] for x in early], output_path)

    sorted_items = sorted(valid_scored, key=lambda x: x[0])
    if limit > 0:
        sorted_items = sorted_items[:limit]
    best_list = [item[1] for item in sorted_items]
    save_proxies(best_list, output_path)

    if is_full_scan:
        st = load_state()
        st["last_stats"] = f" (TCP: {len(stage2_targets)} -> OK: {len(valid_scored)})"
        save_state(st)

    return best_list

def daemon_loop():
    os.makedirs(INSTALL_DIR, exist_ok=True)
    with open(PID_FILE, "w", encoding="utf-8") as f:
        f.write(str(os.getpid()))

    st = load_state()
    if not st.get("started_at"):
        st["started_at"] = time.time()
    save_state(st)

    last_full_scrape = 0.0
    active_pool: set[str] = set()

    while True:
        cfg = load_config()
        output_path = cfg.get("output", DEFAULT_OUTPUT)
        scrape_mins = max(MIN_SCRAPE_MINUTES, int(cfg.get("scrape_minutes", DEFAULT_SCRAPE_MINUTES)))
        now = time.time()

        forced = False
        if os.path.exists(FORCE_RESCAN_FILE):
            forced = True
            try:
                os.remove(FORCE_RESCAN_FILE)
            except Exception:
                pass

        is_full = forced or (last_full_scrape == 0.0) or (now - last_full_scrape >= scrape_mins * 60)

        real_ip = get_real_ip()
        if not real_ip:
            time.sleep(10)
            continue

        if is_full:
            st = load_state()
            st["scanning"] = True
            st["stage"] = "сбор баз"
            save_state(st)
            candidates = fetch_all_candidates()
            candidates.update(active_pool)
        else:
            candidates = active_pool

        valid_list = verify_pool_live(candidates, real_ip, output_path, is_full)
        active_pool = set(valid_list)

        if is_full:
            last_full_scrape = time.time()
            st = load_state()
            st["scanning"] = False
            st["last_scan_end"] = last_full_scrape
            save_state(st)

        slept = 0
        while True:
            cur_cfg = load_config()
            check_sec = max(MIN_CHECK_INTERVAL, int(cur_cfg.get("check_interval", DEFAULT_CHECK_INTERVAL)))
            full_sec = max(MIN_SCRAPE_MINUTES, int(cur_cfg.get("scrape_minutes", DEFAULT_SCRAPE_MINUTES))) * 60
            if (
                slept >= check_sec
                or (time.time() - last_full_scrape >= full_sec)
                or os.path.exists(FORCE_RESCAN_FILE)
            ):
                break
            time.sleep(1)
            slept += 1

def update_from_github(lang: str):
    api_url = "https://" + "api." + "github.com" + f"/repos/{GITHUB_REPO}/releases/latest"
    print(t("upd_check", lang, repo=GITHUB_REPO))
    try:
        req = urllib.request.Request(api_url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=10) as resp:
            release = json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        print(t("upd_err", lang, err=e))
        return

    latest_tag = release.get("tag_name", "").lstrip("v")
    if not latest_tag or latest_tag == CURRENT_VERSION:
        print(t("upd_actual", lang, ver=CURRENT_VERSION))
        return

    download_url = None
    for asset in release.get("assets", []):
        if asset.get("name") == EXE_ASSET_NAME:
            download_url = asset.get("browser_download_url")
            break

    if not download_url:
        print(t("upd_no_asset", lang, tag=latest_tag, asset=EXE_ASSET_NAME))
        return

    if not getattr(sys, "frozen", False):
        print(t("upd_only_exe", lang, tag=latest_tag))
        return

    print(t("upd_dl", lang, tag=latest_tag))
    was_running = stop_daemon()
    new_exe = os.path.join(INSTALL_DIR, f"{EXE_ASSET_NAME}.new")
    try:
        req = urllib.request.Request(download_url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=30) as resp, open(new_exe, "wb") as out:
            shutil.copyfileobj(resp, out)
    except Exception as e:
        print(t("upd_dl_err", lang, err=e))
        return

    bat_path = os.path.join(tempfile.gettempdir(), "proxyman_update.bat")
    restart_cmd = f'start "" /B "{INSTALLED_EXE}" start' if was_running else ""
    bat_content = f"""@echo off
timeout /t 2 /nobreak > nul
move /y "{new_exe}" "{INSTALLED_EXE}" > nul
{restart_cmd}
del "%~f0"
"""
    with open(bat_path, "w", encoding="cp866") as f:
        f.write(bat_content)

    _spawn_hidden_cmd(bat_path)
    print(t("upd_done", lang, tag=latest_tag))
    sys.exit(0)

def uninstall_app(lang: str):
    print(t("uninst_start", lang))
    stop_daemon()
    remove_from_user_path(INSTALL_DIR)

    bat_path = os.path.join(tempfile.gettempdir(), "proxyman_del.bat")
    bat_content = f"""@echo off
ping 127.0.0.1 -n 2 > nul
rmdir /s /q "{INSTALL_DIR}" > nul 2>&1
del "%~f0"
"""
    with open(bat_path, "w", encoding="cp866") as f:
        f.write(bat_content)

    _spawn_hidden_cmd(bat_path)
    print(t("uninst_done", lang))
    sys.exit(0)
def run_diagnostics(lang: str):
    print("[*] Fetching real IP..." if lang == "en" else "[*] Определение реального IP...")
    real_ip = get_real_ip()
    print(f"    Real IP: {real_ip or 'FAILED'}")
    print("[*] Fetching proxy sources..." if lang == "en" else "[*] Загрузка списков прокси...")
    cands = list(fetch_all_candidates())
    print(f"    Total candidates: {len(cands)}")
    sample = random.sample(cands, min(200, len(cands)))
    alive = [p for p in sample if _tcp_ping(p)]
    print(f"    TCP alive from 200 sample: {len(alive)}")
    for p in alive[:15]:
        res = check_single_proxy(p, real_ip)
        print(f"    {p} -> {'OK (' + str(res[0]) + 's)' if res else 'FAIL'}")

def trigger_rescan(lang: str):
    os.makedirs(INSTALL_DIR, exist_ok=True)
    with open(FORCE_RESCAN_FILE, "w", encoding="utf-8") as f:
        f.write("1")
    if not get_running_pid():
        start_daemon(lang)
    else:
        print(t("rescan_sent", lang))

def main():
    if "--daemon" in sys.argv:
        daemon_loop()
        return

    parser = argparse.ArgumentParser(prog="proxyman", description="ProxyMan — Background Elite Proxy Checker")
    parser.add_argument(
        "action",
        nargs="?",
        default="start",
        choices=["start", "rescan", "test", "limit", "check", "interval", "off", "status", "guide", "lang", "update", "uninstall"],
        help="Command (default: start)",
    )
    parser.add_argument("value", nargs="?", help="Optional value (e.g. 'ru'/'en' for lang, number for limit/check/interval)")
    parser.add_argument("-o", "--out", dest="output_path", help="Custom path to .txt output file")
    args = parser.parse_args()

    cfg = load_config()

    if args.action == "lang":
        new_lang = args.value.lower() if args.value and args.value.lower() in ("ru", "en") else None
        if not new_lang:
            cfg.pop("lang", None)
            new_lang = get_lang(cfg)
        else:
            cfg["lang"] = new_lang
            save_config(cfg)
        create_local_guide(new_lang)
        print(t("lang_updated", new_lang))
        return

    lang = get_lang(cfg)

    if args.action != "uninstall":
        is_first_install = ensure_installed_in_appdata(lang)
        if is_first_install:
            if is_double_clicked():
                input("\nPress Enter to close / Нажмите Enter для выхода...")
            return

    if args.output_path:
        cfg = load_config()
        cfg["output"] = os.path.abspath(args.output_path)
        save_config(cfg)
        print(t("out_updated", lang, out=cfg["output"]))
        if get_running_pid():
            stop_daemon()
            start_daemon(lang)
    elif args.action == "start":
        start_daemon(lang)
    elif args.action == "rescan":
        trigger_rescan(lang)
    elif args.action == "test":
        run_diagnostics(lang)
    elif args.action == "limit":
        try:
            new_limit = max(0, int(args.value)) if args.value is not None else DEFAULT_LIMIT
        except ValueError:
            new_limit = DEFAULT_LIMIT
        cfg = load_config()
        cfg["limit"] = new_limit
        save_config(cfg)
        print(t("limit_updated", lang, lim=new_limit))
        if get_running_pid():
            trigger_rescan(lang)
    elif args.action == "check":
        try:
            new_sec = max(MIN_CHECK_INTERVAL, int(args.value)) if args.value is not None else DEFAULT_CHECK_INTERVAL
        except ValueError:
            new_sec = DEFAULT_CHECK_INTERVAL
        cfg = load_config()
        cfg["check_interval"] = new_sec
        save_config(cfg)
        print(t("check_updated", lang, sec=new_sec))
    elif args.action == "interval":
        try:
            new_mins = max(MIN_SCRAPE_MINUTES, int(args.value)) if args.value is not None else DEFAULT_SCRAPE_MINUTES
        except ValueError:
            new_mins = DEFAULT_SCRAPE_MINUTES
        cfg = load_config()
        cfg["scrape_minutes"] = new_mins
        save_config(cfg)
        print(t("interval_updated", lang, mins=new_mins))
    elif args.action == "off":
        if stop_daemon():
            print(t("stopped", lang))
        else:
            print(t("not_running", lang))
    elif args.action == "status":
        pid = get_running_pid()
        cfg = load_config()
        st = load_state()
        out_file = cfg.get("output", DEFAULT_OUTPUT)
        lim = cfg.get("limit", DEFAULT_LIMIT)
        sec = cfg.get("check_interval", DEFAULT_CHECK_INTERVAL)
        mins = cfg.get("scrape_minutes", DEFAULT_SCRAPE_MINUTES)
        count = 0
        if os.path.exists(out_file):
            with open(out_file, "r", encoding="utf-8") as f:
                count = sum(1 for line in f if line.strip())

        if pid:
            state_str = t("status_run", lang, pid=pid)
            started_at = st.get("started_at", 0.0)
            uptime_str = format_duration(time.time() - started_at, lang) if started_at > 0 else "0с"
            if st.get("scanning"):
                last_scan_str = t("scan_now", lang, stage=st.get("stage", "1/2"))
            elif st.get("last_scan_end", 0.0) > 0:
                elapsed = format_duration(time.time() - st["last_scan_end"], lang)
                stats_str = st.get("last_stats", "")
                last_scan_str = t("ago", lang, val=elapsed, stats=stats_str)
            else:
                last_scan_str = t("scan_none", lang)
        else:
            state_str = t("status_stop", lang)
            uptime_str = "-"
            last_scan_str = "-"

        print(
            t(
                "status_line",
                lang,
                state=state_str,
                ver=CURRENT_VERSION,
                uptime=uptime_str,
                last_scan=last_scan_str,
                cnt=count,
                lim=lim,
                sec=sec,
                mins=mins,
                out=out_file,
            )
        )
    elif args.action == "guide":
        print(TEXTS[lang]["guide"])
    elif args.action == "update":
        update_from_github(lang)
    elif args.action == "uninstall":
        uninstall_app(lang)

    if is_double_clicked():
        input("\nPress Enter to close / Нажмите Enter для выхода...")
    else:
        sys.exit(0)

if __name__ == "__main__":
    main()
