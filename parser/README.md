# parser — разбор DM-кода (BYOND / SS13)

Три файла на чистом Python 3 (stdlib, зависимостей нет). Проверено на Python 3.11.

| Файл | Назначение |
|---|---|
| `dm_parser.py` | разбирает один `.dm`-файл: типы, `var`, `proc`/`verb`, `#define`, макро-блоки, `#include` |
| `analyze.py` | индексирует целое дерево `.dm` и отвечает на запросы: поиск proc, наследование, переменные, grep по телам |
| `dm_check.py` | эвристический линтер: проверяет код по правилам из базы знаний (версии BYOND, известные ловушки, пути типов, скобки, строки). Не компилятор |
| `test_dm_parser.py` | 22 unittest-теста |
| `test_dm_check.py` | 45 unittest-тестов линтера |

Парсер работает построчно и не выполняет препроцессор. Поэтому результаты приблизительные:
`#ifdef` не вычисляется, макросы не раскрываются, наследование строится по префиксу пути.
Для подтверждения используйте `grep -rn`.

## Быстрый старт

Из корня репозитория:

```bash
# разбор одного файла (человекочитаемый вывод)
python3 parser/dm_parser.py examples/sample_machinery.dm

# то же в JSON (тела proc не включаются, пока не указан --bodies)
python3 parser/dm_parser.py examples/sample_machinery.dm --json --bodies

# тесты (67 тестов)
cd parser && python3 -m unittest test_dm_parser test_dm_check
```

## Работа с кодбазой (analyze.py)

Команды принимают `<DIR>` — любой каталог с `.dm` (поиск рекурсивный). Для tgstation это `code/`.

```bash
DIR=~/.cache/ss13/tgstation__tgstation__master/code

python3 parser/analyze.py summary $DIR                       # сколько типов, proc, переменных, проблем разбора
python3 parser/analyze.py find-proc $DIR attackby            # все определения proc с таким именем
python3 parser/analyze.py find-type $DIR /obj/machinery      # все типы с этим префиксом пути
python3 parser/analyze.py subtypes $DIR /obj/machinery/apc   # прямые (--direct) или все подтипы
python3 parser/analyze.py resolve $DIR /obj/machinery/apc/high_capacity Initialize --show
                                                             # где proc определён для типа, с учётом наследования
python3 parser/analyze.py vars $DIR /obj/machinery/apc       # переменные типа с учётом наследования
python3 parser/analyze.py grep-body $DIR "SEND_SIGNAL\(" --limit 50 --proc Destroy
                                                             # поиск по телам proc (--proc ограничивает именем)
python3 parser/analyze.py defines $DIR COMSIG_ATOM_          # #define по префиксу имени
python3 parser/analyze.py macros $DIR SUBSYSTEM_DEF          # макро-блоки по имени
python3 parser/analyze.py json $DIR -o /tmp/index.json --no-bodies   # полный индекс в JSON
```

Флаг `--no-cache` ставится до подкоманды:

```bash
python3 parser/analyze.py --no-cache summary $DIR
```

Индекс кэшируется в `~/.cache/dm_parser` (или в `$DM_PARSER_CACHE`). Первый запуск на
tgstation занимает около 8 секунд, повторные — около 1,7 секунды.

## Как читать вывод

- `resolve` печатает цепочку наследования и определения от самого конкретного к общему.
  Строка `file:line` указывает место в исходнике.
- `vars` помечает источник: `declared on T` — переменная объявлена в T;
  `override on T` — значение переопределено в T.
- `summary` печатает число проблем разбора. См. ниже.

## Линтер (dm_check.py)

`dm_check.py` проверяет `.dm`-файлы по правилам из этой базы знаний. Это **эвристика, а не компилятор**:
у неё нет препроцессора, вывода типов и доступа к движку BYOND. OpenDream не используется как эталон
(см. `docs/09`, `docs/12`). Результат нужно сверять с исходником и справкой.

```bash
python3 parser/dm_check.py --rules                       # каталог правил с источниками
python3 parser/dm_check.py FILE.dm --target 516.1659     # проверка одного файла
python3 parser/dm_check.py DIR --tree DIR --target 516.1659 --level WARNING
python3 parser/dm_check.py DIR --tree DIR --json > report.json
```

