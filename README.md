# proxyman
Lightweight background CLI tool for Windows that scrapes free HTTP/SOCKS4/SOCKS5 proxies, verifies true HTTPS tunneling & Elite anonymity, and keeps a .txt list updated in real time.

Автономная фоновая CLI-утилита для Windows: собирает бесплатные HTTP/SOCKS4/SOCKS5 прокси, проверяет реальное HTTPS-туннелирование и элитную анонимность (Elite) и обновляет .txt файл.

---

[English](#english) | [Русский](#русский)

---

## English

**ProxyMan** is a lightweight, standalone background CLI tool for Windows that scrapes free **HTTP**, **SOCKS4**, and **SOCKS5** proxies, verifies real **HTTPS tunneling (`CONNECT` + TLS)** and **Elite (High Anonymous)** level, ranks them by response speed, and keeps only the fastest ones in a `.txt` list in real time.

* **Zero dependencies:** Single `.exe` file — no Python or external libraries required.
* **True HTTPS & CDN filtering:** Establishes real port `443` tunnels (`CONNECT` / `SOCKS4` / `SOCKS5`) with full TLS handshakes, filtering out fake Cloudflare/CDN nodes.
* **Top-speed filtering:** Benchmarks latency and keeps only the fastest Elite proxies (Top-100 by default, configurable via `proxyman limit`).
* **Controlled start:** First run installs the tool to `%LOCALAPPDATA%\ProxyMan`, adds it to `PATH`, and displays the guide without auto-starting background tasks.
* **Silent background mode:** Runs invisibly with no open console window and updates the `.txt` file every 5 seconds during scans.
* **Bilingual:** Supports English and Russian (`proxyman lang en` / `proxyman lang ru`).

### Quick Start
1. Go to the **Releases** section (`NOKkichb/proxyman/releases/latest`) and download `proxyman.exe`.
2. Run `proxyman.exe` once, select your language (`1` for RU, `2` for EN), and read the built-in guide.
3. Restart your terminal (`cmd` or PowerShell) so `proxyman` works from any folder.
4. Run `proxyman` (or `proxyman -o "D:\proxies.txt"`) to start background scraping and checking.

### Commands

| Command | Description |
| :--- | :--- |
| `proxyman` | Start scraping and checking proxies in the background |
| `proxyman rescan` | Force an immediate full re-scrape and check of all proxy lists |
| `proxyman limit 100` | Keep only the top-N fastest proxies (`0` = keep all) |
| `proxyman -o "D:\proxies.txt"` | Set a custom output path for the `.txt` file |
| `proxyman status` | Show current status, version, limit, and active proxy count |
| `proxyman guide` | Display the quick start guide in the console |
| `proxyman lang en` | Switch interface language (`ru` / `en`) |
| `proxyman off` | Stop the background process |
| `proxyman update` | Download and install the latest release from GitHub |
| `proxyman uninstall` | Completely remove the app, config, proxy file, and `PATH` entry |

*Default proxy output location:* `%LOCALAPPDATA%\ProxyMan\proxies.txt`

---

## Русский

**ProxyMan** — автономная фоновая CLI-утилита для Windows, которая автоматически собирает бесплатные **HTTP**, **SOCKS4** и **SOCKS5** прокси, проверяет их на реальное **HTTPS-туннелирование (`CONNECT` + TLS)** и элитную анонимность (**Elite**), сортирует по скорости отклика и поддерживает список самых быстрых серверов в `.txt` файле.

* **Без зависимостей:** Единый `.exe` файл — не требует установки Python и сторонних библиотек.
* **Честная проверка HTTPS и защита от CDN-пустышек:** Проверяет полноценное туннелирование на `443` порт (`CONNECT` / `SOCKS4` / `SOCKS5`) с TLS-рукопожатием, отсеивая фейковые адреса Cloudflare и других CDN.
* **Отбор лучших по пингу:** Замеряет задержку и оставляет только самые быстрые элитные прокси (по умолчанию топ-100, настраивается через `proxyman limit`).
* **Контролируемый запуск:** Первый запуск только устанавливает утилиту в `%LOCALAPPDATA%\ProxyMan`, прописывает в `PATH` и показывает гайд.
* **Тихая работа в фоне:** Работает скрытно без открытых окон консоли и записывает прокси в файл каждые 5 секунд по мере нахождения.
* **Двуязычный интерфейс:** Поддержка русского и английского языков (`proxyman lang ru` / `proxyman lang en`).

### Быстрый старт
1. Перейдите в раздел **Releases** (`NOKkichb/proxyman/releases/latest`) и скачайте файл `proxyman.exe`.
2. Запустите `proxyman.exe` один раз, выберите язык (`1` — Русский, `2` — English) и ознакомьтесь со встроенной памяткой.
3. Перезапустите консоль (`cmd` или PowerShell), чтобы команда `proxyman` работала из любой папки.
4. Введите `proxyman` (или `proxyman -o "D:\proxies.txt"`), чтобы запустить сбор и проверку в фоне.

### Основные команды

| Команда | Что делает |
| :--- | :--- |
| `proxyman` | Запустить сбор и проверку прокси в фоне |
| `proxyman rescan` | Принудительно заново собрать и проверить все базы прямо сейчас |
| `proxyman limit 100` | Оставлять только топ-N самых быстрых прокси (`0` = без лимита) |
| `proxyman -o "D:\proxies.txt"` | Указать свой путь к `.txt` файлу для сохранения |
| `proxyman status` | Показать статус работы, версию, лимит и количество живых прокси |
| `proxyman guide` | Вывести краткую памятку в консоль |
| `proxyman lang ru` | Переключить язык интерфейса (`ru` / `en`) |
| `proxyman off` | Остановить фоновый процесс |
| `proxyman update` | Скачать и установить новую версию с GitHub |
| `proxyman uninstall` | Полностью удалить программу, настройки, файл прокси и запись из `PATH` |

*Файл с прокси по умолчанию:* `%LOCALAPPDATA%\ProxyMan\proxies.txt`

---

## AI-Assisted Development / Создано с помощью ИИ

This project was completely generated and structured using Artificial Intelligence. The source code (`proxyman.py`) relies strictly on the Python standard library, making it easy to read, modify, and recompile with any AI assistant.

Этот проект полностью написан с помощью искусственного интеллекта. Исходный код (`proxyman.py`) использует только стандартную библиотеку Python, поэтому его легко дорабатывать, изменять и пересобирать с помощью любого ИИ-ассистента.

### Prompt for AI Modification / Промпт для редактирования через ИИ

If you want to customize this tool (e.g., add new proxy sources, change check intervals, or filter by country/protocol), copy `proxyman.py` along with the prompt below into your AI assistant:

> **Prompt:**
> Here is the source code of `proxyman.py` — a standalone Windows CLI tool written using only the Python standard library (`urllib`, `socket`, `ssl`, `concurrent.futures`, `winreg`, `argparse`) for compiling into a single `.exe` via PyInstaller (`--onefile`). Keep the zero-external-dependencies architecture, raw socket + TLS (`CONNECT`/SOCKS4/SOCKS5) HTTPS verification, background daemon mode, latency sorting, AppData installation, PATH registration, and GitHub auto-update logic intact. Modify the code to do the following: **[DESCRIBE YOUR CHANGES HERE, e.g., filter only SOCKS5 proxies / save proxies without protocol prefix / change check interval to 30 seconds]**. Provide the complete updated code.
