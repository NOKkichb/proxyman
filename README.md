# proxyman
Lightweight background CLI tool for Windows that scrapes free HTTP/SOCKS4/SOCKS5 proxies, verifies anonymity & speed, and keeps a .txt list updated in real time.

Автономная фоновая CLI-утилита для Windows: собирает бесплатные HTTP/SOCKS4/SOCKS5 прокси, проверяет реальную подмену IP и скорость отклика и обновляет .txt файл.

---

[English](#english) | [Русский](#русский)

---

## English

**ProxyMan** is a lightweight, standalone background CLI tool for Windows that scrapes free **HTTP**, **SOCKS4**, and **SOCKS5** proxies, performs a **two-stage verification** (fast `0.7s` TCP pre-check + real IP-masking verification via HTTP `GET`, HTTPS `CONNECT` + TLS, SOCKS4, and SOCKS5), ranks them by latency, and keeps only the fastest ones in a `.txt` list.

* **Zero dependencies:** Single `.exe` file — no Python or external libraries required.
* **Fast two-stage verification:** Downloads curated proxy sources in parallel, filters open ports via `0.7s` TCP ping across 350 workers, and verifies real external IP masking without `301` redirect issues.
* **Instant early results & top-speed ranking:** Flushes the first 15 verified proxies to your `.txt` file within seconds and atomically writes the full latency-sorted list (Top-100 by default, configurable via `pm limit`) once complete.
* **Separate cleanup & scraping timers:** Re-tests active proxies and removes dead ones every 60 seconds (`pm check 30`), and re-scrapes all proxy sources from scratch every 20 minutes (`pm interval 15`).
* **Short alias `pm`:** Use `pm` instead of `proxyman` for any command once installed.
* **Controlled start:** First run installs the tool to `%LOCALAPPDATA%\ProxyMan`, adds it to `PATH`, and displays the guide without auto-starting background tasks.
* **Silent background mode:** Runs invisibly with no open console window, returns your terminal prompt immediately upon launch, and performs silent updates/uninstalls without deleting your custom `.txt` file.
* **Bilingual:** Supports English and Russian (`pm lang en` / `pm lang ru`).

### Quick Start
1. Go to the **Releases** section (`NOKkichb/proxyman/releases/latest`) and download `proxyman.exe`.
2. Run `proxyman.exe` once, select your language (`1` for RU, `2` for EN), and read the built-in guide.
3. Restart your terminal (`cmd` or PowerShell) so `proxyman` and `pm` work from any folder.
4. Run `pm` or `proxyman` (or `pm -o "D:\proxies.txt"`) to start background scraping and checking.

### Commands

*(You can use `pm` instead of `proxyman` for all commands below)*

| Command | Description |
| :--- | :--- |
| `pm` / `proxyman` | Start scraping and checking proxies in the background |
| `pm rescan` | Force an immediate full re-scrape and check of all proxy lists |
| `pm limit 100` | Keep only the top-N fastest proxies (`0` = keep all) |
| `pm check 30` | Dead-proxy cleanup interval (in seconds): how often to test active proxies and drop dead ones (min. 10s, default 60s) |
| `pm interval 15` | Full source re-scrape interval (in minutes): how often to download and scan all proxy sources from scratch (min. 1m, default 20m) |
| `pm -o "D:\proxies.txt"` | Set a custom output path for the `.txt` file |
| `pm status` | Show service status, uptime, live scan stage / last scan time, timers, and proxy count |
| `pm guide` | Display the quick start guide in the console |
| `pm lang en` | Switch interface language (`ru` / `en`) |
| `pm off` | Stop the background process |
| `pm update` | Download and install the latest release from GitHub |
| `pm uninstall` | Silently remove the app, config, and `PATH` entry (keeps your custom `.txt` file) |

*Default proxy output location:* `%LOCALAPPDATA%\ProxyMan\proxies.txt`

---

## Русский

**ProxyMan** — автономная фоновая CLI-утилита для Windows, которая автоматически собирает бесплатные **HTTP**, **SOCKS4** и **SOCKS5** прокси, проводит **двухэтапную проверку** (быстрый TCP-отсев `0.7с` + проверка реальной подмены IP через HTTP `GET`, HTTPS `CONNECT` + TLS, SOCKS4 и SOCKS5), сортирует по пингу и поддерживает список самых быстрых серверов в `.txt` файле.

* **Без зависимостей:** Единый `.exe` файл — не требует установки Python и сторонних библиотек.
* **Быстрая двухэтапная проверка:** Параллельно скачивает свежие базы, отсеивает мёртвые порты быстрым TCP-пингом в 350 потоков и проверяет реальную анонимность (смену IP без редиректов).
* **Мгновенный старт и сортировка по скорости:** Первые 15 найденных прокси записываются в `.txt` файл сразу, а по завершении скана файл атомарно обновляется полным отсортированным списком лучших (по умолчанию топ-100, настраивается через `pm limit`).
* **Раздельные таймеры очистки и пересбора баз:** Каждые 60 секунд перепроверяет живой список и удаляет умершие прокси (`pm check 30`), а раз в 20 минут скачивает и сканирует все базы заново (`pm interval 15`).
* **Короткая команда `pm`:** После установки любую команду можно вызывать коротко через `pm` вместо `proxyman`.
* **Контролируемый запуск:** Первый запуск только устанавливает утилиту в `%LOCALAPPDATA%\ProxyMan`, прописывает в `PATH` и показывает гайд.
* **Тихая работа в фоне:** Полностью отвязывается от консоли (сразу возвращает строку ввода, окно терминала можно закрыть), не открывает лишних окон при обновлении или удалении и не удаляет ваш пользовательский `.txt` файл при деинсталляции.
* **Двуязычный интерфейс:** Поддержка русского и английского языков (`pm lang ru` / `pm lang en`).

### Быстрый старт
1. Перейдите в раздел **Releases** (`NOKkichb/proxyman/releases/latest`) и скачайте файл `proxyman.exe`.
2. Запустите `proxyman.exe` один раз, выберите язык (`1` — Русский, `2` — English) и ознакомьтесь со встроенной памяткой.
3. Перезапустите консоль (`cmd` или PowerShell), чтобы команды `proxyman` и `pm` работали из любой папки.
4. Введите `pm` или `proxyman` (либо `pm -o "D:\proxies.txt"`), чтобы запустить сбор и проверку в фоне.

### Основные команды

*(Вместо `proxyman` в любой команде можно писать коротко `pm`)*

| Команда | Что делает |
| :--- | :--- |
| `pm` / `proxyman` | Запустить сбор и проверку прокси в фоне |
| `pm rescan` | Принудительно заново собрать и проверить все базы прямо сейчас |
| `pm limit 100` | Оставлять только топ-N самых быстрых прокси (`0` = без лимита) |
| `pm check 30` | Интервал отсеивания нерабочих (в секундах): как часто проверять живой список и удалять умершие прокси (мин. 10с, по умолчанию 60с) |
| `pm interval 15` | Интервал полного пересбора баз (в минутах): раз в сколько минут скачивать и сканировать все источники заново (мин. 1м, по умолчанию 20м) |
| `pm -o "D:\proxies.txt"` | Указать свой путь к `.txt` файлу для сохранения |
| `pm status` | Показать статус работы, аптайм, этап скана / время последнего скана, таймеры и кол-во прокси |
| `pm guide` | Вывести краткую памятку в консоль |
| `pm lang ru` | Переключить язык интерфейса (`ru` / `en`) |
| `pm off` | Остановить фоновый процесс |
| `pm update` | Скачать и установить новую версию с GitHub |
| `pm uninstall` | Тихо удалить программу, настройки и запись из `PATH` (пользовательский `.txt` файл сохраняется) |

*Файл с прокси по умолчанию:* `%LOCALAPPDATA%\ProxyMan\proxies.txt`

---

## AI-Assisted Development / Создано с помощью ИИ

This project was completely generated and structured using Artificial Intelligence. The source code (`proxyman.py`) relies strictly on the Python standard library, making it easy to read, modify, and recompile with any AI assistant.

Этот проект полностью написан с помощью искусственного интеллекта. Исходный код (`proxyman.py`) использует только стандартную библиотеку Python, поэтому его легко дорабатывать, изменять и пересобирать с помощью любого ИИ-ассистента.

### Prompt for AI Modification / Промпт для редактирования через ИИ

If you want to customize this tool (e.g., add new proxy sources, change check intervals, or filter by country/protocol), copy `proxyman.py` along with the prompt below into your AI assistant:

> **Prompt:**
> Here is the source code of `proxyman.py` (v1.0.5) — a standalone Windows CLI tool written using only the Python standard library (`urllib`, `socket`, `ssl`, `concurrent.futures`, `winreg`, `argparse`) for compiling into a single `.exe` via PyInstaller (`--onefile`). Keep the zero-external-dependencies architecture, parallel source fetching, two-stage verification (`0.7s` TCP ping + HTTP `GET` / HTTPS `CONNECT` TLS / SOCKS4 / SOCKS5 IP-masking check), early 15-proxy flush, direct detached daemon mode (`DETACHED_PROCESS` + `PYINSTALLER_RESET_ENVIRONMENT=1`), separate `check` (seconds) and `interval` (minutes) timers, uptime and live scan-stage tracking, latency sorting, AppData installation, `pm.cmd` alias creation, PATH registration, clean `sys.exit(0)` termination, and silent GitHub auto-update/safe uninstall logic intact. Modify the code to do the following: **[DESCRIBE YOUR CHANGES HERE, e.g., filter only SOCKS5 proxies / save proxies without protocol prefix / add custom proxy URLs]**. Provide the complete updated code.
