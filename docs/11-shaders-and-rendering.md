# 11. Шейдеры, фильтры и рендеринг в BYOND/SS13

Короткий ответ: **пользовательских шейдеров (GLSL/HLSL) в DM нет**. Визуальные эффекты строятся из встроенных фильтров (`filter()`), цветовых матриц (`color`), `transform`, плоскостей (`plane`) и `render_source`/`render_target`.

Источники и пометки:
- **[справка]** — справка BYOND, `https://www.byond.com/docs/ref/info.html`: разделы «Filter effects» (чанки 121–123 из 150), «Color matrix», «Generators» (только начало). Раздел «Understanding the renderer» (`contents.html`) не открыт.
- **[код tg]** — `code/` tgstation master, sha 56281fc. Пути относительно `code/`.
- **[readme tg]** — `code/_onclick/hud/rendering/_render_readme.md` в tgstation. Документ внутренний и частично устарел; пункты ниже взяты из его списка «pitfalls».
- **[форум]** — посты byond.com. Прочитаны целиком: `2889670`, `2542016` (первый из 2 чанков), `2373990` (первый из 2 чанков), `2580951` (целиком). Остальное — из поисковых сниппетов, помечено.
- **[notes 512/513/515/516]** — заметки к версиям; см. `docs/07`.
- **[grep]** — подсчёт по `.dm` четырёх кодбаз (`docs/10`).

---

## 1. Шейдеры

- В `.dm` tgstation, BeeStation, Paradise и Baystation12 нет вызовов `shader`/`glsl` (grep: 0 во всех четырёх). **[grep]**
- Запрос «Custom Shaders?» (`post/2542016`, 4 февраля 2020, статус **Open**, не назначен). Lummox JR: похожий запрос уже помечен «not feasible»; для шейдеров нужны серьёзные изменения рендер-конвейера; игры должны поставлять и HLSL, и GLSL версии, потому что BYOND хочет перейти на OpenGL, а webclient уже использует WebGL; при наличии простого транслятора GLSL→HLSL он «более открыт» к идее. Ответ — не реализовано. **[форум]**
- Вывод: шейдерный код в проекте не искать и не писать. Для эффектов использовать фильтры, их комбинации, цветовые матрицы и `transform`.

---

## 2. Фильтры

### 2.1. Синтаксис

```dm
mob.filters += filter(type="drop_shadow", x=0, y=0, size=5, color=rgb(255,255,170))
```

Тип задаётся в `type=`. Список из справки: alpha, angular_blur, blur (Gaussian), bloom, color, displace, drop_shadow, layer, motion_blur, outline, radial_blur, rays, ripple, wave. **[справка]**

Версии добавления: `blur`, `motion_blur`, `outline`, `drop_shadow` — 512 (поисковый сниппет, не открыт). `wave` — 512.1427 (`post/2373990`). `alpha`, `radial_blur`, `angular_blur`, `ripple`, `displace`, `color`, `rays`, `layer` — 513 (`post/2580951`, объявление 513: «New filters: Alpha mask, ripple, displacement map, color matrix, radial blur, angular blur, rays, layering»). **[форум]**

### 2.2. Аргументы (по справке)

Значения по умолчанию указаны только там, где они есть в справке. Прочерк — значение не найдено в прочитанных разделах.

