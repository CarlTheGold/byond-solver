# BYOND Built-in API Reference

This document covers the built-in objects, procs, and vars available in DM. For the full reference, see https://www.byond.com/docs/ref/

## Object Hierarchy

```
/datum          ← root
  /atom         ← mappable
    /area
    /turf
    /movable
      /obj
      /mob
  /image        ← client-side images
  /icon
  /matrix
  /filter
  /particle
  /generator
  /sound
  /savefile
  /list         ← not a datum
  /client       ← not a datum
  /world        ← not a datum
```

## /datum

Base type for all data objects.

### Vars

| Var | Type | Description |
|-----|------|-------------|
| `name` | text | Display name |
| `desc` | text | Description shown on examine |
| `suffix` | text | Appended to name in some contexts |
| `verb` | text | Default verb name |
| `tag` | text | Unique text identifier, used with `locate(tag)`. A non-empty tag keeps the object alive (immortal for GC), per the DM reference |
| `parent_type` | typepath | Parent type |

### Procs

| Proc | Description |
|------|-------------|
| `New()` | Called when object is created (the datum constructor; SS13 uses `Initialize()` instead) |
| `Del()` | Called when object is deleted; SS13 code uses `Destroy()` (`/datum/Destroy`) instead |
| `Stat()` | Returns status text for the status panel |
| `Topic(href, href_list)` | Handles hyperlink clicks |
| `Write()` | Serialize to savefile |
| `Read()` | Deserialize from savefile |
| `Export()` | Export data to another world |
| `Import()` | Import data from another world |

## /atom

Mappable objects. Derived from `/datum`.

### Vars

| Var | Type | Description |
|-----|------|-------------|
| `icon` | icon | Icon file |
| `icon_state` | text | Current icon state |
| `icon_w` | num | Icon anchor X (516+) |
| `icon_z` | num | Icon anchor Y (516+) |
| `dir` | num | Direction (NORTH=1, SOUTH=2, EAST=4, WEST=8, etc.) |
| `density` | num | Whether it blocks movement (1=dense) |
| `opacity` | num | Whether it blocks sight/light |
| `luminosity` | num | Light emission radius |
| `layer` | num | Rendering layer (higher = drawn on top) |
| `plane` | num | Rendering plane |
| `color` | text | Color tint (e.g., "#ff0000") |
| `alpha` | num | Transparency (0-255) |
| `transform` | matrix | Scale/rotate/skew transform |
| `blend_mode` | num | How it blends with what's below |
| `appearance_flags` | num | Bitflags for appearance behavior |
| `filters` | list | Image filters |
| `underlays` | list | Icons drawn underneath |
| `overlays` | list | Icons drawn on top |
| `contents` | list | Objects contained by this atom |
| `loc` | atom | Current location |
| `x`, `y`, `z` | num | Map coordinates |
| `pixel_x`, `pixel_y`, `pixel_z` | num | Pixel offsets |
| `pixel_w`, `pixel_z` | num | Pixel anchor offsets |
| `bound_x`, `bound_y`, `bound_width`, `bound_height` | num | Bounding box |
| `maptext` | text | Text rendered on the atom |
| `maptext_width`, `maptext_height` | num | Maptext dimensions |
| `maptext_x`, `maptext_y` | num | Maptext position |
| `mouse_opacity` | num | Mouse interaction opacity |
| `mouse_over_pointer` | text | Cursor when hovering |
| `mouse_drag_pointer` | text | Cursor when dragging |
| `mouse_drop_pointer` | text | Cursor when dropping |
| `mouse_drop_zone` | text | Drop zone identifier |
| `invisibility` | num | Invisibility level |
| `gender` | text | Grammatical gender (male/female/neuter) |
| `pixloc` | pixloc | Pixel location (516+) |

### Procs

