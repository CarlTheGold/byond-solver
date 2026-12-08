# docs/generated — майнинг кодбаз SS13

Эти файлы созданы `tools/mine_ss13.py` из реального исходного кода. Ничего здесь не написано
вручную: цифры и примеры берутся из кода. Заголовок каждого файла содержит версию источника
(репозиторий и sha коммита).

## Что есть сейчас

Четыре кодбазы. Для каждой — отчёты с префиксом имени кодбазы.

| Кодбаза | Префикс | Файлы | Что внутри |
|---|---|---|---|
| tgstation (master, 56281fc) | `tgstation-` | 5 | подсистемы, сигналы, core-procs, idioms, examples |
| BeeStation-Hornet (master, 149c029) | `beestation-` | 4 | подсистемы, сигналы, core-procs, idioms |
| Paradise (master, ae6a6bf) | `paradise-` | 4 | то же |
| Baystation12 (dev, c995761) | `baystation12-` | 4 | то же (сигналов `COMSIG_*` нет, см. `docs/10-codebase-differences.md`) |

Отчёты:

- `*-subsystems.md` — каждый `SUBSYSTEM_DEF` с полями;
- `*-signals.md` — `COMSIG_*` с числом использований (у Baystation12 — 0);
- `*-core-procs.md` — сигнатуры и места определения для `Initialize`, `Destroy`, `attack_hand`, `examine`, `ui_*` и других;
  порядок — по числу переопределений, не по базовой сигнатуре (см. `docs/10-codebase-differences.md`, раздел 1);
- `*-idioms.md` — частоты макросов и хелперов;
- `tgstation-examples.md` — 20 curated-примеров типовых задач. Только для tgstation (см. ниже).

Сравнение кодбаз по хукам, сигналам, UI и частотам — `docs/10-codebase-differences.md`.

Частоты в `tgstation-idioms.md` получены по 7513 `.dm`-файлам. Пример: `PROC_REF(` — 8875,
`GLOB.` — 6798, `as anything` — 4117, `var/static` — 1753, `SIGNAL_HANDLER` — 4761,
`return ..()` — 6084, `addtimer(` — 1616, `COOLDOWN_` — 1991.

## Как обновить

```bash
# 1. скачать кодбазу (кэш вне репозитория, ~/.cache/ss13/)
python3 tools/fetch_ss13.py tgstation/tgstation

# 2. сгенерировать отчёты в docs/generated/
python3 tools/mine_ss13.py ~/.cache/ss13/tgstation__tgstation__master --name tgstation

# другая кодбаза: скачать и майнить с своим --name (примеры не генерируются)
python3 tools/fetch_ss13.py ParadiseSS13/Paradise
python3 tools/mine_ss13.py ~/.cache/ss13/ParadiseSS13__Paradise__master --name paradise
```

Генератор проверяет, что путь существует и содержит `.dm`, иначе завершается с ошибкой и
не перезаписывает отчёты пустыми. Файлы, созданные для другого `--name`, не трогаются.

`fetch_ss13.py` пишет `SOURCE.txt` с sha коммита. Если sha поменялся, отчёты стоит
перегенерировать. Скрипт сам ничего не коммитит.

## Как использовать

- Если нужна сигнатура или пример обработчика — открывайте `tgstation-core-procs.md`.
- Если нужен шаблон для новой задачи — `tgstation-examples.md`.
- Если нужно понять, принято ли выражение в современном коде — `tgstation-idioms.md`.
- Если пишете компонент или сигнал — `tgstation-signals.md`.

Для проверки конкретного места в коде: `python3 parser/analyze.py find-proc <DIR> <name>`
или `grep -rn` по дереву кодбазы.

## Ограничения

- `*-examples.md` только для tgstation: список `CURATED` в `tools/mine_ss13.py` привязан к строкам
  конкретного дерева. Для других кодбаз совпадения по строке оказались ложными, поэтому файл не создаётся.
- Примеры — это реальный код, но не проверены на компиляцию. Перед использованием
  проверяйте контекст (что это за тип и какой родитель).
- Отчёты — это то, что есть в коде, а не правила. Для правил — `docs/04-ss13-coding-standards.md`, для различий кодбаз — `docs/10-codebase-differences.md`.
- Частоты показывают, что принято в коде, а не что правильно. Для правил смотрите `docs/04-ss13-coding-standards.md`.
