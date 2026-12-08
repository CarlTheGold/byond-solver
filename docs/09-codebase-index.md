# 09. Индекс кодбаз SS13 и BYOND

Какие кодбазы существуют, что с ними можно сделать и что уже сделано в этом репозитории.
Список составлен по GitHub API в 2026-12-08.

## 1. Активные кодбазы SS13 (DM)

| Репозиторий | Ветка | Заметка | Статус в репозитории |
|---|---|---|---|
| `tgstation/tgstation` | master | основной код, /tg/station | **майнится**, `docs/generated/tgstation-*` (sha 56281fc) |
| `ParadiseSS13/Paradise` | master | Paradise (требует BYOND 516.1674+) | **майнится**, `docs/generated/paradise-*` (sha ae6a6bf) |
| `Baystation12/Baystation12` | dev | Baystation 12 (NanoUI, без компонентов и COMSIG) | **майнится**, `docs/generated/baystation12-*` (sha c995761) |
| `Aurorastation/Aurora.3` | master | Aurora (минимум BYOND не найден в `_compile_options.dm`, не проверено) | не скачивалась |
| `ss220-space/Paradise` | master220 | форк Paradise (минимум BYOND 516.1674 по `__byond_version_compat.dm`) | не скачивалась |
| `BeeStation/BeeStation-Hornet` | master | BeeStation (требует BYOND 516.1666+) | **майнится**, `docs/generated/beestation-*` (sha 149c029) |
| `vgstation-coders/vgstation13` | `Bleeding-Edge` (по умолчанию) | vgstation; репозиторий существует (проверено по API 2026-12-08, pushed 2026-12-07) | не скачивалась |
| `Skyrat-SS13/Skyrat-tg` | — | Skyrat (форк tgstation; минимум BYOND 515.1627 по `__byond_version_compat.dm`) | не скачивалась |
| `shiptest-ss13/Shiptest` | — | Shiptest (минимум BYOND 515.1644 по `__byond_version_compat.dm`) | не скачивалась |

Имена, которые не подтвердились через API: `BeeStation-Hornet/BeeStation-Hornet`,
`ParadiseSS13/Paradise-Legacy`, `Cruor/ss13`. Не используйте их.

Список на `spacestation13/SS13-Codebases` (tree.svg, около 180 названий) не сохранён целиком.
Граф в `tree.graphml` содержит маркеры конфликта git и не годится для работы.

## 2. Не SS13, но связано с DM

| Репозиторий | Язык | Зачем |
|---|---|---|
| `OpenDreamProject/OpenDream` | C# (MIT, .NET 10) | открытая реализация DM-компилятора и рантайма. **Не эталон BYOND**: нет `<=>`, `byond,await:`, `load_ext`; `get_dist` упрощён (без `z`); `get_step_towards` использует необъявленную `dir`; `walk_away` — `CRASH("not implemented")` (`DMCompiler/DMStandard/_Standard.dm`). Linux-бинарники есть в Releases «latest» (`DMCompiler_linux-x64`, `OpenDreamServer_linux-x64`). Полезен как второе мнение по синтаксису, не по поведению |
| `SpaceManiac/SpacemanDMM` | Rust | анализатор и language server для DM. Полезно для линтинга |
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
- `dependencies.sh`, `dreamluau.dll`, `rust_g.dll`, `navmap_pathfinder.dll` — внешние библиотеки, которые подключаются через Byondapi/`call_ext` (см. `docs/07-patches-and-versions.md`).

Порядок чтения: `docs/03-ss13-architecture.md`, затем `docs/generated/`.

## 6. Что ещё не сделано

- Майнинг Aurora, vgstation, Skyrat, Shiptest. Инструменты для этого есть (`fetch_ss13.py`, `mine_ss13.py`).
- Примеры `*-examples.md` есть только для tgstation: список `CURATED` в `tools/mine_ss13.py` привязан к строкам
  tgstation. Для других кодбаз примеры не генерируются, потому что совпадения по строке в другом дереве
  оказались ложными (см. `docs/10-codebase-differences.md`).
- Если кодбаза другая, сборка может не скомпилироваться на текущем BYOND. Проверяйте
  `__byond_version_compat.dm` или аналог.
