# BYOND Solver — база знаний для LLM-агентов (DM / SS13)

Этот репозиторий — источник знаний. Агент, которому дали ссылку на него, может писать,
отлаживать и читать код на BYOND (DM) и в кодбазах Space Station 13 без дообучения модели:
читает документы, запускает парсер на реальном коде и сверяется с майнингом tgstation.

## С чего начать агенту

Читайте в таком порядке:

1. `docs/00-overview.md` — что такое BYOND, клиент-сервер, модель объектов, сборка.
2. `docs/01-dm-language.md` — язык DM: синтаксис, типы, списки, препроцессор.
3. `docs/02-builtin-api.md` — встроенные типы, proc и переменные.
4. `docs/03-ss13-architecture.md` — архитектура SS13: подсистемы, компоненты, сигналы, TGUI.
5. `docs/04-ss13-coding-standards.md` — стандарты SS13. **Обязательны** для кода в сборках SS13.
6. `docs/05-common-patterns.md` — типовые шаблоны (Initialize, Destroy, TGUI, таймеры, списки).
7. `docs/06-troubleshooting.md` — ошибки рантайма, harddel, сигналы, компиляция, UI.
8. `docs/07-patches-and-versions.md` — **что изменилось в 515/516**, что исправлено, какие баги открыты.
   Если старый гайд противоречит этому файлу, верьте `docs/07`.
9. `docs/08-forum-solutions.md` — форумные треды с решениями и багами, со статусом проверки.
10. `docs/generated/` — майнинг реального кода tgstation: сигнатуры, примеры, частоты.
11. `docs/09-codebase-index.md` — какие кодбазы SS13 существуют и как их скачать.
12. `parser/README.md` — как запускать парсер из bash.

Главное правило: **сначала проверяйте по коду**. Для SS13-кода — `docs/generated/` и `grep`
по кодбазе, для версии BYOND — `docs/07` и номер сборки.

## Структура

```
byond-solver/
├── README.md                         # этот файл — точка входа
├── docs/
│   ├── 00-overview.md                # движок BYOND, архитектура, сборка
│   ├── 01-dm-language.md             # язык DM
│   ├── 02-builtin-api.md             # встроенные типы, proc, переменные
│   ├── 03-ss13-architecture.md       # архитектура SS13 (tgstation master)
│   ├── 04-ss13-coding-standards.md   # стандарты SS13 (по STANDARDS/STYLE tgstation)
│   ├── 05-common-patterns.md         # шаблоны кода SS13
│   ├── 06-troubleshooting.md         # ошибки, рантаймы, отладка
│   ├── 07-patches-and-versions.md    # версии 515/516, ломающие изменения, фиксы, баги
│   ├── 08-forum-solutions.md         # индекс форумных решений
│   ├── 09-codebase-index.md          # кодбазы SS13 и их состояние в репозитории
│   ├── generated/                    # майнинг tgstation (создаётся tools/mine_ss13.py)
│   │   ├── README.md                 # индекс майнинга и как его обновить
│   │   ├── tgstation-subsystems.md   # все SUBSYSTEM_DEF (141)
│   │   ├── tgstation-signals.md      # все COMSIG_* с числом использований
│   │   ├── tgstation-core-procs.md   # сигнатуры и примеры для core-proc
│   │   ├── tgstation-idioms.md       # частоты макросов и устаревших форм
│   │   └── tgstation-examples.md     # 20 curated-примеров типовых задач
│   └── external/                     # зеркала внешних документов (с лицензиями)
│       ├── dmbyexample/              # DM by Example (MIT)
│       └── tgstation-guides/         # гайды tgstation (AGPL-3.0)
├── parser/
│   ├── dm_parser.py                  # разбор одного .dm-файла (stdlib)
│   ├── analyze.py                    # запросы по всему дереву .dm, кэш
│   ├── test_dm_parser.py             # unittest, 20 тестов
│   └── README.md                     # как запускать парсер
├── tools/
│   ├── fetch_ss13.py                 # скачать кодбазу с GitHub в ~/.cache/ss13/
│   └── mine_ss13.py                  # майнинг кодбазы в docs/generated/
└── examples/
    └── sample_machinery.dm           # пример для парсера и тестов
```

## Парсер из bash

Нужен только Python 3 (stdlib). Подробности — `parser/README.md`.

