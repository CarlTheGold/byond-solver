# SS13 Architecture (verified against /tg/station master)

> **Verification status.** Everything in this file was checked against the
> `tgstation/tgstation` source tree (commit recorded in `docs/generated/`). Names,
> signatures and counts come from that source. The mined reports in `docs/generated/`
> are the complete, machine-produced versions of the tables below.
> Other forks (BeeStation, Paradise, Baystation...) use the same skeleton but
> differ in details. Always grep the codebase you are working in.

## 1. Code layout (tgstation)

Top-level folders under `code/` (verified):

| Path | What is in it |
|------|---------------|
| `code/__DEFINES/` | All `#define`s: `COMSIG_*` signals (`dcs/signals/`), subsystem flags, `TRAIT_*`, `span_*`... (about 20k defines) |
| `code/__HELPERS/` | Helper procs and macros: `_lists.dm` (LAZY* macros), `_helpers.dm`, `mobs.dm`... |
| `code/_globalvars/` | Global variables and `GLOBAL_*` declarations |
| `code/_onclick/` | Click chain: `item_attack.dm` (`attackby`), `other_mobs.dm` (`attack_hand`, `attack_paw`) |
| `code/controllers/` | Master controller (`master.dm`), subsystem base (`subsystem.dm`), subsystems in `subsystem/` |
| `code/datums/` | Non-atom datums: `components/`, `actions/`, `status_effects/`, `ai/`, `screentips/`... |
| `code/game/` | Core game types: `atom/`, `atoms_movable.dm`, `turfs/`, `area/`, `objects/`, `machinery/` |
| `code/modules/` | Feature modules (`antagonists/`, `clothing/`, `mob/`, `tgchat/`, `tgui/`, `unit_tests/`...) |
| `code/world.dm` | `/world` setup |

Module folder names (`code/modules/`) are a good way to find a system:
`modules/tgui`, `modules/tgchat`, `modules/unit_tests`, `modules/antagonists`, `modules/mob`, ...

## 2. Object hierarchy (declared + built-in)

BYOND built-in chain: `/datum` → `/atom` → `/atom/movable` → `/obj` | `/mob`; `/turf` and `/area` directly under `/atom`.

Main SS13 branches (verified paths from the source):

```
/datum
  /datum/component            # composable behavior attached to a parent (AddComponent)
  /datum/action               # buttons granted to mobs
  /datum/status_effect        # timed effects on mobs
  /datum/reagent              # chemistry
  /datum/antagonist           # antag roles
  /datum/controller/subsystem # subsystem base (SUBSYSTEM_DEF)
  /datum/gas_mixture          # atmos gas
  /atom
    /area
    /turf                     # /turf/open, /turf/closed, ...
    /atom/movable
      /obj                    # /obj/item, /obj/machinery, /obj/structure, ...
      /mob                    # /mob/living, /mob/living/carbon/human, /mob/dead, ...
```

Exact trees are large. Use the tools instead of memorising them:

```bash
python3 parser/analyze.py subtypes ~/.cache/ss13/tgstation__tgstation__master/code /obj/machinery --direct
python3 parser/analyze.py resolve  ~/.cache/ss13/tgstation__tgstation__master/code /obj/item/clothing/head/helmet attack_hand
```

## 3. Subsystems and the Master Controller

Subsystems are declared with the `SUBSYSTEM_DEF` macro. The macro creates a global named `SS<name>`.
Other macros use the same mechanism: `PROCESSING_SUBSYSTEM_DEF`, `MOVEMENT_SUBSYSTEM_DEF`,
`TIMER_SUBSYSTEM_DEF`, `FLUID_SUBSYSTEM_DEF` (see `code/__DEFINES/MC.dm`).

```dm
// code/controllers/subsystem/example.dm (illustrative; mirrors real subsystem files)
SUBSYSTEM_DEF(example)
	name = "Example"
	wait = 2 SECONDS              // fire interval (default 20 deciseconds)
	priority = FIRE_PRIORITY_DEFAULT
	ss_flags = SS_NO_INIT         // real variable name is ss_flags

/datum/controller/subsystem/example/fire(resumed = FALSE)
	// one tick of work; yield with CHECK_TICK inside long loops
	for(var/obj/machinery/machine as anything in GLOB.example_machines)
		machine.example_tick()
		if(MC_TICK_CHECK)
			return
```

Facts from `code/controllers/subsystem.dm` (verified):

- `/datum/controller/subsystem/proc/fire(resumed = FALSE)` is the work proc. A subsystem that does no per-tick work must set `ss_flags |= SS_NO_FIRE` (the base `fire()` calls `CRASH` otherwise).
- Other base procs: `PreInit()`, `ignite(resumed = FALSE)`, `update_nextfire()`, `enqueue()`, `dequeue()`, `pause()`, `postpone(cycles = 1)`, `OnConfigLoad()`.
- Default `wait` is `20` (deciseconds), default `priority` is `FIRE_PRIORITY_DEFAULT`, default `ss_flags` is `NONE`.
- Processing subsystems (`PROCESSING_SUBSYSTEM_DEF`) run `process()` on every registered datum.

