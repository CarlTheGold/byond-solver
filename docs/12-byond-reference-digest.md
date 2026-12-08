# Дайджест официальной справки BYOND (`info.html`)

Источник: `https://www.byond.com/docs/ref/info.html` (150 чанков) и оглавление `https://www.byond.com/docs/ref/contents.html` (9 чанков).
Это **конспект**, а не копия справки. Для точных сигнатур и полного текста используйте первоисточник.
Ссылки на разделы даны в виде `[справка: раздел]`.

## Статус чтения

| Диапазон чанков | Раздел справки | Статус |
|---|---|---|
| info 0 | начало: комментарии, garbage collection, cache, icons, icon arithmetic | прочитано, конспект есть |
| info 1–149 (все) | полное чтение справки завершено; разделы по диапазонам ниже | прочитано, конспект есть |
| info 1–32 | mouse, null, preprocessor, #pragma, text, sound, area, atom, movable, движение, New, Stat, vars(atom), overlays, pixel_*, plane, render_*, transform, vis_*, x/y/z, callee, client (procs до MouseUp) | прочитано, конспект есть |
| info 33–50 | client procs (MouseWheel…Stat, Topic), client vars, database, datum, exception, icon, image, list, map, matrix | прочитано, конспект есть |
| info 51–58 | matrix (ops, procs), mutable_appearance, mob, obj, operators (полный список, `*` / `+` / `/` таблицы) | прочитано, конспект есть |
| info 59–66 | `::`, `:=`, `.`/`:`, `?.`/`?:`/`?[]`, `in`, пути, `^`/`|`/`~`, перегрузка операторов, pixloc, procs, `..()`, ASSERT/CRASH, abs–arglist (`animate`, `alist`, `alert`) | прочитано, конспект есть |
| info 67–74 | arglist, named args, astype, block, bound_pixloc, bounds, browse, call/call_ext (строка, Byondapi, await), ceil/floor, ckey, clamp, cmptext, copytext, del, file/fcopy/fdel, filter, findtext, for | прочитано, конспект есть |
| info 75–82 | for (список, числовой, ключ-значение, loop proc), fract, ftime, ftp, generator, get_* (dir, dist, step…), goto, gradient, hascall, hearers, html_*, icon, icon_states, if, image, initial, input, is* (проверки), istype, jointext, json_*, length, lerp, link, list, list2params, load_ext, load_resource, locate, log, lowertext, matrix, max/min, md5, missile, nameof, new, newlist | прочитано, конспект есть |
| info 83–90 | модифицированные типы, noise_hash, nonspantext/spantext, num2text, obounds/ohearers/orange/oviewers, output, params2list, pick/prob, pixloc, rand/rand_seed, range, ref/refcount, regex/REGEX_QUOTE, replacetext, return, rgb/rgb2num, roll, round, run, settings, background/waitfor, sha1, shell, shutdown, sign/sin, sleep, sorttext, sound, spawn, splicetext/splittext, sqrt, startup, stat/statpanel, step* | прочитано, конспект есть |
| info 91–98 | `step_towards`/`switch`/`tan`/`text*`/`throw`/`try`/`time2text`/`trimtext`/`trunc`/`turn`/`typesof`/`uppertext`/`url_*`/`values_*`/встроенные переменные процедур/`vector`/`view`/`viewers`/`walk*`/`while`/`winclone`/`winexists`/`winget`/`winset`/`winshow`/regex | прочитано, конспект есть |
| info 99–106 | regex-переменные, savefile (все процедуры/переменные), sound (все переменные), turf, модификаторы (`const`/`final`/`global`/`tmp`), vector (все), verbs | прочитано, конспект есть |
| info 107–114 | verb-аргументы и `set`, world-процедуры (Export/Topic/Reboot/GetConfig/IsBanned/медали/очки/кредиты/Tick/Profile), начало world-переменных (до `tick_usage`) | прочитано, конспект есть |
| info 115–123 | world-переменные (`game_state`…`visibility`), Big icons, Color gradient, Color matrix, фильтры, генераторы, gliding (начало) | прочитано, конспект есть |
| info 124–131 | gliding (продолжение), HUD, изометрия (формула размера), числа (float32), частицы, pixel movement, projection matrix, regex (синтаксис), renderer, side-view, tiled icons, topdown, TOPDOWN_LAYER, Unicode, skins, клиентские команды | прочитано, конспект есть |
| info 132–139 | клиентские команды `.sound`/`.winset`, embedded winget (`as`-форматы), все контролы skin и параметры, macros (клавиши, геймпад, мышь) | прочитано, конспект есть |
| info 140–149 | параметры skin (`enable-http-images` … `zoom-mode`), Appendix: Byondapi, CSS-атрибуты, HTML-цвета, цветовые пространства, `stddef.dm` (указатель) | прочитано, конспект есть |
| contents 0–8 | оглавление полностью (все разделы, процедуры, переменные, операторы, особые заметки, appendix) | прочитано; сверка имён: все 351 имён из оглавления упомянуты в `docs/12` (скрипт-проверка) |

## Начало справки и сборка мусора (info 0)

- Комментарии: `//` до конца строки; `/* ... */` **вложенные** допустимы. **[справка: comment]**
- Сборка мусора: счётчик ссылок. Циклические ссылки не удаляются (нужно обнулить или `del`). Объект с работающими/спящими процедурами удерживается через `src`. `world.contents` не считается ссылкой. Объект удаляется, когда `loc = null`, без содержимого и без других ссылок. **Моб с непустым `key` и любой объект с непустым `tag` не удаляются GC.** Турфы и области GC сейчас не удаляет. `del` убивает объект и обнуляет все ссылки на него. При завершении мира все объекты уничтожаются. **[справка: garbage collection]**
- Ресурсы: `'file.dmi'` (иконки: `.dmi .bmp .png .jpg .gif`), звуки — в кэше `.rsc`. Компилятор использует существующий кэш. Можно поставлять `.dm` и `.rsc` без отдельных файлов. Лишние `.rsc` подключаются через `#include`. Неиспользуемые ресурсы чистятся по `world.cache_lifespan`. **[справка: cache]**
- Арифметика иконок (`icon += I`, `icon *= 0.5`, `icon -= I`) постепенно выводится; рекомендуется объект `/icon` и `color`/`transform`. **[справка: icon arithmetic]**

## Atom: переменные и процедуры (info 18–24)

- `New(loc)` у атома: вызывается после создания и инициализации переменных. `loc` берётся из первого позиционного аргумента или из именованного `loc=`, даже если в переопределении другое имя. Пример: `birthdate = world.realtime` в `New()`, затем `return ..()`. **[справка: New]**
- `Stat()`: вызывается клиентом периодически. Пример: `stat("health", health)`, `statpanel("Inventory", contents)`. **[справка: Stat]**
- `MouseUp(location, control, params)`; `MouseWheel(delta_x, delta_y, location, control, params)`. Положительные значения — вправо/вверх. **[справка: MouseUp, MouseWheel]**
- `alpha`: 0–255, по умолчанию 255. Влияет на оверлеи и `maptext`, если не задан `RESET_ALPHA`. **[справка: alpha]**
  - При цветовой матрице: чтение `alpha` = 16-й элемент матрицы ×255, с зажимом в 0–255. Запись `alpha` перезаписывает строку альфы: `alpha=255` → `0 0 0 1`, `alpha=51` → `0 0 0 0.2`.
- `appearance`: копирует внешний вид. Копируются `alpha`, `color`, `icon`, `layer`, `maptext*`, `pixel_*`, `plane`, `render_source/target`, `transform`, `overlays`, `underlays`, `vis_flags` и т. д. Не копируются `density`, `dir`, `screen_loc`, `verbs` (их копирует `/mutable_appearance`). **[справка: appearance]**
- `appearance_flags` — битовые флаги (через `+` или `|`):
  - `LONG_GLIDE` — диагональ занимает столько же времени, сколько прямая (иначе в √2 дольше).
  - `RESET_COLOR`, `RESET_ALPHA`, `RESET_TRANSFORM` — оверлей не наследует цвет, альфу, трансформацию родителя. Не действуют под `KEEP_TOGETHER`, если у потомка нет `KEEP_APART`.
  - `NO_CLIENT_COLOR` — игнорировать `client.color`. Наследуется оверлеями.
  - `KEEP_TOGETHER` — рисовать родителя с оверлеями и подложками одним слоем. Фильтры применяются после композита. Для атомов с «волосами/экипировкой», которые должны гаснуть вместе. Дорогой флаг, использовать только когда нужно. Потомки в другой плоскости получают `KEEP_APART` автоматически.
  - `KEEP_APART` — вынести потомка из `KEEP_TOGETHER` (например, полоску здоровья).
  - `PLANE_MASTER` — группирует все объекты плоскости, рисует их на временную поверхность размером с экран, затем накладывает поверх сцены. Сам мастер не рисуется, но его `color`, `transform`, `blend_mode` учитываются. Пример из справки: плоскость 2 с `BLEND_MULTIPLY`, `color = list(null,null,null,null,"#333f")` для затемнения 20% + `BLEND_ADD` для светильников (`spotlight.dmi` 96×96, `pixel_x/y = -32`).
  - `mouse_opacity` у `PLANE_MASTER`: 0 — вся плоскость прозрачна для мыши; 1 — плоскость прозрачна, объекты используют свой `mouse_opacity`; 2 — всё кликабельно, включая сам мастер.
  - `TILE_BOUND` — видимость по `loc`, а не по перекрытию тайла (наследуется оверлеями). Также отключает добавление границы для больших иконок на краю карты.
  - `PIXEL_SCALE` — ближайший сосед при `transform` (пиксель-арт), вместо билинейной выборки.
  - `PASS_MOUSE` — при `render_source` мышь попадает в источник, а не в сам атом.
  - `TILE_MOVER` — атом привязан к сетке, как в `TILE_MOVEMENT_MODE`, независимо от `world.movement_mode`.
- `blend_mode` (по умолчанию 0, `BLEND_DEFAULT` = как у `BLEND_OVERLAY` для самого атома):
  - `BLEND_OVERLAY`, `BLEND_ADD`, `BLEND_SUBTRACT*`, `BLEND_MULTIPLY*`, `BLEND_INSET_OVERLAY*†` (`*` — только в аппаратном режиме рендера, не в редакторе карт; `†` — маска по альфе).
  - Наследуется оверлеями, если они не переопределили. `BLEND_INSET_OVERLAY` полезен для `KEEP_TOGETHER` и для фильтра `layer`. **[справка: blend_mode]**
- `color`: `null` (белый) или цвет `rgb()` (например, `"#00ff00"`), или цветовая матрица (список). Умножается на иконку и `maptext`. Если в цвете есть альфа, `alpha` меняется одновременно. Чтение матрицы возвращает **20 элементов** (копия). Поэтому `color[9] = 0.5` не работает: нужно прочитать, изменить и записать обратно. **[справка: color]**
- `contents`: только `obj`/`mob` (для `/area` — также турфы). Прямое содержимое, не вложенное. Объект с большой иконкой или `step_x` может быть в `contents` нескольких турфов (через `locs`). Перебор `for(var/turf/T in area)` проходит все турфы мира — в большом мире не делать. **[справка: contents]**
- `density`: 0, для моба 1. Два плотных объекта не занимают одно место. **[справка: density]**
- `desc`: `null` по умолчанию. **[справка: desc]**
- `dir`: `SOUTH` по умолчанию. Для иконок с 4 направлениями диагональ выбирает ближайшее предыдущее направление. **[справка: dir]**
- `filters`: список фильтров (по умолчанию пустой список). Можно присвоить один фильтр, список или `null`. Именованный фильтр: `filter(type="...", name="drunk_blur")`, доступ `filters["drunk_blur"]`. Повторное добавление с тем же именем **заменяет** старый. Удаление по имени: `filters -= "foo"` или `filters -= filters["foo"]`. Фильтры применяются после композита `KEEP_TOGETHER`, в том числе к `maptext`. Пример: `obj/blurry` с `filters = filter(type="blur", size=1)`. **[справка: filters]**
- `gender`: `"neuter"` (по умолчанию), `"male"`, `"female"`, `"plural"`; константы `NEUTER`, `MALE`, `FEMALE`, `PLURAL`. Влияет на `\he`, `\his` и т. п. **[справка: gender]**
- `icon`: иконка, по умолчанию `null`. Для динамической иконки, назначенной в переменную, BYOND кладёт её в кэш `.rsc`. Сравнение `usr.icon == MyIcon` не сработает без `fcopy_rsc()`. Во время выполнения можно назначить `file("wall.dmi")`, но это добавляет файл в кэш и занимает время. **[справка: icon]**
- `icon_state`: `null` по умолчанию. Если состояния нет в файле, показывается `null`-состояние (если есть). **[справка: icon_state]**
- `icon_w`, `icon_z` (по умолчанию 0): якорь иконки от юго-западного угла. Увеличение `icon_w` сдвигает иконку влево, `icon_z` — вниз. Не наследуется оверлеями, картинками и `vis_contents`. Заменяют `bound_x`/`bound_y`, которые применялись непоследовательно. **[справка: icon_w, icon_z]**
- `infra_luminosity`: видимость в темноте для мобов с инфракрасным зрением. 0 — нет; 1 — с той же позиции; 2 — с соседней; и т. д. **[справка: infra_luminosity]**
- `invisibility`: 0–101, 101 — абсолютная невидимость (исключается из списков аргументов verb). Моб видит до уровня `see_invisible`. **[справка: invisibility]**
- `layer`: по умолчанию `AREA_LAYER` (1), `TURF_LAYER` (2), `OBJ_LAYER` (3), `MOB_LAYER` (4); снаряды и картинки — `FLY_LAYER` (5). Пример: `layer = MOB_LAYER+1`. `FLOAT_LAYER` у оверлея берёт слой атома. В `ISOMETRIC_MAP` и `SIDE_MAP` слой не главный, его перекрывает расстояние; `TOPDOWN_LAYER` показывает часть карты сверху. `atom.plane` приоритетнее `layer`. **[справка: layer]**
- `loc`: контейнер (атом или `null`). Для областей всегда `null`. **[справка: loc]**
- `luminosity`: целое 0–6. Для областей любое ненулевое значение освещает все объекты внутри. **[справка: luminosity]**
- `maptext`: текст поверх атома (по умолчанию `null`). Ширина/высота по умолчанию — размер тайла из `world.icon_size`. Поддерживает HTML/CSS-подмножество, цвет `#rrggbbaa`. Прозрачность ниже 50% не рисуется без аппаратного рендера. Ссылки `<a>` работают: клик вызывает ссылку и события `MouseDown`/`Click`. `maptext_x`/`maptext_y` — смещение в пикселях вправо и вверх. **[справка: maptext]**
- `mouse_drag_pointer` (по умолчанию 0), `mouse_drop_pointer` (1), `mouse_over_pointer` (0): визуальные указатели. `mouse_drop_zone` (0): `1` — объект принимает перетаскивание. Указатели не влияют на поведение, его задают процедуры. **[справка: mouse pointers]**
- `mouse_opacity`: 0 — прозрачен для мыши; 1 — непрозрачен там, где непрозрачна иконка (по умолчанию); 2 — полностью непрозрачен. Оверлеи и картинки используют `mouse_opacity` родителя. `vis_contents` учитывают свой. **[справка: mouse_opacity]**
- `name`: по умолчанию имя типа с заменой `_` на пробел. **[справка: name]**
- `opacity`: 0 или 1, блокирует свет. **[справка: opacity]**
- `overlays`: список простых иконок поверх основной. Элементы напрямую не читаются, но `+=`, `-=`, `Add`, `Remove`, `Cut` работают. **[справка: overlays]**

## Оверлеи, пиксели, плоскости, визуальное содержимое (info 25–32)