- `--target` — минимальная версия BYOND, с которой сверяем версионные правила (по умолчанию 516.1659).
- `--tree` — каталог всего дерева, нужен для `TP001` (несуществующие пути типов) и `N001`.
  Для SS13 указывайте корень репозитория, а не `code/`: `interface/` и другие каталоги тоже содержат типы.
- `--level` — показывать уровни не ниже заданного: `ERROR`, `WARNING`, `INFO`, `STYLE`.
- Код возврата 0, если нет ERROR; для CI удобно проверять `--level ERROR`.

Что проверяется:

| Группа | Правила | Основа |
|---|---|---|
| Строки и скобки | `S001`–`S004` | незакрытые строки, `{"..."}`, баланс скобок по веткам `#if`/`#else`/`#endif`, пары `#if`/`#endif` |
| Версии BYOND | `V001`–`V024`, `V026`, `V030` | новые функции и синтаксис относительно `--target` (`docs/07`, `docs/12`) |
| Пути типов | `TP001` | литеральный путь `/type/...`, которого нет в `--tree`; путь в `var`/аргументе макроса — только подсказка (WARNING) |
| Предупреждения | `W001`–`W003` | `walk()`, `EDGE_PERSPECTIVE`, `SEE_PIXELS`/`SEE_BLACKNESS` — ловушки из кодбаз |
| Стиль | `T001`, `T002` | `if(x) return` в одной строке, пробелы вместо табов (`docs/04`) |
| Информация | `I001`, `I002`, `N001` | `sleep` в 1/10 с, `usr` в proc, неизвестный идентификатор |

Что **не** проверяется: препроцессор (`#ifdef` не вычисляется, макросы не раскрываются, кроме простых
шаблонов вида `#define M(PATH) .../PATH/...`, которые раскрываются для индекса типов); типы и
аргументы (нет вывода типов); семантика, когда одно имя переменной объявлено в нескольких местах;
наследование через `..()` и правильность `return`. Поведение среды выполнения не проверяется.

Что сделано для точности на реальных кодбазах (тесты в `test_dm_check.py`):
- типы, которые DM создаёт неявно: `/type/var/x`, `/type/name = value`, `/type/proc/name()`,
  `/type/name(args)`, включая объявления с пробелом перед `(`;
- макросы `PRODUCE_SEED(PATH, NAME)`-вида, которые подставляют параметр в путь, и транзитивное
  раскрытие шаблонов макросов;
- `@"..."`, `@'...'`, `@/.../`, `@@...@` — сырые строки с любым разделителем;
- `var /type` и `(A /b)` (деление) не считаются путями типа; `_directive_flags` строится по исходным строкам.

Результаты на ветке `master` (проверено 2026-12-08, `--target` — минимальная версия кодбазы):

| Кодбаза | Цель | ERROR | WARNING | Комментарий |
|---|---|---|---|---|
| tgstation (master 56281fc) | 516.1659 | 0 | 4 | `SEE_*` (2): в tg закомментированы; `walk()` в SDQL (1); `GLOBAL_DATUM(…, /datum/crew_manifest)` — подсказка типа (1) |
| ParadiseSS13/Paradise (ae6a6bf) | 516.1674 | 0 | 23 | `walk()` (19), `SEE_*` (4): реальные нарушения стандарта |
| BeeStation-Hornet (149c029) | 516.1666 | 0 | 9 | `EDGE_PERSPECTIVE` объявлен как `__do_not_use_this__…` (1), `SEE_*` (6), прочее |
| Baystation12 (c995761, dev) | 516.1659 | 0 | 23 | `walk()` (21), `SEE_*` (2) |

До финальной доработки на Baystation12 было 85 ложных `TP001` и 4 ложных ERROR (`S001`/`S003`, сырые
строки и `#ifdef`). Все они разобраны и исправлены; остальные WARNING проверены вручную по коду.