The full list of 141 `SUBSYSTEM_DEF` blocks, with flags, wait, priority and location, is in
`docs/generated/tgstation-subsystems.md`.

## 4. Components

Components add behavior to a parent without subclassing:

```dm
/obj/item/example/Initialize(mapload)
	. = ..()
	AddComponent(/datum/component/example_behavior, 10)
```

Facts (verified): `AddComponent()` is called on the parent; `/datum/component/proc/Initialize(...)` receives the
extra arguments; `/datum/component/Destroy(force = FALSE)` cleans up. Components can return
`COMPONENT_INCOMPATIBLE` (`code/__DEFINES/dcs/declarations.dm`) when they cannot coexist. Browse `code/datums/components/` for examples (`_component.dm` is the base).

## 5. Signals (COMSIG)

Real handler example (`datums/components/acid.dm`): `/datum/component/acid/proc/on_examine(atom/source, mob/user, list/examine_list)` starts with `SIGNAL_HANDLER` and does `examine_list += span_danger(...)`.

Signals are the main decoupling mechanism. Verified current form:

```dm
/obj/machinery/example/Initialize(mapload)
	. = ..()
	RegisterSignal(src, COMSIG_ATOM_EXAMINE, PROC_REF(on_examined))

/obj/machinery/example/Destroy(force)
	UnregisterSignal(src, COMSIG_ATOM_EXAMINE)
	return ..()

/obj/machinery/example/proc/on_examined(atom/source, mob/user, list/examine_list)
	SIGNAL_HANDLER
	examine_list += span_notice("A signal handler ran.")
```

- Register with `PROC_REF(proc_name)`. The old `.proc/name` form is legacy (2 occurrences in tgstation, not used for new code).
- Send with `SEND_SIGNAL(src, COMSIG_X, args...)`. The result is a bitfield; return values such as `COMPONENT_CANCEL_ATTACK_CHAIN` stop the default behavior.
- `SIGNAL_HANDLER` marks handlers that must not sleep.
- Macros and definitions: `code/__DEFINES/dcs/helpers.dm`, `code/__DEFINES/dcs/signals/`.

About 1510 `COMSIG_*` defines exist. Each one, with how often it is sent and registered, is in
`docs/generated/tgstation-signals.md`.

## 6. Interaction chain (verified signatures)

These are the procs that player input reaches. Signatures are from tgstation master; they change between versions, so re-check them when porting code.

| Proc | Signature (tgstation master) | Defined in |
|------|------------------------------|-----------|
| `attack_hand` | `/atom/proc/attack_hand(mob/user, list/modifiers)` | `code/_onclick/other_mobs.dm` |
| `attack_hand_secondary` | `/atom/proc/attack_hand_secondary(mob/user, list/modifiers)` | `code/_onclick/other_mobs.dm` |
| `attack_paw` | `/atom/proc/attack_paw(mob/user, list/modifiers)` | `code/_onclick/other_mobs.dm` | Определён на `/atom`; подтипы переопределяют (например, `/obj/machinery/attack_paw`, `_machinery.dm:732`).
| `attackby` | `/atom/proc/attackby(obj/item/attacking_item, mob/user, list/modifiers, list/attack_modifiers)` | `code/_onclick/item_attack.dm` |
| `attackby_secondary` | `/atom/proc/attackby_secondary(obj/item/weapon, mob/user, list/modifiers, list/attack_modifiers)` | `code/_onclick/item_attack.dm` |
| `attack_self` | `/obj/item/proc/attack_self(mob/user, modifiers)` | `code/_onclick/item_attack.dm` |
| `examine` | `/atom/proc/examine(mob/user)` returns a list; append with `. += ...` | `code/game/atom/atom_examine.dm` |
| `ex_act` | `/atom/proc/ex_act(severity, target)` | `code/game/atom/atom_act.dm` |
| `emp_act` | defined on `/atom` and subtypes | `code/game/atom/atom_act.dm` |
| `Initialize` | `/atom/proc/Initialize(mapload, ...)` | `code/game/atom/atoms_initializing_EXPENSIVE.dm` |
| `Destroy` | `/obj/machinery/Destroy(force)` (also `/datum/component/Destroy(force = FALSE)`) | many |

Return conventions seen in the code:

- `examine(mob/user)` starts with `. = list()` or `. = ..()` and appends strings.
- `Initialize` returns an init hint: `INITIALIZE_HINT_NORMAL` (0), `INITIALIZE_HINT_LATELOAD` (1), `INITIALIZE_HINT_QDEL` (2) (`code/__DEFINES/subsystems.dm`). В Baystation12 значения 1/2/3 (`__defines/__initialization.dm`), см. `docs/10`.
- `Destroy` may return `QDEL_HINT_*` values such as `QDEL_HINT_LETMELIVE` (1) (`code/__DEFINES/qdel.dm`).
- `SHOULD_CALL_PARENT(TRUE)` is a SpacemanDMM annotation for the linter. It does not change behavior.