| Proc | Description |
|------|-------------|
| `New(loc)` | Called on creation with initial location |
| `Del()` | Called on destruction |
| `Click(location, control, params)` | Mouse click |
| `DblClick(location, control, params)` | Double click |
| `MouseDown(location, control, params)` | Mouse button down |
| `MouseUp(location, control, params)` | Mouse button up |
| `MouseDrag(src_object, over_object, src_location, over_location, src_control, over_control, params)` | Drag |
| `MouseDrop(over_object, src_location, over_location, src_control, over_control, params)` | Drop |
| `MouseEntered(location, control, params)` | Mouse enters |
| `MouseExited(location, control, params)` | Mouse exits |
| `MouseMove(location, control, params)` | Mouse moves |
| `MouseWheel(location, control, params)` | Mouse wheel |
| `Enter(O, oldloc)` | Can O enter this atom? Return 1/0 |
| `Exit(O)` | Can O exit this atom? Return 1/0 |
| `Entered(O)` | O entered this atom |
| `Exited(O)` | O exited this atom |
| `Cross(O)` | O is about to cross into this atom |
| `Crossed(O)` | O crossed into this atom |
| `Uncross(O)` | O is about to cross out |
| `Uncrossed(O)` | O crossed out |

## /atom/movable

Things that can move. Derived from `/atom`.

### Additional procs

| Proc | Description |
|------|-------------|
| `Move(dest, dir)` | Attempt to move to dest. Returns 1 on success, 0 on failure |
| `Bump(obstacle)` | Called when movement is blocked by a dense object |

### Movement flow

```
Move(dest)
  → dest.Enter(src)     // can I enter?
  → loc.Exit(src)       // can I leave current location?
  → src.loc = dest      // actually move
  → dest.Entered(src)   // notification
  → loc.Exited(src)     // notification
```

If `Enter` returns 0, `Bump` is called instead.

## /area

Regions painted on the map. One instance per area type (all tiles with the same area type share the instance).

### Additional vars

| Var | Description |
|-----|-------------|
| `desc` | Area description |

### Additional procs

Same as `/atom` (inherits all).

## /turf

Single map tiles. The contents of a turf are objs and mobs on that tile.

### Additional procs

Same as `/atom` (inherits all).

## /obj

Objects on the map. Contents can be objs or mobs.

### Additional procs

Same as `/movable` (inherits all).

## /mob

Mobile objects. Clients connect to mobs. Has extra vars for player control.

### Additional vars

| Var | Description |
|-----|-------------|
| `client` | Connected client (null if NPC) |
| `key` | Player's BYOND key (empty = NPC) |
| `ckey` | Client key (lowercase) |
| `last_move` | Time of last movement |
| `last_move_dir` | Direction of last movement |

### Additional procs

| Proc | Description |
|------|-------------|
| `Login()` | Called when a player connects to this mob |
| `Logout()` | Called when player disconnects |
| `Move(dest, dir)` | Movement (same as movable) |
| `Bump(obstacle)` | Movement blocked |

### Login flow

```
client/New()
  → if mob with matching key exists: connect to it
  → else: create new mob of type world.mob
  → mob.Login()
  → if mob has no loc: find a valid turf via Move()
```

## /client

Player connection. Not a datum.

### Vars

| Var | Description |
|-----|-------------|
| `mob` | Connected mob |
| `key` | Player's BYOND key |
| `ckey` | Lowercase key |
| `view` | View range (e.g., 6 = see 6 tiles in each direction) |
| `screen` | List of atoms shown on screen (HUD elements) |
| `images` | List of image objects |
| `dir` | Current facing direction |
| `pixel_x`, `pixel_y` | Screen pixel offset |
| `show_popup_menus` | Whether to show popup menus |

### Procs

| Proc | Description |
|------|-------------|
| `New()` | Called when client connects |
| `Del()` | Called when client disconnects |
| `Click(object, location, control, params)` | Click (client-level) |
| `MouseDrag(...)` | Drag (client-level) |
| `MouseDrop(...)` | Drop (client-level) |
| `Move(dest, dir)` | Client movement |

## /world

The world itself. Not a datum. Global singleton.

### Vars

| Var | Description |
|-----|-------------|
| `name` | World name |
| `mob` | Default mob type for new connections |
| `turf` | Default turf type |
| `area` | Default area type |
| `contents` | All top-level objects (mobs, objs not contained) |
| `fps` | Frames per second |
| `icon_size` | Icon size in pixels |
| `cache_lifespan` | Resource cache lifetime |
| `hub` | Hub visibility |
| `movement_mode` | Movement mode |
| `process` | System process ID (515+) |
| `byond_version` | BYOND version string |

### Procs

| Proc | Description |
|------|-------------|
| `New()` | Called when world starts |
| `Del()` | Called when world shuts down |
| `Tick()` | Called before map sending (515+, overridable) |
| `Reboot()` | Restart the world |
| `Export(addr, topic)` | Send data to another world |
| `Import()` | Receive data from another world |
| `Topic(href, href_list)` | Handle incoming topic |

