# DM Language Reference

DM (Dream Maker) is an object-oriented, dynamically-typed language with indentation-based block structure (like Python). This document covers the language as used in SS13 (BYOND 515/516).

## Syntax Basics

### Indentation

Blocks are defined by **tabs** (never spaces). A block starts after a line that ends with a colon-like construct (proc definition, `if`, `for`, etc.) and continues with indented lines.

```dm
/obj/machinery/apc
	var/charge = 100
	proc/process()
		if(charge > 0)
			charge -= 1
			return TRUE
		return FALSE
```

### Comments

```dm
// Single-line comment
/* Multi-line comment
   (can be nested) */
```

### Statements

- Semicolons are optional and generally **not used** in SS13.
- Each statement on its own line.
- No braces `{}` — indentation defines blocks.

### Equivalent forms

These are all identical:

```dm
/obj
	var/i1
	var/i2

/obj/var/i1
/obj/var/i2

/obj
	var
		i1
		i2
```

**SS13 convention:** Use the first form (`/obj/var/i1`) for searchability.

## Data Types

DM is dynamically typed. A variable can hold any type. You can optionally declare a type for compile-time checking.

### Primitive types

| Type | Description | Example |
|------|-------------|---------|
| `num` | Number (float, but often used as int) | `42`, `3.14` |
| `text` | String | `"hello"` |
| `null` | Absence of value | `null` |
| `list` | Dynamic array (see below) | `list(1, 2, 3)` |
| `alist` | Associative-only list (516+) | `alist("a" = 1)` |
| `vector` | 2D/3D number vector (516+) | `vector(1, 2, 3)` |
| `pixloc` | Turf + pixel offsets (516+) | `pixloc(turf, 5, 3)` |
| `matrix` | 2D number matrix | `matrix()` |
| `icon` | Icon data | `icon('file.dmi')` |
| `sound` | Sound data | `sound('file.ogg')` |
| `file` | File reference | `file('data.txt')` |
| `savefile` | Serialization | `savefile("data.sav")` |
| `filter` | Image filter | `filter(type="blur")` |
| `particle` | Particle system | `particle(...)` |
| `generator` | Procedural generator | `generator(...)` |
| `callee` | Proc reference (516+) | `caller`, `callee` |

### Object types

Any `/datum` descendant. Referenced by type path: `/obj/item`, `/mob/living`.

### Type declarations

```dm
var/x = 5                    // untyped
var/num/x = 5                // typed as num
var/obj/item/weapon/sword    // typed as specific object
var/list/items               // typed as list
var/list/obj/items           // list of objs (SS13 convention)
```

Type declarations enable compile-time checking. Accessing `.x` on a `/mob` var works; on an untyped var it's a compile error.

## Variables

### Declaration

```dm
var/i                    // declared, value is null
var/i = 5                // declared with value
var/i = 5, j = 10        // multiple on one line (rare in SS13)
```

### Scope

- **Global vars** — declared at top level (outside any object) and visible everywhere. In SS13 they are wrapped in macros: `GLOBAL_VAR_INIT(name, value)` / `GLOBAL_VAR(name)` and accessed as `GLOB.name` (tgstation, see `docs/04-ss13-coding-standards.md`).
- **Type-shared vars (`var/global/...`, `var/static/...`)** — a var inside a type that exists once for all instances of that type. Not a global scope. Within a type, `static` is preferred (tgstation STYLE.md).
- **Object vars** — declared inside an object definition. Accessed via `src.var` or just `var` within the object's procs.
- **Local vars** — declared inside a proc. `var/x = 5` or just `x = 5` (implicit).

### Constants

Use `#define` for constants in SS13 code. `var/const/name = value` also exists in DM (DMByExample) and makes a compile-time constant, but SS13 style uses `#define`:

```dm
#define MAX_HEALTH 100
#define STATE_OFF 0
#define STATE_ON 1
```

### Special variables

| Var | Meaning |
|-----|---------|
| `src` | Current object (the one whose proc is running) |
| `usr` | The mob who triggered this (player) |
| `args` | Arguments passed to the proc (in `..()` calls) |
| `caller` | Reference to the calling proc (516+) |
| `callee` | Reference to the current proc (516+); поля `file`/`line` доступны при `DEBUG` (см. `docs/12`) |

## Operators

### Arithmetic

| Op | Meaning | Notes |
|----|---------|-------|
| `+` | Add / concatenate | `"a" + "b"` = `"ab"` |
| `-` | Subtract | |
| `*` | Multiply | |
| `/` | Divide | Always float division |
| `%` | Modulo | Integer modulo |
| `%%` | Non-integer modulo (515+) | `A %% B = B * fract(A/B)`; A может быть вектором или pixloc |
| `**` | Exponentiation | |
| `++` | Increment | `x++` or `++x` |
| `--` | Decrement | |
| `-x` | Negate | |