| `type` | Аргументы | Значения по умолчанию и флаги |
|---|---|---|
| `alpha` | `x`, `y`, `icon`, `render_source`, `flags` | `flags`: `MASK_INVERSE` (инверсия маски), `MASK_SWAP`. Учитывается при попадании мыши. |
| `angular_blur` | `x`, `y` (центр), `size`, `offset` | `size` — 1. Точность падает, когда `size` × расстояние превышает примерно 300. |
| `blur` (Gaussian) | `size` | `size` — 1. До 6 обрабатывается быстро, выше — несколько проходов. |
| `bloom` | `threshold`, `size`, `offset`, `alpha` | `alpha` — 255. |
| `color` | `color` (матрица), `space` | `space` — `FILTER_COLOR_RGB`; также `FILTER_COLOR_HSV`, `FILTER_COLOR_HSL`, `FILTER_COLOR_HCY`. |
| `displace` | `x`, `y`, `size`, `icon`, `render_source`, `flags` | Красный канал карты — сдвиг влево/вправо, зелёный — вверх/вниз, значение 128 — без сдвига. `FILTER_OVERLAY` — см. справку. |
| `drop_shadow` | `x`, `y`, `size`, `offset`, `color` | `x` — 1, `y` — −1, `size` — 1 (отрицательный — внутренняя тень), `color` — чёрный с 50% прозрачностью. |
| `layer` | `x`, `y`, `icon`, `render_source`, `flags`, `color`, `transform`, `blend_mode` | `flags`: `FILTER_OVERLAY` по умолчанию, или `FILTER_UNDERLAY`. Не учитывается при попадании мыши. |
| `motion_blur` | `x`, `y` | Размер — `sqrt(x²+y²)`. |
| `outline` | `size`, `color`, `flags` | `size` — 1, `color` — чёрный. `flags`: `OUTLINE_SHARP`, `OUTLINE_SQUARE`. |
| `radial_blur` | `x`, `y`, `size`, `offset` | `size` — 0.01. Точность падает, когда `size` × расстояние превышает 6. |
| `rays` | `x`, `y`, `size`, `color`, `offset`, `density`, `threshold`, `factor`, `flags` | `size` — половина ширины тайла; `offset` с периодом 1000; `density` — 10; `threshold` — 0.5; `factor` — 0; `flags` по умолчанию — `FILTER_OVERLAY\|FILTER_UNDERLAY`. |
| `ripple` | `x`, `y`, `size`, `repeat`, `radius`, `falloff`, `flags` | `size` — 1, `repeat` — 2, `radius` — 0, `falloff` — 1, `flags` — `NONE`. `WAVE_BOUNDED` — допустимый флаг. До 10 рябей в одном проходе, если совпадают `repeat`, `falloff`, `flags`. |
| `wave` | `x`, `y`, `size`, `offset`, `flags` | `x`, `y` — направление и период (период = `sqrt(x²+y²)`); `size` — 1; `offset` — фаза в периодах; `flags` — `NONE`, допустимы `WAVE_SIDEWAYS`, `WAVE_BOUNDED`. До 10 волн в одном проходе (`post/2373990`). Анимируется: `offset` меняется от исходного к `offset+1`. |

**Расхождение с обёртками tgstation.** `GLOBAL_LIST_INIT(master_filter_info, ...)` в `code/__HELPERS/filters.dm` задаёт свои значения по умолчанию: `ripple` — `repeat=2`, `falloff=1`, `flags=NONE`; `wave` — `flags=NONE`; `rays` — `size=16`. Справка для `rays` даёт `size` как половину ширины тайла, то есть 16 при тайле 32. Для прямых вызовов `filter()` смотрите справку, для вызовов через `*_filter(...)` — `filters.dm`. **[справка, код tg]**

### 2.3. Примеры вызовов в tgstation (строки проверены)

```dm
// code/__DEFINES/colors.dm:393
#define AMBIENT_OCCLUSION filter(type="drop_shadow", x=0, y=-2, size=4, color="#04080FAA")
// code/__DEFINES/colors.dm:395
#define GAUSSIAN_BLUR(filter_size) filter(type="blur", size=filter_size)
// code/__HELPERS/icons.dm:1103
appearing_part.filters = filter(type="alpha",icon=icon('icons/effects/alphacolors.dmi',"white"),y=0,flags=MASK_INVERSE)
// code/modules/art/statues.dm:556
target_appearance_with_filters.filters = filter(type="color",color=greyscale_with_value_bump,space=FILTER_COLOR_HSV)
```

