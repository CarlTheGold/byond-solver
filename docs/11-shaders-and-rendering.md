# 11. Шейдеры, фильтры и рендеринг в BYOND/SS13

Этот файл отвечает на вопрос «как в BYOND делают шейдерные эффекты». Короткий ответ: **пользовательских шейдеров (GLSL/HLSL) в DM нет**. Эффекты строятся из встроенных фильтров (`filter()`), цветовых матриц (`color`), `transform`, плоскостей (`plane`) и `render_source`/`render_target`.

Пометки:
- **[код tg]** — проверено по `code/` tgstation master (sha 56281fc), путь относительно `code/`.
- **[notes 516]** / **[notes 515]** — проверено по заметкам к версии BYOND (`docs/07`).
- **[форум]** — пост на byond.com, прочитан полностью или по сниппету (см. строку).
- **[readme tg]** — `code/_onclick/hud/rendering/_render_readme.md` в tgstation. Это внутренняя документация tgstation, она частично устарела (см. 5.3).
- **[не проверено]** — утверждение не сверено с первоисточником.

---

## 1. Есть ли шейдеры

- В tgstation, BeeStation, Paradise и Baystation12 в `.dm` нет ни одного `shader`/`glsl`-вызова (grep по `.dm`, 0 во всех четырёх). **[код tg]**
- Запрос на пользовательские шейдеры подавался на форум: «Custom Shaders?» (post 2542016, 2020). Lummox JR ответил, что для этого нужно менять рендер-конвейер, а игры должны будут поставлять HLSL и GLSL версии. Подробности: **[форум]** `https://www.byond.com/forum/post/2542016`. Статус в ответе на момент чтения — не назначен. Не утверждайте, что шейдеры добавлены.
- Старый тред (2015, `forum?post=1903382`) содержит надежду Lummox на шейдеры, но не подтверждает их появление. **[форум]**
- Вывод для агента: для «шейдерного» эффекта используйте фильтр из списка ниже или комбинацию фильтров, `color` и `transform`. Не ищите шейдерный код в проекте. **[код tg]** (grep `shader` пуст)

---

## 2. Фильтры

### 2.1 Список фильтров и параметры по умолчанию

Источник — `GLOBAL_LIST_INIT(master_filter_info, ...)` в `code/__HELPERS/filters.dm`. Это список, которым tgstation описывает фильтры для UI. **[код tg]** Имена параметров и значения по умолчанию здесь — **как их использует tgstation**. Полная сигнатура из справки BYOND по каждому фильтру в этом файле не сверена (см. раздел 7).

| Фильтр (`type=`) | Параметры по умолчанию (tgstation) | Флаги |
|---|---|---|
| `alpha` | `x=0, y=0, icon=ICON_NOT_SET, render_source="", flags=NONE` | `MASK_INVERSE`, `MASK_SWAP` |
| `angular_blur` | `x=0, y=0, size=1` | — |
| `blur` | `size=1` | — |
| `bloom` | `threshold=COLOR_BLACK, size=1, offset=0, alpha=255` | — |
| `color` | `color=matrix(), space=FILTER_COLOR_RGB` | space: `FILTER_COLOR_RGB`, `_HSV`, `_HSL`, `_HCY` |
| `displace` | `x=0, y=0, size=null, icon=ICON_NOT_SET, render_source="", flags=NONE` | `FILTER_OVERLAY` |
| `drop_shadow` | `x=1, y=-1, size=1, offset=0, color=COLOR_HALF_TRANSPARENT_BLACK` | — |
| `layer` | `x=0, y=0, icon=ICON_NOT_SET, render_source="", flags=FILTER_OVERLAY, color=COLOR_WHITE, transform=null, blend_mode=BLEND_DEFAULT` | `FILTER_OVERLAY`; blend: `BLEND_DEFAULT/OVERLAY/ADD/SUBTRACT/MULTIPLY/INSET_OVERLAY` |
| `motion_blur` | `x=0, y=0` | — |
| `outline` | `size=0, color=COLOR_BLACK, flags=NONE` | `OUTLINE_SHARP`, `OUTLINE_SQUARE` |
| `radial_blur` | `x=0, y=0, size=0.01` | — |
| `rays` | `x=0, y=0, size=16, color=COLOR_WHITE, offset=0, density=10, threshold=0.5, factor=0, flags=FILTER_OVERLAY\|FILTER_UNDERLAY` | `FILTER_OVERLAY`, `FILTER_UNDERLAY` |
| `ripple` | `x=0, y=0, size=1, repeat=2, radius=0, falloff=1, flags=WAVE_BOUNDED` | — |
| `wave` | `x=0, y=0, size=1, offset=0, flags=WAVE_SIDEWAYS/WAVE_BOUNDED` | — |

