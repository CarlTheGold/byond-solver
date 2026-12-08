# 10. Различия между кодбазами SS13

Документы `docs/03-ss13-architecture.md`–`05` и шаблоны из `docs/05-common-patterns.md` написаны по **tgstation**. Этот файл нужен, чтобы
агент не переносил tgstation-шаблоны в другую сборку без проверки. Все цифры получены
инструментами из этого репозитория (`tools/mine_ss13.py`, `grep`) на указанных sha.

| Кодбаза | Sha (ветка) | `.dm` в `code/` | Требуемая BYOND | Отчёты |
|---|---|---|---|---|
| tgstation | `56281fc` (master) | 7513 | 516.1659 | `docs/generated/tgstation-*` |
| BeeStation-Hornet | `149c029` (master) | 5329 | 516.1666 | `docs/generated/beestation-*` |
| Paradise | `ae6a6bf` (master) | 3858 | 516.1674 | `docs/generated/paradise-*` |
| Baystation12 | `c995761` (dev) | 3504 | не закреплена (см. ниже) | `docs/generated/baystation12-*` |

Требуемая версия — из `MIN_COMPILER_VERSION`/`MIN_COMPILER_BUILD` (tgstation, BeeStation, Paradise —
`code/__byond_version_compat.dm` или `code/_compile_options.dm`). В Baystation12 в `code/_version.dm`
стоит пустой блок `#if DM_VERSION < 517`, то есть минимум не задан, а блок — заготовка.

Количество `.dm` в таблице — по `code/`. В `find` по всему дереву может быть больше
(например, `_maps/`, `tests/`).

---

## 1. Подсистемы и загрузка

| | tgstation | BeeStation | Paradise | Baystation12 |
|---|---|---|---|---|
| Макросы `*SUBSYSTEM_DEF` (все варианты: `PROCESSING_`, `TIMER_`, `MOVEMENT_` и др.) | 141 | 131 | 87 | 72 |
| Только `SUBSYSTEM_DEF(` (без префикса) | 97 | 96 | 70 | 62 |
| Базовый `Initialize` | `/atom/proc/Initialize(mapload, ...)` | тот же | `/atom/proc/Initialize(mapload, ...)` | `/atom/proc/Initialize(mapload, ...)` (`code/game/atoms.dm:76`) |
| `/atom/New` и `SSatoms` | `/atom/New` определён 1 раз (`game/atom/atoms_initializing_EXPENSIVE.dm:65`), `SSatoms` в 27 файлах | `/atom/New` определён 1 раз, `SSatoms` в 20 файлах | `/atom/New` определён 1 раз (`game/atoms.dm:152`), `SSatoms` в 11 файлах | `/atom/New(loc, ...)` определён 1 раз (`game/atoms.dm:42`), `SSatoms` в 5 файлах |
| Очередь инициализации | `/atom/New(loc, ...)` (`game/atom/atoms_initializing_EXPENSIVE.dm:65`) вызывает `SSatoms.InitAtom(src, FALSE, args)` (строка 73); `InitAtom` определён в `game/atom/atoms_initializing_EXPENSIVE.dm:2`. Порядок по коду (`56281fc`): `Initialize()` (`code/controllers/subsystem/atoms.dm:37`) → `InitializeAtoms()` (`:51`) → `CreateAtoms()` (`:93`): загруженные атомы — `InitAtom(A, TRUE)`, иначе обход `world` с `InitAtom(A, FALSE)`; затем `late_loaders` → `LateInitialize()` (`:68–76`). Очередей с именами `init_queue`/`late_init_queue` в tgstation нет | не проверено построчно | `SSatoms.InitAtom` в `controllers/subsystem/non_firing/SSatoms.dm:63`: `switch(result)`; при `LATELOAD` на загрузке карты атом кладётся в `late_loaders`, иначе сразу `LateInitialize()` | `InitializeAtoms()` в `controllers/subsystems/atoms.dm:40`: проход по `world`, затем `init_queue` (атомы с аргументами из `/atom/New`), затем `LateInitialize` для `late_init_queue` |
| Значения `INITIALIZE_HINT_*` | `NORMAL 0`, `LATELOAD 1`, `QDEL 2` (`__DEFINES/subsystems.dm`) | `NORMAL 0`, `LATELOAD 1`, `QDEL 2` (`__DEFINES/subsystems.dm:79–90`) | `NORMAL 0`, `LATELOAD 1`, `QDEL 2` (`__DEFINES/subsystems.dm:34–36`) | `NORMAL 1`, `LATELOAD 2`, `QDEL 3` (`__defines/__initialization.dm:6–8`) |

Важно: в отчётах `*-core-procs.md` сигнатуры идут по **частоте** переопределений. У Baystation12
самая частая запись для `Initialize` — `/mob/proc/Initialize()` без аргументов, но базовый
атом имеет `(mapload, ...)`. Для выбора сигнатуры смотрите базовое определение (`/atom`, `/datum`),
а не самую частую строку.

---

## 2. Хуки клика и взаимодействий (главное расхождение)