## 7. TGUI (web UI)

TGUI is the standard UI system. The verified pattern on `/obj/machinery` subtypes:

```dm
/obj/machinery/example/ui_interact(mob/user, datum/tgui/ui)
	ui = SStgui.try_update_ui(user, src, ui)
	if(!ui)
		ui = new(user, src, "ExampleConsole")  // second arg is the host, third is the UI name
		ui.open()

/obj/machinery/example/ui_data(mob/user)
	var/list/data = list()
	data["charge"] = charge
	return data

/obj/machinery/example/ui_static_data(mob/user)
	var/list/data = list()
	data["max_charge"] = max_charge  // rarely changes; cached by the client
	return data

/obj/machinery/example/ui_act(action, list/params, datum/tgui/ui, datum/ui_state/state)
	. = ..()
	if(.)
		return
	switch(action)
		if("toggle")
			toggle_power()
			return TRUE
```

Verified base definitions (`code/modules/tgui/external.dm`):

- `/datum/proc/ui_interact(mob/user, datum/tgui/ui)`
- `/datum/proc/ui_data(mob/user)` and `/datum/proc/ui_static_data(mob/user)`
- `/datum/proc/ui_act(action, list/params, datum/tgui/ui, datum/ui_state/state)`
- `/datum/proc/ui_state(mob/user)` returns `GLOB.default_state`
- `/datum/proc/ui_status(mob/user, datum/ui_state/state)` (in `modules/tgui/states.dm`)
- `/datum/proc/ui_assets(mob/user)` and `/datum/proc/ui_host(mob/user)`

Wrong from older notes: `SSmicromanagement.open_ui(...)` does not exist in this tree. The subsystem is `SStgui`.

## 8. Timers, async and deferred calls

```dm
addtimer(CALLBACK(src, PROC_REF(finish_cycle), user), 5 SECONDS, TIMER_UNIQUE | TIMER_STOPPABLE)
INVOKE_ASYNC(src, PROC_REF(slow_work), arg1)   // run a proc without blocking this one
```

- `addtimer(callback, wait, flags)` is used about 1600 times in tgstation. Flags include `TIMER_UNIQUE`, `TIMER_OVERRIDE`, `TIMER_STOPPABLE`, `TIMER_DELETE_ME`.
- `CALLBACK(object, proc_ref, args...)` builds the callback (`#define CALLBACK new /datum/callback`).
- `INVOKE_ASYNC(owner, proc_path, args...)` is defined in `code/__DEFINES/callbacks.dm`.
- `CHECK_TICK` yields when the tick is over budget (`code/__DEFINES/_tick.dm`).

## 9. Global lists and subsystem access

```dm
GLOBAL_LIST_EMPTY(example_machines)       // expands to GLOBAL_LIST_INIT(x, list())
GLOBAL_VAR_INIT(round_id, "")

/obj/machinery/example/Initialize(mapload)
	. = ..()
	GLOB.example_machines += src

/obj/machinery/example/Destroy(force)
	GLOB.example_machines -= src
	return ..()
```

- `GLOB.` is the namespace for globals (6798 uses in tgstation). Top members by use: `cardinals`, `player_list`, `alldirs`, `clients`, `admins`, `areas`, `alive_mob_list`, `dead_mob_list`, `mob_list` (see `docs/generated/tgstation-idioms.md`).
- Subsystem globals are used directly: `SSshuttle`, `SStgui`, `SSmapping`, `SSticker`, `SSjob`, `SSmachines`, `SSair` (most used list in the same file).
- LAZY macros (`LAZYADD`, `LAZYREMOVE`, `LAZYSET`, `LAZYINITLIST` in `code/__HELPERS/_lists.dm`) keep `null` instead of empty lists. Used about 730 times.

## 10. Atmospherics, power, chemistry (brief)

- Atmos: `/datum/gas_mixture` holds gases; turfs hold air; pipes and machines are `/obj/machinery/atmospherics/...`; processed by `SSair`.
- Power: `/obj/machinery/power/...` network; processed by `SSmachines`/power subsystems.
- Chemistry: `/datum/reagent` subtypes define effects; `/datum/chemical_reaction` subtypes define recipes (for example `code/modules/food_and_drinks/recipes/`). Reagent lists are in `code/_globalvars/lists/reagents.dm`.

For exact names, use `grep -rn "proc/" code/game/atoms/...` or `parser/analyze.py find-proc`.

## 11. Mapping

Maps are `.dmm` files; the tgstation build loads map templates via `SSmapping`. Map editing tools: StrongDMM and SpacemanDMM (see `docs/09-codebase-index.md`).