Фильтры из форума и справки (**[форум]** post 2580951, 513): `blur`, `motion_blur`, `outline`, `drop_shadow` — с 512; `wave` (512.1427); `radial_blur`, `angular_blur`, `ripple`, `displace`, `color`, `alpha`, `rays`, `layer` — 513. Список фильтров в справке «Filter effects» (`docs/ref/contents.html`, чанк 0): Alpha mask, Angular blur, Bloom, Color matrix, Displacement map, Drop shadow, Gaussian blur, Layering, Motion blur, Outline, Radial blur, Rays, Ripple, Wave. **[справка]**

Соответствие названий справки и типов: по коду tgstation `Displacement map` — это `displace`, `Color matrix` — `color`. Тип в DM записывается строкой: `filter(type="displace", ...)`. Соответствие не сверено по тексту справки. **[код tg]**

### 2.2 Вызов `filter()`

Примеры из кода tgstation (**[код tg]**):

```dm
// цветная тень у предмета (__DEFINES/colors.dm:393)
#define AMBIENT_OCCLUSION filter(type="drop_shadow", x=0, y=-2, size=4, color="#04080FAA")
// размытие (__DEFINES/colors.dm:395)
#define GAUSSIAN_BLUR(filter_size) filter(type="blur", size=filter_size)
// маска по альфе, инверсная (__HELPERS/icons.dm:1103)
appearing_part.filters = filter(type="alpha", icon=icon('icons/effects/alphacolors.dmi', "white"), y=0, flags=MASK_INVERSE)
// цветовая матрица с HSV (modules/art/statues.dm:556)
target_appearance_with_filters.filters = filter(type="color", color=greyscale_with_value_bump, space=FILTER_COLOR_HSV)
```

`filter()` возвращает значение фильтра; его можно положить в `filters` (список). В tgstation прямой `filter(...)` встречается в 14 местах; основная часть кода работает через `add_filter`.

### 2.3 Именованные фильтры: `add_filter`, `transition_filter`, `remove_filter`

Tgstation хранит фильтры по имени, чтобы не путаться с индексами (`datums/datum.dm`):

```dm
/datum/proc/add_filter(name, priority, list/params, update = TRUE)     // :327
/datum/proc/add_filters(list/list/filters, update = TRUE)              // :358
/datum/proc/transition_filter(name, list/new_params, time, easing, loop) // :431
/datum/proc/get_filter(name)                                           // :484
/datum/proc/get_filter_data(name, copy_data = TRUE)                    // :490
/datum/proc/remove_filter(name_or_names, update = TRUE)                // :496
```

- `add_filter` заменяет старый фильтр с тем же именем (это проверено по коду: цикл по `filter_data` сравнивает `name`). **[код tg]**
- `priority` задаёт порядок: фильтры сортируются по нему (`BINARY_INSERT_DEFINE` с `SORT_PRIORITY_INDEX`). **[код tg]**
- `transition_filter` — анимация параметров одного именованного фильтра (54 вызова в tgstation). **[код tg]**
- В 205 местах tgstation вызывается `add_filter(`, в 112 — `remove_filter(`. **[код tg, grep]**
- Трекер: `filters` не держит ссылку на владельца (Resolved 516.1690, `docs/07`, раздел 5.2). Именованный фильтр через `add_filter`/`get_filter` не зависит от этого места, поэтому используйте его.

Пример из кода (**[код tg]** `game/` и `_onclick/hud/rendering/render_plate.dm`):