## Global Procs

These are available everywhere without qualification.

### Object creation & lookup

| Proc | Description |
|------|-------------|
| `new Type(loc, ...)` | Create instance of Type at loc |
| `locate(Type)` | Find an instance of Type |
| `locate(x, y, z)` | Find turf at coordinates |
| `locate(Type) in Container` | Find Type in Container's contents (справка: `locate(Type) in Container`, по умолчанию `world`). Первый найденный |
| `locate(tag)` | Find object by tag |
| `istype(x, Type)` | Check if x is Type or subclass |
| `astype(x, Type)` | Return x if Type, else null (516+) |
| `del obj` | Destroy object |
| `refcount(obj)` | Reference count (515+) |

### Movement & spatial

| Proc | Description |
|------|-------------|
| `step(atom, dir)` | Move atom one step in dir |
| `step_towards(atom, target, speed)` | Сдвиг в пикселях к цели (1/0). `speed=0` → `step_size` |
| `step_away(atom, target, max=5, speed=0)` | Сдвиг от цели, если дальше `max` шагов |
| `walk(atom, dir, lag=0, speed=0)` / `walk(atom, vector, lag=0)` | Непрерывное движение в направлении; `walk(atom, 0)` останавливает. Возвращает сразу, идёт в фоне |
| `walk_towards(atom, trg, lag=0, speed=0)` | Непрерывное движение к цели (фон) |
| `walk_away(atom, trg, max=5, lag=0, speed=0)` | Непрерывное движение от цели (фон) |
| `walk_rand(atom, lag=0, speed=0)` | Случайное движение (фон) |
| `walk_to(atom, trg, min=0, lag=0, speed=0)` | Непрерывное движение к цели с обходом препятствий (фон); не двигается, если ближе `min` или дальше 2×`world.view` |
| `get_step(atom, dir)` | Get turf one step in dir |
| `get_steps_to(atom, target)` | Get full path (515+) |
| `get_dist(atom1, atom2)` | Distance in tiles (max по x, y, z; диагонали и z-переходы учитываются, препятствия — нет). `-1`, если это один и тот же объект; `infinity`, если хотя бы один вне карты. До 515 значения больше 127 не возвращались. Для пикселей — `bounds_dist()` |
| `get_dir(atom1, atom2)` | Direction from atom1 to atom2 |
| `get_angle(atom1, atom2)` | Angle between atoms |

### View & range

| Proc | Description |
|------|-------------|
| `view(range, center)` | Atoms in view range (optimized in for loops) |
| `oview(range, center)` | Atoms in view, excluding center |
| `range(range, center)` | Atoms within range |
| `orange(range, center)` | Atoms within range, excluding center |
| `block(x1, y1, z1, x2, y2, z2)` | Atoms in rectangular block |
| `hearers(range, center)` | Atoms that can hear center |
| `get_turf(atom)` | Turf containing atom |
| `get_area(atom)` | Area containing atom |

### Text & string