`filter(` в tgstation: 14 строк в 8 файлах. По типу: `"color"` 232, `"outline"` 73, `"layer"` 38, `"alpha"` 36, `"rays"` 14, `"wave"` 10, `"drop_shadow"` 6, `"ripple"` 5, `"radial_blur"` 4, `"motion_blur"` 4, `"angular_blur"` 4, `"displace"` 3, `"displacement"` 2, `"bloom"` 2 (grep; `"displacement"` — не имя фильтра из справки, проверяйте). **[код tg, grep]** В tgstation основная часть кода работает через `*_filter(...)`-хелперы из `code/__HELPERS/filters.dm` (`gauss_blur_filter`, `bloom_filter` `:235`, `alpha_mask_filter`, `color_matrix_filter`, `displacement_map_filter`, `layering_filter`, `motion_blur_filter`). Счётчики: `alpha_mask_filter(` 31, `color_matrix_filter(` 39, `layering_filter(` 5. **[код tg, grep]**

### 2.4. Именованные фильтры (`code/datums/datum.dm`)

```dm
/datum/proc/add_filter(name, priority, list/params, update = TRUE)          // :327
/datum/proc/add_filters(list/list/filters, update = TRUE)                    // :358
/datum/proc/transition_filter(name, list/new_params, time, easing, loop)     // :431
/datum/proc/transition_filter_chain(...)                                     // :462
/datum/proc/get_filter(name)                                                 // :484
/datum/proc/get_filter_data(name, copy_data = TRUE)                          // :490
/datum/proc/remove_filter(name_or_names, update = TRUE)                      // :496
```

Поведение `add_filter` (проверено по коду):
- Фильтр с тем же `name` удаляется из `filter_data` и `filter_cache` и заменяется новым.
- Список сортируется по `priority` (`BINARY_INSERT_DEFINE` с `SORT_PRIORITY_INDEX`).
- Параметры копируются (`params.Copy()`), в них добавляются `name` и `priority`.
- При `update = TRUE` список записывается в `atom.filters` (`filters` для атома или image).
- Вызов работает только для атомов и изображений (`ASSERT(isatom(src) || isimage(src))`).

Счётчики tgstation (`grep -c`, слово целиком): `add_filter(` — 205 строк; `remove_filter(` — 112; `transition_filter(` — 19.

Пример из tgstation (`code/_onclick/hud/rendering/render_plate.dm`): `add_filter("specular_mask", ..., alpha_mask_filter(render_source=SPECULAR_MASK_RENDER_TARGET))` — точная строка приведена в разделе 6, не копируйте сигнатуру на слух.

### 2.5. Анимация

Справка: анимация параметров фильтра через `animate()` (пример с `wave` — `offset` от фазы к фазе+1). `post/2373990`: Lummox JR обсуждал, оставлять ли анимацию за `animate()` или держать её внутри фильтра; в одном из ответов: «It's a normal filter but I used animate() on it». Практически: для именованных фильтров в tgstation есть `transition_filter(...)` (19 строк). **[справка, форум, код tg]**

### 2.6. Производительность (readme tg)

- «Numerically large filters on objects of any size will torpedo performance … (ie blur(size=20) BAD)». Большие фильтры на маленьких объектах тормозят; маленькие фильтры на больших объектах работают лучше. **[readme tg]**
- «Transforms are very slow on clientside … regardless of whether its on overlays or objs». **[readme tg]**
- Справка: blur с размером до 6 — быстро; выше — несколько проходов (раздел 2.2). **[справка]**

---

## 3. Цветовые матрицы (справка «Color matrix»)

Источник: `https://www.byond.com/docs/ref/info.html`, раздел «Color matrix» (Special notes → Display; текст прочитан полностью, чанк 120 из 150). **[справка]**

Матрица преобразует цвет так же, как `/matrix` преобразует координаты, только для RGBA. Она 5×5, но пятый столбец всегда фиксирован, поэтому задаются 20 значений:

```
                |rr rg rb ra 0|
                |gr gg gb ga 0|
[r g b a 255] x |br bg bb ba 0| = [r' g' b' a' 255]
                |ar ag ab aa 0|
                |cr cg cb ca 1|
```

- `rg` читается как «красный → зелёный»: какая доля красного уходит в зелёный на выходе. `c…` — константа.
- Единичная матрица: `rr`, `gg`, `bb`, `aa` равны 1, остальное 0.
- Формула из справки:

