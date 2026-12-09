# 05. Common SS13 Patterns

Частые паттерны из кода tgstation master. Каждый пример взят из реального файла (путь указан)
или явно помечен как шаблон. Если вы пишете для другого форка, сверяйтесь с его кодом:
сигнатуры могут отличаться. Различия хуков и сигналов между кодбазами — `docs/10-codebase-differences.md`.
Шейдерные эффекты, фильтры и рендер-плейты — `docs/11-shaders-and-rendering.md`.

Правила стиля (табы, абсолютные пути, `var/static`, `PROC_REF` и т.д.) — в `docs/04-ss13-coding-standards.md`.

---

## 1. Определение объекта

```dm
/obj/machinery/example_machine
	name = "example machine"
	desc = "A machine that does things."
	icon = 'icons/obj/machines/example.dmi'
	icon_state = "off"
	density = TRUE
	var/charge = 0
	var/max_charge = 1000

/obj/machinery/example_machine/Initialize(mapload)
	. = ..()
	// setup that needs the atom to exist; list registration goes here

/obj/machinery/example_machine/Destroy(force)
	// undo everything Initialize/runtime added
	return ..()
```

Заметки:

- Пути типов в примерах полные и абсолютные. Так правило стиля `STYLE.md` («All BYOND paths must contain the full path») выполняется.
- Проверено: `/obj/machinery/Initialize(mapload)` делает `. = ..()` первой строкой и регистрирует машину в `SSmachines` (`game/machinery/_machinery.dm:174`).
- Проверено: `/obj/machinery/Destroy(force)` вызывает `SSmachines.unregister_machine(src)`, `end_processing()`, очищает компоненты и заканчивается `return ..()` (`game/machinery/_machinery.dm:225`).

## 2. Инициализация и удаление: реальный пример

Из `game/machinery/_machinery.dm`:

```dm
/obj/machinery/Initialize(mapload)
	. = ..()
	SSmachines.register_machine(src)
	if(ispath(circuit, /obj/item/circuitboard))
		circuit = new circuit(src)
	...

/obj/machinery/Destroy(force)
	SSmachines.unregister_machine(src)
	end_processing()
	clear_components()
	unset_static_power()
	...
	return ..()
```

Правила (из `STANDARDS.md`, «Prefer Initialize() over New()»):

- В `Initialize` вызывайте `. = ..()` первым. В `Destroy` — `return ..()` последним.
- Всё, что вы добавили в глобальные списки или подсистемы, убирайте в `Destroy`.
- Новые атомы: `Initialize`, а не `New`.
- Возвращаемое значение `Initialize` — init hint (`INITIALIZE_HINT_*`, `code/__DEFINES/subsystems.dm`). Значения 0/1/2 — tgstation и Paradise; в Baystation12 1/2/3 (`docs/10`).

## 3. Атака рукой, предметом, паттерн «родитель первый»

Сигнатуры из tgstation master (проверено):

| Proc | Сигнатура | Файл |
|------|-----------|------|
| `attack_hand` | `/atom/proc/attack_hand(mob/user, list/modifiers)` | `_onclick/other_mobs.dm` |
| `attack_paw` | `/atom/proc/attack_paw(mob/user, list/modifiers)` | `_onclick/other_mobs.dm` | Определён на `/atom`; подтипы переопределяют (например, `/obj/machinery/attack_paw`, `_machinery.dm:732`).
| `attackby` | `/atom/proc/attackby(obj/item/attacking_item, mob/user, list/modifiers, list/attack_modifiers)` | `_onclick/item_attack.dm` |
| `attack_self` (предмет) | `/obj/item/proc/attack_self(mob/user, modifiers)` | `_onclick/item_attack.dm:90` |

**attack_hand** — реальный пример, `game/machinery/doors/airlock.dm:883`:

```dm
/obj/machinery/door/airlock/attack_hand(mob/user, list/modifiers)
	. = ..()
	if(.)
		return
	if(!HAS_SILICON_ACCESS(user))
		...
```

**attackby** — реальный пример, `game/objects/items/puzzle_pieces.dm:377`:

```dm
/obj/machinery/puzzle/keycardpad/attackby(obj/item/attacking_item, mob/user, list/modifiers, list/attack_modifiers)
	. = ..()
	if(!istype(attacking_item, /obj/item/keycard) || used)
		return
	var/obj/item/keycard/key = attacking_item
	...
```

Правило: `. = ..()` в начале, и если родитель вернул `TRUE`, вы уже обработали событие.
Цепочка атак прерывается возвратом `TRUE` (или `COMPONENT_CANCEL_ATTACK_CHAIN` для сигналов).

**attack_self** — реальный пример, `_onclick/item_attack.dm:90`:

```dm
/obj/item/proc/attack_self(mob/user, modifiers)
	if(SEND_SIGNAL(src, COMSIG_ITEM_ATTACK_SELF, user) & COMPONENT_CANCEL_ATTACK_CHAIN)
		return TRUE
	interact(user)
```