```dm
add_filter("emissive_mask", 1, alpha_mask_filter(render_source = OFFSET_RENDER_TARGET(EMISSIVE_BLOOM_MASK_RENDER_TARGET, offset)))
add_filter("emissive_bloom", 2, bloom_filter(threshold = COLOR_BLACK, size = bloom_scale, offset = ceil(bloom_scale / 2)))
```

### 2.4 Хелперы-обёртки

`code/__HELPERS/filters.dm` содержит обёртки вида `*_filter(...)`: `gauss_blur_filter`, `bloom_filter` (`:235`), `alpha_mask_filter`, `color_matrix_filter`, `displacement_map_filter`, `layering_filter`, `motion_blur_filter` и др. Используйте их, а не сырой `filter()`. Счётчики в tgstation: `alpha_mask_filter` 31, `color_matrix_filter` 39, `layering_filter` 5, `add_filter` 205. **[код tg, grep]**

### 2.5 Производительность

- Большой `size` у blur/bloom на большом объекте очень дорог. Из readme tgstation: «`blur(size=20)` — плохо». **[readme tg]** В заметках релиза 512.1427 описано исправление: blur и motion_blur с большими размерами вешали клиент; теперь при больших размерах используется несколько проходов низкого качества (исправление от Kaiochao). **[notes 512]**
- `transform` на клиенте медленный, если его много (overlays и objs). **[readme tg]**
- Маленький фильтр на маленьком объекте — дешёвый. Большой объект с маленьким фильтром работает лучше, чем маленький объект с большим фильтром. **[readme tg]**

---

## 3. Рендеринг: планы, `render_source`/`render_target`, relay

### 3.1 Планы (`plane`)

Значения из `code/__DEFINES/layers.dm` (**[код tg]**):

| Константа | Значение |
|---|---|
| `LOWEST_EVER_PLANE` | −50 |
| `WALL_PLANE` / `GAME_PLANE` / `FLOOR_PLANE` | −5 / −4 / −6 |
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

Значения плана в форуме: от −1000 до 1000. **[форум]** Расчёт смещения (`GET_NEW_PLANE`, `OFFSET_RENDER_TARGET`) — `code/__HELPERS/_planes.dm:28` и `:79`. **[код tg]**

### 3.2 Plane master и plate

- Плейн-мастер — `/atom/movable/screen/plane_master` (235 строк в 24 файлах tgstation). Он отображает группу объектов одного плана и может применять к ней фильтры. **[код tg]**
- `render_plate.dm` содержит плейты `rendering_plate/*`: `particle_weather`, `turf_lighting`, `emissive_slate`, `emissive_bloom_mask`, `emissive_bloom`, `specular_mask`, `overlay_light`, `specular`, `lighting`, `light_mask`. **[код tg]**
- Связь между плейтами: `add_relay_to(target_plane, blend_override, relay_layer, relay_color)` (`render_plate.dm:604`). Она добавляет relay с нужным blend-режимом. **[код tg]**
- Цель рендера (`render_target`) у плейт — строка с `*` в начале: `"*RENDER_PLANE_EMISSIVE_BLOOM_MASK"` и т.п. Звёздочка означает «не рисовать на карте, только в off-screen буфер». **[код tg] `__DEFINES/layers.dm:66,70,88`, [справка] `render_target`/`*`**

### 3.3 `render_source`/`render_target`

- `render_target` — объект рисуется в off-screen буфер с этим именем.
- `render_source` — объект (обычно фильтр) берёт картинку из буфера вместо своего icon. **[справка info.html; форум post 2889670]**
- Использование в tgstation (grep): `render_target` — 86 строк в 27 файлах; `render_source` — 90 строк. **[код tg, grep]**
- Поля, которые `render_source`/`render_target` **не копируют**: `blend_mode`, `plane`, `layer`, `vis_contents`, `mouse_opacity` и другие. Список из readme, не полный: «Known non copied appearance vars include: blend_mode, plane, layer, vis_contents, mouse_opacity...». **[readme tg]**
- Если плейт нужно повторить с другими значениями, их задают вручную (readme: «you will have to manually extrapolate the vars that are set»). **[readme tg]**