```
new_red   = red*rr + green*gr + blue*br + alpha*ar + 255*cr
new_green = red*rg + green*gg + blue*bg + alpha*ag + 255*cg
new_blue  = red*rb + green*gb + blue*bb + alpha*ab + 255*cb
new_alpha = red*ra + green*ga + blue*ba + alpha*aa + 255*ca
```

- Удобнее думать о строках: каждая строка — что становится из одной единицы входного канала. Первая строка — RGBA-результат для единицы красного.
- Константа умножается на 255: `cr = 1` добавляет 255 к красному.

Форматы значения для `atom.color` и `client.color`:

- RGB-only, 9–12 значений: `list(rr,rg,rb, gr,gg,gb, br,bg,bb, cr,cg,cb)`.
- RGBA, 16–20 значений: `list(rr,rg,rb,ra, gr,gg,gb,ga, br,bg,bb,ba, ar,ag,ab,aa, cr,cg,cb,ca)`.
- Построчно: `list(red_row, green_row, blue_row, alpha_row, constant_row)`, где строка — три значения `rgb()` или `null` (строка по умолчанию).

Чтение переменной, заданной матрицей, возвращает полный список из 20 значений: каждые 4 — строка без пятого столбца. В `MapColors()` (процедура `icon`) значения передаются аргументами, а не списком. **[справка]**

### Другие цветовые пространства

Фильтр `color` (раздел 2.2) позволяет считать матрицу в других пространствах. Тогда вместо red/green/blue стоят значения этого пространства: в HSL — hue вместо red, saturation вместо green, luminance вместо blue; alpha остаётся alpha. Порядок: RGB → пространство матрицы → матрица → обратно в RGB. **[справка]**

### Градиенты (связанный раздел «Color gradient»)

Градиент — список «позиция, цвет»: `list(0, "#f00", 1, "#fff")`; можно `list("red", "white")`. Числа можно пропускать (заполняются соседними), повторять одно число для резкого перехода, добавить `"loop"` для повторения; `"space"` задаёт пространство интерполяции. Сейчас градиенты используются частицами и процедурой `gradient`. **[справка]**

Замечания по версиям: 516.1667 — альфа зажимается в 0–255; 516.1689 — чтение альфы при матрице даёт `matrix[16]*255`, запись — через обнуление строки альфы (`docs/07`, раздел 4).

---

## 4. Планы, `render_source`/`render_target`

### 4.1. Планы (`code/__DEFINES/layers.dm`, tgstation)

| Константа | Значение |
|---|---|
| `LOWEST_EVER_PLANE` | −50 |
| `GAME_PLANE` / `WALL_PLANE` / `FLOOR_PLANE` | −4 / −5 / −6 |
| `DISPLACEMENT_PLANE` | −12 |
| `WEATHER_MASK_PLANE` | −13 |
| `LIGHTING_PLANE` | 10 |
| `EMISSIVE_PLANE` | 13 |
| `RENDER_PLANE_EMISSIVE` | 14 |
| `RENDER_PLANE_EMISSIVE_BLOOM_MASK` | 15 |
| `RENDER_PLANE_EMISSIVE_BLOOM` | 16 |
| `RENDER_PLANE_SPECULAR_MASK` | 17 |
| `RENDER_PLANE_LIGHTING` | 22 |
| `RENDER_PLANE_LIGHT_MASK` | 23 |
| `RENDER_PLANE_SPECULAR` | 24 |
| `ABOVE_LIGHTING_PLANE` | 25 |
| `WEATHER_GLOW_PLANE` | 26 |

Диапазон `plane` в 513: −10000…10000, `FLOAT_PLANE` можно задавать относительно (`FLOAT_PLANE+3`) (`post/2580951`). Значение «−1000…1000» из старых заметок не подтверждено; см. `docs/07`. **[код tg, форум]**

`GET_NEW_PLANE` — `code/__HELPERS/_planes.dm:28`; `OFFSET_RENDER_TARGET` — `:79`. **[код tg]**

### 4.2. Plane master