- `overlays`: снимок внешнего вида на момент добавления (объект-оверлей не обновляется). `FLOAT_LAYER` (-1) и любое отрицательное значение — оверлей «плавает» с слоем атома; между собой оверлеи сортируются по своим отрицательным значениям (-2 ниже -1). Пример из справки: `ARMOR_LAYER = FLOAT_LAYER-1`, `CLOTHES_LAYER = FLOAT_LAYER-2`. Альтернатива — собрать список в нужном порядке и присвоить `overlays = L`. **[справка: overlays]**
- `override` (только у `image`): если 1, картинка показывается **вместо** атома и его оверлеев. Наследует `color`, `alpha`, `transform`, `appearance_flags`, если свои не заданы. **[справка: override]**
- `pixel_x`, `pixel_y`: сдвиг иконки в пикселях; для тайла 32 px диапазон ±32 (больше не гарантировано за краем карты). У оверлеев и картинок свои смещения. Чисто визуально: не влияет на столкновения и `view()`. **[справка: pixel_x, pixel_y]**
- `pixel_w`, `pixel_z`: то же, но для isometric и side-view. В topdown ведёт себя как `pixel_x/y`, но не поворачивается вместе с `client.dir`. **[справка: pixel_w, pixel_z]**
- `pixloc` (только чтение у area и turf, запись у movable): позиция по `loc`, `step_x`, `step_y`, `bound_x`, `bound_y`; `null` если не на турфе. Возвращаемое значение — копия, `p.step_x += 12` не меняет объект, а `obj.pixloc += vector(12,0)` меняет. Эквивалент `bound_pixloc(src, SOUTHWEST)`. **[справка: pixloc]**
- `plane`: по умолчанию `FLOAT_PLANE`; допустимо целое от -10000 до 10000 или `FLOAT_PLANE+p`. Значение `plane` приоритетнее `layer`. Положительные рисуются выше, отрицательные — ниже. `FLOAT_PLANE` у оверлея и картинки берёт плоскость родителя; без родителя — 0. Почти заменяет `EFFECTS_LAYER` и `BACKGROUND_LAYER`. **[справка: plane]**
- `render_source` (строка): рендерер берёт видимый на карте объект с таким же `render_target` и рисует его вместо своей иконки. Цвет, трансформация, фильтры и `appearance_flags` применяются. Оверлеи и визуальное содержимое тоже рисуются. Мышь попадает в сам объект, а не в источник (для источника нужен `PASS_MOUSE`). Источник должен быть виден игроку. Якорь — юго-запад. **[справка: render_source]**
- `render_target` (строка): объект рисуется в «слот» (slate), который можно переиспользовать. Если строка начинается с `*`, объект не рисуется на карте, но попадает в слот. Пиксель-переменные `PLANE_MASTER` при повторном рисовании как `render_source` не применяются. Если карт несколько (`map_control`), источник работает только на той же карте. **[справка: render_target]**
- `suffix`: строка после имени в панелях статуса. **[справка: suffix]**
- `text` (по умолчанию первая буква имени): символ для текстового клиента. Несколько символов = «текстовый фильм», каждый показывается 0,1 с. `<font bgcolor=...>` задаёт фон. **[справка: text]**
- `transform`: аффинная матрица 3×3 относительно центра иконки; на `maptext` не действует. Чтение возвращает копию. `turn(src.transform, 45)`, `src.transform *= 2`, `matrix().Turn(45)`, `Scale(2,2)`. `null` сбрасывает. Допустим список из 6 чисел. **[справка: transform]**
- `underlays`: как `overlays`, но обрабатываются первыми. С отрицательным слоем оказываются под объектом. На карте в редакторе при стопке турфов верхний — турф, остальные — underlays. **[справка: underlays]**
- `verbs`: список verbs объекта; `+=`/`-=`. **Не сохраняется в savefile автоматически.** Пример: `verbs += /mob/proc/kazaam`. **[справка: verbs]**
- `vis_contents`: визуальное содержимое. Элементы — турфы, movable и картинки. Выглядит как оверлей, но это самостоятельный объект: клик по нему не считается кликом по родителю, у него свой `mouse_opacity`. Не влияет на `view()`, `range()` и доступность verbs. Нахождение в списке считается ссылкой для GC. При нескольких турфах смещения (`pixel_x/y`) применяются автоматически. Большие блоки в `vis_contents` дороги. **[справка: vis_contents]**
- `vis_flags` (для турфов, объектов и мобов): `VIS_INHERIT_ICON`, `VIS_INHERIT_ICON_STATE`, `VIS_INHERIT_DIR`, `VIS_INHERIT_LAYER`, `VIS_INHERIT_PLANE`, `VIS_INHERIT_ID` (ведёт себя как обычный оверлей, в том числе `mouse_opacity` родителя), `VIS_UNDERLAY`, `VIS_HIDE`. `VIS_INHERIT_ICON/ICON_STATE/DIR/ID` наследуют флаг «движется» у контейнера. **[справка: vis_flags]**
- `vis_locs`: список родителей, в чьём `vis_contents` объект находится. Не считается ссылкой для GC. **[справка: vis_locs]**
- `x`, `y`, `z`: присваивать можно, но не рекомендуется. Лучше `locate()` и `Move()`. Для областей на карте — турф с минимальными `z`, `y`, `x`. **[справка: x, y, z]**
- `callee` — примитивный тип для работающей/спящей процедуры. Получить через `callee` или `caller`. Поля: `args`, `caller`, `category`, `desc`, `file`, `line`, `name`, `proc`, `src`, `type`, `usr`. `file` и `line` — только если компилировано с `DEBUG`. Пример обработчика `world/Error(err)` со стеком вызовов. Список `args` — изменяемый и влияет на процедуру. **[справка: callee]**
- `client`: объект игрока. Переназначение `N.client = M.client` вызывает `M.Logout()` и `N.Login()`. Установка `key` моба даёт то же. Допустимо добавлять vars, procs и verbs клиенту. **[справка: client]**
- Процедуры `client` (список): `AllowUpload`, `Center`, `CheckPassport`, `Click`, `Command`, `DblClick`, `Del`, `East`, `Export`, `GetAPI`, `Import`, `IsByondMember`, `MeasureText`, `MouseDown`, `MouseDrag`, `MouseDrop`, `MouseEntered`, `MouseExited`, `MouseMove`, `MouseUp`, `MouseWheel`, `Move`, `New`, `North`, `Northeast`, `Northwest`, `RenderIcon`, `SendPage`, `SetAPI`, `SoundQuery`, `South`, `Southeast`, `Southwest`, `Stat`, `Topic`, `West`. **[справка: procs (client)]**
  - `AllowUpload(filename, filelength)`: по умолчанию 1. Пример: отказ при `filelength >= 524288` (512 КБ).
  - `Center()`: вызывается клавишей центра; по умолчанию `walk(usr, 0)`.
  - `CheckPassport(id)`: подписка на запись хаба. Возвращает дни (округлено вверх) или `-1` для пожизненной. Для Steam — `"steam:NNNNNN"`. **[справка: CheckPassport]**
  - `Click(object, location, control, params)`: по умолчанию вызывает `object.Click(location, control, params)`. В аргументах `location` может быть устаревшим из-за лага. **[справка: Click (client)]**
  - `Command(command)`: вызывается, если команда не распознана как verb, и для telnet-подключений. Текст не интерпретируется (кавычки и `\` приходят как есть). **[справка: Command]**
  - `Del()`: при отключении. По умолчанию вызывает `mob.Logout()`. Моб не удаляется сам. **[справка: Del (client)]**
  - `Export(file)` / `Import(query)`: клиентский файл, привязанный к `world.hub`. Без аргумента `Export()` удаляет файл. Общий доступ для миров с одинаковым `hub`. Не для секретов. **[справка: Export, Import]**
  - `GetAPI(api, key)`: только Steam. Ключи: `"id"`, `"name"`, `"stat: Name"`, `"achievement: Name"`, `"achievement-data: Name"`, `"achievements"`. Возвращает `null` при ошибке. **[справка: GetAPI]**
  - `IsByondMember()`: дни (округлено вверх) или `-1` для пожизненных. **[справка: IsByondMember]**
  - `MeasureText(text, style, width=0)`: возвращает `"WxH"` строкой. Нужно, чтобы подобрать `maptext_width`/`maptext_height`, потому что клиенты рисуют по-разному. **[справка: MeasureText]**
  - `MouseDown/Drag/Drop/Entered/Exited/Move/Up(object, location, control, params)` — то же, что у atom, но в client порядок аргументов иной (объект первым). Для `MouseDrag` и `MouseDrop` первым идёт `src_object`. Для `MouseDown` и `MouseUp` вызывается всегда, даже над пустым местом (`object` и `location` могут быть `null`). **[справка: MouseDown (client), MouseDrag (client), MouseDrop (client)]**
  - `MouseWheel` — см. предыдущие разделы.

## Client: процедуры (продолжение, info 33–35)

- `MouseWheel(object, delta_x, delta_y, location, control, params)`: не вызывается над браузерным или прокручиваемым контролом. Для точечной обработки — `atom.MouseWheel()`. **[справка: client MouseWheel]**
- `Move(loc, dir)`: вызывается direction-процедурами; по умолчанию `src.mob.Move()` и отмена автоматического движения `walk(usr, 0)`. **[справка: client Move]**
- `New(TopicData)`: возвращает моба для подключения или `null` для отказа. Порядок по умолчанию: существующий моб с тем же key → прототип моба с тем же key → `world.mob` с именем и полом из key. Если `TopicData` не `null`, вызывается `client.Topic(TopicData)`. Пример загрузки моба из savefile в `client/New()` и сохранения в `mob/Logout()`. Для этого переменные должны быть `tmp`, иначе в файл попадёт пол большой части мира. **[справка: client New]**
- Направления `North`, `Northeast`, `Northwest`, `South`, `Southeast`, `Southwest`, `East`, `West` — возвращают 1/0 и вызывают `Move()`. **[справка: North, South…]**
- `RenderIcon(object)`: процедура клиента, возвращает кэш-файл (не `/icon`). Учитывает оверлеи, картинки, `vis_contents`, `maptext`, фильтры. Для `/image` картинка должна быть известна клиенту, иначе `null`. Невидимый на карте объект отправляется клиенту на следующем тике карты. `render_source` внутри `RenderIcon` работает только если `render_target` в той же «сцене». **[справка: RenderIcon]**
- `SendPage(msg, recipient, options)`: спрашивает разрешение игрока. Опции: `summon` (0/1), `email` (0/1; иначе короткоживущее сообщение, обычно полчаса), `subject`. Возвращает число получателей. **[справка: SendPage]**
- `SetAPI(api, key, value)` (только Steam): `stat: Name` (возвращает 1 при успехе), `achievement: Name` (0 — сбросить, 1 — выдать). **[справка: SetAPI]**
- `SoundQuery()`: список `/sound`-датумов с полями `file`, `channel`, `repeat`, `status` (поддерживается только `SOUND_PAUSED`), `offset`, `len`, `wait`. Громкость и частота не возвращаются. **[справка: SoundQuery]**
- `Stat()` клиента: если процедура спит, повторно не вызывается, пока не завершится. Пример: `while(!updategold && !updateinventory) sleep(5)`, `if(statpanel("Gold")) stat("Gold", mob.gold)`. Обновляется обычно только видимая панель. **[справка: client Stat]**
- `Topic(href, href_list[], hsrc)`: вызывается при подключении с «connection topic» и при нажатии ссылки. По умолчанию вызывает `hsrc.Topic()`. Параметр `src=\ref[obj]` направляет на объект. Значения в `href_list` всегда строки: `text2num()`, `locate()`. Всегда проверять ввод и права на объект, потому что клиент может подделать ссылку. Вызывать `..()` по умолчанию, если не хотите перехватить. **[справка: client Topic]**

## Client: переменные (info 36–41)

- `address` (только чтение): сетевой адрес.
- `authenticate` (задаётся при компиляции): `0` отключает аутентификацию через hub. По умолчанию `1`. Соединения с локальной машиной не проверяются. В Dream Seeker `.configuration hub-address none` отключает hub-доступ полностью.
- `bounds` (только чтение), `bound_x`, `bound_y`, `bound_width`, `bound_height`: список `(x, y, width, height, z)` в пикселях — область карты, которую видит viewport с учётом смещений и `eye`. Для `client.dir = NORTH` и форматов `TOPDOWN_MAP`/`SIDE_MAP`. `null`, если viewport не на карте.
- `byond_build`: минорная версия клиента. Для клиентов до 512 — 0.
- `byond_version`: мажорная версия клиента. Можно отказывать устаревшим клиентам.
- `ckey` (только чтение): канонический key (то, что возвращает `ckey()`). Подходит как имя каталога сохранений.
- `color`: матрица или цвет поверх всей карты. Комбинируется с `atom.color` (сначала `atom.color`). Объекты с `NO_CLIENT_COLOR` не затрагиваются. Можно анимировать. Для ночи: `list(0.2,0.05,0.05, 0.1,0.3,0.2, 0.1,0.1,0.4)`. **[справка: client.color]**
- `command_text`: **устарел в 4.0**. Вместо него `command` у `Input control` со знаком `!`. Текст в командной строке: `"say "`. `".alt "` включает режим макросов. Пример MUD-командной строки: `command_text = "> "` и `verb/command(C as command_text)`. Вход без разбора. **[справка: command_text]**
- `computer_id` (текст, только чтение): уникальный id компьютера. Нужен, чтобы находить несколько аккаунтов на одной машине.
- `connection` (только чтение): `"seeker"`, `"telnet"`, `"world"` (`world.Export()` с другого сервера), `"cgi"`, `"web"`, `"http"`. Пустая строка — рукопожатие не завершено.
- `control_freak`: флаги отключения пользовательских опций. `CONTROL_FREAK_ALL` (=1) отключает всё: свои макросы, пользовательский скин, окно Options & Messages, пункты меню, F2 для `.screenshot`. `CONTROL_FREAK_SKIN` и `CONTROL_FREAK_MACROS` — по отдельности. Значение меняется во время работы. Если отключили макросы, стрелки для движения должны быть в скине. **[справка: control_freak]**
- `default_verb_category` (по умолчанию `"Commands"`): панель для verbs с пустой категорией. `null` скрывает её.
- `dir` (по умолчанию `NORTH`): поворот карты на экране. Не поворачивает иконки. Клавиши движения переназначаются: при `SOUTH` стрелка «вверх» вызывает `client.South()`. Удобно для игр на двоих.
- `edge_limit`: ограничение прокрутки глаза. Формат `"x1,y1 to x2,y2"` или `"SOUTHWEST to NORTHEAST"`. Работает с `perspective` в режиме `EDGE_PERSPECTIVE` (или если границы не больше viewport). Пример: `Entered`/`Exited` у `area/house` выставляют и сбрасывают `M.client.edge_limit`.
- `eye`: центр карты (по умолчанию моб). `lazy_eye` и `edge_limit` сдвигают его. Видимость объектов считается от моба, если `perspective` не `EYE_PERSPECTIVE`. `virtual_eye` — фактический центр. Пример `client.eye = locate(5,5,1)` фиксирует карту. **[справка: eye]**
- `fps`: клиентская версия `world.fps`. Например, `client.fps = 40` при `world.fps = 10` даёт плавные анимации на клиенте без нагрузки на сервер. `0` — синхронно с сервером.
- `gender` клиента: по умолчанию пол моба из `key`; влияет на `\he`, `\his`.
- `glide_size`: шаг прокрутки карты в пикселях. `0` — авто (минимум 4). Переименовано из `pixel_step_size`.
- `images`: список `/image`, показываемых игроку. Удалить картинку из списка, не удаляя её: `images -= I`. Показ через `usr << I`.
- `inactivity`: тики с последнего действия (`/10` для секунд).
- `key` (только чтение): key игрока. После привязки к мобу `M.key == M.client.key`.
- `lazy_eye`: максимальное отставание моба от `eye` (в тайлах). `0` — глаз всегда в центре. Пример `lazy_eye = 5` для view 11×11: карта сдвигается на 5 тайлов при выходе за пределы. Допускает значения вида `"17x11"`, `"0x5"`.
- `mob`: моб клиента. `client == mob.client`, `client.mob == mob`, `client.key == mob.key`.
- `mouse_pointer_icon`: `.dmi` с состояниями: `""` (над пустым местом или объектом с `MOUSE_INACTIVE_POINTER`), `"over"`, `"drag"`, `"drop"`, `"all"`.
- `perspective`: `MOB_PERSPECTIVE` (по умолчанию), `EYE_PERSPECTIVE` (видимость от глаза), `EDGE_PERSPECTIVE` (прокрутка ограничена границами карты `1,1..world.maxx,world.maxy`; не держит моба в центре у края). Значения комбинируются через `|`. **Это уточняет наши заметки про `EDGE_PERSPECTIVE` (docs/11): по справке он ограничивает прокрутку границами карты, а не «ловушка».**
- `pixel_x`, `pixel_y`, `pixel_w`, `pixel_z`: смещение точки обзора; анимируется через `animate()`. `pixel_w/z` — для изометрии и side-view.
- `pixel_step_size`: переименовано в `glide_size`.
- `preload_rsc`: по умолчанию `1` (предзагрузка компилированных ресурсов). `0` — ничего, `2` — все, включая загруженные игроками, или URL zip-архива с `.rsc` или отдельными файлами. Обновление пакета — переименовать файл (например, `mygame_rsc_02.zip`), потому что закэшированный пакет не перезакачивается.
- `screen`: список HUD-объектов. Verb можно повесить на объект экрана (`set src in usr.client.screen`).
- `script`: DM Script для клиента — `<STYLE>`, псевдонимы (`alias`), макросы (`macro`). Можно строкой в двойных кавычках или файлом `.dms` в одинарных. Пример `client/script = "<STYLE>BODY {font: monospace}</STYLE>"`. Клиентские скрипты игрока выполняются до `client.script`, поэтому стили разработчика важнее по умолчанию. **[справка: client.script]**
  - `#define URL "byond://host:port"` в `.dms` — ссылка на мир (connection script). Кавычки обязательны, иначе `//` будет комментарием.
  - `#define PASSWORD_TRIGGER "assword:"` — для telnet-миров без подавления эха пароля.
  - Псевдонимы: `alias/say(msg as text)`, возвращают команду. Команды из псевдонима не разворачиваются повторно.
  - Макросы: `macro`, например `ALT+I return "inventory"`. Синтаксис как в skin. Старые `.dms` (до 507) надо обновить.
- `show_map` (по умолчанию 1): `0` — только текст. Для текстовых MUD: `world.view = 0`, `mob.density = 0`.
- `show_popup_menus` (по умолчанию 1): `0` — правый клик идёт в обработчики мыши, а не в контекстное меню.
- `show_verb_panel` (по умолчанию 1): `0` — скрыть панель verbs.
- `statobj`: объект для панели статуса (по умолчанию `client.mob`).
- `statpanel`: активная панель статуса; `"verbs"` — панель команд. Можно присвоить для переключения.
- `tick_lag`: клиентский `world.tick_lag`. Например, `0.25` при `world.tick_lag = 1` даёт 40 FPS на клиенте.
- `timezone`: смещение в часах от UTC.
- `verbs` (список): verbs клиента.
- `view`: по умолчанию `world.view` (5). Значения: `-1..34` или `"WIDTHxHEIGHT"`. Максимум около 5000 тайлов (≈70×70). **[справка: client.view]**
- `virtual_eye` (только чтение): фактический центр карты (`eye` или `turf`, или `null`, если глаз вне карты).

## Database (info 41–43)

- `/database` — SQLite. Поддерживаются числа (INTEGER, FLOAT), TEXT, BLOB (кэшированные файлы, например иконки), NULL.
- Процедуры `/database`: `New(filename)`, `Open(filename)` (закрывает открытую базу), `Close()` (закрывает запросы; обычно достаточно удалить датум), `Error()`, `ErrorMsg()`.
- `/database/query`: `New(text, item1, ...)` = `Add()`; `Add(text, ...)` — `?` заменяется аргументами; строки берутся в кавычки; файлы из кэша — BLOB; после `Execute` следующий `Add` сам вызывает `Clear()`. `Execute(db)`: можно передать имя файла вместо датума. `NextRow()` (1/0), `GetRowData()` (ассоциативный список, `null` для NULL), `GetColumn(n)`, `Columns()`/`Columns(n)` (нужен `Execute` до вызова), `RowsAffected()`, `Reset()` (возврат в начало без повторного запроса), `Clear()`, `Close()`, `Error()`, `ErrorMsg()`.
- Пример: `q = new("SELECT quest,complete FROM quests WHERE name=?", usr.key)`; `if(!q.Execute(db)) return null`; `while(q.NextRow())`. **[справка: database]**

## Datum (info 44–45)

- Родитель по умолчанию `/datum`. `parent_type` задаётся вручную, чтобы поставить тип где угодно (в том числе в корне). **[справка: datum, parent_type]**
- Примитивы (не наследуются от `/datum`): `/world` (procs, vars и procs можно переопределять), `/client` (vars и procs; `parent_type=/datum` можно выставить вручную), `/list`, `/savefile` (`byond_version`, `byond_build` переопределяются), `/alist`, `/pixloc`, `/vector`, `/callee` (нельзя создать через `new`). **[справка: datum primitives]**
- Процедуры datum: `New()`, `Del()`, `Write(savefile/F)`, `Read(savefile/F)`, `Topic(href, href_list[])`.
  - `Del()`: **всегда** вызывать `..()` в конце. Для атома содержимое тоже удаляется. Для мира `Del()` датумов не вызывается автоматически, только `world/Del()`.
  - `Read()`/`Write()`: по умолчанию читают и пишут переменные. Переменные `tmp`, `global`, `const` и с начальным значением пропускаются.
- Переменные datum: `type` (только чтение), `parent_type`, `tag`, `vars` (список имён переменных; значение — `vars[name]`).
  - `tag`: уникальная строка, `locate(tag)` возвращает объект. **Датум с непустым `tag` не удаляется сборщиком мусора** (неявная ссылка). Пустой `""` или `null` убирает.
- `exception` (датум): переменные `name`, `file`, `line` (только при `DEBUG`), `desc` (стек только для `world.Error()`). Создаётся автоматически при runtime-ошибке внутри `try`/`catch` или при наличии `world.Error()`. Не вызывает `New()`. Макрос `EXCEPTION` создаёт свой с текущими файлом и строкой. **[справка: exception]**

## Icon (info 45–47)

- `/icon` — иконка в памяти. Чтобы показать, присвоить `atom.icon = I` (станет файлом в кэше).
- Большинство операций сейчас лучше делать через свойства атома: цвет — `color`, матрица — `color` с 20 значениями, поворот — `transform`, отражение, масштаб, наложение — оверлеи и `KEEP_TOGETHER` или `layering filter`. Таблица соответствий в справке «icon object». **[справка: icon object]**
- Процедуры:
  - `Blend(icon, function=ICON_ADD, x=1, y=1)`: `ICON_ADD`, `ICON_SUBTRACT`, `ICON_MULTIPLY`, `ICON_OVERLAY`, `ICON_AND`, `ICON_OR`, `ICON_UNDERLAY`. Для всех кроме OVERLAY, UNDERLAY, OR прозрачность складывается по ИЛИ. Можно `rgb()`. Выравнивание по юго-западу; `x,y` — позиция второй иконки.
  - `Crop(x1,y1,x2,y2)`: вырезает, дополняет прозрачностью. Для `TILED_ICON_MAP` размеры кратны `world.icon_size`.
  - `DrawBox(rgb, x1, y1, x2=x1, y2=y1)`: заливка на каждом кадре; `null` — прозрачный.
  - `Flip(dir)`: зеркало; `Flip(NORTH)` = `Flip(SOUTH)` — не то же, что поворот на 180°. Квадратную иконку можно отразить по диагонали.
  - `GetPixel(x, y, icon_state, dir=0, frame=0, moving=-1)`: возвращает `"#RRGGBB"` или `"#RRGGBBAA"`; для прозрачного — `null`.
  - `Width()`, `Height()`, `IconStates(mode=0)`.
  - `Insert(new_icon, icon_state, dir, frame, moving, delay)`: добавляет состояние, направление, кадр. За один раз можно добавить не более 16 кадров (`frame <= total+16`). Другой размер — `src` перемасштабируется. Положительный `delay` выключает rewind, отрицательный — включает. Пример с пульсирующей стрелкой из справки.
  - `MapColors(...)`: 4 формы — 9 коэффициентов + опционально `r0 g0 b0`; `rgb()`-формы; 20-коэффициентная с альфой; `rgba`-форма. Пример grayscale: `MapColors(0.299,0.299,0.299, 0.587,0.587,0.587, 0.114,0.114,0.114, 0,0,0)`. Инверсия: `MapColors(-1,0,0, 0,-1,0, 0,0,-1, 1,1,1)`.
  - `New(icon, icon_state, dir, frame, moving)`: `new/icon(...)` или `icon(...)`. Подгружает иконку в память.
  - `Scale(width, height)`: масштабирование с антиалиасингом. Для `TILED_ICON_MAP` дополняется прозрачными пикселями справа и сверху.
  - `SetIntensity(r, g=r, b=r)`: умножение яркости.
  - `Shift(dir, offset, wrap=0)`: сдвиг пикселей; без `wrap` — прозрачность заходит с другой стороны.
  - `SwapColor(old_rgb|rgba, new_rgb|rgba)`: замена цвета палитры. Без альфы в старом цвете — альфа сохраняется. Если новый цвет полностью прозрачен — старый становится прозрачным.
  - `Turn(angle)`: поворот по часовой на угол. Для не квадратной иконки не работает.
- Пример из справки: `var/icon/I = new(usr.icon, icon_state="", dir=EAST)`, `I.Turn(90)`, `usr.icon = I`.

## Image (info 48)

- `image(icon, loc, ...)`: виртуальная картинка, видна только тем, кому её выдали (`usr << I` или `client.images += I`). Ведёт себя как часть объекта: клик по ней — клик по `loc`-объекту.
- `loc` картинки — объект, к которому прикреплена картинка (не контейнер). Слой по умолчанию — над объектом, как оверлей. Перемещение объекта двигает картинку.
- Переменные картинки — как у атома, плюс `override`. `usr.overlays += image('shirt.dmi', icon_state="red")` — оверлей-снимок: последующие изменения картинки на него не влияют.

## List (info 48–50)

- Объявление: `var/list/L`, `var/L[]` (то же самое), `var/M[10]` (начальный размер 10). `new/list(size)` создаёт список из `null`. `list(...)`.
- Индексация с 1, `L.len`. Увеличение `len` дополняет `null`; уменьшение скрывает элементы. `var/grid[10][5]` — список списков. `new/list(10,5)` — то же.
- Ассоциативные списки: `params["player"] = "James"`, `list(player = "James", score = 2000)`. Для ассоциативных индексов нужна строка или объект. Числовой индекс нельзя присвоить по ключу. Отсутствующий ключ → `null`. `alist()` — строго ассоциативный список с уникальными ключами, допускает числовые ключи. **[справка: list associations]**
- Операторы: `+`, `+=`, `-`, `-=`, `|`, `|=`, `&`, `&=`, `^`, `^=`, `in`. Для списков — объединение, разность, пересечение, симметрическая разность. **[справка: list operators]**
- Процедуры:
  - `Add(Item1, ...)`: список-аргумент добавляет свои элементы.
  - `Copy(Start=1, End=0)`: `End=0` — до конца.
  - `Cut(Start=1, End=0)`: удаляет `[Start, End)`.
  - `Find(Elem, Start=1, End=0)`: позиция или 0.
  - `Insert(Index, Item1, ...)`: возвращает индекс после вставленных; `Index=0` или `len+1` — добавление в конец; элементы-списки вставляются поэлементно. **Не работает с `contents` и `overlays`.**
  - `Join(Glue, Start=1, End=0)`: то же, что `jointext`.
  - `Remove(Item1, ...)`: возвращает 1, если что-то удалено; удаляет с конца (обратно `Add`).
  - `RemoveAll(Item1, ...)`: удаляет все вхождения, возвращает число. Быстрее `while(list.Remove(...))`.
  - `Splice(Start=1, End=0, Item1, ...)`: вырезает и вставляет на месте. Отрицательные индексы — с конца; выход за границы — зажимается; `End < Start` — меняются местами. Не работает с `contents` и `overlays`. Пример: `L.Splice(2,4,"firetruck","camel","joystick","balloon")`.
  - `Swap(Index1, Index2)`: меняет местами, ассоциации сохраняются. Не работает с `contents` и `overlays`.
- `len` — переменная списка.

## Map и matrix (info 50)

- `#include "mapname.dmm"`: карты загружаются в последовательные z-уровни. Если карт нет, размер задаётся `maxx`, `maxy`, `maxz`, по умолчанию заполняется `world.turf` и `world.area`. Пример трёх уровней. **[справка: map]**
- `matrix` (датум): шесть значений `a`–`f`. Умножение `x' = a*x + b*y + c`, `y' = d*x + e*y + f`. Единичная: `1 0 0 / 0 1 0`. Порядок умножения важен: `Scale`, затем `Turn`. Не то же, что цветовая матрица. Назначается в `atom.transform`. **[справка: matrix]**

## Matrix, mutable_appearance, mob, obj, операторы (info 51–58)

**Matrix (операторы и процедуры).**
- Операторы присваивания (`+=`, `-=`, `*=`, `/=`, `&=`) на `/matrix` изменяют объект на месте, их можно применять прямо к `atom.transform`. Бинарные операторы создают новую матрицу.
- Процедуры: `Add(M2)`, `Subtract(M2)`, `Multiply(M2)` или `Multiply(n)` (порядок важен: `A*B` ≠ `B*A`), `Scale(x,y)` (если `y` опущен — `x` для обеих осей), `Translate(x,y)` (в пикселях), `Turn(angle)` (по часовой стрелке, в градусах), `Interpolate(M2, t)` (`t` = 0 — `src`, 1 — `M2`; можно экстраполировать), `Invert()` (вырожденную матрицу не меняет; вырожденная — например, все нули), все процедуры возвращают `src`.
- `turn()` применяется и к матрице, и отдельной процедурой (см. ссылки на `turn proc`).

**mutable_appearance.**
- Создаётся через `new/mutable_appearance(источник)` (атом, image или appearance). Присвоение в `appearance` создаёт неизменяемый appearance.
- Нужен для многих изменений подряд без создания временных appearance. Чтение `overlays` создаёт временный список, который можно менять; с обычными appearance многие изменения `overlays` дают много лишнего мусора.
- Технически наследник `/image`, но справка предупреждает не полагаться на это: поведение может измениться.
- Пример: `var/mutable_appearance/ma = new(src); ma.color = rgb(51,255,51); ma.transform = matrix(2,0,0,0,2,0); appearance = ma`.

**mob.**
- `mob` наследует `/atom/movable`, подключается к клиенту (`client`). NPC — `client = null`.
- `Login()`: по умолчанию, если у моба нет `loc`, ставит его рядом с (1,1,1); переподключение определяется проверкой `loc == null`. Вызывается из `client.New()`.
- `Logout()`: вызывается из `client.Del()`, а также при смене моба. При смене моба `key` исходного моба уже `null`; при отключении — не `null`. Это способ различить отключение и переключение.
- `ckey` — каноническая форма `key` (как `ckey()`), удобна как имя каталога сохранений. `key` у NPC — «желаемый» ключ: при входе игрока с таким ключом он привязывается к этому мобу. Ключи сравниваются в канонической форме: `"Dan"` и `"dan"` эквивалентны.
- `group` — список (по умолчанию пуст). Моб меняется местами с членом своей группы при `Bump`. Группы могут быть асимметричны (A в списке B, B — нет).
- `see_in_dark` по умолчанию 2 (шкала как у `luminosity`). `see_infrared` по умолчанию 0; 1 включает инфравидение. `see_invisible` — максимальный уровень `invisibility`, который видит моб.
- `sight` (по умолчанию 0) — битовые флаги: `SEE_INFRA`, `SEE_SELF`, `SEE_MOBS`, `SEE_OBJS`, `SEE_TURFS`, `SEE_PIXELS`, `SEE_THRU`, `SEE_BLACKNESS`, `BLIND`. Комбинируется через `|`, снимается через `&= ~`.
  - `SEE_PIXELS` поддерживается только в topdown-картах. Работает как `SEE_BLACKNESS` + `SEE_TURFS` + `SEE_OBJS` + `SEE_MOBS`: все атомы рисуются даже на скрытых тайлах, а поверх ставятся чёрные квадраты.
  - Чёрные тайлы `SEE_BLACKNESS` и `SEE_PIXELS` рисуются на плейне 0.
- Процедуры моба: `Bump`, `Click`, `Cross`, `Crossed`, `DblClick`, `Del`, `Enter`, `Entered`, `Exit`, `Exited`, `Login`, `Logout`, `Mouse*`, `Move`, `New`, `Read`, `Stat`, `Topic`, `Uncross`, `Uncrossed`, `Write`.
- `obj`: `parent_type` по умолчанию `/atom/movable`. Процедуры и переменные — тот же набор, что у моба, без `Login`/`Logout`/`group`/`ckey`/`key`/`client`/`see_*`/`sight`.

**Операторы (полный список и приоритет, сверено с info 50–58).**
- Порядок от высшего к низшему: `() . : / ::`, `[] . :`, `?[] ?. ?:`, унарные `~ ! - ++ -- * &`, `**`, `* / % %%`, `+ -`, `< <= > >= <=>`, `<< >>`, `== != <> ~= ~!`, `&`, `^`, `|`, `&&`, `||`, `?:` (тернарный), присваивания `= += -= *= /= %= %%= &= |= ^= <<= >>= := &&= ||=`, `in`.
- Внутри строки — слева направо; присваивания — справа налево.
- `A #= B` эквивалентно `A = A # B`, кроме `~=` и `:=`.
- `!A`: 1, если A ложно (0, пустая строка, `null`), иначе 0.
- `!=` ≡ `<>`. Для проверки «не эквивалентны» использовать `~!`.
- `%` — по модулю целых: A и B усекаются до целых. Если A — вектор, его компоненты целые; если A — pixloc, работает как 2D-вектор.
- `%%` — модуль для дробных чисел (`B * fract(A/B)`). A может быть вектором; A — pixloc, работает как 2D-вектор. `%%=` меняет A на месте; `%=` — только целые.
- `&`, `|`, `^`, `<<`, `>>`: 24-битная ширина (0 ≤ A,B ≤ 2^24−1). Для списков `&` — пересечение в порядке списка A; для `/icon` — наложение. `&=` для списков удаляет элементы A, которых нет в B; для `/icon`/`/matrix` меняет объект на месте.
- `&&`: возвращает первое ложное значение или последнее истинное, второй операнд не вычисляется при ложном первом. `&&=` вычисляет A один раз, `A &&= B` ≠ `if(A) A = B` для сложных выражений. Не перегружается.
- Сравнение `>`, `<`, `>=`, `<=` для текста — чувствительно к регистру (как `sorttextEx()`).
- `<=>`: −1, 1, 0. Если один из операндов NaN, результат 0, но по справке «следует считать неоднозначным».
- Указатели: `&A` возвращает указатель на переменную, список-элемент или аргумент; `*p` читает и пишет значение (`*p = 5`, `*pl *= 10`). Указатель на переменную мёртвой процедуры: чтение даёт `null`, запись молча ничего не делает; для элементов списка выход за границы — обычная ошибка. С `spawn()` процедура раздваивается, указатели принадлежат исходной (продолжающей работу) ветке.
- `(*p).MyProc()` или `p.MyProc()`; `p = &list` позволяет `p[index]`.
- `**`: возведение в степень. `A * B`:
  - число × число — произведение; `icon` × число/цвет — `ICON_MULTIPLY`; `matrix` × `matrix` — произведение; число × матрица — масштаб; вектор × матрица — 2D-преобразование; вектор × вектор — покомпонентное произведение.
- `A + B`: текст — конкатенация; `icon` + цвет — `ICON_ADD`; `turf`/`pixloc` + вектор — новый pixloc со смещением; `matrix` + `matrix` — покомпонентная сумма; вектор + вектор — покомпонентная сумма.
- `A - B`: число; `icon` − цвет — `ICON_SUBTRACT`; `turf`/`pixloc` − вектор — pixloc со смещением `-B`; `pixloc − turf/pixloc` — вектор от A к B.
- `A / B`: число; при `B == 0` — ошибка (крэш). `icon` / число или цвет — деление RGB; `matrix / matrix` — `A` × обратная `B`; число / матрица — масштаб `1/B`; `pixloc / (число или вектор)` — вектор, деление по правилам; вектор / вектор — покомпонентное деление.
- `++`/`--`: префикс возвращает новое значение, постфикс — старое.
- `+=`, `-=`, `*=`, `/=`: для `icon`, `matrix`, `pixloc`, вектора меняют объект на месте.
- `:` (runtime search) — обращение к свойству (var или proc) переменной без явного прототипа; если свойства нет, возникает ошибка времени выполнения. `.` — то же, но проверка при компиляции; если переменной присвоено значение неправильного типа, ошибка возникает в рантайме.

## Операторы (продолжение), пути, перегрузка, pixloc, процедуры A–M (info 59–66)

**Операторы.**
- `::` — область видимости. `::A` = `global.A` (и `:A()` = `global.A()`). `A::B` для константного типа и static var — ссылка на static var (единственный случай, когда `A::B` — lvalue). `A::B` для обычной переменной = `initial(A:B)`; для константного пути компилятор подставляет значение во время компиляции. `parent_type::var` и `type::var` (в static var) позволяют переопределять переменную через значение родителя. Пример: `better/price = parent_type::price + 40`.
- `A::B()` для процедуры — ссылка на процедуру типа `A` (скобки — подсказка компилятору, вызова нет); `A` должен быть константным типом. `call(T, /thing::DoSomething())()` вызывает версию из `/thing`, а не из `/thing/better`.
- `:=` — «assign into»: вычисляет B, затем A. Если A — датум с `operator:=`, вызывается он (src = A, аргумент B), результат записывается в переменную A (по умолчанию — старое A). Иначе — обычное `A = B`.
- `=` и `op=` цепочками, справа налево: `a = b += c` меняет b и a; `(a = b) += c` меняет только a.
- `==` — точное равенство; `~=` — эквивалентность (списки — поэлементно, `matrix` — по компонентам, датумы — только по перегрузке `~=`; 516+ учитываются и значения ассоциативных списков).
- `.` и `:` — доступ к свойствам. `.` проверяет при компиляции (`var/mob/M; M.name = ...` — ошибка компилятора, если свойства нет); `:` — только в рантайме. `.` после вызова процедуры, элемента списка или сложного выражения без известного типа ведёт себя как `:`. Справка: предпочитать `.`.
- `?.` — как `.`, но при `null` доступ не выполняется; чтение даёт `null`, присваивание пропускается и правая часть не вычисляется. `A?.B` ≈ `A && A.B`, но `A` вычисляется один раз. С вызовом процедуры или сложным выражением без типа — как `?:`.
- `?:` — то же, без проверки при компиляции (безопаснее `?.` при неизвестном типе).
- `?[]` — null-условный доступ к списку: при `null` индекс не вычисляется (`bad?[idx++]` не меняет `idx`), в присваивании `rhs` тоже не вычисляется. Перегрузка `[]` применяется и к `?[]`.
- `? :` — тернарный оператор.
- `in`: приоритет ниже `!` и присваиваний. `!A in List` сначала даёт 0/1 — писать `if(!(A in List))` и `has = (thing in src)`. Если `List` не список (например, `null`), `in` вернёт 0 без ошибки (в отличие от `List.Find`). Для атома `A in List` ≡ `A in List.contents`. Для ассоциативных списков `List[A]` быстрее, если значение всегда истинно.
- `^` (xor): для списков — элементы, которые есть ровно в одном из списков (сначала из A, потом из B). `^=` для списков: удаляет общие элементы из A и добавляет элементы только из B.
- `|` и `|=`: для списков — объединение (элементы A, затем новые из B). Для `/icon` — наложение: прозрачность только там, где прозрачны оба. `|=` для списков добавляет недостающие элементы B в A.
- `||`: первое истинное значение или последнее ложное; `||=`: `A = A || B`, B вычисляется только если A ложно; не перегружается.
- `~A` (побитовое «не»; 24 бита). Для `/matrix` — новая обратная матрица.
- `~!` — неэквивалентность (`!(A ~= B)`), в паре с `~=`.
- `in`, `&&`, `||`, `!`, `?`, `==`, `!=`, `.`, `:` и `=` — не перегружаются. `~=`/`~!` и `:=` — можно.

**Перегрузка операторов (`operator*`).** Процедуры с именем `operator` + знак (например, `operator+`, `operator+=`, `operator[]`, `operator[]=`, `operator""`, `operator_turn`, `operator<<`, `operator>>`, `operator<=>`, `operator~=`, `operator~!`, `operator:=`). `A * B` вызывает `A.operator*(B)`.
- Ключевые правила:
  - Унарный минус: `operator-()` без аргументов.
  - `A << B` как вывод: `operator<<(B, A, window)`, три аргумента, возвращаемое значение игнорируется; `..()` переводит получателя в список клиентов и повторяет.
  - `A >> B` как ввод: `operator>>(null, A)`, результат присваивается B.
  - `[]` для чтения, `[]=` для записи (возврат игнорируется).
  - `turn(A, B)` → `operator_turn(B)`.
  - Текстовое преобразование `"[A]"`: `operator""()` возвращает текст; не работает для `world << obj`, в `input()` списках и других скиновых местах.
- Парные операторы: `~=`/`~!`, `<`/`>=`, `>`/`<=` — достаточно переопределить один из каждой пары.
- Если переопределён `+`, но не `+=`, то `A += B` ≡ `A = A + B`. Если переопределён `+=` и процедура возвращает не `null`, её значение становится новым `A`.
- Не перегружаются: `=`, `!`, `&&`, `||`, `&&=`, `||=`, `?`, `==`, `!=`, `.`, `:`.
- Отсутствие перегрузки → ошибка времени выполнения.

**pixloc.**
- Примитив: `loc` (турф), `step_x`, `step_y`; `x`, `y`, `z` — мировые пиксельные координаты с 1. Выход за границы допустим. Изменение `x`/`y` пересчитывает `loc` и `step_*`.
- `atom.pixloc` берётся только из `loc` и `step_x/y`. Для границ/центра — `bound_pixloc()`.
- Арифметика: вектор ± pixloc, разность двух pixloc — вектор, `%` и `%%` — вектор; `min`, `max`, `clamp`, `round`, `floor`, `ceil`, `trunc`, `fract` (возвращают вектор).
- `loc` — `null`, если карта изменилась и pixloc стал невалидным. `z` в диапазоне 1..`world.maxz`.

**Процедуры (`procs`).**
- Глобальные процедуры — `proc/name()`. Процедуры объектов — `obj/proc`, `mob/proc`, `turf/proc`, `area/proc`, `world/proc`, `client/proc`, датумы.
- Тип возвращаемого значения: `proc/GetTarget() as /mob/player` (или `as num`, `as list`). Используется компилятором для `.`/`?.`; без `as` они ведут себя как `:`/`?:`.
- `.()` — рекурсивный вызов текущей процедуры (аргументы по умолчанию текущие). `..()` — родительская версия (аргументы по умолчанию текущие). Переопределение одной процедуры дважды в одном типе — избегать.
- `..()` для встроенных процедур: `mob/Move() ... return ..()`.
- Вызов переопределения у родителя: `..()`. Пример из справки: `O.history()` вызывает `P.history()` через `..()`.

**Встроенные процедуры (A–M, info 59–66).**
- `ASSERT(expr)` — падение с выводом выражения и стека, если `expr` ложно. Нужен `DEBUG`.
- `CRASH(msg)` — падение с сообщением и стеком.
- `abs(A)`.
- `addtext(...)` — конкатенация текста (как `+`; для совместимости).
- `alert(Usr=usr, Message, Title, Button1="Ok", Button2, Button3)` — спит до нажатия кнопки, возвращает текст нажатой кнопки.
- `alist(A=a, B=b, ...)` — ассоциативный список. Ключи — числа тоже возможны; ключи не повторяются; у каждого ключа есть значение (даже `null`); порядок ключей не управляется пользователем. Быстрее обычного списка для `+`/`-`. Ключи-константы; сокращение `alist(player = "James Byond")` для текстовых ключей-имён.
- `animate(Object, var=..., time, loop, easing, flags, delay, tag, command)`, `animate(Object, appearance=..., ...)`, `animate(Object)`:
  - `Object` опускается — шаг добавляется к последней последовательности; если нет других аргументов — анимация остановлена.
  - Плавно анимируются: `alpha`, `color`, `glide_size`, `infra_luminosity`, `layer`, `maptext_width/height/x/y`, `luminosity`, `pixel_x/y/w/z`, `transform`. Ступенчато: `dir`, `icon`, `icon_state`, `invisibility`, `maptext`, `suffix`.
  - `space` — именованная переменная цветового пространства при анимации `color` (не для матриц).
  - Easing: `LINEAR_EASING` (по умолчанию), `SINE`, `CIRCULAR`, `QUAD`, `CUBIC`, `BOUNCE` (по умолчанию `EASE_OUT`), `ELASTIC` (по умолчанию `EASE_OUT`), `BACK`, `JUMP`. Комбинируются с `EASE_IN`/`EASE_OUT` через `|`.
  - Флаги: `ANIMATION_END_NOW` (старую анимацию доводит до конца), `ANIMATION_LINEAR_TRANSFORM` (линейная интерполяция `transform`, без сохранения размера при повороте), `ANIMATION_PARALLEL`, `ANIMATION_RELATIVE` (для `transform`/`color` — умножение на текущее; для `alpha`, `pixel_*`, `layer` и др. — сложение), `ANIMATION_CONTINUE`, `ANIMATION_SLICE` (показать срез с `delay=старт`, `time=длина`; `time<0` — снять срез), `ANIMATION_END_LOOP`.
  - Фильтры анимируются через `animate(filters[filters.len], size=5, time=10)`; после этого `animate(src, ...)` продолжает последовательность для атома.
  - Именованные последовательности: `tag=name`. Они всегда параллельны; одноимённая последовательность заменяет предыдущую. Остановка: `animate(Object, tag=name)`.
  - Клиентская команда `command` выполняется в конце шага; `[[*]]` разворачивается в ссылку на анимируемый объект (формат `ref()` без кавычек). Пример: `.sound 'bounce.ogg' atom=[[*]] ...`. Нужна, чтобы синхронизировать звук с анимацией.
- `arccos(X)`, `arcsin(X)` — в градусах; `arccos(0)=90`, `arcsin(1)=90`.
- `arctan(Num)` — в градусах, диапазон −90…90. `arctan(x, y)` — полярный угол −180…180, 0° — восток, против часовой стрелки; `arctan(0,0)` даёт 0. `arctan(Vector)` — только x, y.
- Пример поворота: `transform = matrix().Turn(-arctan(dx, dy))` (спрайт смотрит на восток).
- `arglist(List)` — список как аргументы процедуры; ассоциативные элементы — именованные аргументы. Встроенные инструкции обычно не поддерживают `arglist`, пользовательские процедуры — поддерживают.

## Встроенные процедуры A–F (info 67–74)

- **Именованные аргументы** (`named arguments`): `MyProc(a=1, b=2, c=3)`, можно смешивать с позиционными (`MyProc(1, b=2, c=3)`), порядок любой. Имя, не совпавшее с аргументом процедуры, — ошибка рантайма (в отличие от лишних позиционных). Непереданные — `null` или значение по умолчанию. При переопределении объектной процедуры именованные аргументы сопоставляются с именами **новой** процедуры; имена лучше сохранять. Дороже позиционных — не использовать в горячем коде.
- **`arglist(List)`**: элементы списка становятся аргументами; ассоциативные элементы — именованными аргументами. Пользовательские процедуры поддерживают его всегда; встроенные — только те, что принимают именованные аргументы.
- **Аргументы процедуры**: `proc/Sum(a, b)`, значения по умолчанию `desc="big and bad"`; `var/` неявен; тип в аргументах пишется как в `var`. Для `as`-типа см. раздел процедур (info 59–66).
- **`ascii2text(N)`** — текст из кода символа; Unicode — UTF-8, любой допустимый кодпоинт.
- **`astype(Val, Type)`**: возвращает `Val`, если он принадлежит `Type`, иначе `null`. Тип может быть не указан: если `astype()` справа от присваивания — берётся тип левой части (как у `new`); иначе — тип первого аргумента (как у `istype`). Пример: `var/obj/box/B = astype(obstacle)`; `astype(B)?.closed`.
- **`block(Start, End)`** или **`block(x1,y1,z1, x2,y2,z2)`** — список турфов 3D-блока, границы включительные; концы можно опустить (берутся начала). Пример: `for(T in block(1,1,1, 10,10))`.
- **`bound_pixloc(Atom, Dir)`**: pixloc угла, стороны или центра (`Dir=0`) по границам атома (`bound_x/y`). Если `bound_x` или `bound_y` ненулевые — `bound_pixloc(atom, SOUTHWEST)` отличается от `atom.pixloc`. Вне карты — `null`.
- **`bounds(...)`**: список атомов (кроме областей) в ограничивающем прямоугольнике. Варианты: `bounds(Ref=src, Dist=0)`, `bounds(Ref, x_offset, y_offset, extra_width=0, extra_height=0)`, `bounds(x, y, width, height, z)` (абсолютные координаты, `1,1` — левый нижний угол карты). `Dist` — расстояние в пикселях; смещение `bounds(src,-6,0)` = что атом коснётся, если сдвинется на 6 пикселей на запад. Вектор можно использовать вместо пары x/y или width/height. `obounds()` — без самого `Ref`.
- **`bounds_dist(Ref, Target)`**: расстояние между рамками в пикселях: `12` — зазор 12, `0` — касаются, `-2` — перекрываются на 2 пикселя.
- **`break [Label]`** и **`continue [Label]`**: метки перед циклом — `finding_loners:` (с отступом блока). `continue` в `for(Init,Test,Inc)` переходит к `Inc`, в `for(x in list)` — к следующему элементу, в `while`/`do-while` — к условию. После цикла `for(M in ...)` переменная цикла равна `null`, если цикл завершился без `break`. В `switch` в C-синтаксисе `break` выходит из `case`.
- **`browse(Body, Options)`**: HTML или файл клиенту; `null` закрывает окно. Опции (разделители `,`, `&`, `;`): `window=name` (именованное всплывающее окно; без него — встроенная панель), `file=name` (имя в кэше клиента), `display=0` (только отправить, не показывать; остальные аргументы игнорируются), `size=WxH`, `border`, `can_close`, `can_resize`, `can_minimize`, `titlebar` (при `titlebar=0` отключаются `can_close` и `can_minimize`). Для окна `name` браузер адресуется как `name.browser` в `output()`/`winset()`. Пример: `usr << browse('monster.png',"display=0")` и затем `<img src=monster.png>`.
- **`browse_rsc(File, FileName)`**: отправляет ресурс в кэш клиента. Повторно не передаёт, если уже есть.
- **`call(ProcRef)(Args)`** и **`call(Object, ProcName)(Args)`**: динамический вызов. `call(MyProc)("Hello")`; `call(src, Proc)("Hello")` где `Proc` — строка с именем. Вызов библиотек через `call()` перенесён в `call_ext()`.
- **`call_ext(LibName, FuncName)(Args)`** и **`call_ext(LoadedFunc)(Args)`**: внешние библиотеки (`.dll`/`.so`). Разрешено, если библиотека в `bin/` пользователя, сервер запущен с `-trusted`, либо сервер получил разрешение через запрос. Иначе ошибка рантайма.
  - Строковая версия (до 515 — единственная): `extern "C" char *func(unsigned int argc, char *argv[])`. Аргументы не-строки передаются пустыми строками. Возвращённая строка копируется BYOND.
  - Byondapi: имя с префиксом `byond:`, функция `CByondValue func(u4c argc, CByondValue argv[])`. Сборка с `byondapi.h`. Ссылки считаются вручную (`ByondValue_IncRef`/`DecRef`) или через C++-обёртку `ByondValue` и возвращаемый тип `ByondValueResult`.
  - Асинхронная: префикс `byond,await:` (в справке и с `byond_await:` в примере — проверить написание на практике). Функция без возврата получает третий аргумент `waiting_proc` (`/callee`), результат — `Byond_Return(waiting_proc, value)`; спящая процедура возвращается в планировщик как после `spawn`.
  - Префиксы соглашений вызова Windows: `@` для `__stdcall`, например `call_ext("test.dll", "@merge")` или `"byond:@merge"`.
- **`ceil(A)`, `floor(A)`** (число, pixloc или вектор): `ceil(1.45)=2`, `ceil(-1.45)=-1`; `floor(1.45)=1`, `floor(-1.45)=-2`.
- **`ckey(Key)`**: удаляет пунктуацию и пробелы, переводит в нижний регистр; результат уникален для разных ключей. Пригодно как имя каталога в savefile (`/players/<ckey>`). Для любой строки, не только ключа. `mob.ckey` даёт то же значение без вычисления.
- **`ckeyEx(Text)`**: как `ckey`, но сохраняет регистр, `-` и `_`. Раньше называлась `cKey`, старый код компилируется с предупреждением.
- **`clamp(Value, Low, High)`** или **`clamp(List, Low, High)`**: число, текст, pixloc или вектор (`null` = 0). Границы можно передавать в любом порядке. Для объектов возвращает новый объект. Для списка изменяет **исходный** список — для сохранения оригинала передавать `list.Copy()`.
- **`cmptext(...)`** — сравнение без учёта регистра и без `\proper`/`\improper`; **`cmptextEx(...)`** — с учётом регистра, эквивалентно `==` для двух строк (строки интернируются).
- **`copytext(T, Start=1, End=0)`**: позиции — **байтовые**; `End` — позиция сразу после последнего символа; `End=0` = `length(T)+1`. Отрицательные позиции — с конца (`copytext("Hi there", -5) = "there"`). Для Unicode — `copytext_char()`.
- **`cos(X)`** — в градусах: `cos(0)=1`, `cos(90)=0`.
- **`del Object`**: уничтожает объект, обнуляет все ссылки. Процедуры с `src == Object` тихо завершаются. Вызывает `Del()`; если `Del()` не вызывает `..()`, удаление **отменяется** (справка предупреждает: на это не полагаться). Ручное удаление дорого — лучше обнулять ссылки. Объекты без ссылок удаляются GC без поиска. Для датумов в SS13 — `Destroy()`.
- **`do ... while(E)`**: тело выполняется, пока `E` истинно, минимум один раз.
- **`EXCEPTION(value)`**: создаёт `/exception` (как `new/exception(value, __FILE__, __LINE__)`); значение в `exception.name`.
- **`fcopy(Src, Dst)`**: копирование; `Src` — кэш-файл (`'...'`), savefile или внешний файл (`"..."`). Пути, оканчивающиеся на `/`, копируют каталог целиком. Возвращает 1/0. Пример из справки — перекомпиляция мира по загруженному файлу через `shell()`; опасно.
- **`fcopy_rsc(File)`**: копирует в кэш ресурсов (`.rsc`). При присваивании `file()` в `atom.icon` вызывается неявно. Нужен явно, если хранить ресурсы в структурах и сравнивать их.
- **`fdel(File)`**: удаляет файл; путь с `/` — каталог целиком. Возвращает 1/0.
- **`fexists(File)`**: 1/0.
- **`file(Path)`**: объект файла во внешней файловой системе (`"..."`, вычисляется в рантайме). Нужен для `browse(file("help.html"))`, где строка не интерпретируется как файл. `<<` дописывает в файл.
- **`file2text(File)`** / **`text2file(Text, File)`**: чтение и запись текста. Пример с `shell("talk < talk.in > talk.out")`.
- **`filter(type=..., parameter=...)`**: создаёт фильтр. Абстрактный фильтр (не привязан к атому) копируется при присвоении — последующие изменения не влияют на атом; прикреплённый фильтр (`obj.filters[1]`) меняет вид и может анимироваться. `filters = null` убирает все. Именованный фильтр: `name=` и доступ `filters["shadow"]`. Подробности по видам фильтров — раздел `docs/11`.
- **`findlasttext(Haystack, Needle, Start=0, End=1)`** / **`findlasttextEx(...)`**: поиск с конца, без регулярных выражений. Отрицательные позиции — с конца. Регистр: `findlasttext` — нечувствителен, `findlasttextEx` — чувствителен. Возвращает 0, если не найдено.
- **`findtext(Haystack, Needle, Start=1, End=0)`**: первая позиция; нечувствителен к регистру; `Needle` может быть регулярным выражением. **`findtextEx(...)`**: чувствителен к регистру (старое имя `findText` компилируется с предупреждением). Пример: `findtext("Hi There","there")` = 4 (найдено).
- **`flick(Icon, Object)`**: временная подмена иконки на `Object` (атом или картинка); `icon` не меняется.
- **`flist(Path)`**: список имён файлов и подкаталогов с суффиксом `/`; путь вида `dir/prefix`, без рекурсии.
- **`floor`, `ceil`** — см. выше.
- **`for(Var as Type in List)`**, **`for(Var in Start to End step Step)`**, **`for(Key, Value in AssocList)`**: `Type` — `area`, `turf`, `mob`, `obj` через `|`; по умолчанию фильтр по объявленному типу `Var`. `List` по умолчанию — `world`. `Start to End` включает `End`; шаг по умолчанию 1.

## Циклы, геометрия, генераторы, Get/Is-процедуры, JSON, list, locate, matrix (info 75–82)

**`for` (продолжение).**
- `for(var/x in list)`: при обходе списка — по **копии** списка (кроме `world`); изменения исходного списка не влияют на текущий цикл. Для изменяемого списка — `for loop proc` (`for(Init, Test, Inc)`), он видит изменения.
- Объявление переменной внутри `for`: `for(var/client/Player)` — область видимости только в цикле.
- Типизированная переменная: скрытый `istype()`. Пропускаются `null` и объекты других типов.
- Числовая форма `for(var/count in 1 to 100)` ≡ `for(Var = Start, Var <= End, Var += Step)`; при отрицательном шаге сравнение `>=`. Конец и шаг вычисляются один раз (`list.len` не перечитывается).
- Ключ-значение: `for(var/item, price in prices)` — по ассоциативному списку без повторного поиска. Для обычного списка значение всегда `null`. Тип ключа проверяется через `as`.
- `for loop proc`: `for(Init, Test, Inc)`, любая часть может отсутствовать (без `Test` — бесконечный цикл). Запятые можно заменить точками с запятой. `#pragma syntax C for` включает C-синтаксис, где запятая связывает операторы.

**Геометрия и поиск шага.**
- `fract(A)`: дробная часть с тем же знаком: `fract(-1.45) = -0.45`. Для pixloc — вектор.
- `get_dir(Loc1, Loc2)`: ближайшее направление (при почти вертикальном смещении с небольшим отклонением — диагональ).
- `get_dist(Loc1, Loc2)`: в тайлах, полные шаги (без препятствий, диагонали и переходы по z учитываются), max по x, y, z. `-1`, если объекты одинаковые; `infinity`, если один вне карты. До 515 не возвращал больше 127.
- `get_step(Ref, Dir)` — турф шага; `get_step_away(Ref, Trg, Max=5)` — шаг от цели, `0` если `Ref` дальше `Max`; `get_step_rand(Ref)` — случайный; `get_step_to(Ref, Trg, Min=0)` — шаг к цели с учётом препятствий, `null` если в пределах `Min` или цель дальше двух `world.view` шагов; `get_step_towards(Ref, Trg)` — позиция шага от `Ref` в направлении `Trg` (справка не говорит про препятствия; в отличие от `get_step_to`, который их учитывает); `get_steps_to(Ref, Trg, Min=0)` — список направлений для `step()`, `null` если пути нет.

**`goto`.** `goto Label` переходит к метке (`End:` на отдельной строке). Справка: использовать осторожно (спагетти-логика); для циклов — `while`/`for` с `break`/`continue`.

**`gradient(...)`.** Цвет (строка `#RRGGBB` или `#RRGGBBAA`) между элементами градиента: `gradient("red", "black", 0.2)` → `#cc0000`. Градиент — список `(позиция, цвет, ..., "loop", space=COLORSPACE_HSL)`; индекс `index=` или последний аргумент. `gradient(list(0.5,"red",0.5,"white","loop"), world.time/100)` — мигание красно-белым. По умолчанию индекс 0…1, можно выйти за пределы.

**`generator(type, A, B, rand)`.**
- Типы: `num` (число), `vector`, `box` (вектор внутри коробки A…B), `color` (строка или матрица цвета; интерполяция, без раздельной рандомизации компонентов), `circle` (кольцо радиусов A…B, XY), `sphere` (сферическая оболочка, XYZ), `square` (квадраты A·2…B·2, XY), `cube` (кубы).
- `rand`: `UNIFORM_RAND` (по умолчанию), `NORMAL_RAND` (ближе к середине), `LINEAR_RAND` (пропорционально модулю), `SQUARE_RAND` (пропорционально квадрату).
- Результат — датум `/generator`, значение получать через `G.Rand()`. Старые сборки до векторов возвращали списки.
- Используется в клиентских частицах и в коде процедур.

**`hascall(Object, ProcName)`** — 1, если у объекта есть процедура или verb с таким именем.

**`hearers(Depth=world.view, Center=usr)`** — как `viewers()`, но список мобов, которые слышат центр. Непрозрачные объекты блокируют звук так же, как свет.

**`html_decode(text)`** — обратная операция `html_encode()`: `&lt;` → `<`.

**`html_encode(text)`** — экранирует HTML-символы (`<` → `&lt;`, `>` → `&gt;`). Ссылки (URL) сохраняются: их спецсимволы не трогаются. Старые коды форматирования `\red` удаляются. Для игрового ввода в HTML — обязательно.

**`icon(icon, state, dir, frame, moving)`** — то же, что `new/icon()`: создаёт `/icon` из файла или из `/icon`. `state`, `dir`, `frame` ограничивают выборку. `moving` = ненулевое — только состояния движения, `0` — только без движения, `null` (по умолчанию) — все. Поддерживает именованные аргументы.

**`icon_states(Icon, mode=0)`** — список состояний. Для больших иконок при `world.map_format = TILED_ICON_MAP` `mode` важен:
- Большая иконка 64×64 с состоянием `open` содержит `open`, `open 0,0`, `open 1,0`, `open 0,1`, `open 1,1` (пустое имя → `0,0` и т. д.).
- `mode=0` — только под-состояния (`open 0,0` …), можно извлечь через `icon()`.
- `mode=1` — только основные имена (`open`), полноразмерные.
- `mode=2` — все.

**`if`.** `if(E) S1 else if(E2) S2 else S3`; `else` необязателен; фигурные скобки опциональны.

**`image(icon, loc, icon_state, layer, dir)`** — то же, что `new/image()`; возвращает `0` при ошибке. Аргумент `icon` может быть иконкой, прототипом/экземпляром объекта, другой картинкой или **appearance**: если это appearance, он используется вместо внешнего вида типа картинки; `null` — дефолтный вид; иконка — дефолтный вид с другой иконкой; текст без `icon_state` — это `icon_state`. По умолчанию слой картинки — `FLY_LAYER` (над всем). Картинка прикреплена к `loc` (например, моб — над мобом). Пример: `overlays += image('pants.dmi', "red")` короче, чем `icon('pants.dmi',"red")`, и не создаёт файл. `/image/thing` — аргументы в `New()` те же, что у `image()`.

**`initial(Var)`** — исходное значение var, для сброса или сравнения. `if(!I) I = initial(icon)`.

**`input(Recipient=usr, Message, Title, Default) as Type in List`.**
- Спит до ответа. Тип — комбинация `text`, `message`, `num`, `anything`, `null` (можно отменить), через `|`: `as null|anything in options`. По умолчанию `text`.
- Если цель — не игрок, возвращается `Default`; если его нет и `null` не разрешён — ошибка, которая роняет вызывающую процедуру.
- Для выбора из списка — `in list(...)`; `options["[item]: $[item.price]"] = item` и выбор ключа.
- **Всегда валидировать**: `floor()` для дробных, `min(amount, gold)`, отказ от отрицательных; для текста — убрать `"\n"`, `html_encode()`.

**Проверки типов.**
- `isarea(...)`, `isturf(...)`, `ismob(...)`, `isobj(...)`, `isloc(...)` (моб/объект/турф/область), `ismovable(...)` (объект или моб). Все аргументы должны пройти проверку, иначе 0.
- `isfile(File)`: объекты `file()` и файлы в кэше ресурсов. `isicon(Icon)`: `/icon` и иконки в кэше.
- `isinf(n)`, `isnan(n)`: `NaN` не равен и не больше/меньше самого себя. `isnum(Val)`, `istext(Val)`, `islist(Object)` — включает `contents` и `overlays`. `isnull(Val)`.
- `ispath(Val)` — путь типа; `ispath(Val, Type)` — путь, производный от Type. `ispath(new/mob)` — ложь (экземпляр, не путь).
- `ispointer(Value)` — указатель; не проверяет живость (объект мог быть удалён, индекс выйти за границы).
- `issaved(Var)` — 1, если переменная попадает в savefile (не `global`, `const`, `tmp`).
- `istype(Val, Type)` — `Val` производен от `Type`; с одним аргументом — объявленный тип переменной.

**`jointext(List, Glue, Start=1, End=0)`** — объединение элементов через `Glue`; не-текст конвертируется; один элемент → текст без разделителя; пустой список → `""`. Отрицательные позиции — с конца. `List.Join(Glue, Start, End)` то же.

**JSON.**
- `json_decode(JSON, flags)`: массивы → списки; объекты → ассоциативные списки; нечисловые ключи разрешены (кроме strict). Число как ключ → текст: `{1:2}` → `list("1"=2)`. `NaN` и `Infinity` распознаются (регистр важен). `true`/`false` → 1/0. Флаг `JSON_STRICT` — только двойные кавычки для строк и ключей, `NaN`/`Infinity` не разрешены (но `{__number__:"NaN"}`, формат `json_encode()`, распознаётся). `JSON_ALLOW_COMMENTS` — комментарии `//` и `/* */`; сейчас включён по умолчанию.
- `json_encode(Value, flags)`: простой список и матрица → массив; ассоциативный → объект; датумы не сериализуются, а превращаются в `"[Value]"`; `NaN`/infinity → `{"__number__":"NaN"}`; самоссылочный список → `null` во вложенной копии; форматирование BYOND (`\red`) удаляется. `JSON_PRETTY_PRINT` — пробелы и отступы табами.
- Пример из справки: `usr << output(url_encode(json_encode(info)), "mybrowser:myJSfunction")`.

**`length(E)`** — длина текста (в **байтах**; `length_char()` — в символах), списка, файла (`length(file("test.txt"))`), вектора (порядок: 2 или 3). `lentext(T)` — устарело, использовать `length`.

**`lerp(A, B, factor)`** — интерполяция: `lerp(1, 5, 0.25) = 2`. Для чисел, матриц (по правилам `Interpolate`), векторов, турфов/pixloc (турфы должны быть на одном z). Всегда новый объект. Для линейной интерполяции матриц — `A + (B-A) * factor`.

**`link(url)`** — `O << link(url)` открывает URL. `byond://address:port?topic` — переход на другой мир, `?topic` — топик текущего мира. Пример: `usr << link("?myTopic")`.

**`list(...)`**: `list(1,2,3)`; ассоциативный — `list("player" = "James Byond", "score" = 2000)`; сокращение `list(player = "...")` (именованные аргументы). `var/L[]` — объявление списка размера 2 — см. пример. `newlist(A, B, ...)` — список новых объектов; `newlist(/obj/scroll/readme { name = "..." })` — с инициализацией.

**`list2params(List)`** — `"name1=value1&name2=value2"` (form-urlencoded, `%xx`, пробел → `+`). Объекты превращаются в ссылки (как `\ref[]`); обратно — `params2list()` и `locate()`.

**`load_ext(LibName, FuncName)`** — предзагрузка функции библиотеки для `call_ext(loaded)(args)`. Пример: `logfunc ||= load_ext("my_lib", "byond:OutputToLog")`. Ошибка поиска — ошибка рантайма.

**`load_resource(File, KeepTime)`** — клиент загружает ресурс заранее. `KeepTime`: `0` — по умолчанию (Dream Seeker держит ресурсы не менее 5 минут после использования), `-1` — постоянно, `1800` — полчаса. Можно несколько файлов со своим `KeepTime`. При нехватке памяти клиент может выгрузить.

**`locate(...)`**:
- `locate(Type) in Container` (по умолчанию `world`), `locate(X,Y,Z)` — турф, `locate(Tag)` — объект по `tag` (уникален), `locate(TextRef)` — по `\ref` тексту. Типы сопоставляются как `istype()`: `locate(/obj)` найдёт `/obj/armor`. Возвращается первый найденный. В присваивании с объявленным типом `Type` можно опустить.

**`log(X, Y)`** — логарифм по основанию X; `log(Y)` — натуральный (основание e). `X ** log(X,Y) == Y`.

**`lowertext(T)`** — нижний регистр. `uppertext(T)` — верхний.

**`matrix(...)`**: `matrix()` — единичная; `matrix(M)` — копия; `matrix(a,b,c,d,e,f)` (порядок столбцов); `matrix(x, y, MATRIX_SCALE)`; `matrix(n, MATRIX_SCALE)`; `matrix(angle, MATRIX_ROTATE)` (градусы по часовой); `matrix(x, y, MATRIX_TRANSLATE)`.

**`max(...)` / `min(...)`**: несколько аргументов, или один список. Числа, текст, pixloc, вектор; **типы нельзя смешивать** (кроме `null` с числом или текстом). Для объектов возвращается новый объект.

**`md5(T)` / `md5(F)`**: хеш текста или файла. Для проверки целостности файла использовать `file()`: `md5(file("mygame.rsc"))`. Для данных сохранения — хеш поверх значений, в справке отмечено: хеш защищает только при условии, что исходный текст (формула) секретен. Нетекст и не-файл → `null`.

**`missile(Type, Start, End)`** — визуальная ракета от `Start` до `End`. `Type` — прототип объекта (его иконка) или иконка-файл. Пример: `missile(/obj/fireball, usr, loc)`.

**`nameof(Var | ProcRef | Path)`** — компиляционное имя переменной, процедуры (`/mob::Enter()` → `"Enter"`) или последняя часть пути. Существует только во время компиляции. Пример: очередь отложенных вызовов `call(object, procname)(a, b, c)`.

**`new Type(Args)`** — создание экземпляра; аргументы передаются в `New()`. Если `Type` опущен и `new` в присваивании — берётся тип левой части. `/area`, `/turf`, `/obj`, `/mob` принимают местоположение (по умолчанию `null`). Новые area или turf заменяют существующие в точке.

## Модифицированные типы, шум, текст, output, pick/rand, pixloc, regex, rgb, sleep/spawn, shell, startup, step (info 83–90)

- **Модифицированные типы**: `path { var = val; var2 = val2 }` — можно везде, где используется тип (например, `newlist(/obj/scroll/readme { name = "..." })`). Фигурные скобки обязательны (иначе путь и инициализация не разбираются как одно выражение), точка с запятой нужна между присваиваниями в одной строке.
- **`noise_hash(num1, num2, ...)`** / `noise_hash(list)` / `noise_hash(hash_name, ...)` — детерминированное число от 0 до 1 (не включая 1) по входам; первый аргумент-текст пока не используется. Нечисла — непредсказуемо.
- **`nonspantext(Haystack, Needles, Start=1)`** — число символов подряд, не входящих в `Needles`; `spantext(...)` — число символов подряд, входящих. Регистрозависимы; байтовые позиции (`*_char()` варианты); отрицательный `Start` — с конца. Пример: `nonspantext("apples, oranges", ", ") = 6`.
- **`num2text(N, SigFig=6)`** и **`num2text(N, Digits, Radix)`** — см. таблицу в `docs/02`.
- **`obounds(Ref, Dist=0)`**, `obounds(Ref, x_offset, y_offset, extra_width, extra_height)` — как `bounds()`, но без `Ref`.
- **`ohearers(Depth=world.view, Center=usr)`**, **`oviewers(...)`** — как `hearers()`/`viewers()` без центра и его содержимого.
- **`orange(Dist, Center=usr)`** — как `oview()`, но без учёта видимости; `range(Dist, Center=usr)` — как `view()`, но без учёта видимости. Размер можно задать строкой `"13x11"` (прямоугольник); `Dist=0` — центр, его содержимое и турф.
- **`output(msg, control)`** — отправка в контрол скина: `usr << output("Your score is [score].", "scorepane.output")`. `":output"` — контрол по типу (по умолчанию). Ячейка сетки: `"examplegrid:3,2"`. Браузерный контрол: `output(params, "control:scriptname")`, где `params` — `list2params()`, JavaScript-функция вызывается с этими параметрами (`:browser:replace`). Пример в справке: динамическое обновление блока HTML без мерцания. Получатель — `world` → вывод каждому клиенту.
- **`oview(Dist, Center=usr)`**, **`oviewers(Depth, Center)`** — см. выше.
- **`params2list(Params)`** — разбор `name1=value1&name2=value2` (разделитель `;` тоже работает), `%xx`-экранирование, `+` = пробел, `%0d%0a` для переноса строки. Повторяющиеся имена → список значений (порядок не гарантирован). Значения — текст: числа через `text2num()`, ссылки на объекты — `locate()`.
- **`pick(Val1, Val2, ...)`** / **`pick(List)`** — случайный элемент. Веса: `prob(P); Val` (P=200 — вдвое чаще обычного; 50 — вдвое реже); в списковой форме веса недоступны.
- **`pixloc(...)`**: `pixloc(x, y, z)` (мировые пиксели, с 1), `pixloc(Atom)`, `pixloc(Atom, x, y)` и `pixloc(Atom, Vector)` (смещения), `pixloc(Pixloc)`, `pixloc(Pixloc, x, y)`, `pixloc(Pixloc, Vector)`. Вне карты — `null`. Формула из справки: `world_x = (tile_x − 1) * pixels_per_x_tile + step_x + 1` (аналогично `y`).
- **`prob(P)`** — 1 с вероятностью P процентов.
- **`rand(L=0, H)`** — целое от L до H включительно; `rand()` — от 0 до 1. **`rand_seed(Seed)`** — инициализация генератора; без вызова — от системных часов. Последовательность одинакова с тем же seed в одной системе, но порядок вызовов в реальном времени всё равно меняет результат.
- **`ref(Object)`** — текст ссылки, то же, что `"\ref[Object]"`.
- **`refcount(Object)`** — число ссылок, без учёта временной ссылки в стеке. `0` — либо последняя ссылка и объект удалён, либо тип не считает ссылки; ненулевое значение не гарантирует удаления (мобы с `key` GC не удаляет мягко; клиенты и области не удаляются мягко); `0` не означает бессмертие (например, `args`).
- **`regex(pattern, flags)`** — датум `/regex` (шаблон и флаги, например `"i"`); `regex(Regex)` — копия. **`REGEX_QUOTE(text)`** — экранирование спецсимволов; **`REGEX_QUOTE_REPLACEMENT(text)`** — экранирование `$` в замене. Методы регэкспа — отдельная страница справки (`regex procs`), не конспектирована.
- **`replacetext(Haystack, Needle, Replacement, Start=1, End=0)`** — см. таблицу в `docs/02`. Замена — текст или процедура (получает найденный текст, без автоматического регистра). Регэксп: поведение как у `regex.Replace()`.
- **`replacetextEx(...)`** — регистрозависимая версия.
- **`return E`** — завершает процедуру, возвращает `E`. Без `E` — значение `.` (по умолчанию `null`).
- **`rgb(R, G, B[, A])`** — `#RRGGBB`/`#RRGGBBAA`, 0–255. Компоненты в другом пространстве: `rgb(x, y, z, space=COLORSPACE_HSL)` или пятым аргументом `rgb(0, 100, 50, , COLORSPACE_HSL)`. Именованные аргументы: `r`/`red`, `g`/`green`, `b`/`blue`, `a`/`alpha`, `h`/`hue`, `s`/`saturation`, `c`/`chroma`, `v`/`value`, `l`/`luminance`, `y` (HCY luminance); для `space` — полное имя; сравнение по первой букве. Короткие `#rgb` и `#rgba` тоже допустимы. Пример: `src.icon += rgb(20,0,0)` — красный оттенок на иконке.
- **`rgb2num(color[, space])`** — список компонентов (3 или 4). `rgb2num("#5af", COLORSPACE_HSL)` → `(210, 100, 66.6667)`.
- **`roll(ndice=1, sides)`** / **`roll("3d4+5")`** — сумма бросков, каждая грань равновероятна; можно сохранить формулу в тексте.
- **`round(A)`** — устарело, использовать `floor(A)`. **`round(A, B)`** — до ближайшего кратного B: `round(1.45, 1.5) = 1.5`. Для вектора `B` может быть вектором; для pixloc — учитываются только x, y.
- **`run(File)`** — как `link()`, но показывает файл (кэш или внешний). Пример: `usr << run(M.picture)`.
- **`settings (proc)`** — `set` в теле процедуры/verb: `name`, `desc`, `category`, `hidden`, `popup_menu`, `instant`, `invisibility`, `src`, `background`, `waitfor`. Большинство применимо только если процедура вызывается как verb.
- **`set background = 1`** — процедура периодически засыпает, чтобы другие события обрабатывались. Переключения — только в точках цикла (конец `for`/`while`). Вызываемые ею процедуры в фон не переходят. Осторожно с гонками состояния: если фоновая процедура взаимодействует с переменными, которые меняют другие процедуры.
- **`set waitfor = 0`** — вызывающий получает управление сразу при первом `sleep` в вызываемой процедуре; возвращаемое значение — текущее значение `.`. `New()`: раньше `waitfor=0` по умолчанию, сейчас по умолчанию 1; явная установка `waitfor = 1` в `New()` выдаёт предупреждение.
- **`sha1(T | F)`** — хеш SHA-1; для файла — `file()`, для кэша — `'name'`; не текст/файл → `null`. Предупреждение из справки о секретности текста — то же, что у `md5`.
- **`shell(Command)`** — запуск внешней программы: `null` при ошибке, иначе код выхода. Команда зависит от ОС; перенаправлять ввод/вывод в файлы. Требует разрешения хостера при запуске в Dream Seeker; в Dream Daemon — только в `-trusted`. Без аргументов возвращает, разрешён ли `shell()`. Вызывающая процедура спит до окончания.
- **`shutdown(Addr, Natural=0)`** — остановка дочернего мира по адресу (его возвращает `startup()`); `Natural=0` — убить, `1` — дождаться выхода. Без адреса — текущий мир.
- **`sign(A)`** — −1, 0, 1; для вектора — покомпонентно.
- **`sin(X)`** — в градусах: `sin(90)=1`.
- **`sleep(Delay)`** — пауза в десятых долях секунды для текущей и вызывающих процедур. Без аргумента — возвращает управление, как только в очереди нет более срочных событий. `sleep(-1)` — только при накоплении очереди (проверка backlog); `sleep(0)` — всегда спит минимально. Результат `sleep` в `Entered()`/`Exited()` теряется (`Move()` игнорирует возврат). Если `src` удалён во время сна, процедура завершается при возврате. Важно: `sleep(1)` = 0.1 с, не тик; для N тиков — `sleep(N * world.tick_lag)`. Тикер: `spawn while(1)` + `sleep`.
- **`sorttext(T1, T2, ...)`** — 1, −1, 0: регистр не учитывается. **`sorttextEx`** — с учётом регистра, заглавные идут перед строчными.
- **`sound(file, repeat=0, wait, channel, volume)`** — `usr << 'giggle.wav'` (без параметров); `sound('gigue.midi', 1)` — повтор; `sound('boom.wav', volume=50)`. Файлы музыки — MIDI, `.mod`, `.it`, `.s3m`, `.xm`, `.oxm`; эффекты — `.wav`, `.ogg`, `.raw`, `.wma`, `.aiff`. `wait=0` прерывает текущий звук на канале, `1` — встаёт в очередь. `channel` — 0 (любой) или 1–1024 (не для MIDI). `volume` — 0…100 (по умолчанию 100).
- **`spantext(...)`** — см. `nonspantext`.
- **`spawn(Delay=0) Statement`** — выполнить после задержки (1/10 с). Отрицательная задержка — выполнить сейчас, до продолжения; `0` — после уже ожидающих событий. Переменные процедуры (включая аргументы) копируются: изменения одной стороны не видны другой; объекты, списки, датумы — общие. Указатели на переменные остаются у исходной процедуры. Пример: `spawn(30) storm()`.
- **`splicetext(Text, Start=1, End=0, Insert="")`** — `splicetext("banana", 3, 6, "laclav")` = `"balaclava"`. Эквивалент `copytext(Text,1,Start) + Insert + copytext(Text,End)`, быстрее. Отрицательные позиции — с конца; выход за границы — зажим; `End < Start` — поменять местами. Байтовые позиции; `splicetext_char()` — по символам.
- **`splittext(Text, Delimiter, Start=1, End=0, include_delimiters=0)`** — см. `docs/02`. Регэксп с захватывающими группами: группы в списке (`regex(",")` — без запятой, `regex("(,)")` — с запятой); несовпавшие группы — `null`. Для обрезки пробелов сначала `trimtext()`/`copytext()`, сама splittext не обрезает.
- **`sqrt(A)`** — квадратный корень.
- **`startup(File, Port=0, Options...)`** — запускает новый мир в отдельном процессе; возвращает `ip:port`. Опции: `-once` (выключить при выходе всех игроков), `-close` (закрыть дочернюю копию DreamDaemon по завершении), `-log <file>`, `-logself`, `-safe` (только файлы в каталоге dmb, `shell()` запрещён; по умолчанию, если каталог совпадает с именем dmb), `-home <path>`, `-ultrasafe` (запрет всего доступа к файлам; по умолчанию без совпадения каталога), `-trusted` (полный доступ к файлам и `shell()`; ОС всё равно применяет свои права), `-params <text>` (в `world.params`), `-quiet`, `-nologdates`, `-CGI` (`world.executor`, `html/CGI.dm`), `-suid <path>`, `-suidself`, `-cd <path>`, `-port P` (или позиционный аргумент), `-ports <list>` (например `1234,1236,1240-1250`), `-ip <address>` (только числовой адрес), `-webclient` / `-nowebclient`, `-verbose` (детали ошибок без ограничения).
- **`stat(Name, Value)`** — строка в панели статистики в `Stat()`. Имя уникально в панели (повтор заменяет). Список без имени — по строке на элемент (инвентарь). Пример: `stat("description", src.desc); if(src == usr) stat(src.contents)`.
- **`statpanel(Panel, Name, Value)`** — смена панели по умолчанию (если без `Name`/`Value`), либо строка в указанную панель. С одним аргументом `Panel` — возвращает 1, если игрок смотрит на панель (можно пропустить вычисления).
- **`step(Ref, Dir, Speed=0)`** / **`step(Ref, Vector)`** — сдвиг в пикселях (`Speed` 0 — `Ref.step_size`); возвращает 1/0. Вектор — сдвиг на пиксели.
- **`step_away(Ref, Trg, Max=5, Speed=0)`** — шаг от `Trg`, если `Ref` не дальше `Max`.
- **`step_rand(Ref, Speed=0)`** — случайный шаг.
- **`step_to(Ref, Trg, Min=0, Speed=0)`** — шаг к цели с учётом препятствий.

## switch … walk_* … winset, regex (info 91–98)

- **`step_towards(Ref, Trg, Speed)`** — один шаг в направлении `Trg` (без поиска пути), 1/0. **`step_away(Ref, Trg, Max=5, Speed=0)`** — шаг от `Trg`, только если `Ref` не дальше `Max` шагов. **`step_to(Ref, Trg, Min=0, Speed=0)`** — путь с учётом препятствий; ничего не делает, если `Ref` в пределах `Min` или цель дальше 2×`world.view`.
- **`switch`**: `if(A1, A2, ...)`, диапазон `if(5 to 10)`, `else`. Значения — константы. Выражение вычисляется один раз. Пересекающиеся диапазоны — поведение не определено (компилятор не предупреждает). **C-подобный синтаксис**: `#pragma syntax C switch` (с `#pragma push/pop` вокруг) — `case value:`, `default:`, проваливание без `break`, `case 1,2:`.
- **`tan(X)`** — в градусах: `tan(45) = 1`, `tan(90)` — бесконечность (приблизительно).
- **`text(FormatText, Args...)`** — подстановка по `\[\]` в тексте (альтернатива вложенным выражениям).
- **`text2ascii(T, pos=1)`** — позиция в **байтах**. Для кодов ≥ 0x80 символ многобайтовый; следующую позицию считать как `pos + length(ascii2text(result))`. Таблица: 0–0x7F — 1 байт, 0x80–0x7FF — 2, 0x800–0xFFFF — 3, 0x10000–0x10FFFF — 4. Вариант по символам — `text2ascii_char()`.
- **`text2file(Text, File)`** — дописывает текст в файл (создаёт). Пример: запись в `oracle.in`, затем `shell("oracle < oracle.in > oracle.out")`.
- **`text2num(T)`** / **`text2num(T, radix)`** — radix от 2 до 36 (по умолчанию 10). Хвостовой нечисловой текст игнорируется; без числового префикса — `null`. (Поведение с NaN — см. 515.1631 в `docs/07`.)
- **`text2path(T)`** — путь типа или `null` (если типа нет). Пример: `text2path("/turf/[src.color]")`.
- **`throw Value`** / **`try … catch(var/e)`**: `throw` останавливает процедуру и переходит к ближайшему `catch`, значение получает `catch`. Ошибки в косвенно вызванных процедурах тоже попадают в `catch`. Без `try` — `world.Error()` (если определён), затем процедура завершается и управление возвращается вызывающему. `catch` обязателен для каждого `try`, но переменная и тело — необязательны. **`EXCEPTION(msg)`** — создаёт `/exception` с `file` и `line` (нужна отладочная информация). Пример: `world.log << "\[e\] on \[e.file\]:\[e.line\]"`. Можно бросать любое значение, включая `null`.
- **`time2text(timestamp, format, timezone)`** — `timestamp` из `world.realtime` или `world.timeofday`. Поля: `YYYY`, `YY`, `Month` (полное), `MMM`, `MM`, `Day` (полное), `DDD`, `DD`, `hh`, `mm`, `ss`. Значения `world.timeofday` (0…864000) трактуются как время текущей даты. Формат по умолчанию: `"DDD MMM DD hh:mm:ss YYYY"`. `timezone` — смещение от UTC в часах.
- **`trimtext(Text)`** — срезает все Unicode-пробелы с обоих концов (включая неразрывные).
- **`trunc(A)`** — целая часть к нулю: `trunc(1.45)=1`, `trunc(-1.45)=-1`; работает с числом, pixloc и вектором.
- **`turn(Dir, Angle)`** — кратно 45° (против часовой). Неверный угол — ближайшее кратное 45 к 0. Неверный `Dir` (0, UP, DOWN) — случайное направление, кроме угла 0. **`turn(Icon, Angle)`** — иконка, **по часовой**; неквадратная не поворачивается; для `/icon`-датума возвращает новый датум. **`turn(Matrix, Angle)`** — новая матрица, по часовой (`transform = turn(transform, 90)`). **`turn(vector, angle)`** — 2D, против часовой; **`turn(vector, vector_B)`** — поворот вокруг `B` по правилу левой руки, угол — длина `B` в градусах.
- **`typesof(Type1, Type2, ...)`** — список типа и всех потомков (включая базовый). Работает и с процедурами/вербами: `verbs += typesof(/mob/admin_commands/verb)`.
- **`uppertext(T)`** — заглавные.
- **`url_decode(UrlText)`** — обратное к `url_encode()`; `Topic()` делает это сам.
- **`url_encode(PlainText, format=0)`** — `format=0`: строка запроса (пробел → `+`, большинство символов экранируются). `format=1`: полный URL, перекодируются только недопустимые символы. Пример: `"?msg=[url_encode(M.key)]"`.
- **`values_cut_over(Alist, Max, inclusive=0)`** / **`values_cut_under(Alist, Min, inclusive=0)`** — удаляют элементы по значению: не-числа и NaN тоже удаляются. Возвращают число удалённых. Не ассоциативный список — ничего не делают. Исправлено в `docs/02` (раньше было описано неверно).
- **`values_dot(A, B)`** — скалярное произведение ассоциативных списков по общим ключам (умножаются только общие ключи).
- **`values_product(Alist)`** — произведение числовых значений (векторы не учитываются); без чисел — `1`.
- **`values_sum(Alist)`** — сумма числовых значений; без чисел — `0`.
- **Встроенные переменные процедур**:
  - `.` — возвращаемое значение, по умолчанию `null`; `. = ..()` в переопределении.
  - `args` — список аргументов (переменное число).
  - `callee` / `caller` — объект вызова: `p.type`, `p.src`, `p.usr`, `p.file`, `p.line` (при отладочной информации). Удобно в `world/Error(err)`: цикл `for(var/callee/p = caller, p, p = p.caller)`.
  - `global.` — принудительно глобальная переменная/процедура (нужна при совпадении имени с локальной).
  - `src` — объект, которому принадлежит процедура; для глобальных процедур значимо только при вызове как verb.
  - `usr` — игрок, инициировавший действие. Правило справки: **«never put usr in a proc, only verbs»**. Для программного вызова verb `usr` не задаётся. Небезопасно в `Move()`/`Enter()`. Безопаснее в `mob/Login()` использовать `src`. `usr` — умолчание для `view()`, `range()`, `input()`, `alert()` внутри процедур: в процедурах задавайте центр/получателя явно.
- **`vector(x, y[, z])`**, **`vector(String)`** (разделитель — запятая или `x`), **`vector(List)`**, **`vector(Vector)`**, **`vector(Pixloc)`**.
- **`view(Dist=5, Center=usr)`** — список видимых объектов; `Dist=0` включает центр, его содержимое, турф и содержимое турфа; размер можно строкой `"11x17"`. Умолчание — `world.view`. Три разных вызова: `view(usr)` — что видит `usr` (учитывая его `see_invisible`, темноту); `view(usr.loc)` — обычная видимость без способностей моба; `view(usr.client)` — что реально видит игрок (может отличаться при смене `client.eye`). **`viewers(Depth=world.view, Center=usr)`** — мобы, которые видят центр.
- **`walk(Ref, Dir, Lag=0, Speed=0)`** / **`walk(Ref, Vector, Lag=0)`** — непрерывное движение, возвращает сразу, работает в фоне. `walk(Ref, 0)` — остановка. Новый вызов walk-функции отменяет предыдущий для того же `Ref`. Вектор копируется. `Lag` — в тиках мира.
- **`walk_away(Ref, Trg, Max=5, Lag, Speed)`**, **`walk_rand(Ref, Lag, Speed)`**, **`walk_to(Ref, Trg, Min=0, Lag, Speed)`**, **`walk_towards(Ref, Trg, Lag, Speed)`** — то же, с обходом препятствий для `walk_to`; `walk_to` не работает, если цель дальше 2×`world.view`.
- **`while(E) Statement`** — пример `var/i = 3; while(i) world << i--`.
- **`winclone(Player, Window, Clone)`** — клон окна, панели, меню или набора макросов из skin-файла (как в файле, а не текущее состояние). Виден только выбранному игроку. Имена `"window"`, `"pane"`, `"menu"`, `"macro"` — создают новый контрол, если в skin его нет. Новое окно невидимо по умолчанию; задайте `size` до добавления контролов (для якорей). Удаление: `winset(usr, "clonedwindow", "parent=none")`. Пример: панель в дочерний контрол через `winset(usr, "a_child", "left=newpane")`.
- **`winexists(Player, ControlId)`** — тип контрола или `""`. Спит процедуру (нужен ответ клиента). Не видит контролы, описанные в skin, но не созданные.
- **`winget(Player, ControlId, Params)`** — `ControlId`: `"window"`, `"window.control"`, `":type"` (контрол по умолчанию), `"window.*"` (все контролы окна и само окно, с нужным параметром), список через `;`. `Params` — имя параметра или список через `;`. Результат — текст; при списке — формат `list2params()` (разбор `params2list()`). Экранирование кавычек/обратного слеша. **Спит процедуру.** Специальные ключи (пустой или null `ControlId`): `focus`, `windows`, `panes`, `menus`, `macros`, `sound`, `hwmode`, `url` (`IP:port`; port 0 — локальный .dmb), `num-lock`, `caps-lock`, `scroll-lock`, `dpi` (1 — норма, 1.25 — +25%), `screen-pos`, `screen-size`.
- **`winset(Player, ControlId, Params)`** — `Params`: текст вида `"is-visible=true;text-color=#f00"`, список `list2params()`, либо ассоциативный список. Вложенные кавычки эскейпятся несколько раз (пример: `command=say "` → `"say \\\"\""`). Для нескольких контролов сразу — `ControlId = null` и полные пути `"window.control.param=..."`. Специальные: **`reset=true`** — сброс skin (удаляет созданные в рантайме контролы/окна); **`command=.quit`** — выполнить клиентскую команду (лучше список `list("command"=".quit")` или `url_encode()`). **`browser-options`** — `find`, `devtools`, `refresh`, `zoom`, `byondstorage` (по умолчанию все выключены, через `+`/`-`, общие для всех browser-контролов). Пример: `winset(usr, null, "browser-options=devtools,find")`.
- **`winshow(Player, Window, Show=1)`** — то же, что `is-visible` через `winset()`.
- **`/regex`-датум** — `regex(pattern, flags)` или `new/regex(...)`; копия — `regex(Regex)`. Флаги — строка (в примерах `"i"`, `"g"`). Методы: **`Find(haystack, Start=1, End=0)`** — позиция в байтах или 0; ставит `text`, `index`, `match`, `group` (список захваченных групп; `group[1]` — первая), `next` (для флага `g`, Start по умолчанию = `src.next`). Конец `End` — позиция после последнего байта, но совпадение может выйти за него. **`Replace(haystack, replacement, Start=1, End=0)`** — заменяет первое совпадение (или все при `g`). Замена — текст с `$1…$9` (группы), `` $` `` (до совпадения), `$'` (после), `$0`/`$&` (всё совпадение), `$$` (литерал `$`); либо **процедура** `(match, group1, group2, …)`, возвращающая строку. Пример из справки — «pig latin» через `Replace(msg, /proc/word2piglatin)`. Варианты по символам — `Find_char()`, `Replace_char()`. Если в строке не-ASCII — позиции байтовые.

## regex vars, savefile, sound, turf, модификаторы, vector, verbs (info 99–106)

- **regex, переменные**: `text` — searched/replaced text (после `Replace` на не-глобальном шаблоне — текст **после** замены); `next` — позиция для следующего `Find` (глобальный `g`).
- **`savefile`** — база данных внутри одного файла: «каталоги» (`/Dir1/Dir2`, не реальные папки). `new/savefile(name)`: в двойных кавычках — внешний файл (существующий или новый), в одинарных — ресурс из rsc (копируется во временный файл, изменения не сохраняются), без имени — временный файл. `F.cd = "/Dir"`, относительные пути, `"."`, `".."`. Список подкаталогов — `F.dir` (`dir.Add()`, `dir.Remove()`, `dir.Find()`; порядок не гарантирован). Буфер: `F << Val` (запись, перезаписывает буфер каталога), `F >> Var` (чтение с начала буфера, null в конце; `F["Path"] >> Var` — читает именно из пути). Объект записывается с каталогом, тип — в буфер `"type"`, турф — с координатами. Повторные ссылки на тот же объект при одной операции сохраняются как ссылки (не дубликаты). Вызывается `Write()`/`Read()` объекта.
  - Вложенный savefile при чтении возвращает данные из rsc — оборачивать `new/savefile(myfile)` вручную.
  - `eof`: 0 — есть данные, 1 — конец; `eof = -1` удаляет буфер.
  - `name` — реальное имя файла.
  - **Блокировки**: `Lock(timeout)` (1 успех, 0 неудача; `-1` — ждать бесконечно), `Unlock()` (снимает эксклюзивный замок, но оставляет чтение для других процессов). Замок берётся автоматически при первой записи; без таймаута `new/savefile(name, 0)` при блокировке падает с ошибкой; с таймаутом возвращает `name` пустым. CGI — нужен таймаут. `Flush()` — сбросить буферы.
  - **`ExportText(path=cd, file)`** / **`ImportText(path=cd, source)`** — текстовый DM-подобный формат (для ручной правки и обмена). `source` — строка (разбирается как содержимое) или `file()` (имя файла).
  - **`byond_build`** / **`byond_version`** — совместимость формата: не использовать новые возможности выше указанной сборки/версии (0 — не заботиться). Задаётся компиляцией: `savefile/byond_build = 1600`, `savefile/byond_version = 514`. По умолчанию миры, скомпилированные до 515, ставят 514.
- **`sound`** (датум; `sound()` или `new/sound()`): `usr << sound('bubbles.wav')`. Файл может быть списком — проигрывается первый совместимый (например `.ogg` и `.mp3` для веб-клиента). Переменные:
  - `file`, `repeat` (0 нет, 1 повтор, 2 вперёд-назад), `wait` (1 — ждать других на канале), `channel` (0 — любой; 1–1024 — конкретный; если сменить через `SOUND_UPDATE`, канал обязан быть задан; `null`-звук на канале 0 влияет на все каналы), `volume` (0–100, по умолчанию 100).
  - `frequency`: от −100 до 100 — кратное скорости (2 — вдвое быстрее, −1 — назад); вне этого диапазона — Гц (44100 — CD; 11025 — хорошо для эффектов). Чтобы ускорить без изменения тональности: `frequency = 1.2`, `pitch = 1/1.2`.
  - `pitch`: кратное тона (2 — октава вверх, 0.5 — вниз); фильтр 0.5–2, до трёх фильтров подряд — диапазон ~0.125–8, качество хуже на краях.
  - `offset` (секунды; текущая позиция при `SOUND_UPDATE`), `len` (длина, заполняет `SoundQuery`), `pan` (−100 влево, 100 вправо; для музыки −100…0).
  - `params`: ассоциативный список или строка `list2params`: `on-end` (вызов verb-процедуры `set name = ".intro-ended"` по окончании), `on-preempt` (при вытеснении; без него срабатывает `on-end`).
  - `priority` 0–255 (высокий приоритет может вытеснить низкий).
  - `status` — битовые флаги: `SOUND_MUTE` (не играть, но продолжать), `SOUND_PAUSED` (пауза), `SOUND_STREAM` (поток: меньше памяти, но не играть несколько раз одновременно и не назад; только при первом запуске в режиме normal/3D), `SOUND_UPDATE` (обновить уже играющий звук на канале, иначе стартует с начала).
  - **3D**: `x`, `y`, `z` (по умолчанию 0; положительный `x` — справа, `y` — над головой, `z` — впереди); `falloff` (по умолчанию 1: до этого расстояния громкость максимальна); `environment` (реверберация: пресеты 0–25, 23-элементный список; `-1` — без изменения, меньше −1 — выключить с 515); `echo` (18-элементный список, EAX2-параметры `Direct`, `Room`, `Obstruction` и др.); `atom` — привязка к атому (его относительная позиция относительно центра обзора, пропущенная через `transform`); `transform` — матрица 3×3 в списке из 9 (row-major, по умолчанию единичная). Атом должен быть в диапазоне обзора, иначе обновления не придут.
  - Пример: `S.transform = list(1,0,0, 0,sqrt(0.5),sqrt(0.5), 0,0,0)` — поворот на 45°, звук «сверху впереди».
- **`turf`**: прототип `/turf/floor`, `/turf/wall` и т.д. (объявлены с `desc`, `density`). Турфы **нельзя переместить**; создаются/удаляются изменением `world.maxx/maxy/maxz`. `new(old_turf)` заменяет старый турф (`var/turf/wall/T = new(old_turf)`). `parent_type` по умолчанию `/atom`. Переменные турфа — те же, что у atom (включая `pixloc`, `render_source`, `render_target`, `vis_contents`, `icon_w`, `icon_z`, `pixel_w`, `pixel_z`).
- **Жёстко заданные типы**: `datum` (предок всех объектов), `atom`, `atom/movable`, `obj`, `mob`, `turf`, `area`, `savefile`, `client`, `list`, `world`. Пользовательские типы могут наследовать что угодно, **кроме** `/world`, `/list`, `/client`, `/savefile`.
- **Модификаторы типов**: `global`, `const`, `tmp`, `final`.
  - `const` — константа со scope переменной (в отличие от `#define`); пример `var/const/max_items = 100` в `mob`.
  - `final` — переменную или процедуру нельзя переопределить подтипом или присвоить на этапе компиляции. Финальную процедуру нельзя переопределить.
  - `global` — одна общая копия (например `var/global/count` внутри процедуры; без `global` — отдельная копия на каждый экземпляр).
  - `tmp` — не записывается в savefile. Список встроенных `tmp`-переменных: `type`, `parent_type`, `vars`, `verbs`, `group`, `loc`, `locs`, `vis_locs`, `x`, `y`, `z`, `ckey`, `bound_x`, `bound_y`, `bound_width`, `bound_height`, `mouse_over_pointer`, `mouse_drag_pointer`, `mouse_drop_pointer`. Для ссылок на внешние объекты (например, `leader` у моба) — обязательно `tmp`.
- **`vector`** (примитив): 2D или 3D (`len` = 2 или 3, можно менять). Индексация `[]`, `for` по компонентам. Операции: `+`, `-`, `*`, `/` (число или поэлементно вектор). Смешивание размерностей — результат в большей размерности. Функции: `min`, `max`, `clamp`, `round`, `floor`, `ceil`, `trunc`, `fract`. Методы: `A.Cross(B)` (3D, длина = произведение длин × синус угла; порядок важен), `A.Dot(B)` (скалярное; для `arccos` — обязательно `clamp(...,-1,1)`), `A.Interpolate(B, t)` (A + (B−A)·t; `t=1` обрабатывается точно), `V.Normalize()` (вырожденный не меняет), `A.Turn(angle)` и `A.Turn(B)`. Переменные: `len`, `size` (модуль; запись `size = 1` нормализует; для нулевого вектора без эффекта), `x`, `y`, `z`.
  - **Важно**: `A.Turn(angle)` — **по часовой** (2D), `turn(vector, angle)` — **против часовой**. Справка: «For legacy reasons, it rotates in the opposite direction». Вращение вокруг `B` в методе — по правилу правой руки, в `turn(vector, B)` — левой. Оба изменяют разные вещи: метод меняет исходный вектор, `turn()` возвращает копию.
- **verbs**: привязываются к `mob`, `obj`, `turf`, `area`. Доступны игроку, если есть доступ к `src`. Динамически: `new verb_path(Destination, Name, Desc)` (например, `new/mob/DM/verb/kill(M)`). Удобно привязывать verb к объекту (например, к свитку), а не к игроку: `obj/scroll/kill/verb/kill(mob/M)` с `set src = usr.contents` — implicit source (verb работает, пока объект у игрока). Переменные verb — те же, что у процедуры (`src`, `usr`, `args`, `callee`, `caller`).

## Verb-аргументы и settings, world-процедуры и начало world-переменных (info 107–114)

- **Типы аргументов verb** (`mob/verb/tell(mob/M, msg as text)`): константные — `text`, `password` (только `input()`), `message` (многострочный), `command_text` (сырой остаток строки), `num`, `icon`, `sound`, `file`, `key`, `color`, `null` (необязательный). Фильтры списка — `mob`, `obj`, `turf`, `area`, `anything`. Комбинация через `|`: `M as mob|obj in view()`. Значение по умолчанию включает `null`: `M = usr as null|mob|obj in view()`. Для `anything` со списком: `set_aggression(a="on" as null|anything in list("on","off"))`. Для mob/obj/turf/area без `in` список по умолчанию — `view()`. Без указания типа берётся тип переменной.
- **Расширение аргументов** (`in MyProc(A, expanding)`): список может ссылаться на предыдущие аргументы и на текст, который пользователь уже ввёл. Спецпеременная `expanding` = 1 во время подсказок, 0 при финальной проверке — можно скрыть «секретные» варианты из подсказок, но принимать при полном вводе.
- **verb `set`**:
  - `name` (по умолчанию имя узла; начало с `.` — скрыто из подсказок до ввода точки);
  - `desc` (`(target,message) …` в скобках переопределяет строку синтаксиса в F1);
  - `category` (null — не показывать в панелях; `client.default_verb_category`, `client.show_verb_panel`);
  - `hidden` (1 — не видно в меню и подсказках, но доступно при полном вводе);
  - `popup_menu` (1 по умолчанию; 0 — не в контекстном меню);
  - `instant` (1 — обходит ограничение «один verb за тик»: такие verb опережают обычные в очереди; нельзя менять для встроенных verb, кроме своих замен; пример `usr.Move(get_step(usr,NORTH), NORTH)`);
  - `invisibility` (0–100; по умолчанию как у источника);
  - `src` — `set src in List` (игрок должен указать источник в команде) или `set src = List` (выбирается случайно, если несколько). Допустимые списки: `view()`, `oview()`, `world`, `world.contents`, `usr`, `usr.contents`, `usr.loc`, `usr.group`. Умолчания: `mob` → `src = usr`; `obj` → `src in usr`; `turf`/`area` → `src = view(0)`. Пример: `obj/MagicCloak/verb/disappear()` с `set src = usr.contents`.
  - `visibility` — устаревшее, заменено `invisibility`.
  - `background`, `waitfor` — как у процедур (см. `docs/12`, info 83–90).
- **world (процедуры)** — ключевые:
  - `New()` — после загрузки мира; до него — инициализация глобальных переменных и объектов карты.
  - `Del()` — при остановке; вызывается только у `world`; остальные объекты уничтожаются молча. Таймаут на сон в `world/Del()` — **30 секунд** (`sleep`, `world.Export()`).
  - `Error(exception)` — для необработанных runtime-ошибок и `throw` без `catch`. Возврат игнорируется.
  - `Export(Addr, File, Persist, Clients, Method)` — `byond://server?topic` (вызывает `world.Topic()` на другом сервере) или HTTP(S) (`http://...`). HTTP возвращает список заголовков + `"STATUS"` (код как текст) и `"CONTENT"` (файл). По умолчанию `GET`; с 516.1664 — HTTPS, POST/PUT. Для POST — ассоциативный список как form-data. Вызывающий **спит** во время передачи (`spawn()` перед вызовом).
  - `Import()` — получить файл, пришедший в `Topic()` (кладётся в rsc). Пример: `new savefile(world.Import())` в `Topic()`.
  - `Topic(T, Addr, Master, Keys)` — по умолчанию `"ping"` возвращает число игроков + 1; `"Reboot"`/`"Del"` — только от master-сервера. **Всегда валидировать входящий текст.**
  - `GetConfig(set, param)`, `SetConfig(set, param, value)` — наборы: `env` (переменные окружения, не сохраняются), `admin`, `ban` (баны; `keyban`/`ipban` — устаревшие алиасы), пространства `SYSTEM`, `USER` (по умолчанию), `HOME`, `APP` (`world.SetConfig("APP/keyban", …)`); при чтении пространства объединяются: APP перекрывает HOME, HOME — USER, USER — SYSTEM. Формат бана: `type` (`sticky`, `session`, `time`), `reason`, `message`, `keys`, `IP`, `computer_id`, `time` (секунды, только при `time`).
  - `IsBanned(key, address, computer_id, type)` — вызывается до `client/New()`; по умолчанию читает `ban`-файл (параметры через `params2list`). Возвращает список или `null`; `"Login=1"` — впустить, но не пускать в игру; `"message=…"` — текст для игрока; `"reason=…"` — для администраторов. Переопределяя, вызывать `..()` и менять `.["Login"]`.
  - **Кредиты** `AddCredits(player, credits, note)`, `PayCredits(player, credits, note)`, `GetCredits(player)` — 1/0/null (null — хаб недоступен); требуют hub password, не публиковать его в открытом коде.
  - **Медали** `GetMedal(medal, player)` (1/0/null; без `medal` — список всех полученных в `list2params`), `SetMedal(medal, player)` (1, если выдана впервые; 0 — уже была), `ClearMedal(medal, player)`. Если мир уже знает результат, хаб не запрашивается.
  - **Очки** `GetScores(key, fields)` (поля через `;`, без `fields` — все; без `key` — список ключей), `GetScores(count, field)`, `GetScores(count, skip, field)` (топ по полю, порядок задан в настройках поля на хабе), `SetScores(key, fields)` (`""` — удалить запись; `"Field"=""` — удалить поле).
  - `IsSubscribed(player)` — дней подписки, `-1` — пожизненная, `null` — нет связи с хабом; `IsSubscribed(player, "BYOND")` — членство BYOND. Замена устаревшему `client.CheckPassport()`.
  - `OpenPort(port=0)` — 0 или `"any"` — любой свободный, `"none"` — закрыть. Переопределяемо: вызов `..()` обязателен. Порты ограничиваются `ports` в `cfg/byond.txt` и опцией `-ports`.
  - `Reboot(reason)` — 0/null (код игры), 1 (Ctrl+R в Dream Seeker), 2 (через `Topic()`), 3 (SIGUSR1 в UNIX). По умолчанию перезагружает мир, игроки перезаходят. Переопределяя — вызывать `..()`. Для Dream Seeker `usr` — моб запустившего.
  - `Repop()` — пересоздать уничтоженные объекты карты.
  - `Tick()` — каждый серверный тик после сна и команд, до отправки карты клиентам. Не спать (встроенный `waitfor=0`). Пример: двигать игроков по `move_dir` с `try/catch`.
  - `Profile(command, type, format)` — `PROFILE_STOP`, `PROFILE_CLEAR`, `PROFILE_AVERAGE`, комбинируются через `|`; сокращения `PROFILE_START`, `PROFILE_REFRESH`, `PROFILE_RESTART`. Тип `"sendmaps"` — профиль отправки карты (колонки `name`, `value`, `calls`). Формат `"json"`. Возврат — список: первые 6 значений — имена колонок (`name`, `self`, `total`, `real`, `over`, `calls`).
- **world (переменные)**:
  - `address` — адрес хоста (`byond://[address]:[port]`; в CGI — веб-адрес); `internet_address` — внешний адрес; `port`, `url`.
  - `area` — тип области по умолчанию для клеток без области (`/area`; `0` — отключить).
  - `byond_build`, `byond_version` — версия рантайма; `DM_VERSION` — компиляция.
  - `cache_lifespan` — дни хранения неиспользуемых файлов в rsc (30 по умолчанию; 0 — только текущая сессия, как в CGI).
  - `contents` — все области, турфы, мобы, объекты (`for(A)` = `for(A in world.contents)`).
  - `cpu` — процент тика на процедуры и отправку карты; `map_cpu` — только отправка карты. `tick_usage`.
  - `executor` — путь к DreamDaemon для UNIX CGI (`html/CGI.dm` настраивает сам).
  - `fps` — по умолчанию 10 (вычисляется как `10 / tick_lag`; значения выше 40–50 дают джиттер; для пиксельного движения обычно 40). При чтении — целое число. Клиент может иметь свой `client.fps`.
  - `loop_checks`, `map_format`, `maxx`, `maxy`, `maxz`, `mob`, `movement_mode`, `params` (`-params` из `startup`), `process`, `realtime`, `reachable`, `sleep_offline`, `system_type`, `tick_lag`, `time`, `timeofday` (0…864000), `timezone`, `turf`, `version`, `view` (по умолчанию 5), — полный перечень в `vars (world)`.

## World-переменные (хвост), фильтры, генераторы, gliding (info 115–123)

- **world-переменные (продолжение)**:
  - `game_state` — 0 норма, 1 «сервер полон» (только для хаба и сайта; на вход игроков не влияет). `visibility` — 0 скрыть из хаба (`world.visibility = 0`, компиляция `visibility=0`).
  - `host` — ключ хоста, если доступен через пейджер; иначе `null` или пустая строка.
  - `hub` — путь хаба `"Имя.Игра"` (`null` — незарегистрированная игра; живая игра видна в хабе и без регистрации). `hub_password` — пароль хаба; при чтении возвращается хеш, а не значение.
  - `icon_size` — размер тайла по умолчанию (`32` или `"16x48"`). Квадратный размер рекомендован для topdown (иначе сбои при `client.dir` = EAST/WEST и с пиксельным движением). Для изометрии ширина определяет смещения (`pixel_x`, `step_x`, глайд), высота — «выступы»; `pixel_w`/`pixel_z` — без учёта `dir`.
  - `internet_address` — внешний адрес (для NAT); `address` — локальный.
  - `log` — вывод для отладки (то же место, что у runtime-ошибок). Можно перенаправить: `world.log = file("mylog.txt")`.
  - `loop_checks` (по умолчанию 1) — защита от очень долгих циклов/рекурсий; `0` — отключить (компилятор предупредит). Перед отключением проверить, что цикл не бесконечный.
  - `map_format`: `TOPDOWN_MAP` (по умолчанию; слои важны), `TILED_ICON_MAP` (устарело: большие иконки нарезаны на состояния вида `"door 0,0"`; для старых игр), `ISOMETRIC_MAP` (порядок отрисовки по расстоянию, слои только внутри тайла; большие иконки — в квадрат по ширине, только для плотных объектов; `icon_size` ширина — кратна 4), `SIDE_MAP` (3/4 вид, нижние тайлы ближе; `pixel_y` корректируется по виртуальной высоте = ширине). HUD в любом формате — тайловый; размер HUD округляется до целых экранных тайлов.
  - `map_cpu` — процент тика на отправку карты.
  - `maxx`, `maxy`, `maxz` (по умолчанию 0; при компиляции — нижняя граница, растёт по карте; если хоть одно задано, остальные по умолчанию 1). Новые зоны заполняются `world.turf` и `world.area`. Турфы из `new(old_turf)` замещаются (см. выше).
  - `mob` — тип моба для входящих игроков (по умолчанию `/mob`; `0` — не создавать). Если на карте уже есть моб с ключом игрока — подключается к нему.
  - `movement_mode`: `LEGACY_MOVEMENT_MODE` (по умолчанию; в Enter/Exit турф учитывает содержимое, `mob.Cross()` — при `mob.group`), `TILE_MOVEMENT_MODE` (всё на сетке; сбрасывает `step_x/y` и bounds из savefile), `PIXEL_MOVEMENT_MODE` (пиксельное движение; legacy-поведение турфа отключено). Для отдельного атома в других режимах — флаг `TILE_MOVER` в `appearance_flags`.
  - `name` — название мира (по умолчанию из `<world>` в `.dmb`).
  - `params` — `params2list()` из `-params` при запуске (или `startup`).
  - `port` — текущий порт (0 — не открыт). `reachable` — 1, если хаб подтвердил доступность (при неопределённости — считается доступным).
  - `process` — ID процесса (число; текст только при переполнении).
  - `realtime` — 1/10 секунды с 00:00:00 GMT 1 января 2000 («BYOND era»). Округляется до нескольких секунд; для точности — `timeofday`.
- **Фильтры** (`filter(type=…)`, `mob.filters += filter(…)`; можно анимировать `animate(f, …)`; у `filter` есть `render_source` для `render_target`; перечень типов): `alpha`, `angular_blur`, `bloom`, `color`, `displace`, `drop_shadow`, `blur`, `layer`, `motion_blur`, `outline`, `radial_blur`, `rays`, `ripple`, `wave`.
  - **alpha**: `x`, `y` (смещение маски), `icon`, `render_source`, `flags` (`MASK_INVERSE` — инвертировать; `MASK_SWAP` — поменять местами изображение и маску). Прозрачное в изображении или маске → прозрачное в результате. **Учитывается для клика мышью** (в отличие от большинства).
  - **angular_blur**: `x`, `y` (центр), `size` (по умолчанию 1, «степени»), `offset` (радиус без размытия). Большие `size × distance` (> ~300) дают артефакты; можно разбить на несколько проходов; размытия складываются как `sqrt(A²+B²)`.
  - **bloom**: `threshold` (цвет, выше которого пиксель светится), `size`, `offset` (рост перед размытием, как у drop_shadow), `alpha` (255 по умолчанию). Дорогой эффект — лучше на целом plane.
  - **blur** (`size`, по умолчанию 1): до 6 — эффективно; выше — несколько проходов, «читерский» быстрый режим. **Gaussian**.
  - **color**: `color` — матрица (см. `docs/11`), `space` — `FILTER_COLOR_RGB` по умолчанию или другое цветовое пространство.
  - **displace** (карта смещения): `x`, `y`, `size` (макс. искажение, пикс.), `icon`/`render_source`, `flags` (`FILTER_OVERLAY` — наложить искажённое поверх исходного). Красный → смещение влево/вправо (128 — ноль), зелёный → вверх/вниз; прозрачные пиксели карты — без эффекта.
  - **drop_shadow**: `x` (1), `y` (−1), `size` (1; отрицательное — инсет-тень), `offset` (0; рост перед размытием — даёт обводку), `color` (50% чёрного по умолчанию). Комбинация: outline + blur + underlay. Фактически — внешнее свечение.
  - **layer** (композит): `x`, `y`, `icon`/`render_source`, `flags` (`FILTER_OVERLAY` по умолчанию; `FILTER_UNDERLAY`), `color` (или матрица), `transform` (без `PIXEL_SCALE`, билинейное масштабирование), `blend_mode` (применяется к верхнему изображению). **Не учитывается для клика.**
  - **motion_blur**: `x`, `y` — вектор, размытие одного направления; сила `sqrt(x²+y²)`.
  - **outline**: `size` (1), `color` (чёрный), `flags`: `0`, `OUTLINE_SHARP` (без сглаживания), `OUTLINE_SQUARE` (острые углы квадратного объекта). Лучше всего при размере около 1.
  - **radial_blur**: `x`, `y` (центр), `size` (по умолчанию 0.01 — на пиксель расстояния), `offset`. Размытие нарастает от центра (эффект «зум»). Точность падает при `size × distance > 6`. Обычно — на всём plane.
  - **rays** (анимируемые лучи): `x`, `y`, `size` (по умолчанию половина ширины тайла), `color` (можно матрицу — используются диагональные значения; позволяет выходить за 0…1), `offset` (время; повтор каждые 1000), `density` (целое, по умолчанию 10: больше — уже и чаще), `threshold` (0.5 — отсечение слабых), `factor` (0 — одинаковая длина; 1 — длина от 0 до `size`), `flags` (по умолчанию `FILTER_OVERLAY | FILTER_UNDERLAY`: на plane — поверх, для остальных — под изображением; `0` — только лучи; `FILTER_OVERLAY`; `FILTER_UNDERLAY`).
  - **ripple** (круговая рябь): `x`, `y`, `size` (макс. искажение, 1), `repeat` (период, пикс., 2), `radius` (внешний радиус, 0), `falloff` (1 — как в воде; 0 — без затухания), `flags` (`WAVE_BOUNDED`). Формула: `size · sin(2πr') / (2.5·falloff·r'² + 1)`, `r' = (radius − distance) / repeat`. Анимация: радиус 0 → больше, размер → 0. До 10 рябей в одном проходе при одинаковых `repeat`, `falloff`, `flags`.
  - **wave**: `x`, `y` (направление и период, `sqrt(x²+y²)`), `size` (1), `offset` (фаза в периодах, анимация `offset → offset+1` зацикленно), `flags` (`WAVE_SIDEWAYS` — поперечная волна; `WAVE_BOUNDED` — искажение внутри изображения). До 10 волн в одном проходе с одинаковыми `WAVE_BOUNDED`. Пример из справки: `WaterEffect()` — 7 волн со случайными направлениями и периодом 10–30, `animate(f, offset=…, time=0, loop=-1, flags=ANIMATION_PARALLEL)` + `animate(offset=f:offset-1, time=rand()*20+10)`.
- **Генераторы** (`generator`, для частиц — выполняются на клиенте): числовые, векторные, «формы», цветовые (цвет или матрица 20 чисел). Операции: `+ - * /`, унарный `-`, `turn()` / `generator.Turn()` — поворот по часовой в XY. Умножение 3D-вектора на матрицу цвета (R,G,B → x,y,z) даёт 3D-преобразование.
- **Gliding** (глайдинг) — BYOND сглаживает переход между тайлами; связан с `glide_size`, `animate_movement`, `step_size`, `step_x/y`, `bound_*`, `movement_mode`, `fps` клиента. (Продолжение раздела — в info 124.)

## Gliding, HUD, изометрия, числа, частицы, pixel movement, projection matrix, regex-синтаксис, renderer, unicode, skins, клиентские команды (info 124–131)

- **Gliding** (продолжение): `glide_size` — скорость глайда (в серверных тиках; масштабируется при `client.fps` > `world.fps`); если не задан — клиент подбирает сам. Глайд или прыжок определяется расстоянием относительно `step_size` (по умолчанию ширина тайла): сильно больше — не глайд. `animate_movement` — управляет глайдом (или отключает). Флаг `LONG_GLIDE` в `appearance_flags`: диагональ занимает столько же времени, что и прямая (движение на `glide_size` по доминирующей оси). Иначе — по прямой (диагональ дольше). В LEGACY-режиме глайд отключается, если хоть один из `bound_*`/`step_*` не по умолчанию; кроме случая `client.fps` > `world.fps`.
- **HUD / экранные объекты**: любой movable-атом становится HUD через `screen_loc` и добавлением в `client.screen`. Значения: `"1,1"` (юго-запад), `"4,NORTH"`, `"SOUTHEAST"`, пиксельные смещения, проценты, два угла для тайлинга иконки. `screen_loc = "0,0"` — рамка за пределами карты (декоративная). Вторая карта: `"map2:1,1"`; размер HUD определяется крайними иконками. Для фонового содержимого и подписей — overlays или `/image`. Размер экрана: `client.view`/`world.view`, `map_format`, `icon_size`.
- **Изометрия** (`ISOMETRIC_MAP`): 2:1 — ромб в основании ширины `W` и высоты `W/2`; рекомендуется `icon_size` с шириной кратной 4; высота иконки — основание + выступы. Пример: 64×80 — основание 64×32, над ним 48 пикселей вертикальных структур. `pixel_x`/`pixel_y` смещают по «земле», `pixel_w`/`pixel_z` — горизонтально/вертикально. Порядок отрисовки — по удалённости (ближе — поверх), `layer` работает внутри тайла. Чтобы стена прятала объект сзади — стена на «задней» части тайла. `client.dir` поворачивает карту. **Размер экрана (формула справки)**: `pixel_width = round(icon_width·(vw+vh)/2)`, `pixel_height = round(icon_width·(vw+vh−2)/4) + icon_height`, `screen_width = round((pixel_width+icon_width−1)/icon_width)`, `screen_height = round((pixel_height+icon_height−1)/icon_height)`. Пример: тайл 64×64, `world.view=6` (13×13) → экран 13×7 тайлов. HUD — в экранных координатах; `1,1` — юго-запад. Экранные объекты всегда поверх изометрических тайлов. `TOPDOWN_LAYER` добавляется к `layer` (например `TOPDOWN_LAYER+TURF_LAYER`) — для отдельной топдаун-зоны; смешивать с изометрией не рекомендуется (разносить по z). `EFFECTS_LAYER` — поверх обычных иконок, «в основном заменён `plane`».
- **Числа** (важно для расчётов): все числа — 32-битные float. Точные целые — до ±16 777 216 (2²⁴). Дробные: `0.1` не точно; пример `for(i = 0, i < 100, i += 0.1)` не даёт 1000 итераций; для коррекции — `i = round(i + 0.1, 0.1)`. Точны дроби со знаменателем-степенью двойки (0.5). Вычитание/прибавление больших и малых чисел теряет точность (100 000 000 + 1 = 100 000 000). Деление на не-степени двойки даёт округление; точность ~ 6 десятичных знаков (24 бита).
- **Частицы** (`/particles`, на клиенте): `particles = new/particles/snow` у obj/mob, `client?.screen += …`. Переменные набора: `width`, `height` (размер изображения частицы), `count` (макс. число), `spawning` (частиц за тик, дробное), `bound1`/`bound2` (границы по x,y,z; по умолчанию ±1000), `gravity` (ускорение пикс./тик²), `gradient` (градиент цвета), `transform` (матрица до 3D). При спавне: `lifespan`, `fade`, `fadein` (тики), `icon` (файл или взвешенный список `list('confetti.dmi'=5, 'coin.dmi'=1)`; без иконки — точка), `icon_state` (строка или взвешенный список), `color` (число при градиенте), `color_change`, `position` (от центра, пикс.; генератор), `velocity`, `scale` (список `list(1,1)`), `grow`, `rotation`, `spin`, `friction` (0–1 за тик; также для дрейфа). Каждый тик: `drift` (дополнительное ускорение; генератор `sphere`/`circle` для снега и углей). `icon`, `icon_state` — не генераторы. Изменение `gravity`/матрицы — присваивать новое значение (поэлементная запись не обновляет поток). Один датум на несколько атомов — у каждого свои частицы. Команда клиента `.add-particles [ref] count` — разовый спавн (через `winset(player, null, list(command=".add-particles \\ref[src] 100"))`).
- **Pixel movement**: `bound_x` (левый край), `bound_y` (нижний край), `bound_width`, `bound_height`, `step_size` (скорость по умолчанию), `step_x`/`step_y` (смещение от угла `loc`). Положение bounding box = `loc` + `step_x + bound_x` и `step_y + bound_y`; **не зависит от `pixel_x/y/z`** (визуальные). `TILE_MOVEMENT_MODE`: `step_*` кратны размеру иконки, bounds на границах тайла. В других режимах — флаг `TILE_MOVER`. `locs` — турфы под атомом; `contents` турфа включает «overhangers» из соседних. `Move()`: «slide» (может остановиться на полпути) и «jump» (всё или ничего; дальше `step_size` и на тайл больше; смена z — jump; на не-турф — jump). Возврат `Move()` — пикселей пройдено (по максимуму в одном направлении). Быстрый slide делится на части. `Enter`/`Exit` могут вызываться для нескольких турфов/областей и не вызываться вовсе, если граница турфа не пересечена. `Cross`/`Uncross` — для объектов (пересечение), `Crossed`/`Uncrossed` — парные. `bounds(…)`, `obounds(…)` — список атомов в прямоугольнике; `bounds_dist(A, B)` — расстояние в пикселях; отрицательное — столкновение. Глайд в пиксельном режиме — только при `client.fps` > `world.fps`.
- **Projection matrix** (только для `particles.transform`): 2D 3×3 (`a d 0 / b e 0 / c f 1`; `x' = a·x + b·y + c`, `y' = d·x + e·y + f`) — обычный `/matrix`. 3×4 (x,y,z с переносом): список из 12 `list(xx,xy,xz, yx,yy,yz, zx,zy,zz, cx,cy,cz)` (4-я строка опциональна). 4×4 (с `w`): список из 16, `w' = xw·x + yw·y + zw·z + ww`, координаты делятся на `w'`. Пример перспективы: `zw = 1/D` — точка на `z = D` выглядит вдвое дальше. Координаты `z` после проекции должны быть в диапазоне −100…100 (иначе частица не показывается).
- **Regex — синтаксис (сводка)**: `.` — любой символ, кроме перевода строки; `^`/`$` — начало/конец текста (или строки при `m`); `\A`, `\Z`; `[…]` и `[^…]`; `\b`/`\B`; `(…)` — захват, `(?:…)` — без захвата; `\1`…`\9` — обратные ссылки. Квантификаторы жадные по умолчанию; `?` после них — нежадные; `{n}`, `{n,}`, `{n,m}`. `\xNN` (ASCII), `\uNNNN` (16-бит), `\UNNNNNN` (21-бит), `\d`, `\D`, `\l` (A–Z без учёта регистра), `\L`, `\w`, `\W`, `\s`, `\S`. Утверждения: `(?=…)`, `(?!…)`, `(?<=…)`, `(?<!…)` (lookbehind — фиксированная длина в байтах). Флаги: `i`, `g`, `m`. Рекомендуется raw-строка `@"\d+"`. Примеры из справки: `regex("B.*D")`, `regex(@"[0-3]")`, `regex("foo|bar","i")`, `regex(@"\d+","g")`.
- **Renderer (порядок отрисовки)**: каждый atom имеет `appearance`: underlays → main icon → overlays; overlays/underlays — тоже appearances (рекурсивно). `image`-объекты (видимые выбранным игрокам; `override` заменяет иконку и overlays основного appearance), `vis_contents`, `maptext` (над иконкой, группируется с ней), частицы — группируются с основной иконкой. `color`, `transform` наследуются оверлеями (складываются; применяются к наследнику после его собственных), сбрасываются флагами `RESET_COLOR`, `RESET_ALPHA`, `RESET_TRANSFORM`. **`filters` применяются только к основной иконке** (оверлеи их не наследуют). `KEEP_TOGETHER` (KT) — группа рендерится на временной поверхности, к ней применяются `color`, `transform`, `filters` целиком (тогда `RESET_*` не работают); `KEEP_APART` (KA) — исключить из группы (вложенные KT — только внутренняя). Overlay с другим `plane`, чем владелец KT, отделяется как KA (и может выйти через несколько вложенных групп). Слои и планы: `layer` и `plane`; `FLOAT_LAYER` (любое отрицательное значение) — overlay/underlay «плавает» (сортируется по соседям без отрицательного слоя); основной спрайт не может плавать. `FLOAT_PLANE` — аналогично для плана. Порядок отрисовки: 1) `plane`, 2) подплан (HUD выше не-HUD; `BACKGROUND_LAYER` — свой подплан), 3) в зависимости от `world.map_format`: для topdown — `layer`, для изометрии — физическая позиция, 4) порядок генерации спрайтов. Микрослои (для топдауна) — тай-брейк при одинаковом `layer` (движущиеся — выше). **`PLANE_MASTER`** (appearance_flags): объект-«родитель» плана — все спрайты плана группируются как KT, применяются его `color`/`transform`/`filters`; сам по себе иконку не рисует (overlays добавляемы).
- **Side-view** (`SIDE_MAP`): 3/4 вид, ниже = ближе; `icon_size` вида `"32x24"` — `pixel_y` и `step_y` корректируются (виртуальная высота = ширина; `pixel_y = 32` сдвигает на один тайл назад); `pixel_w`/`pixel_z` и экранные объекты — без корректировки. `client.dir` не меняет размер тайла.
- **Tiled icons** (`TILED_ICON_MAP`, по умолчанию для проектов до 455): большие иконки режутся на состояния `"name x,y"` (`"flag 3,2"`; без имени — `"0,0"`) плюс миниатюра `"name"`. Размер иконок кратен `icon_size`, иначе дополняется. `Crop()`/`Scale()` — дополняют до полного тайла. `icon.Insert()` вставляет одиночный тайл в конкретный кусок. `icon()` — извлечь один тайл. Пример: оверлеи из кусков с `pixel_x = tile_x*32`. Современные проекты — нативный размер больших иконок (`map_format` по умолчанию).
- **Topdown** (по умолчанию): `layer` — основной порядок; большие иконки — поверх других на том же слое; underlays — под атомом, overlays — над ним. `world.view`/`client.view` задают точный размер HUD (кроме выступающих HUD-объектов). Экранные объекты поверх иконок, если не использовать `plane` или `BACKGROUND_LAYER`.
- **TOPDOWN_LAYER**: к `layer` атома добавляется специальное большое значение (только для не-topdown `map_format`), например `TOPDOWN_LAYER + TURF_LAYER`. Подходит для титульного экрана/боевой карты в RPG (лучше держать на отдельных z). Поверх `EFFECTS_LAYER`; `TOPDOWN_LAYER + EFFECTS_LAYER` — выше обоих. Совмещается с `BACKGROUND_LAYER` (приоритетнее всего). `FLOAT_LAYER` — берёт слой прикреплённого атома.
- **Unicode**: UTF-8. Кодовые точки: 0–0x7F → 1 байт, 0x80–0x7FF → 2, 0x800–0xFFFF → 3, 0x10000–0x10FFFF → 4. Текстовые процедуры работают с **байтовыми** позициями (`length("abcdéfg") = 8`; `f` — позиция 7). `text2ascii()` возвращает код по байтовой позиции (многобайтовые — надо учитывать длину). Индексация `[]` тоже по байтам. Обрезка посреди символа → U+FFFD (�). `_char`-варианты (`copytext_char`, `length_char`, `text2ascii_char`…) — по символам, медленные; использовать `-offset` вместо `length_char(text)-offset`. ANSI-код конвертируется в UTF-8 по локали при загрузке.
- **User interface skins**: скин — макросы клавиатуры/геймпада, меню, окна и/или панели; всё — «контролы», с которыми работают `winset()`, `winget()`, `output()`, `winclone()`, `winexists()`, `winshow()`. Минимальный скин — одно окно с одним контролом `map` и одним набором макросов.
- **Клиентские команды** (не verbs; Dream Seeker): `.winset`, `.output <control> <text>` (как `output()`; без текста — очистить), `.options`, `.reboot`, `.reconnect`, `.host`, `.profile`, `.screenshot` (`auto` — без диалога, в `BYOND/screenshots`), `.gamepad-mapping`, `.command` (подсказка), `.sound <file> <options>` (`.sound none …` — остановить/изменить), `.add-particles <object> <count>` (отрицательное — «поглощает» обычные спавны; если объект неизвестен клиенту — ничего), `.configure <option> <value>` (только `graphics-hwmode`, `sound`, `delay`), `.quit`. Встроенный `winget` в командах — `[[expression]]`, например `[[*]]`, `[[* as escaped]]` (`.output statuslabel [[* as escaped]]`).