## 4. Examine: возвращаемый список

Сигнатура: `/atom/proc/examine(mob/user)`. Возвращает список строк. Добавляйте через `. +=`, а родителя вызывайте первым.

Реальный пример, `modules/power/apc/apc_main.dm:344`:

```dm
/obj/machinery/power/apc/examine(mob/user)
	. = ..()
	if(machine_stat & BROKEN)
		if(opened != APC_COVER_REMOVED)
			. += "The cover is broken and can probably be <i>pried</i> off with enough force."
			return
		...
```

Заметка: `span_*` макросы (`span_notice`, `span_danger`) оформляют текст (`docs/03-ss13-architecture.md`, раздел 7). Сообщение, которое выводит `examine`, попадает в список как строка.
Для дополнения examine без наследования используйте сигнал `COMSIG_ATOM_EXAMINE` (`docs/03-ss13-architecture.md`, раздел 5).

## 5. UI (TGUI)

Реальный пример, `game/machinery/PDApainter.dm`, и `game/machinery/bank_machine.dm`:

```dm
/obj/machinery/pdapainter/ui_interact(mob/user, datum/tgui/ui)
	ui = SStgui.try_update_ui(user, src, ui)
	if(!ui)
		ui = new(user, src, "PaintingMachine", name)
		ui.open()

/obj/machinery/pdapainter/ui_data(mob/user)
	var/data = list()
	if(stored_pda)
		data["hasPDA"] = TRUE
		data["pdaName"] = stored_pda.name
	else
		data["hasPDA"] = FALSE
		data["pdaName"] = null
	return data

/obj/machinery/computer/bank_machine/ui_act(action, params, datum/tgui/ui)
	. = ..()
	if(.)
		return
	switch(action)
		if("siphon")
			...
			. = TRUE
```

Правила:

- Открытие: `SStgui.try_update_ui(user, src, ui)`, потом `new(user, src, "Имя интерфейса", заголовок)` и `ui.open()`.
- Данные: `ui_data` (динамические), `ui_static_data` (редкие, клиент кеширует).
- Действия: `ui_act(action, params, datum/tgui/ui, datum/ui_state/state)` возвращает `TRUE`, если обработано.
- `SSmicromanagement.open_ui(...)` в этом коде **не существует**.
- Состояние доступа: `ui_state(mob/user)` возвращает `GLOB.default_state` по умолчанию. Другие состояния: `code/modules/tgui/states.dm`.

Полное описание: `docs/external/tgstation-guides/tgui/tutorial-and-examples.md`.

## 6. Компоненты

Проверено: `AddComponent(/datum/component/x, args...)` добавляет компонент к `src`. Компонент определяет `Initialize(...)` и `Destroy(force = FALSE)`
(`datums/components/_component.dm:68`, `:77`).

```dm
/obj/item/example/Initialize(mapload)
	. = ..()
	AddComponent(/datum/component/acid, 10)
```

Компонент сам подписывается на сигналы родителя через `RegisterSignal(parent, ...)` и снимает подписку в `Destroy`.
Пример в `datums/components/acid.dm`: `RegisterSignal(parent, COMSIG_ATOM_EXAMINE, PROC_REF(on_examine))` и обработчик с `SIGNAL_HANDLER`.

## 7. Сигналы

Шаблон (проверено по `datums/components/acid.dm` и `STANDARDS.md`):

```dm
/obj/machinery/example/Initialize(mapload)
	. = ..()
	RegisterSignal(src, COMSIG_ATOM_EXAMINE, PROC_REF(on_examined))

/obj/machinery/example/Destroy(force)
	UnregisterSignal(src, COMSIG_ATOM_EXAMINE)
	return ..()

/obj/machinery/example/proc/on_examined(atom/source, mob/user, list/examine_list)
	SIGNAL_HANDLER
	examine_list += span_notice("Пример: сигнал обработан.")
```

Отправка: `SEND_SIGNAL(src, COMSIG_ITEM_ATTACK_SELF, user)`. Возвращённое значение — битовая маска.

## 8. Таймеры и асинхронность

Реальные примеры: `game/atom/atom_act.dm:149`, `game/machinery/ai_slipper.dm:54`:

```dm
addtimer(CALLBACK(src, PROC_REF(hitby_react), hitting_atom), 0.2 SECONDS)
addtimer(CALLBACK(src, PROC_REF(power_change)), cooldown_time)
```

- `CALLBACK(object, PROC_REF(name), args...)` создаёт `/datum/callback`.
- `SECONDS` — макрос `*10` (`code/__DEFINES/time.dm:69`): `5 SECONDS` — это 50 децисекунд.
- Флаги `addtimer`: `TIMER_UNIQUE`, `TIMER_OVERRIDE`, `TIMER_STOPPABLE`, `TIMER_DELETE_ME` (`code/__DEFINES/subsystems.dm`).