`/atom/movable/screen/plane_master` — объект с флагом `PLANE_MASTER`, который управляет планом целиком. Счётчики tgstation (`grep -c`, слово целиком): `plane_master` — 248 строк; `PLANE_MASTER` — 27 строк. Базовые файлы: `plane_master_subtypes.dm`, `plane_master_controller.dm`, `plane_master_group.dm`. **[код tg, grep]**

Ограничение из readme tg: `SEE_BLACKNESS` (затемнение, основанное на luminosity) «does not function with our rendering format» — см. раздел 7.1.

### 4.3. `render_target`, `render_source`, `*`-префикс

- `render_target` — объект (с потомками) рисуется в off-screen буфер с этим именем.
- `render_source` — фильтр или объект берёт картинку из этого буфера. **[справка]**
- Имя со звёздочкой (`"*name"`) — буфер не рисуется на карте, только в slate. Без звёздочки — рисуется и в буфер, и на карте. **[форум, post 2889670]**
- Уникальные имена строятся через `REF()`: `as_item.render_target = "blood_target_[REF(as_item)]"` (`code/datums/elements/decals/blood.dm:45`), `effect_relay.render_target = "*immerse_[REF(movable)]"` (`code/datums/elements/immerse.dm:271`), `rust_overlay.render_target = "*rust_overlay_[REF(rust_overlay)]"` (`code/modules/antagonists/heretic/items/heretic_armor.dm:923`). Определение `REF` — `code/__HELPERS/ref.dm:4`. **[код tg, grep]** Старые посты используют `"\ref[src]"` — в tgstation это не применяется; используйте `REF()`.
- Readme tg (п. 3): «render_target/source will only copy certain rendering instructions … Known non copied appearance vars include: blend_mode, plane, layer, vis_contents, mouse_opacity». Значит, эти переменные надо задавать на буфере явно. **[readme tg]**
- Счётчики tgstation (`grep -c`): `render_target` — 81 строка; `render_source` — 61 строка. **[код tg, grep]**

### 4.4. Плейты tgstation (`code/_onclick/hud/rendering/render_plate.dm`)

Классы `/atom/movable/screen/plane_master/rendering_plate/*` (проверено по grep): `transparent`, `game_world`, `unlit_game_plate`, `particle_weather` (+ `emissive`), `turf_lighting`, `emissive_slate`, `emissive_bloom_mask`, `emissive_bloom`, `specular_mask`, `overlay_light`, `specular`, `lighting`, и далее (light mask и др.).

`/atom/movable/screen/plane_master/proc/add_relay_to(target_plane, blend_override, relay_layer, relay_color)` (`render_plate.dm:604`):
- если relay на `target_plane` уже есть, возвращается без действия (`get_relay_to`);
- если смещение (`offset`) ещё не применено, выполняется `CRASH` — порядок важен.

Readme tg ссылается на `relay_render_to_plane`, но в коде такого proc **нет**; реальный — `add_relay_to`. **[код tg]**

---

## 5. Пример эмиссии (туториал Ter13, `post/2889670`)

Пост «Advanced Rendering» (прочитан полностью). Из него проверенные фрагменты:

```dm
// плейн с эмиссией (светящиеся объекты)
render_target = "*emissiveplane"
// затемнение: эмиссия как слой поверх, затем инверсия маски
filter(type="layer", render_source="*emissiveplane")
filter(type="alpha", render_source="*emissiveplane", flags=MASK_INVERSE)
// блокер: объект, который гасит эмиссию под собой
render_target = "\ref[src]"          // без звёздочки: рисуется и на карте, и в буфер
emissive_blocker.render_source = "\ref[src]"
```

Точные значения цветовых матриц и порядок плейтов — в самом посте. Здесь не переписываем их на память. **[форум]**

Замечание: в tgstation для эмиссии используется `emissive_appearance()` (раздел 6), а не пост-версия.

---

## 6. Свет и эмиссия в tgstation

