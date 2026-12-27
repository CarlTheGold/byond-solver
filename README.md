# BYOND Solver — база знаний для LLM-агентов (DM / SS13)

<p align="center">
  <img src="docs/assets/byond-icon-emerald.png" width="128" alt="Иконка BYOND, изумрудная версия">
</p>

Этот репозиторий — источник знаний. Агент, которому дали ссылку на него, может писать,
отлаживать и читать код на BYOND (DM) и в кодбазах Space Station 13 без дообучения модели:
читает документы, запускает парсер на реальном коде и сверяется с майнингом tgstation.

> Агенту: сначала прочитайте **`START_HERE.md`** — там параметры общения, стиль ответов и правила работы.
> Операционные сценарии (триггер → шаги → проверка) — в **`skills.md`**.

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
   Если старый гайд противоречит этому файлу, верьте `docs/07-patches-and-versions.md`.
9. `docs/08-forum-solutions.md` — форумные треды с решениями и багами, со статусом проверки.
10. `docs/generated/` — майнинг четырёх кодбаз SS13: сигнатуры, примеры, частоты.
11. `docs/09-codebase-index.md` — какие кодбазы SS13 существуют и как их скачать.
12. `docs/10-codebase-differences.md` — **чем отличаются кодбазы** (хуки, сигналы, UI). Перед переносом шаблона проверьте здесь.
13. `docs/11-shaders-and-rendering.md` — шейдеры в BYOND (их нет, есть фильтры), `filter()`, планы, `render_target`/`render_source`, `KEEP_TOGETHER`.
14. `docs/12-byond-reference-digest.md` — **конспект официальной справки BYOND** (`info.html`): null, препроцессор, `#pragma`, текст, atom/movable, движение, переменные атома. Статус чтения (сколько чанков из 150) — в начале файла.
15. `parser/README.md` — как запускать парсер и линтер из bash. `parser/dm_check.py` — эвристическая проверка
    кода по этой базе знаний (версии BYOND, ловушки, пути типов); не компилятор.

Для DM-кода доступен линтер `parser/dm_check.py`. Использовать его или нет, решает агент; подробности и команда — в `START_HERE.md`, раздел 0.

Главное правило: **сначала проверяйте по коду**. Для SS13-кода — `docs/generated/` и `grep`
по кодбазе, для версии BYOND — `docs/07-patches-and-versions.md` и номер сборки.

## Структура

```
byond-solver/
├── START_HERE.md                     # стартовый файл для агента: параметры общения и стиля
├── skills.md                         # навыки агента: сценарии под задачи (S1–S13)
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
│   ├── 10-codebase-differences.md    # различия кодбаз: хуки, сигналы, UI, версии BYOND
│   ├── 12-byond-reference-digest.md  # конспект официальной справки BYOND (info.html, contents.html)
│   ├── 13-release-516.1689-analysis.md # разбор официального архива 516.1689 (бинарники, компилятор, справка)
│   ├── 11-shaders-and-rendering.md   # фильтры, рендер-конвейер, шейдеры (их в DM нет)
│   ├── generated/                    # майнинг кодбаз (tools/mine_ss13.py)
│   │   ├── README.md                 # индекс майнинга и как его обновить
│   │   ├── tgstation-*.md            # 5 файлов: subsystems, signals, core-procs, idioms, examples
│   │   ├── beestation-*.md           # 4 файла (без examples)
│   │   ├── paradise-*.md             # 4 файла (без examples)
│   │   └── baystation12-*.md         # 4 файла (без examples)
│   └── external/                     # зеркала внешних документов (с лицензиями)
│       ├── dmbyexample/              # DM by Example (MIT)
│       └── tgstation-guides/         # гайды tgstation (AGPL-3.0)
├── parser/
│   ├── dm_parser.py                  # разбор одного .dm-файла (stdlib)
│   ├── analyze.py                    # запросы по всему дереву .dm, кэш
│   ├── dm_check.py                   # эвристический линтер по правилам базы знаний
│   ├── test_dm_parser.py             # unittest, 22 теста
│   ├── test_dm_check.py              # unittest, 46 тестов линтера
│   └── README.md                     # как запускать парсер
├── tools/
│   ├── fetch_ss13.py                 # скачать кодбазу с GitHub в ~/.cache/ss13/
│   ├── mine_ss13.py                  # майнинг кодбазы в docs/generated/
│   └── inspect_byond_build.py        # разбор архива сборки BYOND (статически, без запуска)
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

# эвристическая проверка кода (не компилятор; см. parser/README.md)
python3 parser/dm_check.py --rules
python3 parser/dm_check.py FILE.dm --tree ~/.cache/ss13/tgstation__tgstation__master --target 516.1659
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

Сейчас промайнены четыре кодбазы: tgstation (master, `56281fc`), BeeStation-Hornet (master, `149c029`),
Paradise (master, `ae6a6bf`) и Baystation12 (dev, `c995761`). Примеры `*-examples.md` есть только для
tgstation. Список остальных кодбаз — в `docs/09-codebase-index.md`.

Чем кодбазы отличаются (например, в Baystation12 нет `COMSIG_*` и TGUI, в Paradise хук называется
`attack_by`) — в `docs/10-codebase-differences.md`.

## Версии BYOND

- **Минимум для tgstation:** 516.1659. Сборка 516.1660 заблокирована `#error`
  (`code/__byond_version_compat.dm`); по заметкам 516 это регрессия `(var in vars)`, исправленная в 516.1661. См. `docs/03-ss13-architecture.md`.