## Клиентские команды .sound/.winset, embedded winget, контролы и параметры skin, macros (клавиши, геймпад, мышь) (info 132–139)

- **`.sound`** (клиентская команда): `.sound 'click.ogg'` — проиграть сразу (без задержки сервера, например для мышиных макросов). `.sound none|- опции` — обновить/остановить. Опции (через пробел): `update` (= `SOUND_UPDATE`), `channel=N`, `volume=N`, `mute=T`, `pause=T` (подразумевают `update`), `wait` (встать в очередь канала), `repeat=once|infinite|rewind`, `falloff=N`, `x=N`, `y=N`, `z=N`, `atom=[0x200001b]` (ссылка через `ref()`), `transform=` список до 9 чисел через запятые без пробелов. `T` — `true/on/1` или `false/off/0`.
- **`.winset`** (клиентская команда): `.winset "control.param=value;..."`. Условие: `cond ? choice1 : choice2` — `cond` — параметр, сравниваемый через `=` (истина) или `!=`; `choice1` и `choice2` могут содержать несколько параметров, разделённых **пробелом** (`;` завершает условие); `choice2` опционален. Пример: `.winset "bigbutton.is-checked=true ? window.background-color=#ff0000 : window.background-color=none"`.
- **Embedded winget** (в командах скина, например `button.command`, `on-size`, `map.on-show`, макросах): `[[id.param]]` — winget по контролу; `[[param]]` — по инициатору; `parent`, `parent.id` — родитель и соседний контрол; `.x`/`.y` — для позиции/размера. Особые значения: `[[*]]` в `on-size` — размер; `[[width]]`, и т.д. Форматы: `as arg` (по умолчанию: числа как есть, булевы 0/1, размер/позиция `X Y` через пробел, прочее — DM-экранировано в кавычках), `as escaped` (без кавычек, DM-экранирование; размер/позиция — через запятую; по умолчанию, если `[[...]]` в двойных кавычках), `as string` (DM-строка в кавычках), `as params` (URL-кодирование для `list2params`), `as json` (числа как есть; размер/позиция — объект `{x,y}`; булевы `true/false`), `as json-dm` (JSON, DM-экранированный), `as raw` (без изменений).
- **Контролы skin (14 типов)**: `bar`, `browser`, `button`, `child`, `grid`, `info`, `input`, `label`, `macro`, `main` (окно или панель), `map`, `menu`, `output`, `tab`.
  - **Создание/удаление во время выполнения**: `winset()` с новым id и параметрами `type`, `parent`, `pos`, `size`, якорями. Удаление — `parent` пустой. Только контролы, созданные в рантайме, можно удалить. Меню и макросы — через `name` (и `command` или `map-to`).
  - **bar**: значение 0–100 (`value`), `dir` (`north`, `south`, `east`, `west`, `clockwise`/`cw`, `counterclockwise`/`ccw`; по умолчанию `east`), `angle1` (0) и `angle2` (180) для дуги (по часовой от севера), `bar-color`, `is-slider`, `width`, `on-change`.
  - **browser**: `auto-format` устарел (не используется); `inner-background-color`, `on-show`, `on-hide`, `show-history`, `show-url`, `use-title`. Popup через `browse(…, "окно")` создаёт окно с контролом `browser`; полный id — `окно.browser`. Вызов JS-функции: `usr << output(url_encode(json_encode(info)), "mybrowser:myJSfunction")` (аргументы разделяются `&` или `;`, поэтому `url_encode`). Объект `BYOND` в JS: `BYOND.winset(id, {isChecked: false})` (camelCase допустим), `await BYOND.winget(id, "isChecked")` (возвращает Promise), `BYOND.command(".sound 'ding.ogg'")`, `BYOND.topic(params)` (отправляет `client.Topic()`). `byondStorage` — хранилище (включается `browser-options`): `hubStorage` (для всей игры хаба), `serverStorage` (одинаковый хаб и адрес сервера), `domainStorage` (то же без порта); `localStorage` фактически ведёт себя как `sessionStorage`. Из JS: `byond://winset?id=...&param=...`, `byond://winget?callback=fn&id=...&property=...` (колбэк получает объект с `id.property`).
  - **button**: `button-type` (`pushbutton` — нажать один раз; `pushbox` — переключатель; `checkbox`; `radio` — сбрасывает другие кнопки той же `group`), `command`, `group`, `image`, `is-checked`, `is-flat`, `text`.
  - **child**: контейнер для одной или двух панелей, между ними может быть сплиттер. `is-vert`, `left`/`top`, `right`/`bottom`, `lock`, `show-splitter`, `splitter`.
  - **grid**: таблица ячеек. `cells` (колонки×строки; `-1` — не менять), `cell-span` (объединение ячеек вправо/вниз; только runtime, не при `is-list`), `current-cell` (туда пишется вывод без указания ячейки), `is-list` (одномерный список), `show-lines`, `show-names`, `small-icons`, `style`, `enable-http-images`, `highlight-color`, `line-color`, `link-color`, `visited-color`. Вывод: `winset(usr, "thegrid", "current-cell=3,2")` + `usr << output("Text", "thegrid")`; или `output("Text", "thegrid:3,2")`; для списка — `"thegrid:5"`. Атом можно вывести в ячейку (`output(atom, ...)`), он кликабелен и перетаскиваем; **атом должен быть постоянным** (иначе ячейка опустеет). Ограничения: один стиль шрифта на ячейку; ячейка либо ссылка, либо нет; одно изображение; одинаковые отступы со всех сторон; всегда 1 пиксель под линии сетки.
  - **info**: классическая статпанель (вкладки статистики и verbs), фактически сетка 3 колонки. Вывод через `stat()` и `statpanel()` в `mob/Stat()`. Параметры: `allow-html`, `has-stats`, `has-verbs`, `highlight-color`, `multi-line`, `on-hide`/`on-show`/`on-tab`, `prefix-color`, `suffix-color`, `tab-*`. Может быть разделена: одна панель — статы, другая — verbs.
  - **input**: поле ввода; по умолчанию для клиентских команд. Параметры: `command` (к вводу добавляется команда; если начинается с `!`, остальное — подсказка по умолчанию, которую можно стереть), `is-password`, `multi-line`, `no-command`, `on-blur`, `on-focus`, `text`. В стандартном режиме встроенные verbs (`.click`) и локальные (`.winset`) не принимаются введённым текстом — их можно вызвать через меню Client в Options & Messages.
  - **label**: `align` (по умолчанию `center`, также `left`/`right`/`top`/`bottom` и углы; можно `WEST` и т.п.; `0` — центр), `allow-html` (сейчас HTML вырезается), `image`, `image-mode`, `keep-aspect`, `text`, `text-wrap`.
  - **macro**: `command`, `map-to`, `name`, `pass-through`.
  - **main**: окно (`is-pane` = false) или панель (внутри child/tab). Общие: `icon`, `image`, `image-mode`, `inner-pos`/`inner-size`, `keep-aspect`, `outer-pos`/`outer-size`, `title`, `on-status`. **Только окно**: `alpha` (0–255, по умолчанию 255), `can-close`, `can-minimize`, `can-resize`, `is-fullscreen`, `is-maximized`, `is-minimized`, `macro`, `menu`, `on-close`, `screen-pos`, `screen-size`, `statusbar`, `titlebar`, `transparent-color`. **Только панель**: `can-scroll` (`none`, `horizontal`, `vertical`, `both`).
  - **map**: `icon-size`, `letterbox`, `on-hide`/`on-show`, `style`, `text-mode`, `view-size`, `zoom`, `zoom-mode`.
  - **menu**: `can-check`, `command`, `group`, `index`, `is-checked`, `name`.
  - **output**: `enable-http-images`, `image`, `legacy-size`, `link-color`, `max-lines`, `style`, `visited-color`.
  - **tab**: `current-tab` (имя панели; если панели нет в табе — добавится), `multi-line`, `on-tab`, `tabs`.