| Proc | Description |
|------|-------------|
| `length(text)` | String length |
| `findtext(text, sub, start, end)` | Find substring |
| `findtextEx(text, sub, start, end)` | Case-SENSITIVE find (справка: `findtext` нечувствителен к регистру, `findtextEx` — чувствителен) |
| `copytext(text, start, end)` | Extract substring. Позиции в байтах, не в символах (для Unicode — `copytext_char()`). Отрицательные позиции считаются с конца; `end=0` = `length+1` |
| `lowertext(text)` | Lowercase |
| `uppertext(text)` | Uppercase |
| `capitalize(text)` | Capitalize first letter |
| `trimtext(text)` | Trim whitespace (515+) |
| `replacetext(text, find, replace)` | Replace all occurrences. Регистр не учитывается; если `find` в нижнем регистре, замена повторяет регистр найденного (`One` → `Two`). `find` может быть регэкспом; `replace` может быть процедурой (получает найденный текст). Для регистрозависимого — `replacetextEx()` |
| `splittext(text, delimiter, Start=1, End=0, include_delimiters=0)` | Split to list. Разделитель — текст (регистрозависимый) или регэксп; подряд идущие разделители дают пустые элементы (`"a,,b"` → 3). Пустая строка → пустой список. Старт/конец не обрезают строку (515.1624). Регэксп с группами — группы попадают в список |
| `jointext(list, delimiter)` | Join list to text |
| `num2text(N, SigFig=6)` / `num2text(N, Digits, Radix)` | Number to text. Научная нотация, если значащих цифр больше `SigFig`: `num2text(12,1)` = `"1.2e1"`. Вторая форма — с основанием (`num2text(11, 2, 16)` = `"0b"`), только целая часть, в пределах 32 бит |
| `text2num(text)` | Text to number |
| `md5(text)` / `md5(file("path"))` | MD5 hash. Для внешнего файла передавать `file()`, иначе хешируется само имя. Для кэша — `md5('name')`. Не text/file → `null` |
| `url_encode(text)` | URL encode |
| `url_decode(text)` | URL decode |
| `html_encode(text)` | HTML encode |
| `html_decode(text)` | HTML decode |
| `prob(num)` | Random chance (0-100) |
| `rand(L=0, H)` / `rand()` | Случайное целое от L до H включительно; без аргументов — от 0 до 1 (дробное). `rand_seed(seed)` задаёт последовательность (воспроизводима только в той же системе) |
| `pick(...)` | Random choice from args |
| `input()` | Player input prompt |
| `alert()` | Alert dialog |
| `yesno()` | Yes/no dialog |
| `choice()` | Choice dialog |
| `time2text(time, format)` | Time to text |
| `text2time(text)` | Text to time |
| `ftime(file, IsCreationTime)` | Время изменения файла (по умолчанию) или создания (`IsCreationTime=1`) (515+) |

### Math

| Proc | Description |
|------|-------------|
| `abs(num)` | Absolute value |
| `sqrt(num)` | Square root |
| `sin(num)`, `cos(num)`, `tan(num)` | Trigonometry |
| `asin`, `acos`, `atan`, `atan2` | Inverse trig |
| `log(Y)` / `log(X, Y)` | Натуральный логарифм (`log(Y)`) или логарифм по основанию X (`X ** log(X,Y) == Y`) |
| `exp(num)` | Exponential |
| `floor(num)` | Floor (515+) |
| `ceil(num)` | Ceiling (515+) |
| `trunc(num)` | Truncate (515+) |
| `fract(num)` | Fractional part (515+) |
| `sign(num)` | Sign: -1, 0, or 1 (516+) |
| `isnan(num)` | Is NaN (515+) |
| `isinf(num)` | Is infinity (515+) |
| `lerp(a, b, t)` | Linear interpolation (516+) |
| `clamp(num, min, max)` | Clamp value |
| `max(...)` | Maximum |
| `min(...)` | Minimum |
| `round(num, multiple)` | Round to multiple |
| `noise_hash(x, y, z)` | Procedural noise (515+) |

### JSON

| Proc | Description |
|------|-------------|
| `json_encode(data, flags)` | Encode to JSON |
| `json_decode(text, flags)` | Decode from JSON |

### Timing & concurrency

| Proc | Description |
|------|-------------|
| `sleep(time)` | Yield for time (deciseconds) |
| `spawn` | Fork current proc |
| `timeofday` | Current time (ms since midnight) |
| `world.time` | World time (ticks) |
| `world.timeofday` | Time of day |
| `world.realtime` | Real time |

### File & resource

| Proc | Description |
|------|-------------|
| `file(path)` | File reference |
| `fcopy(src, dest)` | Copy file |
| `fexists(path)` | Check if file exists |
| `fcopy_rsc(file)` | Copy to resource cache |
| `load_rsc(file)` | Load from resource cache |
| `icon_states(icon)` | List icon states |
| `flick(icon_state, atom)` | Play icon animation |

### Client communication

| Proc | Description |
|------|-------------|
| `winget(client, control, param)` | Query client UI state. Спит вызывающую процедуру; `control` — `"win.ctrl"`, `":map"` (по типу), `"win.*"` (все), список через `;`. Результат — `params2list()` при списке |
| `winexists(client, control)` | Тип контрола (`""` если нет). Спит процедуру |
| `winclone(client, window, clone)` | Клон окна/панели/меню из skin-файла; клон виден только этому игроку, по умолчанию невидим. Удалить: `winset(client, clone, "parent=none")` |
| `winshow(client, window, show=1)` | То же, что `is-visible` через `winset()` |
| `winset(client, control, params)` | Set client UI state |
| `animate(atom, ...)` | Animate atom properties |
| `flick(icon_state, atom)` | Flick icon animation |
| `sound(...)` | Create sound |
| `image(icon, loc, icon_state)` | Create image object |
| `client.RenderIcon(object)` | Client proc: render an atom or appearance (with overlays, visual contents, maptext, filters) to a cache icon file, not an `/icon` datum. Image objects must already be known to the client. Справка BYOND, конспект `docs/12`, раздел «Client: процедуры». Глобальной процедуры `render_icon` в оглавлении справки нет; справка прочитана полностью (info 0–149) |
| `measuretext(text, ...)` | Measure text dimensions (516+) |