### 3.4 Плейн `default` и `SEE_BLACKNESS`

- `/atom/movable/screen/plane_master/default` (`plane_master_subtypes.dm`) — заглушка для плана 0. Комментарий в коде: `SEE_BLACKNESS` в tgstation не работает с форматом карты, это **SIDE_MAP** («this does not function with the SIDE_MAP map format»). **[код tg]**
- В `__DEFINES/sight.dm` строки `SEE_PIXELS` и `SEE_BLACKNESS` закомментированы. Причина — см. выше. **[код tg]**
- В 516.1663 `SEE_PIXELS`/`SEE_BLACKNESS` отсекались. **[notes 516]**
- Поэтому не используйте `SEE_BLACKNESS` для затемнения темноты в tgstation. Вместо этого используется собственный свет (раздел 4).
- Во внешних кодбазах `SEE_BLACKNESS` в ходу: BeeStation (5 файлов; `camera_advanced.dm:309`, `minebot.dm:509`), Paradise (4 файла; `unsealed_arts.dm:138`, `eyes.dm:99`). Там это флаг `sight`/`vision_flags`, а не механизм плана. **[код, grep]** Проверяйте, какой путь рендеринга используется в вашей сборке.

### 3.5 `KEEP_TOGETHER`, `BLEND_INSET_OVERLAY`, `appearance_flags`

- `KEEP_TOGETHER` (`appearance_flags`) — группирует объект и его визуальные дочерние элементы и применяет фильтры ко всей группе. В tgstation 94 вхождения. **[код tg]**
- Обёртка для нескольких источников: `ADD_KEEP_TOGETHER(x, source)` / `REMOVE_KEEP_TOGETHER(x, source)` (`__DEFINES/_flags.dm:293–305`). Она держит TRAIT_KEEP_TOGETHER и снимает флаг только тогда, когда не осталось источников. Используйте эти макросы, если к объекту может прийти несколько источников. **[код tg]**
- `BLEND_INSET_OVERLAY` (5) накладывает иконку, маскируя её фоном. В tgstation 24 вхождения. Комментарий в `__DEFINES/blend_modes.dm:25`: полезен для overlay у объекта с `KEEP_TOGETHER` или для layering-фильтра. **[код tg]**
- Заметки: 516.1652 — для `KEEP_TOGETHER` с большими границами описан обход (workaround) с `BLEND_INSET_OVERLAY` у дочерних объектов; 516.1659 — вложенные visual bounds у `KEEP_TOGETHER`. **[notes 516]**
- `BLEND_*` — встроенные константы BYOND. В tgstation они закомментированы в `blend_modes.dm` (`// #define BLEND_ADD 2`), потому что это справочник. **Не переопределяйте их в проекте.** **[код tg]**
- `PLANE_MASTER|NO_CLIENT_COLOR` — флаги appearance у плейт (`render_plate.dm`). Имя флага говорит, что цвет клиента на них не действует; точная семантика не проверена по справке. **[код tg, не проверено по справке]**

### 3.6 `client.color`

- В tgstation `client.color` в коде не используется, кроме примера в SDQL2 (`modules/admin/verbs/SDQL2/SDQL_2.dm:96`). **[код tg]**
- 516.1678: анимация `client.color` теряла pixel offsets. **[notes 516]**
- Если нужен цвет всего экрана, используйте плейт или фильтр, а не `client.color`, либо проверьте версию BYOND (`docs/07`).

### 3.7 `EDGE_PERSPECTIVE` и `EYE_PERSPECTIVE`

- Используйте `EYE_PERSPECTIVE`. **[код tg]** В tgstation, Paradise и Baystation12 `EDGE_PERSPECTIVE` не используется (grep: 0 файлов). **[код, grep]**
- В BeeStation `EDGE_PERSPECTIVE` объявлен как ловушка: `#define EDGE_PERSPECTIVE __do_not_use_this__use_EYE_PERSPECTIVE()` (`code/__DEFINES/client_eye.dm:49`). Компилятор выдаст ошибку, если использовать. **[код BeeStation]**
- В 516.1657 `EDGE_PERSPECTIVE` упомянут в заметках. Детали в сохранённых заметках не записаны. Не используйте его без проверки по первоисточнику (`docs/07`, `notes/516`).