```bash
# разобрать один файл
python3 parser/dm_parser.py examples/sample_machinery.dm

# запросы по кодбазе (для tgstation — каталог code/)
DIR=~/.cache/ss13/tgstation__tgstation__master/code
python3 parser/analyze.py summary $DIR
python3 parser/analyze.py find-proc $DIR attackby
python3 parser/analyze.py resolve $DIR /obj/machinery/apc attackby --show
python3 parser/analyze.py subtypes $DIR /obj/machinery --direct
python3 parser/analyze.py grep-body $DIR "SEND_SIGNAL\(" --limit 20
```

## Майнинг кодбаз SS13

Основной сценарий — сборки SS13. Майнинг берёт реальный код, а не пересказ, поэтому
отчёты обновляются повторным запуском.

```bash
# 1. скачать кодбазу (кэш вне репозитория, нужен только доступ к codeload.github.com)
python3 tools/fetch_ss13.py tgstation/tgstation

# 2. сгенерировать отчёты в docs/generated/
python3 tools/mine_ss13.py ~/.cache/ss13/tgstation__tgstation__master --name tgstation
```

Сейчас майнится только tgstation (master, sha `56281fc`, 7513 `.dm`-файлов). Список других
активных DM-кодбаз (Paradise, Baystation12, Aurora, BeeStation, vgstation, Skyrat, Shiptest) —
в `docs/09-codebase-index.md`. Их майнинг не запускался.

## Версии BYOND

- **Текущая сборка для tgstation:** 516, минимум build 1659. Сборка 1660 не компилируется
  (`#error` в `code/__byond_version_compat.dm`). См. `docs/03`.
- **515** — указатели, `::`, `nameof()`, `__TYPE__`/`__PROC__`, `call_ext`/Byondapi.
- **516** — векторы, pixloc, `alist()`, `caller`/`callee`, `astype()`, WebView2 в клиенте.
- Полный список ломающих изменений, фиксов и открытых багов — `docs/07`.

Самое важное, что противоречит старым гайдам: `call()` → `call_ext()`; `splittext` не обрезает;
`time2text(0)` возвращает не текущее время (используйте `null`); `text2num` не парсит NaN;
`render_source` якорится к левому нижнему углу. Подробнее — `docs/07` и раздел 6 там же.

## Ключевые факты

| Факт | Детали |
|---|---|
| Язык | DM (Dream Maker), объектный, единичное наследование, пути типов вида `/obj/machinery/apc` |
| Движок | BYOND — клиент-серверный: Dream Seeker (клиент), Dream Daemon (сервер), Dream Maker (компилятор) |
| Сервер | авторитетен: клиент шлёт ввод, сервер решает, что происходит |
| Отступы | **только табы** (правило стиля SS13, `docs/04`); парсер выдаёт предупреждение на пробельный отступ |
| Конкурентность | кооперативная: `spawn`, `sleep`, `addtimer`; потоков нет |
| Память | счётчик ссылок, циклы не собираются; в SS13 удаляют через `qdel()` (очередь GC), а не `del` |
| Инициализация в SS13 | `Initialize(mapload, ...)`, а не `New()` |
| Удаление в SS13 | `Destroy()` заканчивается `return ..()`; `qdel()`, не `del` |

## Внешние ресурсы

| Ресурс | URL |
|---|---|
| Справка DM (основная) | https://www.byond.com/docs/ref/info.html |
| Руководство BYOND | https://www.byond.com/docs/guide/ |
| Заметки 515 | https://www.byond.com/docs/notes/515.html |
| Заметки 516 | https://www.byond.com/docs/notes/516.html |
| Трекер багов BYOND | https://www.byond.com/forum/5 |
| Форум BYOND | https://www.byond.com/forum/ |
| tgstation (код) | https://github.com/tgstation/tgstation |
| tgstation (вики) | https://tgstation13.org/wiki/ |
| BeeStation (вики) | https://wiki.beestation13.com/ |
| DM by Example | https://spacestation13.github.io/DMByExample/ |
| OpenDream (DM в C#, не SS13) | https://github.com/OpenDreamProject/OpenDream |
| SpacemanDMM (анализатор DM) | https://github.com/SpacemanDMM/SpacemanDMM |

## Правила вклада

- Факты сверяйте с первоисточником: справкой BYOND, заметками о версии, кодом кодбазы.
- Если факт проверен только по сниппету поиска, пометьте это (как в `docs/08`).
- Не копируйте большие куски чужого кода. Для tgstation используйте майнинг, для
  DMByExample и гайдов — зеркала в `docs/external/` с сохранением лицензий.
- Числа в `docs/generated/` не правьте вручную: перегенерируйте `tools/mine_ss13.py`.
- Объём: короткие, точные документы. Агенту нужны факты и примеры, а не пересказы.