### Comparison

| Op | Meaning |
|----|---------|
| `==` | Equal (considers associated values for lists in 516) |
| `!=` | Not equal |
| `<`, `>`, `<=`, `>=` | Less/greater |
| `<=>` | Three-way comparison: 1 if >, -1 if <, 0 if equal (516+). If an operand is NaN the result is 0 (справка называет это неоднозначным; см. `docs/12`) |
| `~=` | Approximate equal (for floats) |
| `in` | Membership test: `x in list` |

### Logical

| Op | Meaning |
|----|---------|
| `&&` | AND |
| `\|\|` | OR |
| `!` | NOT |
| `?:` | Ternary: `cond ? a : b` |

### Assignment

| Op | Meaning |
|----|---------|
| `=` | Assign |
| `+=`, `-=`, `*=`, `/=`, `%=` | Compound assign |
| `%%=` | Non-integer modulo assign (515+) |

### Other

| Op | Meaning |
|----|---------|
| `:` | Runtime type cast / var access bypass: `x:var` (avoid in SS13, use proper casting) |
| `?.` | Safe navigation (516+): `x?.var` returns null if x is null |
| `as` | Type cast: `x as /mob` |
| `<<` | Output: `mob << "text"` sends text to mob |
| `>>` | Input: `x >> "prompt"` |
| `&` | Pointer creation (515+): `&x` |
| `*` | Pointer dereference (515+): `*ptr` |
| `::` | Scope operator (515+): `::A` = `global.A`; `A::B` — static var или начальное значение var (`initial(A:B)`); `A::B()` — ссылка на proc типа `A` (A — константный тип); `parent_type::var` в объявлении. Справка BYOND, info 59 |

### String interpolation

Square brackets embed values in strings:

```dm
world << "Health: [src.health]"
world << "[usr] attacks [src] with [W]"
```

## Control Flow

### If statements

```dm
if(condition)
	// do something
else if(other)
	// do something else
else
	// default
```

### Switch

```dm
switch(state)
	if(STATE_OFF)
		// off
	if(STATE_ON)
		// on
```

### Loops

```dm
// While
while(condition)
	// loop

// Do-while
do
	// loop
while(condition)

// For (counted)
for(var/i = 1, i <= 10, i++)
	// loop

// For (iterate list)
for(var/obj/item in src.contents)
	// loop

// For (key, value in associative list) — 516+
for(var/k, var/v in mylist)
	// loop

// For (range) — optimized
for(var/turf in range(5, src))
	// loop

// For (view/block/hearers) — optimized
for(var/mob in view(5, src))
	// loop
```

### Break/Continue

```dm
for(var/i in list)
	if(i == 5)
		break       // exit loop
	if(i == 3)
		continue    // skip to next iteration
```

## Procs (Functions/Methods)

### Definition

```dm
/obj/machinery/apc/proc/process()
	// body
	return TRUE

// With typed parameters
/obj/machinery/apc/proc/attackby(obj/item/W, mob/user)
	// body

// With default values
/obj/machinery/apc/proc/update_icon(state = "on")
	// body

// With variadic args
/obj/machinery/apc/proc/log(...args)
	// body
```

### Calling

```dm
src.process()           // call on self
obj.process()           // call on another object
..()                    // call parent proc (super)
..(args)                // call parent with args
```

### Return

```dm
return          // return null
return value    // return a value
return ..()     // return parent's return value
```

### Return types (515+)

```dm
/obj/proc/get_name() as text
	return name
```

### Special proc modifiers

```dm
proc/myproc()           // normal proc
verb/myverb()           // player-accessible command
verb/myverb() as /obj   // verb with "as" for verb panel placement
```

### `set` statements

```dm
proc/myproc()
	set waitfor = FALSE   // don't block the caller
	set category = "Admin" // verb category
	set name = "Do Thing"  // verb display name
	set src in view(1)     // verb source filter
```

## Verbs

Verbs are procs that players can invoke directly. They appear in the verb panel or as clickable actions.

```dm
/mob/verb/smile()
	world << "[usr] grins."

// Verb with parameters (player input)
verb/say(msg as text)
	world << "[usr] says, [msg]"
```

## Objects

### Definition

```dm
/obj/machinery/apc
	name = "APC"
	icon = 'apc.dmi'
	icon_state = "off"
	density = TRUE
	var/charge = 100
	var/state = STATE_OFF

	proc/New()
		..()
		// initialization

	proc/process()
		// tick logic
```