### External libraries

| Proc | Description |
|------|-------------|
| `call_ext(lib, func)(args...)` | Call external library (515+, replaces `call` for libraries). Вызов в два шага: сначала поиск функции, затем аргументы. Строковая версия или Byondapi (`byond:name`); асинхронная `byond,await:` спит до `Byond_Return()`. Справка, `call_ext` |
| `load_ext(lib, func)` | Load external proc info (516+) |

### Other

| Proc | Description |
|------|-------------|
| `initial(var)` | Get initial value of a var |
| `nameof(proc_or_var)` | Get name at compile time (515+) |
| `ispointer(x)` | Check if pointer (515+) |
| `vector(...)` | Create vector (516+) |
| `pixloc(...)` | Create pixloc (516+) |
| `alist(...)` | Create associative list (516+) |
| `values_sum(list)` | Sum of values (516+) |
| `values_product(list)` | Product of values (516+) |
| `values_dot(list1, list2)` | Dot product (516+) |
| `values_cut_over(alist, max, inclusive=0)` | Удаляет элементы со значением больше `max` (или равным, если `inclusive`); не-числа и NaN тоже удаляются (516+) |
| `values_cut_under(alist, min, inclusive=0)` | Удаляет элементы со значением меньше `min` (516+) |
| `turn(dir, angle)` / `turn(icon, angle)` / `turn(matrix, angle)` / `turn(vector, angle)` / `turn(vector, vector)` | Поворот направления (кратно 45°, против часовой), иконки (по часовой), матрицы, вектора (2D или вокруг вектора B) | ⚠ Метод `V.Turn(angle)` поворачивает **по часовой** (обратно `turn()`), для совместимости; см. справку vector/Turn.
| `typesof(type, ...)` | Список типа и всех его потомков; работает и с процедурами/вербами |
| `text2path(text)` | Текст → путь типа или `null` |
| `text2ascii(text, pos=1)` | Код первого символа по **байтовой** позиции (`*_char()` варианты — по символам) |
| `try` / `catch(var/e)` / `throw value` | Обработка исключений: `throw` передаёт значение в `catch`; без try — в `world.Error()`. `EXCEPTION(msg)` создаёт `/exception` с `file`/`line` |

## Direction Constants

| Constant | Value | Meaning |
|----------|-------|---------|
| `NORTH` | 1 | North |
| `SOUTH` | 2 | South |
| `EAST` | 4 | East |
| `WEST` | 8 | West |
| `NORTHEAST` | 5 | Northeast |
| `NORTHWEST` | 9 | Northwest |
| `SOUTHEAST` | 6 | Southeast |
| `SOUTHWEST` | 10 | Southwest |
| `UP` | 16 | Up |
| `DOWN` | 32 | Down |
| `ALL_DIRS` | 15 | All cardinal directions |
| `CARDINAL_DIRS` | 15 | Cardinal only |
| `TURN_RIGHT` | 0 | Turn right |
| `TURN_LEFT` | 1 | Turn left |
| `REVERSE_DIR` | 2 | Reverse direction |

## Common Patterns

### Checking if something is in view

```dm
if(src in view(5, usr))
	// visible
```

### Finding objects of a type

```dm
for(var/obj/machinery/m in world)
	if(istype(m, /obj/machinery/apc))
		// found APC
```

### Safe type casting

```dm
var/atom/A = something
if(istype(A, /obj/machinery))
	var/obj/machinery/M = A  // safe now
```

### Sending messages

```dm
// To a specific mob
mob << "You see something."

// To all mobs in view
view(5, src) << "Something happens."

// To all mobs
world << "Server announcement"

// To all mobs except one
for(var/mob/m in world)
	if(m != src)
		m << "Message"
```