- **Параметры skin — общие**: `id`, `is-disabled`, `parent`, `saved-params`, `type`. Для позиционных: `anchor1`, `anchor2` (проценты контейнера; `none` по умолчанию; `anchor1` — положение, `anchor2` — растяжение; `100,100` — правый нижний угол, `50,0` — верхний центр), `background-color` (`#rrggbb` или `none`), `border` (`none`, `line`, `sunken`), `drop-zone` (по умолчанию `true` для grid, info, map; `false` остальных), `flash`, `focus`, `font-family`, `font-size`, `font-style`, `inner-mouse-pos`, `is-visible`, `is-transparent`, `mouse-pos`, `on-size`, `outer-mouse-pos`, `pos`, `right-click`, `size`, `text-color`.
  - **Форматы параметров**: boolean (`true/false`), число, строка, позиция `x,y`, размер `WxH`, enum.
  - `dpi` (только чтение, глобальный): 1 = 100%, фиксируется при старте Dream Seeker.
- **macros (клавиатура/геймпад/мышь)**:
  - Имя макроса — полная комбинация (`CTRL+E`, `Space+REP`, `Alt+Shift+F1`), регистр и порядок модификаторов не важны. Модификаторы: `SHIFT+`, `CTRL+`, `ALT+`, `+REP` (повтор при удержании), `+UP` (при отпускании).
  - **`Any`** и **`Any+UP`** — любая клавиша/кнопка геймпада (модификатор — только `UP`). В команде `[[*]]` — имя клавиши. Вербы, привязанные к `Any`, ставить `set instant = 1`. Используется для собственной обработки клавиш.
  - **Клавиши** (сводка): `A`–`Z`, `0`–`9`, `Numpad0`–`Numpad9`; `North` (↑), `South` (↓), `East` (→), `West` (←); `Northwest` (Home), `Southwest` (End), `Northeast` (PgUp), `Southeast` (PgDn); `Center`, `Return`, `Escape`, `Tab`, `Space`, `Back` (Backspace), `Insert`, `Delete`, `Pause`, `Snapshot`, `LWin`, `RWin`, `Apps`, `Multiply`, `Add`, `Subtract`, `Divide`, `Separator`, `Shift`, `Ctrl`, `Alt` (когда не модификаторы), `VolumeMute`/`VolumeUp`/`VolumeDown`, `MediaPlayPause`/`MediaStop`/`MediaNext`/`MediaPrev`.
  - **Геймпад**: кнопки `GamepadFace1` (A/X, низ ромба), `GamepadFace2` (B/Circle, право), `GamepadFace3` (X/Square, лево), `GamepadFace4` (Y/Triangle, верх); `GamepadL1`, `GamepadR1`, `GamepadL2`, `GamepadR2`, `GamepadSelect`, `GamepadStart`, `GamepadL3`, `GamepadR3`. Направления (одна за раз; диагонали — виртуальные): `GamepadUp`, `GamepadDown`, `GamepadLeft`, `GamepadRight`, `GamepadUpLeft`, `GamepadUpRight`, `GamepadDownLeft`, `GamepadDownRight`. Стики: `GamepadLeftAnalog`, `GamepadRightAnalog` (в справке у правого стика ошибочно написано «Left analog stick»); могут иметь команду, маппиться на `GamepadDir`/`GamepadDir4`/`Mouse`; `[[x]]`, `[[y]]`, `[[*]]`. D-pad: `GamepadDir` (8 направлений), `GamepadDir4` (4); в команде `[[*]]` — номер направления (может быть 0). `GamepadRaw` — сырые данные без обработки dead zone; в команде `[[id]]` (Button0…Button15, Axis0…Axis11), `[[value]]`, `[[*]]` = `id value`. Для 2–4 геймпадов — `Gamepad2`, `Gamepad3`, `Gamepad4` вместо `Gamepad` (`Gamepad2Raw` и т.д.). Если в игре нет собственных маппингов — включаются стандартные (D-pad → стрелки; тогда `Any` срабатывает на кнопку и на клавишу одновременно; чтобы этого избежать — маппить одно направление на `None`). Маппинг `map-to`: `GamepadLeft` → `West` (стрелка влево); для D-pad-целей указывать gamepad не нужно.
  - **Мышь как макросы** (замена verb): `MouseDown`, `MouseUp`, `MouseClick`, `MouseDblClick`, `MouseOver`, `MouseMove`, `MouseDrag`, `MouseDragMove`, `MouseDrop`, `MouseWheel`. Цели для маппинга: `Mouse`, `MouseLeftButton`, `MouseRightButton`, `MouseMiddleButton`. Встроенные ключевые слова в команде: `action`, `src`, `loc`, `button`, `drag`, `buttons`, `keys`, `over`, `id`, `icon` (смещение иконки от 1,1 внизу слева), `tile`, `vis`, `screen_loc`, `screen` (пиксели от 0,0 внизу слева), `screen_tile`, `screen_offset`, `delta` (колесо), `left`/`right`/`middle`, `shift`/`ctrl`/`alt`, `link`, `cell`, `drag-cell`, `drop-cell`, `params`. Пример: `my-mousedown-verb [[src]] [[button]] "keys=[[keys as params]];drag=[[drag as params]]"`; verb `verb/my_mousedown_verb(object as anything in src, button as text, params as text)` (`set instant = 1`). В drag/drop — префиксы `src.`/`over.`.

