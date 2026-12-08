# docs/generated — майнинг кодбаз SS13

Эти файлы созданы `tools/mine_ss13.py` из реального исходного кода. Ничего здесь не написано
вручную: цифры и примеры берутся из кода. Заголовок каждого файла содержит версию источника
(репозиторий и sha коммита).

## Что есть сейчас

| Файл | Источник | Что внутри |
|---|---|---|
| `tgstation-subsystems.md` | tgstation master, sha 56281fc | все `SUBSYSTEM_DEF` с полями (141 блок) |
| `tgstation-signals.md` | то же | все `COMSIG_*` с числом использований |
| `tgstation-core-procs.md` | то же | сигнатуры и реальные примеры для `Initialize`, `Destroy`, `attack_hand`, `attackby`, `examine`, `ui_*` и других |
| `tgstation-idioms.md` | то же | частоты макросов и хелперов, новых и устаревших форм |
| `tgstation-examples.md` | то же | 20 curated-примеров типовых задач (Initialize, Destroy, TGUI, таймеры, компоненты, LAZY-списки, CHECK_TICK) |

Частоты в `tgstation-idioms.md` получены по 7513 `.dm`-файлам. Пример: `PROC_REF(` — 8875,
`GLOB.` — 6798, `as anything` — 4117, `var/static` — 1753, `SIGNAL_HANDLER` — 4761,
`return ..()` — 6084, `addtimer(` — 1616, `COOLDOWN_` — 1991.

## Как обновить

```bash
# 1. скачать кодбазу (кэш вне репозитория, ~/.cache/ss13/)
python3 tools/fetch_ss13.py tgstation/tgstation

# 2. сгенерировать отчёты в docs/generated/
python3 tools/mine_ss13.py ~/.cache/ss13/tgstation__tgstation__master --name tgstation
```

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

- Только tgstation. Другие кодбазы (см. `docs/09-codebase-index.md`) не майнились.
- Примеры — это реальный код, но не проверены на компиляцию. Перед использованием
  проверяйте контекст (что это за тип и какой родитель).
- Частоты показывают, что принято в коде, а не что правильно. Для правил смотрите `docs/04`.
