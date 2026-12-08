# 09. Индекс кодбаз SS13 и BYOND

Какие кодбазы существуют, что с ними можно сделать и что уже сделано в этом репозитории.
Список составлен по GitHub API в 2026-12-08.

## 1. Активные кодбазы SS13 (DM)

| Репозиторий | Ветка | Заметка | Статус в репозитории |
|---|---|---|---|
| `tgstation/tgstation` | master | основной код, /tg/station | **майнится**, см. `docs/generated/` (sha 56281fc) |
| `ParadiseSS13/Paradise` | master | Paradise | не майнилось |
| `Baystation12/Baystation12` | dev | Baystation 12 | не майнилось |
| `Aurorastation/Aurora.3` | master | Aurora | не майнилось |
| `ss220-space/Paradise` | master220 | форк Paradise | не майнилось |
| `BeeStation/BeeStation-Hornet` | — | BeeStation | не майнилось (ветка по умолчанию не проверена) |
| `vgstation-coders/vgstation13` | — | vgstation | не майнилось (имя проверено по API) |
| `Skyrat-SS13/Skyrat-tg` | — | Skyrat (форк tgstation) | не майнилось |
| `shiptest-ss13/Shiptest` | — | Shiptest | не майнилось |

Имена, которые не подтвердились через API: `BeeStation-Hornet/BeeStation-Hornet`,
`ParadiseSS13/Paradise-Legacy`, `Cruor/ss13`. Не используйте их.

Список на `spacestation13/SS13-Codebases` (tree.svg, около 180 названий) не сохранён целиком.
Граф в `tree.graphml` содержит маркеры конфликта git и не годится для работы.

## 2. Не SS13, но связано с DM

| Репозиторий | Язык | Зачем |
|---|---|---|
| `OpenDreamProject/OpenDream` | C# | open-source реализация DM-рантайма. Полезно для понимания поведения, но не SS13 |
| `SpacemanDMM/SpacemanDMM` | Rust | анализатор и language server для DM. Полезно для линтинга |
| `spacestation13/DMByExample` (зеркало в `docs/external/dmbyexample/`) | Markdown | примеры языка, MIT |
| `tgstation/tgstation` guides (зеркало в `docs/external/tgstation-guides/`) | Markdown | правила tgstation, AGPL-3.0 |

## 3. Как получить кодбазу

Скрипт `tools/fetch_ss13.py` скачивает tarball с `codeload.github.com` и распаковывает его
в `~/.cache/ss13/<owner>__<name>__<ref>/`. Для каждого репозитория рядом появляется
`SOURCE.txt` с sha коммита.

```bash
python3 tools/fetch_ss13.py tgstation/tgstation
python3 tools/fetch_ss13.py Baystation12/Baystation12 --ref dev
```

Кэш находится вне репозитория, поэтому большие данные не попадают в Git.

## 4. Как работать с кодбазой

```bash
python3 parser/analyze.py summary ~/.cache/ss13/tgstation__tgstation__master/code
python3 parser/analyze.py find-proc ~/.cache/ss13/tgstation__tgstation__master/code attackby
python3 parser/analyze.py subtypes ~/.cache/ss13/tgstation__tgstation__master/code /obj/machinery
```

Первый запуск на tgstation занимает около 8 секунд, дальше используется кэш.
Подробнее — `parser/README.md`.

## 5. Структура tgstation (master)

- `code/` — весь DM-код. Внутри: `__DEFINES/`, `__HELPERS/`, `_globalvars/`, `_onclick/`,
  `controllers/` (MC и подсистемы), `datums/` (компоненты, сигналы, движение), `game/`,
  `modules/` (~100 подпапок, включая `tgui`, `tgui_input`, `tgchat`, `reagents`, `unit_tests`).
- `_maps/` — карты (`.dmm`) и часть DM-кода карт (например, `_basemap.dm`). `parser/analyze.py` по умолчанию обходит всё дерево, поэтому для кода SS13 указывайте `code/`.
- `tgstation.dme` — список файлов для компиляции (в корне). В `code/` есть `_compile_options.dm` с опциями сборки, включая закомментированный `REFERENCE_TRACKING_STANDARD`.
- `SpacemanDMM.toml` — конфиг анализатора SpacemanDMM (см. раздел 2).
- `dependencies.sh`, `dreamluau.dll`, `rust_g.dll`, `navmap_pathfinder.dll` — внешние библиотеки, которые подключаются через Byondapi/`call_ext` (см. `docs/07`).

Порядок чтения: `docs/03-ss13-architecture.md`, затем `docs/generated/`.

## 6. Что ещё не сделано

- Майнинг Paradise, Baystation12, Aurora, BeeStation, vgstation, Skyrat, Shiptest.
  Инструменты для этого уже есть (`fetch_ss13.py`, `mine_ss13.py`). Нужен запуск и проверка выхода.
- Если кодбаза другая, сборка может не скомпилироваться на текущем BYOND. Проверяйте
  `__byond_version_compat.dm` или аналог.