## Параметры skin (140–147), Appendix: Byondapi, CSS, цвета, stddef.dm (info 140–149)

- **Параметры skin, продолжение (140–147)**:
  - `enable-http-images` (grid, output; по умолчанию `false`): разрешает `<img>` тянуть изображения из сети; иначе только локальные.
  - `flash` (window): `N>0` — мигать N раз, `-1` — бесконечно, `0` — остановить.
  - `focus` (все; **глобальный** read-only): true, если контрол в фокусе; `winget(, "focus")` без id возвращает id контрола в фокусе.
  - `font-family` (строка, CSS-подобный фолбэк `"Arial,Helvetica"`; шрифты подключаются через `extra_resources`, например `var/list/extra_resources = list('myfont.ttf','myfont_bold.ttf')`), `font-size` (число; 0 — по умолчанию; output ведёт себя иначе при `legacy-size`), `font-style` (`bold`, `italic`, `underline`, `strike`; через пробел или запятую).
  - `group` (button, menu): радио-группа; кнопки в разных окнах/панелях или меню/подменю — всегда разные группы.
  - `has-stats`, `has-verbs` (info; по умолчанию true): только одна info-панель может иметь статпанели; только одна — verbs.
  - `highlight-color` (grid, info; по умолчанию `#00ff00`).
  - `icon` (main): файл иконки окна. Windows `.ico` **не** используется; только форматы BYOND. Для pane — иконка на вкладке.
  - `icon-size` (map) — **устарел**, использовать `zoom`.
  - `id`: read-only; можно `:type` для контрола по умолчанию (например `:map`); свойство `is-default` (`true` у главного окна и основных map/info/output/input/browser); менять в рантайме не рекомендуется.
  - `image`, `image-mode` (`center` по умолчанию, `stretch`, `tile`): фон. В output картинка всегда тайлится; иконки в output не показывают фон под прозрачными частями (показывают цвет фона). `keep-aspect` — сохранять пропорции при растяжении.
  - `index` (menu; write-only; по умолчанию 1000): позиция среди соседних пунктов.
  - `inner-background-color` (browser): `#rrggbb`, `none` (белый) или `transparent`; частичная прозрачность не поддерживается — документ внутри браузера.
  - `inner-mouse-pos` / `mouse-pos` (все; read-only; **не** показываются при `winget("*")`), `outer-mouse-pos` — с рамками.
  - `inner-pos`, `inner-size` (main; read-only): внутренняя область без заголовка/статусбара/рамок. `outer-pos`, `outer-size` — с ними. `outer-size` у панели с `can-scroll` — с полосами прокрутки.
  - `is-checked` (button, menu; по умолчанию false; у меню может быть установлен даже при `can-check=false`), `is-default`, `is-disabled` (все, macro, menu; запрещает), `is-flat` (button — плоский вид), `is-fullscreen` (window; подавляет `can-resize`, `titlebar`, `is-maximized`, `is-minimized`, которые возвращают значения «как без fullscreen»), `is-list` (grid — гибкий список), `is-maximized`, `is-minimized` (window), `is-pane` (main; read-only), `is-password` (input: звёздочки, копирование запрещено, `text` читается), `is-slider` (bar: ползунок, а не прогресс), `is-transparent` (все; очень ограничено; bar и label работают лучше), `is-vert` (child: вертикальный сплиттер), `is-visible` (все; по умолчанию true), `keep-aspect` (label, main).
  - `left`/`top`, `right`/`bottom` (child): id панелей слева/справа (или сверху/снизу); взаимозаменяемы. `lock` (child): `left`/`right`/`none` — при изменении размера сплиттер остаётся у выбранной стороны. `splitter` (child; 0–100, по умолчанию 50) — процент под левую/верхнюю панель; `show-splitter` (по умолчанию true).
  - `legacy-size` (output; по умолчанию `true`): увеличенные шрифты (легаси); `false` — точный размер.
  - `letterbox` (map; по умолчанию `true`): при `zoom=0` вписывать всю карту, остаток — цветом фона; иначе заполнять экран с обрезкой.
  - `line-color` (grid; по умолчанию `#c0c0c0`), `link-color` (grid, output; по умолчанию `#0000ff`), `visited-color` (grid, output; по умолчанию `#0000ff`).
  - `macro` (main, window): id набора макросов для окна. `menu` (main, window): id меню.
  - `map-to` (macro): имя макроса-цели (например, `SOUTH`) — для маппинга геймпада/мыши.
  - `max-lines` (output; по умолчанию 1000; 0 — без ограничения; допускается превышение 5% для уменьшения мерцания).
  - `multi-line`: input (по умолчанию `false`; read-only для этого контрола), info и tab (по умолчанию `true`; для tab — переносить вкладки в несколько рядов).
  - `name`: macro — комбинация клавиш (`R+REP`, `CTRL+Northwest`, `GamepadLeft`); menu — подпись (`\t` даёт горячую клавишу, реально работает только макрос; пустое имя — разделитель).
  - `no-command` (input): только ввод текста, Enter не запускает команду.
  - `on-blur`, `on-focus` (input): команды при потере/получении фокуса.
  - `on-close` (window), `on-change` (bar; `[[*]]` → новое значение; срабатывает при отпускании ползунка), `on-hide`/`on-show` (browser, info, map; **нельзя редактировать в DM**; работает только для default-контрола), `on-size` (все; команда после resize; при перетаскивании — по окончании; **не** срабатывает на изменения через `winset`; `[[*]]`, `[[width]]`, `[[height]]`), `on-status` (main; `[[*]]` — текст статусбара; `[[from]]` — контрол-источник, например `[[from.type]]`, `[[from.parent.pos.x]]`), `on-tab` (info, tab; `[[*]]` — id новой вкладки).
  - `outer-pos`, `outer-size` (main, read-only; `outer-size` — включая заголовок/статусбар/рамки; при максимизации — максимальный размер).
  - `parent`: write-only; для создания и удаления (пустое значение) контрола, созданного в рантайме; `name` важен для меню и макросов; `command` или `map-to` — для действия.
  - `pass-through` (macro): после пользовательского макроса выполнить стандартное действие (сейчас только для мышиных макросов; например, переопределить `MouseDown` и сохранить обработку).
  - `pos` (все, кроме pane): позиция верхнего левого угла относительно контейнера.
  - `prefix-color`, `suffix-color` (info): цвета колонок статпанели (по умолчанию `none` = `text-color`; в BYOND 3.0 — красный и синий).
  - `right-click` (все): если true — правый клик ведёт себя как обычный.
  - `saved-params` (все): `;`-список параметров, сохраняемых с контролом (например, зум карты); не редактируется в Dream Maker.
  - `screen-pos`, `screen-size` (main; глобальные; read-only): позиция и размер рабочей области монитора (без панели задач) для окна; глобально — основной монитор.
  - `size`: ширина×высота; `0` — занять всё место справа/вниз. Для окна — внутренний размер вне максимизации/минимизации. Для panel с `can-scroll` — полный прокручиваемый размер (`outer-size` и `inner-size` — отображаемая область с полосами и без).
  - `show-history`, `show-url`, `use-title` (browser): кнопки назад/вперёд, адресная строка, заголовок документа переопределяет заголовок окна/панели.
  - `show-lines` (grid; `none`/`horizontal`/`vertical`/`both`; по умолчанию `both`), `show-names` (grid; по умолчанию `true`; имена атомов рядом с иконкой; без иконки и без names — пустая ячейка), `small-icons` (grid; по умолчанию `false`).
  - `statusbar` (window; по умолчанию `true`; показывает имя атома под мышью).
  - `stretch` (label) — **устарел**; использовать `image-mode`.
  - `style` (grid, map, output): пользовательская таблица стилей; изменения в рантайме могут не повлиять на уже выведенный текст. Для map — влияет на `maptext`; изменения — на следующем обновлении.
  - `tab-background-color`, `tab-text-color`, `tab-font-family/size/style` (info): оформление вкладок; обычные `background-color`, `text-color`, `font-*` — для содержимого.
  - `tabs` (tab): список id панелей через запятую; префикс `+` — добавить, `-` — удалить. При `winset` плюс нужно кодировать как `%2B` (через `url_encode`/`list2params`).
  - `text` (button, input, label): текст контрола; для input — только в рантайме.
  - `text-color` (все): цвет текста.
  - `text-mode` (map): показывать текст вместо иконок даже при наличии иконок; текст используется, если иконок нет.
  - `text-wrap` (label): перенос длинного текста.
  - `title` (main): заголовок окна или панели (на вкладке). Для default-окна `world.name` имеет приоритет.
  - `titlebar` (window; по умолчанию `true`): без заголовка — не будет кнопок закрытия/сворачивания/разворачивания. При `is-fullscreen` игнорируется.
  - `transparent-color` (window): цвет, который становится прозрачным; метод **устарел**.
  - `type` (все, macro, menu; read-only).
  - `use-title` (browser): см. `show-history`.
  - `value` (bar; 0–100 %; по умолчанию 0), `dir` (bar; `north`/`south`/`east`(по умолч.)/`west`/`clockwise`/`counterclockwise`; `cw`/`ccw`, числовые направления), `width` (bar; по умолчанию 10; 0 — вся доступная ширина).
  - `view-size` (map, window only): размер карты в пикселях после `zoom` (`10×10` тайлов по 32 px → 320×320; `zoom=2` → 640×640). При `zoom=0` фактический зум определяется размером контрола, родным размером карты и `letterbox`.
  - `visited-color` — см. выше.
  - `zoom` (map; по умолчанию 0 — растянуть под доступное; 1 — оригинал; 2 — 200 %; 0.5 — 50 %), `zoom-mode` (map): `normal` (по умолчанию — пиксельный вид с частичным смешением при нецелом зуме), `distort` (ближайший сосед; возможны неравномерные пиксели), `blur` (билинейная выборка).