---

## 4. Свет и эмиссия

- Освещение tgstation — через плейты `lighting` (BLEND_MULTIPLY) и `overlay_light` (BLEND_ADD). Тени у `OVERLAY_LIGHT` при отрицательной мощности используют `BLEND_SUBTRACT`. **[код tg]**
- `emissive_appearance()` (`code/__HELPERS/lighting.dm:2`) задаёт `color` через `GLOB.emissive_color(_no_bloom)`. Используется 269 раз. **[код tg, grep]**
- Флаги эмиссии: `EMISSIVE_NO_BLOOM 1`, `EMISSIVE_BLOOM 2` (`__DEFINES/lighting.dm`). Они кодируются в зелёный и красный каналы цвета. **[код tg]**
- Типы источников света: `NO_LIGHT_SUPPORT 0`, `COMPLEX_LIGHT 1`, `OVERLAY_LIGHT 2`, `OVERLAY_LIGHT_DIRECTIONAL 3`, `OVERLAY_LIGHT_BEAM 4`. **[код tg]**
- Пороги отсечения: `LIGHTING_CUTOFF_*` (VISIBLE 0 … FULLBRIGHT 100). `set_light_cutoff` (`render_plate.dm:359`) — `color_matrix_filter` с именами `light_cutdown`/`light_cutup`. **[код tg]**
- Bloom для emissive: `DEFAULT_EMISSIVE_BLOOM_SIZE 2`, `MAXIMUM_EMISSIVE_BLOOM_SIZE 5` (`modules/client/preferences/emissive_bloom.dm:22`). **[код tg]**
- `specular`: `add_filter("specular_mask", ..., alpha_mask_filter(render_source=SPECULAR_MASK_RENDER_TARGET))` (`render_plate.dm`). **[код tg]**

Сравнение (grep, **[код, grep]**; построчно не сверено). Файлы: `render_target` / `plane_master`: tgstation 27 / 24; Baystation12 7 / 0; BeeStation 18 / 20; Paradise 6 / 14. Строки `filter(`: tgstation 14 (в 8 файлах), Baystation12 28, BeeStation 26, Paradise 5. Не переносите архитектуру tgstation в Baystation12 без проверки.

---

## 5. Версии BYOND и «шейдерные» баги

### 5.1 Изменения, которые меняют картинку

| Версия | Что | Что сделать |
|---|---|---|
| 516.1674 | `wave`: амплитуда исправлена, эффект стал сильнее (примерно вдвое) | Пересмотрите параметры `wave` в существующих эффектах |
| 516.1689 | Чтение `alpha` при цветовой матрице: `matrix[16]*255`; запись через clear row | Не полагайтесь на старое чтение альфы |
| 516.1667 | Цветовая матрица: альфа зажимается в 0–255 | — |
| 516.1648 | `render_source` и `SIDE_MAP`/`ISOMETRIC_MAP` — якорь в левом нижнем углу | Пересчитайте смещения |
| 516.1649 | `atom.pixloc` включает `bound_x/y` | Пересчитайте координаты |
| 516.1655 | `radial`/`angular blur` принимают аргумент `offset` | — |
| 516.1663 | `SEE_PIXELS`/`SEE_BLACKNESS` отсекались | Не используйте |
| 516.1678 | `client.color` анимация теряла pixel offsets | — |
| 516.1657 | `EDGE_PERSPECTIVE` (детали см. 3.7) | — |

Источники: `docs/07`, раздел 2.2. Здесь перечислены только те пункты, которые касаются рендеринга.

### 5.2 Открытые баги рендера (по трекеру)

`docs/07`, раздел 5: WebView2 error 0x80010108 (Open), скачки FPS при переходах CPU (Open). Статусы на 2026-12-08, см. `docs/07`.

### 5.3 Устаревшие утверждения readme tgstation