- `emissive_appearance(icon, icon_state="", atom/offset_spokesman, layer, alpha=255, appearance_flags=NONE, offset_const, effect_type=EMISSIVE_BLOOM)` — `code/__HELPERS/lighting.dm:2`. Используется 269 раз (grep). **[код tg, grep]**
- Внутри: `GLOB.emissive_color_no_bloom` (`lighting.dm:12`) и ветка `EMISSIVE_BLOOM` (`:13`). **[код tg]**
- Константы: `EMISSIVE_NO_BLOOM 1`, `EMISSIVE_BLOOM 2` (`code/__DEFINES/lighting.dm`). **[код tg]**
- Типы источников света: `NO_LIGHT_SUPPORT 0`, `COMPLEX_LIGHT 1`, `OVERLAY_LIGHT 2`, `OVERLAY_LIGHT_DIRECTIONAL 3`, `OVERLAY_LIGHT_BEAM 4`. **[код tg]**
- Пороги отсечения: `LIGHTING_CUTOFF_*` (VISIBLE 0 … FULLBRIGHT 100). `set_light_cutoff` (`render_plate.dm:359`) — `color_matrix_filter` с именами `light_cutdown`/`light_cutup`. **[код tg]**
- Свечение эмиссии: `DEFAULT_EMISSIVE_BLOOM_SIZE 2`, `MAXIMUM_EMISSIVE_BLOOM_SIZE 5` (`modules/client/preferences/emissive_bloom.dm:22`). **[код tg]**
- Имена буферов (`code/__DEFINES/layers.dm`): `EMISSIVE_BLOOM_MASK_RENDER_TARGET "*RENDER_PLANE_EMISSIVE_BLOOM_MASK"` (:66), `SPECULAR_MASK_RENDER_TARGET "*RENDER_PLANE_SPECULAR_MASK"` (:70), `LIGHT_MASK_RENDER_TARGET "*RENDER_PLANE_LIGHT_MASK"` (:88). **[код tg]**

---

## 7. Ловушки

### 7.1. `SEE_BLACKNESS`, `SEE_PIXELS`

- В `code/__DEFINES/sight.dm` (строки 48, 54) оба define закомментированы. **[код tg]**
- `plane_master_subtypes.dm:309–317`: `SEE_BLACKNESS` не работает с форматом рендера SIDE_MAP. **[код tg]**
- Readme tg (п. 2): darkness plane «unused, as it doesn't work with our rendering format», и SEE_BLACKNESS работает «if the SEE_BLACKNESS flag is set properly». Эти два утверждения противоречат друг другу; tgstation сам не использует механизм. **[readme tg]**
- Заметки 516.1663: `SEE_PIXELS`/`SEE_BLACKNESS` отсекались. **[notes 516]**
- Для затемнения в tgstation используется свет (раздел 6).

### 7.2. `EDGE_PERSPECTIVE`

- В tgstation, Paradise, Baystation12 не используется (grep: 0 файлов). **[grep]**
- В BeeStation объявлен как ловушка (`code/__DEFINES/client_eye.dm:49`). **[код BeeStation]**
- Справка BYOND (`client.perspective`, конспект `docs/12`, раздел «Client: переменные»): `EDGE_PERSPECTIVE` ограничивает прокрутку границами карты `1,1..world.maxx,world.maxy` и не держит моба в центре у края. `EYE_PERSPECTIVE` меняет расчёт видимости с позиции моба на позицию глаза. **[справка]**
- `EDGE_PERSPECTIVE`: см. `client.perspective` в справке (`docs/12`): прокрутка ограничена границами карты. В tgstation (`56281fc`) `EDGE_PERSPECTIVE` не используется (0 вхождений). **[справка + код tgstation, проверено]**
- Вывод: для рендера и HUD использовать `EYE_PERSPECTIVE` (как в наших рекомендациях); `EDGE_PERSPECTIVE` — только если нужны границы карты, и помнить, что моб не центрируется у края.

### 7.3. `client.color`

- В tgstation `client.color` в коде не используется, кроме примера в SDQL2 (`modules/admin/verbs/SDQL2/SDQL_2.dm:96`). **[код tg, grep]**
- 516.1678: анимация `client.color` теряла смещения пикселей. **[notes 516]**