- **Appendix → Byondapi** (C-API для внешних библиотек через `call_ext()`): заголовок `byondapi.h`; линковка: Windows — `byondapi.lib`, Linux — `byondcore.so` из `bin` BYOND. Типы: `u4c` (беззнаковый 4 байта), `s4c`, `1c`/`2c` суффиксы для 1/2 байт. Основная структура — `CByondValue` (числа, null, строки, объекты, списки). Строки: выделить буфер, вызвать `Byond_ToString()`; запись — `ByondValue_SetStr()`. Функции возвращают bool, при ошибке — `Byond_LastError()` (двухшаговый буфер: длина 0 — ошибка; ненулевая — требуемая длина). Ссылки: `ByondValue_IncRef()`/`DecRef()`; результаты API уже имеют +1 ref → нужно `DecRef`; возвращаемое значение из `call_ext` — с ссылкой. Потоки: серверные вызовы из чужого потока блокируются до главного; `Byond_ThreadSync()` — выполнить callback в главном потоке. C++-обёртки: `byondapi_cpp_wrappers.cpp/h`, класс `ByondValue`; аргументы `call_ext` можно типизировать как `ByondValue v[]`, возвращаемое — `CByondValue`; `CatchingByondExceptions` в `try` превращает ошибки в исключение `ByondExtException`. Пример: `extern "C" BYOND_EXPORT CByondValue merge(int n, ByondValue v[])`.
- **CSS-атрибуты (DM-CSS)**: подмножество CSS для output, maptext и прочих контролов. Поддерживаются: `color`, `background`, `background-color`, `background-image` (только output), `font`, `font-family`, `font-style`, `font-weight`, `font-size`, `text-decoration` (`underline`, `overline`, `line-through`, `blink`, `none`), `text-align` (`justify` — output/maptext), `vertical-align` (только maptext и другие; `top`/`middle`/`bottom`), `text-indent`, `margin-left/right/top/bottom/margin`, `width`/`height` (для картинок), `line-height` (output: <1 не учитывается; только безразмерные числа, проценты, em), `white-space` (`normal`, `nowrap`, `pre`, `pre-wrap`, `pre-line`), `text-overflow` (только maptext: `clip`, `ellipsis`, строка; по умолчанию пустая), `text-shadow` (только maptext), `-dm-text-outline` (только maptext; `width color style`, стиль — пусто или `sharp`/`square`, см. фильтр outline). Псевдоклассы: `:link` (output, maptext, other), `:visited` (output), `:active` (не используется), `:hover` (maptext). Псевдоклассы меняют только цвет текста.
- **HTML-цвета**: `#rrggbb`, `#rrggbbaa` (alpha в некоторых случаях), `#rgb` (= `#rrggbb` по повтору цифр, `#F00` = `#FF0000`). Именованные (важно: не все совпадают с CSS): `black #000000`, `silver #C0C0C0`, `gray/grey #808080`, `white #FFFFFF`, `maroon #800000`, `red #FF0000`, `purple #800080`, `fuchsia/magenta #FF00FF`, **`green #00C000`** (не `#008000`), `lime #00FF00`, `olive/gold #808000`, `yellow #FFFF00`, `navy #000080`, `blue #0000FF`, `teal #008080`, `aqua/cyan #00FFFF`.
- **Цветовые пространства** (см. также `rgb`, `rgb2num`, `gradient`, `animate`, фильтр `color`): `COLORSPACE_RGB` (по умолчанию; 0–255 на компонент, альфа опционально); `COLORSPACE_HSV` (hue 0–360, 0 — красный, 60 — жёлтый, 120 — зелёный; saturation и value 0–100; value — яркость наибольшей компоненты); `COLORSPACE_HSL` (hue 0–360; saturation 0–100; luminance 0–100 — среднее min и max; чистые тона: S=100, L=50); `COLORSPACE_HCY` (hue 0–360, chroma 0–100, Y — яркость по восприятию: для чистого красного Y ≈ 29,9; при chroma 0 и 100 цвета воспринимаются одинаково яркими).
- **stddef.dm**: специальный файл, который включается в каждый проект при компиляции; содержит константы и встроенные datum. Чтобы его увидеть — создать в Dream Maker новый файл `stddef.dm` (заполнится автоматически). Содержимое может меняться между версиями BYOND, но обратная совместимость поддерживается.