- **Минимум для других кодбаз** (`docs/10-codebase-differences.md`, `docs/09-codebase-index.md`): BeeStation 516.1666, Paradise 516.1674. Baystation12 не закрепляет версию (заготовка `DM_VERSION < 517`). Skyrat 515.1627, Shiptest 515.1644, ss220 Paradise 516.1674 — по их `__byond_version_compat.dm` (проверено по GitHub API 2026-12-08, код не скачивался).
- **515** — указатели, `::`, `nameof()`, `__TYPE__`/`__PROC__`, `call_ext`/Byondapi.
- **516** — векторы, pixloc, `alist()`, `caller`/`callee`, `astype()`, WebView2 в клиенте.
- Полный список ломающих изменений, фиксов и открытых багов — `docs/07-patches-and-versions.md`.

Самое важное, что противоречит старым гайдам: `call()` → `call_ext()`; `splittext` не обрезает;
`time2text(0)` возвращает `null` (516.1668), а не текущее время; `text2num` не парсит NaN;
`render_source` якорится к левому нижнему углу. Подробнее — `docs/07-patches-and-versions.md` и раздел 6 там же.

## Ключевые факты

| Факт | Детали |
|---|---|
| Язык | DM (Dream Maker), объектный, единичное наследование, пути типов вида `/obj/machinery/apc` |
| Движок | BYOND — клиент-серверный: Dream Seeker (клиент), Dream Daemon (сервер), Dream Maker (компилятор) |
| Сервер | авторитетен: клиент шлёт ввод, сервер решает, что происходит |
| Отступы | **только табы** (правило стиля SS13, `docs/04-ss13-coding-standards.md`); парсер выдаёт предупреждение на пробельный отступ |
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
| SpacemanDMM (анализатор DM) | https://github.com/SpaceManiac/SpacemanDMM |

## Правила вклада

- Факты сверяйте с первоисточником: справкой BYOND, заметками о версии, кодом кодбазы.
- Если факт проверен только по сниппету поиска, пометьте это (как в `docs/08-forum-solutions.md`).
- Не копируйте большие куски чужого кода. Для tgstation используйте майнинг, для
  DMByExample и гайдов — зеркала в `docs/external/` с сохранением лицензий.
- Числа в `docs/generated/` не правьте вручную: перегенерируйте `tools/mine_ss13.py`.
- Объём: короткие, точные документы. Агенту нужны факты и примеры, а не пересказы.