- «DirectX 9» и «Lummox said he will change the renderer for 515» — устаревшие фразы; на момент чтения не подтверждены. Не используйте как факт.
- В readme сказано «`displacement filter` использует normal maps, а не displacement maps» (`readme tg`, п. 11). Это заявление tgstation; справка BYOND по этому пункту не сверена. **[не проверено]**
- В readme упомянута функция `relay_render_to_plane`. В коде tgstation её **нет**; есть `add_relay_to` (`render_plate.dm:604`). **[код tg]** Используйте `add_relay_to`.

---

## 6. Чек-лист для агента

1. Не ищите и не пишите шейдеры. Используйте `filter()` с именованными фильтрами (`add_filter`, `transition_filter`, `remove_filter`).
2. Для нескольких эффектов на одном объекте используйте `priority`, а не индексы.
3. Для группы объектов с фильтром — `KEEP_TOGETHER` через `ADD_KEEP_TOGETHER`/`REMOVE_KEEP_TOGETHER`.
4. Для вторичного рендера — `render_target` со звёздочкой (`"*NAME"`) и `render_source` в фильтре. Не забудьте, что `blend_mode`, `plane`, `layer`, `vis_contents` не копируются. **[readme tg]**
5. Не используйте `SEE_BLACKNESS` и `SEE_PIXELS` для затемнения. Используйте плейты света (tgstation) или свой механизм.
6. Не используйте `EDGE_PERSPECTIVE`. Используйте `EYE_PERSPECTIVE`.
7. Не переопределяйте `BLEND_*`.
8. Большие `size` у blur/bloom на больших объектах — тормоза. Уменьшайте или меняйте структуру.
9. Проверяйте версию BYOND по `docs/07` раздел 2.2: `wave`, альфа при матрице, `KEEP_TOGETHER`.
10. Не копируйте архитектуру плейтов tgstation в другую кодбазу без проверки (`docs/10`).

---

## 7. Что не проверено

- **Сигнатуры фильтров из справки BYOND** (`wave`, `radial_blur`, `angular_blur`, `color`, `displace`, `rays`). Прочитан только чанк 0 из 9 страницы `docs/ref/contents.html` (оглавление). Страница `docs/ref/info.html` имеет 150 чанков, раздел `filter` не найден. Параметры в разделе 2.1 взяты из `master_filter_info` в tgstation, а не из справки. Сверяйте по справке, прежде чем утверждать.
- **«Understanding the renderer»** в справке BYOND — не прочитан полностью.
- **Форумный тред «Advanced Rendering»** (Ter13, `post/2889670`, Sep 2023; ред. Jun 2024) — прочитан только chunk 0 из 4. Он содержит пример emissive-плейта с color matrix и `render_target = "*emissiveplane"` и фильтр `layer` с `alpha` (`MASK_INVERSE`). Веб-страница помечена как непроверенный источник.
- **Заметки 516.1657 про `EDGE_PERSPECTIVE`** — детали не сохранены.
- **Сравнение кодбаз по `render_target`/`plane_master`/`filter(`** — только grep, построчно не сверено.

---

## Источники

- `code/__HELPERS/filters.dm`, `code/datums/datum.dm`, `code/__DEFINES/layers.dm`, `code/__DEFINES/lighting.dm`, `code/__HELPERS/lighting.dm`, `code/__DEFINES/blend_modes.dm`, `code/__DEFINES/_flags.dm`, `code/__DEFINES/sight.dm`, `code/_onclick/hud/rendering/` (tgstation master, sha 56281fc).
- `code/_onclick/hud/rendering/_render_readme.md` (tgstation).
- `code/__DEFINES/client_eye.dm` (BeeStation-Hornet master, sha 149c029).
- `https://www.byond.com/docs/ref/info.html` (renderer, filter), `https://www.byond.com/docs/ref/contents.html` (оглавление «Filter effects»).
- Форум: `post/2542016` (шейдеры, feature request), `post/2373990` (wave, 512.1427), `post/2580951` (513 features), `post/2889670` (Advanced Rendering, частично).
- `docs/07-patches-and-versions.md` (раздел 2.2 и 5).