| Задача | tgstation / BeeStation | Paradise | Baystation12 |
|---|---|---|---|
| Предмет бьёт по объекту | `/atom/proc/attackby(obj/item/attacking_item, mob/user, list/modifiers, ...)` (tgstation); BeeStation — `attackby(obj/item/attacking_item, mob/user, list/modifiers)` | `/atom/proc/attack_by(obj/item/attacking, mob/user, params)` (`_onclick/item_attack.dm:98`). Имя `attack_by`, не `attackby`. Есть устаревшая ветка `attackby__legacy__attackchain` (`item_attack_legacy.dm:35`) | **Нет `attackby` вообще.** Есть `/obj/item/proc/resolve_attackby(atom/target, mob/living/user, click_params)` (`_onclick/item_attack.dm:49`). Для машин — `/obj/machinery/proc/component_attackby(obj/item/I, mob/user)` |
| Клик рукой | `attack_hand(mob/user, list/modifiers)` | `attack_hand(mob/user as mob, params)` (`_onclick/other_mobs.dm:30`) | `/atom/proc/attack_hand(mob/user)` (`_onclick/other_mobs.dm:72`), `/atom/attack_hand(mob/user)` (`game/atoms.dm:841`) |
| `examine` | `examine(mob/user)` | `/atom/proc/examine(mob/user, infix = "", suffix = "")` | `/atom/proc/examine(mob/user, distance, is_adjacent, infix = "", suffix = "")` (`game/atoms.dm:381`) |

Следствие: код, написанный по tgstation (`attackby`, `list/modifiers`, `COMSIG_ITEM_ATTACK_SELF`),
в Paradise и Baystation12 не будет вызываться. Перед тем как переопределять хук, найдите его
в коде той кодбазы, с которой работаете:

```bash
grep -rn --include=*.dm -E "^/atom[^ ]*proc/attack_by|proc/resolve_attackby" <codebase>/code
```

---

## 3. Сигналы и компоненты

| | tgstation | BeeStation | Paradise | Baystation12 |
|---|---|---|---|---|
| Сигналы `COMSIG_*` | 1510 define | 864 | 414 | **0** |
| `SEND_SIGNAL` / `RegisterSignal` | 1563 / 4742 | 1183 / 1983 | 534 / 986 | **0 / 0** |
| `AddComponent` | 1583 | 668 | 423 | **0** |
| Аналог | — | — | — | `/singleton/observ` (`code/datums/observation/observation.dm`): `register(event_source, listener, proc_call)`, `unregister`, `register_global`, `raise_event()`. Глобальные события — `GLOB.destroyed_event`, `GLOB.moved_event`, `GLOB.dir_set_event` и т. д. |

Если задача — «подписаться на перемещение объекта», то в tgstation это `RegisterSignal(src, COMSIG_MOVABLE_MOVED, ...)`,
а в Baystation12 — `GLOB.moved_event.register(...)` через observ-систему. Не смешивайте их.

---

## 4. Интерфейсы (UI)

| | tgstation | BeeStation | Paradise | Baystation12 |
|---|---|---|---|---|
| TGUI (`ui_interact`/`ui_data`/`ui_act`) | да (`modules/tgui`) | да | да (`/datum/proc/ui_act` и др., 237 определений `ui_act`) | **ноль упоминаний tgui** в `code/` |
| Старый UI | — | — | — | **NanoUI** (`datum/nanoui`, `datum/topic_state`, `ui_interact(mob/user, ui_key, datum/nanoui/ui, ...)`), ~685 упоминаний |

`docs/04-ss13-coding-standards.md` требует TGUI для новых UI игрока. Это правило для tgstation и BeeStation. В Baystation12 новые
UI — это NanoUI, потому что TGUI там не подключён. Перед созданием UI проверьте, что используется в кодбазе.

---

## 5. Частоты конструкций (из `docs/generated/*-idioms.md`)

| Конструкция | tgstation | BeeStation | Paradise | Baystation12 |
|---|---|---|---|---|
| `PROC_REF(` | 8875 | 4279 | 2716 | 826 |
| `to_chat(` | 9756 | 10288 | 11464 | 7415 |
| `span_*` | 20991 | 17312 | 1 | 0 |
| `qdel(` | 3524 | 3067 | 3000 | 1573 |
| `CHECK_TICK` | 246 | 229 | 130 | 90 |
| `GLOB.` | 6798 | 6100 | 6141 | 3426 |
| `istype(` | 6260 | 5405 | 5828 | 5170 |
| `ADD_TRAIT` | 2013 | 1060 | 843 | 0 |

Что это значит: `span_*` — хелперы оформления текста, их почти нет в Paradise (1) и совсем нет в Baystation12 (0).
`PROC_REF(` в Baystation12 встречается 826 раз против 8875 в tgstation; причину в этом файле не выясняли.

---

## 6. Что проверять перед переносом кода

1. Версия BYOND: в кодбазе есть `MIN_COMPILER_*` или `DM_VERSION`-проверка.
2. Хук, который вы переопределяете: `grep -rn "proc/<name>(" <codebase>/code`. Сверяйте базовое определение.
3. Сигнал или событие: `grep -rn "COMSIG_" <codebase>/code` или `grep -rn "_event" <codebase>/code`. Если `COMSIG` нет, используйте observ-систему.
4. UI: `grep -rln "tgui" <codebase>/code`. Если TGUI нет, используйте то, что есть (NanoUI в Baystation12).
5. Макросы из tgstation (`GLOB.`, `COOLDOWN_*`, `TRAIT_*`) могут не существовать. Проверьте `grep -rn "define NAME" <codebase>/code`.

Инструменты для проверки: `parser/analyze.py find-proc <codebase>/code <name>` даёт все определения
с учётом наследования; `grep -rn` подтверждает детали.