### 7.4. `KEEP_TOGETHER`, `BLEND_INSET_OVERLAY`

- `KEEP_TOGETHER` — 67 строк в tgstation. **[код tg, grep]**
- Макросы: `ADD_KEEP_TOGETHER(x, source)` / `REMOVE_KEEP_TOGETHER(x, source)` (`code/__DEFINES/_flags.dm:293–305`) — трейт `TRAIT_KEEP_TOGETHER`, несколько источников. **[код tg]**
- `BLEND_INSET_OVERLAY` — 24 строки в tgstation. Заметки 513: «uses the bottom image as a mask for the top» (`post/2580951`). **[форум, grep]**
- 516.1652: обход с `BLEND_INSET_OVERLAY` для `KEEP_TOGETHER` с большими границами. 516.1659: вложенные visual bounds. **[notes 516]**
- Значения `BLEND_*` в tgstation: `BLEND_DEFAULT 0`, `BLEND_OVERLAY 1`, `BLEND_ADD 2`, `BLEND_SUBTRACT 3`, `BLEND_MULTIPLY 4`, `BLEND_INSET_OVERLAY 5` (`code/__DEFINES/blend_modes.dm`). **[код tg]**

### 7.5. Displacement

- Справка: карта сдвига, красный/зелёный каналы (раздел 2.2). **[справка]**
- Readme tg (п. 11): «does not … use displacement maps, but instead uses normal maps». Утверждение расходится со справкой. Опирайтесь на справку и не выводите из readme.

### 7.6. Прочие пункты readme tg (устарели)

В текущем README tgstation (`56281fc`) пунктов «Texture Atlas», «Large icons … stretch the screen», «Particles are just fancy overlays», «Byond uses DirectX 9» нет. Это пункты старого README: не использовать их как факты без проверки по актуальным заметкам.

---

## 8. Версии BYOND и изменения рендера

Источники: `docs/07`, разделы 2.1, 2.2, 4. Только проверенные строки.

| Версия | Изменение |
|---|---|
| 512.1427 | `wave` добавлен; до 10 волн в одном вызове; клиент должен быть 1427+ (`post/2373990`) |
| 513 | `render_source`/`render_target`, `vis_flags`; фильтры `alpha`, `ripple`, `displace`, `color`, `radial_blur`, `angular_blur`, `rays`, `layer`; `plane` −10000…10000; `FLOAT_PLANE` относительно; `BLEND_INSET_OVERLAY`; флаг `PASS_MOUSE` для render targets (`post/2580951`) |
| 515.1597 | `rgb2num(null)` (`atom.color` может вернуть `null`) |
| 515.1598 | Частицы показывались на каждом втором кадре |
| 515.1599 | Топологическая сортировка `SIDE_MAP` |
| 515.1603 | Два фильтра подряд иногда не рендерились |
| 515.1604 | Параллельные анимации color matrix прыгали к концу |
| 515.1609 | Позиция `displace` неверна при `render_source` |
| 516.1648 | `render_source` и `SIDE_MAP`/`ISOMETRIC_MAP` якорятся к левому нижнему углу — пересчитайте смещения |
| 516.1649 | `atom.pixloc` включает `bound_x/y` |
| 516.1652 | Обход для `KEEP_TOGETHER` с большими границами (`BLEND_INSET_OVERLAY`) |
| 516.1655 | `radial_blur`/`angular_blur` принимают `offset` |
| 516.1657 | `EDGE_PERSPECTIVE` (детали не сохранены) |
| 516.1659 | Вложенные visual bounds |
| 516.1663 | `SEE_PIXELS`/`SEE_BLACKNESS` отсекались |
| 516.1667 | Цветовая матрица зажимает альфу |
| 516.1674 | `wave`: исправлена амплитуда |
| 516.1678 | `client.color`-анимация теряла смещения пикселей |
| 516.1689 | Чтение альфы при цветовой матрице: `matrix[16]*255`; запись через clear row |

Открытые баги рендера (WebView2, FPS, и т.п.) — `docs/07`, раздел 5.

---

## 9. Сравнение кодбаз (grep, без построчной сверки)

