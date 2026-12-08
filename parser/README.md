# parser — разбор DM-кода (BYOND / SS13)

Два файла на чистом Python 3 (stdlib, зависимостей нет). Проверено на Python 3.11.

| Файл | Назначение |
|---|---|
| `dm_parser.py` | разбирает один `.dm`-файл: типы, `var`, `proc`/`verb`, `#define`, макро-блоки, `#include` |
| `analyze.py` | индексирует целое дерево `.dm` и отвечает на запросы: поиск proc, наследование, переменные, grep по телам |
| `test_dm_parser.py` | 20 unittest-тестов |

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

# тесты
cd parser && python3 -m unittest test_dm_parser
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