## Итог чтения info.html

Справка `info.html` (150 чанков, 0–149) прочитана полностью. Конспекты записаны для всех разделов; раздел «Appendix» закрыт, `stddef.dm` — указатель (содержимое не выгружено, см. «Открытые вопросы»).

## Сверка с репозиторием (сделано для info 33–50)

| Тема в репозитории | Что сказано в справке | Результат |
|---|---|---|
| `docs/11` §7.2 `EDGE_PERSPECTIVE` (детали «не сохранены») | `client.perspective`: ограничивает прокрутку границами карты, моб не центрируется у края | **исправлено** в `docs/11` |
| `docs/02` `render_icon(atom, client)` | `RenderIcon` — процедура клиента `client.RenderIcon(object)`, возвращает кэш-файл | **исправлено** в `docs/02`; глобальная форма ещё не проверена (info 51+) |
| `docs/02` `tag`: «immortal for GC» | Непустой `tag` — неявная ссылка, объект не удаляется GC | совпадает |
| `docs/01`, `docs/07` `RemoveAll` (515+) | `RemoveAll` есть, возвращает число удалённых; быстрее `while(Remove)` | совпадает по сути; версию 515 в справке не нашёл, в info 33–50 она не указана |
| `docs/01` `pixloc` (516+), `docs/07` 516.1649 | Pixloc — примитив; `pixloc` у атома read-only для area/turf и writable для movable; `pixloc` копия | совпадает |
| `docs/07` `preload_rsc` «отменяется клиентом» (post 2992012, Resolved 516.1690) | `preload_rsc`: 0/1/2/URL, по умолчанию 1; в конспекте про отмену клиентом ничего нет | **не подтверждено справкой**; источник — форум, оставлено с пометкой |
| `docs/07` `RenderIcon()` с `/image` на сервере падал | `RenderIcon` — клиентская процедура; `/image` должна быть известна клиенту | **уточнено**: вызов на сервере — не та процедура; проверить формулировку в `docs/07` при следующем обновлении |
| `docs/02` `image(icon, loc, icon_state)` | Конспект (раздел «Image»): `image('icon.dmi', usr)`, `image('shirt.dmi', icon_state="red")`; видна только тем, кому выдана | совпадает по форме вызова |
| `docs/01` `callee` (516+) | `callee` — примитивный тип с полями `args`, `caller`, `file`, `line`, `proc`, `src`, `usr` и др.; `file`/`line` — при `DEBUG` (конспект, Atom/proc) | совпадает; `DEBUG` не отражён в `docs/01`, добавить при следующем обновлении |