`examples/sample_machinery.dm` проходит без замечаний. Заведомо неверный файл (незакрытые строки и скобки,
несовпадающие `#if`/`#endif`) даёт ERROR, а код возврата при этом ненулевой.

## Обязательная проверка для агентов

Агент, который пишет или меняет DM-код, должен прогнать его через `dm_check.py` до ответа пользователю
и указать в ответе число ERROR и WARNING. Инструкция и критерии — в `START_HERE.md`, раздел 0.
Без `--tree` не проверяются пути типов (`TP001`); для кода из кодбазы передавайте корень репозитория.

## Известные ограничения

- На tgstation (7513 файлов, master 56281fc) после фикса `var/protected` остаётся 13 строк с проблемами разбора (проверено 2026-12-08 через `dm_parser.parse_file` по всем `.dm`; до фикса было 16):
  - 3 строки с отступом пробелами: `__DEFINES/rust_g.dm:19`, `__HELPERS/_dreamluau.dm:2,4`;
  - 8 строк, которые не склеились с предыдущим выражением: `))`, `)`, `.[key] = ...` в
    `stacks/sheets/leather.dm:291`, `sheet_types.dm:159,304,473`, `mapping/reader.dm:802,804,807`;
    строка `"5.11.0"` в `tgs/v5/__interop_version.dm:1`;
  - 2 строки абсолютных путей в многострочных списках: `uplink_kits.dm:315`, `waystation.dm:42`.
  Эти строки не разобраны, поэтому в их окрестности могут быть пропущены элементы. Для нужного
  файла сверяйте `grep`.
- Порог склейки `_MAX_JOIN_LINES = 3000` (`dm_parser.py`). Измерено на tgstation: 60 — много
  проблем (обрывались длинные `GLOBAL_LIST_INIT`), 400 — 342 проблемы, 3000 — 13.
- `summary` печатает `SUBSYSTEM_DEF blocks: 97` — это точное совпадение имени макроса. Всего макросов,
  оканчивающихся на `SUBSYSTEM_DEF`, 141 (проверено по индексу парсера): `SUBSYSTEM_DEF` 97,
  `PROCESSING_SUBSYSTEM_DEF` 32, `MOVEMENT_SUBSYSTEM_DEF` 5, `FLUID_SUBSYSTEM_DEF` 2,
  `TIMER_SUBSYSTEM_DEF` 2, `VERB_MANAGER_SUBSYSTEM_DEF` 2, `AI_CONTROLLER_SUBSYSTEM_DEF` 1.
  Эту же сумму 141 печатает `tools/mine_ss13.py` в `docs/generated/tgstation-subsystems.md`, хотя
  заголовок там говорит только про `SUBSYSTEM_DEF`.
- Макросы вида `#define FOO(x) ...` не раскрываются. Тело proc берётся как есть.
- Ветки `#ifdef`/`#ifndef` индексируются все; поле `cond` в результатах показывает условие.
- `var/protected = FALSE` и подобные имена, совпадающие с модификатором, разбираются как имя
  переменной (фикс `_add_var`, тест в `test_dm_parser.py`).

## Использование из Python

```python
import sys
sys.path.insert(0, "parser")
import analyze

idx = analyze.Index("/path/to/code", keep_bodies=True, use_cache=True)

idx.find_proc("Initialize")                          # все определения proc с таким именем
idx.resolve("/obj/machinery/apc/high_capacity", "Initialize")  # цепочка наследования, самый конкретный первым
idx.effective_vars("/obj/machinery/apc")            # (owner, name, value, file, line), потомок первым
idx.subtypes("/obj/machinery/apc", direct=True)     # прямые подтипы
```

Методы: `find_proc`, `resolve`, `effective_vars`, `subtypes`, а также поля `types`, `procs`,
`vars`, `defines`, `macros`, `issues`, `failed`. У определений proc (`ProcDef`) и переменных (`VarDef`) есть поля `file` и `line`.
`procs` — словарь по типу, а не список.

Для разбора одного файла достаточно `dm_parser.parse_file(path)`, который возвращает
`ParseResult` с полями `types`, `vars`, `overrides`, `procs`, `defines`, `macros`, `includes`, `issues`.