Подсчёт: `grep -rP --include='*.dm' -c` с границами слова, регистрозависимо; сумма строк по всем `.dm`. Колонки — tgstation | Baystation12 | BeeStation | Paradise.

| Маркер | tgstation | Baystation12 | BeeStation | Paradise |
|---|---|---|---|---|
| `render_target` | 81 | 17 | 46 | 17 |
| `plane_master` | 248 | 0 | 107 | 60 |
| `filter(` | 14 | 28 | 26 | 5 |
| `BLEND_MULTIPLY` | 27 | 21 | 15 | 11 |
| `emissive_appearance(` | 269 | 115 | 85 | 82 |
| `shader` / `glsl` в `.dm` | 0 | 0 | 0 | 0 |

**[grep]** Числа — строки, а не вызовы: порядок величин, а не точное сравнение. Baystation12 без `plane_master`: архитектуру плейтов tgstation туда не переносить без проверки (`docs/10`).

---

## 10. Чек-лист

1. Шейдеры не искать и не писать. Использовать `filter()`, именованные фильтры (`add_filter`, `transition_filter`, `remove_filter`) и цветовые матрицы.
2. Параметры по умолчанию брать из справки; обёртки tgstation могут отличаться (раздел 2.2).
3. Большие `size` у blur и bloom на больших объектах дорогие (readme, п. 5).
4. `transform` на клиенте дорогой — не делать много на overlays/objs (readme, п. 1).
5. Для вторичного рендера: `render_target` со звёздочкой и `REF()` в имени; задать `blend_mode`, `plane`, `layer`, `vis_contents`, `mouse_opacity` явно на буфере (readme, п. 3).
6. Не использовать `SEE_BLACKNESS`/`SEE_PIXELS` для затемнения; в tgstation — плейты света.
7. Не использовать `EDGE_PERSPECTIVE`; использовать `EYE_PERSPECTIVE`.
8. Версию BYOND проверять по `docs/07`: `wave`, матрица и альфа, `KEEP_TOGETHER`, `client.color`, `SIDE_MAP`.
9. Не переносить архитектуру плейтов tgstation в другую кодбазу без проверки (`docs/10`).

---

## 11. Не проверено

- «Understanding the renderer» (`contents.html`, `notes/renderer`) — не открыто.
- Страницы переменных `render_target`, `render_source`, `plane`, `vis_contents`, `appearance_flags` в `info.html` — не открыты; сведения взяты из `contents.html`, readme и постов.
- Генераторы и частицы — только начало раздела.
- Точный код матриц в `post/2889670` — не переписан.
- `EDGE_PERSPECTIVE`: семантика взята из справки (`client.perspective`); заметки 516.1657 по нему не сверены.
- Readme tg: пункты (Texture Atlas, DirectX 9 и т.п.) в текущем README tgstation отсутствуют (см. 7.6).
- Баги рендера из трекера (`docs/07`, раздел 5) не сверены построчно.

---

## Источники

- Справка BYOND: `https://www.byond.com/docs/ref/info.html` (чанки 0, 118–123 из 150); `https://www.byond.com/docs/ref/contents.html` (чанк 0 из 9).
- Форум: `post/2542016` (2020, Open); `post/2373990` (2018, Resolved 512.1427); `post/2580951` (513 features, Announcements); `post/2889670` (Ter13, Advanced Rendering).
- tgstation master (sha 56281fc): `code/__HELPERS/filters.dm`, `code/datums/datum.dm`, `code/__DEFINES/layers.dm`, `code/__DEFINES/lighting.dm`, `code/__HELPERS/lighting.dm`, `code/__HELPERS/ref.dm`, `code/__DEFINES/blend_modes.dm`, `code/__DEFINES/_flags.dm`, `code/__DEFINES/sight.dm`, `code/__DEFINES/colors.dm`, `code/_onclick/hud/rendering/` (включая `_render_readme.md`).
- BeeStation-Hornet master (sha 149c029): `code/__DEFINES/client_eye.dm`.
- `docs/07-patches-and-versions.md`, `docs/10-codebase-differences.md`.