### Inheritance

```dm
/obj/machinery/apc
	// base APC

/obj/machinery/apc/high_capacity
	// inherits everything, overrides what it needs
	charge = 200
```

### Creating instances

```dm
var/obj/machinery/apc/A = new /obj/machinery/apc(loc)
// or with additional args
var/obj/machinery/apc/A = new /obj/machinery/apc(loc, extra_arg)
```

### Type checking

```dm
if(istype(x, /obj/machinery))
	// x is a machinery or subclass

// astype() returns the object or null (516+)
var/obj/machinery/m = astype(x, /obj/machinery)
if(m)
	// safe to use m as machinery
```

### Safe navigation (516+)

```dm
// Instead of: if(x) x.do_thing()
x?.do_thing()

// Instead of: if(x) return x.name
return x?.name
```

## Lists

```dm
var/list/items = list()              // empty list
var/list/items = list(1, 2, 3)      // with values
var/list/items = list("a" = 1)      // associative

// Access
items[1]          // first item (1-indexed)
items["key"]      // associative access
items.len         // length
items += item     // add
items -= item     // remove
items *= 2        // duplicate

// Common procs
items.Add(item)       // add (returns index)
items.Remove(item)    // remove
items.Cut()           // clear
items.Find(item)      // find index
items.Copy()          // copy list
items.Join(", ")      // join to text
items.Split(", ")     // split text to list
items.Sort()          // sort
items.Shuffle()       // randomize
items.Pick()          // random item
items.RemoveAll(item) // remove all copies (515+)
```

### Alists (516+)

Associative-only lists. More performant when indexed access isn't needed. Keys can be numbers. No duplicate keys.

```dm
var/alist/data = alist("name" = "test", "value" = 42)
```

## Preprocessor

```dm
#define MAX_HEALTH 100          // macro
#undef MAX_HEALTH               // undefine
#ifdef DEBUG                    // conditional
#endif
#ifndef DEBUG                   // if not defined
#endif
#if defined(DEBUG)              // expression
#endif
#include "file.dm"              // include file
#pragma warning disable: 1234   // suppress warning (515+)
#pragma multiple                // allow multiple inclusion (515+)
```

### Pseudomacros (515+)

| Macro | Meaning |
|-------|---------|
| `__TYPE__` | Current type path |
| `__PROC__` | Reference to current proc |
| `__IMPLIED_TYPE__` | Type inferred from context |
| `__FILE__` | Current file |
| `__LINE__` | Current line number |

## Pointers (515+)

```dm
var/x = 5
var/ptr = &x    // create pointer
*ptr = 10       // dereference and assign (x is now 10)
```

Pointers can target proc-local vars, allowing a sleeping proc's values to be modified.

## Vectors and Pixlocs (516+)

```dm
var/v = vector(1, 2, 3)        // 3D vector
var/v = vector(1, 2)           // 2D vector

var/p = pixloc(turf, 5, 3)     // turf + pixel offsets
var/p = pixloc(10, 20, 1)      // x, y, z

// Vectors and pixlocs can be used as Move() locations
mob.Move(pixloc)
```

## Output

```dm
// Send text to a mob
mob << "Hello"
mob << "<b>Bold</b>"

// Send to all mobs
world << "Server message"

// Send to a client
client << "Message"

// Output with sound
mob << sound('sound.ogg')

// Output with icon
mob << icon('icon.dmi')
```

## Common Gotchas

1. **`=` vs `==`** — `=` is assignment, `==` is comparison. Using `=` in an `if` is a compile error (good).
2. **Indentation** — spaces instead of tabs cause compile errors.
3. **`src.` prefix** — not needed within an object's own procs. `src.var` and `var` are the same.
4. **`usr` is null** — when a proc is called by the game (not a player), `usr` is null. Always check.
5. **`..()` placement** — depends on the proc. In SS13 the rule is: `Destroy()` ends with `return ..()`; `Initialize()` calls `..()` first (see `docs/03-ss13-architecture.md`, `docs/05-common-patterns.md`). Do not copy the `New()`/`Del()` rule from old guides.
6. **List indexing** — DM lists are **1-indexed**, not 0-indexed.
7. **`in` operator** — `x in list` checks membership. `x in world` checks if x is in world.contents.
8. **String escapes** — `\n` newline, `\t` tab, `\\` backslash, `\"` quote.
9. **Type paths in strings** — `"/obj/item"` is a string, not a type. Use `/obj/item` without quotes.
10. **Circular references** — objects referencing each other won't be garbage collected.
