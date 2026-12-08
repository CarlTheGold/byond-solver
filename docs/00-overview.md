# BYOND Engine Overview

## What is BYOND?

BYOND is a proprietary multiplayer game engine and programming environment created by Dan Gibson and Andrew Lincoln. It provides:

- **DM (Dream Maker)** — an object-oriented programming language
- **Dream Maker** — the compiler/IDE (`.dme` environment → `.dmb` bytecode)
- **Dream Daemon** — the server runtime
- **Dream Seeker** — the client (rendering + input)

BYOND is best known as the engine behind **Space Station 13 (SS13)**, one of the largest DM codebases in existence (~1M+ lines).

## Architecture: Client-Server

```
┌─────────────┐     TCP      ┌─────────────┐
│ Dream Seeker│ ◄──────────► │ Dream Daemon│
│  (client)   │   commands   │  (server)   │
│             │   updates    │             │
│ - renders   │              │ - runs DM   │
│ - sends input              │ - authoritative
│ - animations               │ - garbage collects
└─────────────┘              └─────────────┘
```

### Key principles

1. **Server is authoritative.** Clients only send input (commands, clicks). The server decides what happens. A client cannot move through a wall even if it wants to — the server validates every action.

2. **Server sends appearances, not state.** The server tells the client *what to draw* (appearances + locations). The client sorts and renders. Appearance changes trigger updates to watching clients.

3. **Viewport-based updates.** The server gathers atoms within the client's view range (plus a small buffer) and sends their appearances. The client requests new chunks as it moves.

4. **Client-side animation.** Gliding, icon state animations, and rendering details are handled client-side. The server doesn't know about them.

5. **Appearance IDs.** BYOND represents a full appearance (icon, overlays, color, transform, etc.) with a single ID. Once the client knows what an ID means, communicating changes is cheap.

### Client queries (server → client round-trips)

Some procs need client data (e.g., `winget()` for UI state, `input()` for player input). These work via:

1. Server sends a message (e.g., `WINGET_MSG`) with a prompt ID.
2. The current proc is **split** (duplicated) and put on a background queue. *(Внутренний протокол, в справке не описан; справка говорит только о том, что вызов спит до ответа — `sleep`, `input`, `call_ext` с `byond,await:`.)*
3. Client replies with the data + prompt ID.
4. Server finds the waiting proc, gives it the return value, and resumes it.

This is the same mechanism behind `sleep()`, `spawn()`, `shell()`, and `input()`.

## The Object Model

DM is object-oriented with **single inheritance**. Every type is a path from the root `/`:

```
/datum              ← root of all data objects
  /atom             ← mappable objects
    /area           ← regions (painted on map)
    /turf           ← single tiles
    /movable        ← things that can move
      /obj          ← objects (items, machinery)
      /mob          ← mobile objects (players, NPCs)
  /client           ← player connections (not a datum)
  /world            ← the world itself (not a datum)
  /list             ← dynamic arrays (not a datum)
  /savefile         ← serialization (not a datum)
```

### Type paths

Types are referenced by their full path: `/obj/machinery/apc`, `/mob/living/carbon/human`.

- `new /obj/machinery/apc(loc)` creates an instance.
- `istype(x, /obj/machinery)` checks inheritance.
- A child inherits all vars and procs from its parent.

### Special variables

| Var | Meaning |
|-----|---------|
| `src` | The object whose proc/verb is running (like `this`) |
| `usr` | The mob who triggered the action (the player) |
| `..()` | Calls the parent proc (super call) |
| `loc` | Current location (turf, obj, or null) |
| `contents` | List of objects contained by this object |
| `world` | The world object (global) |
| `client` | The client connected to a mob |

## Compilation

1. **`.dme`** (environment) — lists all `.dm` files to include.
2. **`.dm`** files — source code.
3. **`.dmb`** — compiled bytecode (what Dream Daemon runs).
4. **`.rsc`** — resource cache (icons, sounds downloaded by clients).

The compiler resolves inheritance, type-checks where possible, and generates bytecode. There is **no JIT** and **no ahead-of-time native compilation** — DM always runs through the BYOND VM.

## Concurrency Model

DM uses **cooperative multitasking**, not threads:

- `sleep(n)` — yields control for `n` deciseconds (1/10s). The proc resumes later.
- `spawn` — forks the current proc; both continue independently.
- `set background = 1` — процедура периодически засыпает, чтобы обрабатывались другие события (см. справку, раздел `background setting`). Вызывающий код не ждёт её иначе, чем обычно; вызываемые ею процедуры не становятся фоновыми. Переключения возможны только в точках цикла (`for`/`while`).

There is no preemption. A proc runs until it sleeps, spawns, or returns. This means:

- **No race conditions** in the traditional sense (no two procs run simultaneously).
- **But** — a proc that sleeps can have its state changed by other procs when it resumes. Always re-validate after `sleep()`.

## Garbage Collection

DM uses **reference counting**:

- When an object's refcount hits zero, it's deleted.
- **Circular references leak** — two objects pointing at each other will never be collected. Break cycles manually or use `del`.
- `world.contents` does NOT count as a reference (so `/mob` and `/obj` in the world can be GC'd).
- Objects with running/sleeping procs are referenced by `src` and won't be collected.
- Mobs with a non-empty `key` and objects with a non-empty `tag` are immortal.
- Turfs and areas are never garbage collected.
- `del obj` forcibly destroys an object and nulls all references to it.

## Networking

- **Protocol:** TCP, proprietary BYOND protocol.
- **Peer-to-peer:** Possible via `world.Export()` / `world.Import()` / `world.Topic()`, but not persistent connections. Used for things like cross-server high scores.
- **Security:** The server never trusts the client. All game logic runs server-side. Client-side savefiles can be tampered with (a known cheating vector).

## BYOND Versions

BYOND uses "5.0" as the major version with build numbers:

| Build | Year | Key changes |
|-------|------|-------------|
| 514 | ~2022 | Particle `fade_in`, compiler speedups |
| 515 | 2024 | **Pointers** (`&`/`*`), return types, `nameof()`, `__TYPE__`/`__PROC__`, `final`, Byondapi, threaded map sending |
| 516 | 2024–2026 | **Vectors**, **pixlocs**, **alists**, `<=>` operator, `for(k,v in list)`, `astype()`, `?.` operator, `sign()`, `lerp()`, WebView2 browser |

See `07-patches-and-versions.md` for full details on breaking changes.

## Alternative Implementations

- **OpenDream** — a C# reimplementation of the DM compiler/runtime built on RobustToolbox (the SS14 engine). Aims for BYOND compatibility so SS13 code can run outside BYOND. Still in development; покрытие неполное (см. `docs/09`).
- **SS14 (Space Station 14)** — a complete rewrite of SS13 in C# using RobustToolbox. Not DM-based.

## File Types

| Extension | Purpose |
|-----------|---------|
| `.dm` | DM source code |
| `.dme` | Environment (project) file — lists all `.dm` files |
| `.dmb` | Compiled bytecode |
| `.dmi` | Icon file (sprites, animations, directional states) |
| `.dmm` | Map file |
| `.rsc` | Resource cache (icons/sounds for client download) |
| `.sav` | Savefile |