## 9. Списки, lazy-списки, глобальные списки

```dm
// lazy: список создаётся при первом использовании и обнуляется, когда пуст
var/list/embedded_objects
LAZYADD(embedded_objects, I)
LAZYREMOVE(embedded_objects, I)

// глобальные: объявление и регистрация
GLOBAL_LIST_EMPTY(example_machines)

/obj/machinery/example/Initialize(mapload)
	. = ..()
	GLOB.example_machines += src

/obj/machinery/example/Destroy(force)
	GLOB.example_machines -= src
	return ..()
```

Макросы: `LAZYINITLIST`, `LAZYADD`, `LAZYREMOVE`, `LAZYSET` (`code/__HELPERS/_lists.dm`).
Проверено на строках 52, 62, 64 этого файла.

## 10. Итерация по спискам

```dm
for(var/obj/machinery/machine as anything in GLOB.example_machines)
	machine.example_tick()
```

- `as anything` пропускает неявную проверку типа (`STANDARDS.md`, «Avoid unnecessary type checks»). В tgstation так написано 4117 раз.
- Для ассоциативных списков: `for(var/key in list)` и `list[key]`.
- Для длинных циклов: `if(MC_TICK_CHECK) return` внутри `fire()`.

## 11. Ошибки и отладка

- `CRASH("msg")` — runtime-ошибка. Для рабочего режима с продолжением: `. = <значение>` до `CRASH`.
- `stack_trace(message)` — трасса без остановки proc.
- `to_chat(user, span_warning("..."))` — сообщение игроку (`modules/tgchat/to_chat.dm:52`).
- Для harddel-поиска см. `docs/06-troubleshooting.md`.

## 12. Проверки типов и null

```dm
if(!thing)            // общий null-check
	return
if(!istype(thing, /obj/item))  // вариант istype
	return
var/obj/item/I = thing // явное приведение
```

Не используйте `:` для доступа к переменным, чтобы обойти тип (`STANDARDS.md`, «Dont override type safety checks»).

## 13. Константы

Проверено по коду tgstation master:

```dm
// time (code/__DEFINES/time.dm)
#define SECONDS *10      // use as: 5 SECONDS  (=50 deciseconds)
#define MINUTES SECONDS*60
#define HOURS MINUTES*60
// DECISECONDS *1 (code/__DEFINES/time.dm:67)

// direction (BYOND built-ins NORTH..DOWN; tgstation adds helpers in code/__DEFINES/directional.dm)
// NORTH 1, SOUTH 2, EAST 4, WEST 8, UP 16, DOWN 32 (BYOND built-in values)
#define REVERSE_DIR(dir) ( ((dir & 85) << 1) | ((dir & 170) >> 1) )  // directional.dm:29
#define ISDIAGONALDIR(d) (d&(d-1))                                      // directional.dm

// lists of directions (code/_globalvars/lists/mapping.dm)
GLOB.cardinals   // cardinal directions list
GLOB.alldirs     // all 8 directions list

// damage types (code/__DEFINES/combat.dm:7)
#define BRUTE "brute"
#define BURN "burn"
#define TOX "toxin"        // note: value is "toxin"
#define OXY "oxygen"       // note: value is "oxygen"
#define STAMINA "stamina"

// body zones (code/__DEFINES/...)
#define BODY_ZONE_HEAD "head"
#define BODY_ZONE_CHEST "chest"
#define BODY_ZONE_L_ARM "l_arm"
#define BODY_ZONE_R_ARM "r_arm"
#define BODY_ZONE_L_LEG "l_leg"
#define BODY_ZONE_R_LEG "r_leg"
```

Не полагайтесь на числа: всегда используйте макросы из кода. Значения ниже в старой версии этого файла были неверны и удалены:

- `#define SECONDS 10` — неверно. `SECONDS` это `*10` для умножения.
- `#define CARDINAL_DIRS 15`, `#define ALL_DIRS 15`, `#define TURN_RIGHT/LEFT` — в tgstation этих макросов нет. Используйте `GLOB.cardinals` и `GLOB.alldirs`.
- `#define CLONE "clone"` — в проверенном дереве такого макроса нет.
- `#define TOX "tox"`, `#define OXY "oxy"` — неверно, значения `"toxin"` и `"oxygen"`.

## 14. Что не сделано в этом файле

Паттерны для экономики, химии, атмосферы, мобов и антагонистов описаны в `docs/03-ss13-architecture.md` (разделы 10, 9) и в коде (`modules/reagents/`, `modules/antagonists/`, `modules/mob/`).
Если нужен конкретный паттерн, найдите его: `python3 parser/analyze.py grep-body <code_dir> "<regex>"`, а также `docs/generated/tgstation-idioms.md`.