## Открытые вопросы этого файла

Справка `info.html` (0–149) и оглавление `contents.html` (0–8) прочитаны полностью. Оставшиеся вопросы — не из справки, а из-за её пределов или из других источников:

- **`stddef.dm`**: справка говорит, что его содержимое можно увидеть, создав файл `stddef.dm` в Dream Maker. Самого содержимого в справке нет; в репозитории не сохранено. Для выгрузки нужен доступ к Dream Maker; без него содержимое не проверено.
- **Глобальная форма `render_icon`**: в справке и оглавлении отсутствует, только `client.RenderIcon()`. Наличие в исходниках не проверено.
- **`preload_rsc` «отменяется клиентом»** (форум, post 2992012): справка такого не описывает; в `docs/07` помечено как не подтверждённое справкой.
- **Протокол split/background queue, `WINGET_MSG`** (`docs/00`, строка 44): справкой не описаны; оставлено с пометкой.
- **`DEBUG`-поля `callee`** (`file`, `line`): в справке упомянуты, но точное поведение без `DEBUG` (что возвращается) не выписано.
- **Точная проверка `<=>` с NaN**: справка указывает результат 0 и называет поведение неоднозначным; в коде не проверялось.
- **Минимальные версии** Aurora.3 и vgstation13 — не определены (см. `docs/07`).
- **Кодбазы**: Skyrat-tg, Shiptest, ss220 Paradise, Aurora.3, vgstation13 не промайнены (см. `docs/09`, `docs/10`); в `docs/12` для них данных нет.
- **Высокий счётчик `PROC_REF` у Baystation12 (826)** — причина не выяснена (`docs/10`).
