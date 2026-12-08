# 04. SS13 Coding Standards

**Первоисточник:** официальные руководства /tg/station (AGPL-3.0), зеркало в
`docs/external/tgstation-guides/` (`guides/STANDARDS.md`, `guides/STYLE.md`, `CONTRIBUTING.md`,
`tgui/*.md`). Этот файл — краткая сводка. Если сводка и руководство расходятся, прав
руководство (текущий master). Форки могут отличаться и в API, и в системах: BeeStation близок к tgstation,
Paradise переименовал хук `attackby` в `attack_by`, Baystation12 не использует компоненты, сигналы `COMSIG_*` и TGUI.
См. `docs/10-codebase-differences.md`. Проверяйте конкретный проект.

Ниже у каждого правила указан раздел источника. Примеры кода — из тех же руководств, если не сказано иное.

---

## 1. Общие принципы

- **Объектно-ориентированный код.** Используйте наследование и переопределение proc вместо проверок типа
  и особых случаев (`STANDARDS.md`, «Object Oriented Code»).
- **Не пишите «хакерский» код.** Такой код допустим, только если другого способа нет. «Я не придумал
  другого способа» — не довод. Скажите об этом прямо и попросите помощи (`STANDARDS.md`, «Avoid hacky code»).
- **Без дублирования.** Повторяющийся код выносите в proc или в объект (`STANDARDS.md`, «No duplicated code»).
- **Модульность.** Новый класс — в новый файл, если это не противоречит соседним файлам (`STANDARDS.md`, «Other Notes»).
- **Отступы — табы, не пробелы** (`STYLE.md`, «Tabs, not spaces»). Пробелы внутри строки для выравнивания
  тоже не нужны.
- **Ответственность за код.** Если вы добавили код, вы помогаете его поддерживать и исправлять runtime-ошибки
  (`STANDARDS.md`, «Other Notes»).

## 2. Безопасность

Источник: `STANDARDS.md`, «Develop Secure Code».

- Считайте любой ввод игрока потенциально вредоносным. Используйте `stripped_input()` вместо `input()`
  (`code/__HELPERS/text.dm:119`). В дереве tgstation есть также `tgui_alert()` и `tgui_input_list()`
  (`code/modules/tgui_input/`).
- Проверяйте состояние **после** ввода. Если игрок должен что-то держать в руке, проверьте, что предмет
  ещё в руке, когда он подтвердил действие. Иначе возможен «input stalling».
- Не давайте открыть несколько одинаковых окон ввода одновременно. Рассмотрите таймаут.
- Все вызовы topic (`href`) проверяйте на корректность для текущего состояния. Клиент может подделать любой href.
- **SQL:** параметризованные запросы и `format_table_name` для имён таблиц. Не подставляйте данные в строку запроса
  (`STANDARDS.md`, раздел «SQL» и «Develop Secure Code»).
- Не используйте `locate(ref)` без списка. Ищите в `contents`, например `locate(ref) in contents`.
- Информация, которой игрок не должен знать (например, число готовых к раунду), не выводится в интерфейс.
- Опасные админские функции закрывайте за административной ролью.

## 3. Типы и пути

Источники: `STANDARDS.md` («Dont override type safety checks», «Do not use text/string based type paths»),
`STYLE.md` («Paths and Inheritence»).

- **Не используйте `:` для обхода проверок типов.** Приводите тип явно (`var/obj/item/I = thing`) или проверяйте `istype()`.
  Исключение — известные узкие места по производительности.
- **Не используйте строки как пути к типам.** `var/path = /obj/item/baseball_bat` — верно. `"/obj/item/..."` компилятор
  не проверит.
- **Полные абсолютные пути.** Вложенные блоки (`datum` → `var` → `proc`) запрещены, кроме переменных объекта на один уровень.
  Пишите `/datum/datum1/proc/proc1()`, а не вложенный блок. Это нужно для поиска по тексту.
- **Типы начинаются с `/`, в snake_case.** Типы данных начинаются с `datum`: `/datum/component/acid`.
- **Указывайте максимально точный тип**, например `var/obj/machinery/apc/A`, а не `var/obj/A`, если это возможно.
- **Аргументы и переменные:** формат `var/name` (`STYLE.md`, «Use var/name format»).

## 4. Именование

Источник: `STYLE.md`, «Variables».

- Понятные имена, без сокращений. Избегайте отрицательных имён (`is_not_ready`).
- Переменные со временем: если единица не децисекунды, пишите её в имени (`delta_time_seconds`, а не `delta_time`).
  Для времени используйте `SECONDS`, `MINUTES`, `HOURS` (`code/__DEFINES/time.dm`).
- Не уменьшайте и не увеличивайте в коде через `++`, если это ухудшает чтение (`STYLE.md`, «increment/decrement»).
- Имена файлов в нижнем регистре, без пробелов (`STANDARDS.md`, «Files»). Избегайте одинаковых имён файлов в разных папках.

## 5. Переменные, аргументы, статические данные

- **`var/static` вместо `var/global`.** `var/global` в DM означает «одна переменная на тип», а не глобальная. Для
  этого используйте `static` (`STYLE.md`, «Use static instead of global»). В дереве tgstation 1753 таких объявлений.
- **`src.var` в аргументах New/Initialize.** Если аргумент и переменная называются одинаково, пишите `src.is_red = is_red`
  (`STYLE.md`, «When passing vars through New() or Initialize()'s arguments»).
- **Именованные аргументы**, если смысл не очевиден (`STYLE.md`, «Prefer named arguments»).
- **Макросы вместо магических чисел и строк.** Например, `#define STATE_ON 2` вместо `if(state == 2)` (`STYLE.md`, «No magic numbers or strings»).
- **Ассоциативные списки с ключами-строками в кавычках:** `list("a" = "b")`, а не `list(a = "b")` (`STYLE.md`, «Use»).
- **Глобальные списки и переменные:** `GLOBAL_LIST_*`, `GLOBAL_VAR_*`, доступ через `GLOB.` (см. `docs/03-ss13-architecture.md`, раздел 9).

## 6. Процедуры

- **Ранний `return`** вместо вложенных `if` (`STYLE.md`, «Use early returns»).
- **Условие сравнивает переменную с числом в виде `thing operator number`:** `if(count <= 10)`, а не `if(10 >= count)` (`STYLE.md`, «Control statements»).
- **Не пишите код после `if` в той же строке:** `if(x) return` запрещено (`STYLE.md`, «Control statements»).
- **Переменная `.`** — возвращаемое значение. Предпочитайте явный `return`; `. = ..()` — исключение, которое разрешено и даже предпочтительно (`STANDARDS.md`, «Dot variable»).
- **`return .` в runtime-устойчивых proc.** Если proc может упасть, но вызывающий должен получить значение, задайте `.` заранее (`STANDARDS.md`, «Exception: Runtime resilience»).
- **Геттеры и сеттеры** — см. `STYLE.md`, «Getters and setters».

## 7. Инициализация и удаление

Источники: `STANDARDS.md`, «Prefer Initialize() over New() for atoms», `STYLE.md`.

- Для атомов (`/atom` и потомки) используйте `Initialize(mapload, ...)`, а не `New()`. При загрузке карты BYOND вызывает
  `New()` для каждого атома. `/atom/New` (`code/game/atom/atoms_initializing_EXPENSIVE.dm:65`) передаёт работу в `SSatoms.InitAtom`:
  во время загрузки атомы ставятся в очередь, а `Initialize` вызывается после загрузки карты. Поэтому тяжёлую работу
  переносите в `Initialize`, а не в `New`.
- **`Initialize` возвращает init hint**: `INITIALIZE_HINT_NORMAL` (0), `INITIALIZE_HINT_LATELOAD` (1), `INITIALIZE_HINT_QDEL` (2). В Baystation12 значения другие (1/2/3), см. `docs/10`.
  (`code/__DEFINES/subsystems.dm`).
- Не конвертируйте старый `New` в `Initialize` без причины, если вы не меняете этот код. Изменения в родительских вызовах
  могут вызвать баги, которые трудно найти (`STANDARDS.md`, абзац после заголовка).
- **`Destroy(force)`**: отпишитесь от сигналов, уберите себя из списков и глобальных реестров, затем `return ..()`.
  Не `del`, а `qdel()`.

## 8. Сигналы и компоненты

Источник: `STANDARDS.md`, «RegisterSignal()».

- Ссылки на proc: `PROC_REF(name)` для своего типа или предка, `TYPE_PROC_REF(/type, name)` для несвязанного типа,
  `GLOBAL_PROC_REF(name)` для глобальных proc. Для verb — `VERB_REF` / `TYPE_VERB_REF`. Эти макросы не дают строковых ошибок.
- Обработчик начинается с `SIGNAL_HANDLER` (линт на sleep). Если нужен sleep, используйте `INVOKE_ASYNC()`.
- На одном объекте один сигнал регистрируется один раз. `override = TRUE` — только с комментарием, почему это не баг.
- Корневые proc, которые шлют сигнал, помечайте `SHOULD_CALL_PARENT(TRUE)`.

## 9. Производительность

Источники: `STANDARDS.md`, «All process procs need to make use of delta-time», «Do not abuse associated lists», «Startup/Runtime tradeoffs».

- **Delta-time.** `process(seconds_per_tick)` вызывается с интервалом подсистемы. Значения в секундах умножайте на `seconds_per_tick`.
  Не привязывайте логику к частоте вызова.
- **Не используйте `walk()`, `walk_to()`, `walk_towards()`, `walk_away()`, `walk_rand()`.** Используйте `SSmove_manager`
  (`datums/move_manager.dm`). В дереве tgstation эти функции остались только в обёртках (`controllers/subsystem/movement/movement_types.dm`).
- **Не злоупотребляйте ассоциативными списками.** Они дорогие по памяти и скорости, для часто используемых данных
  предпочитайте переменные и списки с числовыми индексами.
- **Иконка против appearance.** `icon` — для изображения, `appearance` — для всего остального (`STANDARDS.md`, раздел «Optimization»).
- **`for(var/x in 1 to N)` быстрее, чем `for(var/i = 1, i <= N, i++)`**, пока не меняется `N` (`STANDARDS.md`, «In-To for-loops»).
- **Списки обходите с `as anything`** (`STANDARDS.md`, «Avoid unnecessary type checks»): пропускается неявная проверка типа,
  и `null` в списке даёт runtime, что помогает найти утечки.

## 10. UI

Источник: `docs/external/tgstation-guides/guides/STANDARDS.md`, раздел «User Interfaces» (правило: новые UI игрока — на TGUI, кроме критичных: чат, кнопка observe, stat panel, поле ввода чата). Документация TGUI — `docs/external/tgstation-guides/tgui/`.

- Все новые игровые интерфейсы — на **TGUI**. Исключения — критичные интерфейсы (чат, stat panel, кнопка observe, поле ввода чата),
  которые должны работать без TGUI.
- Пример интерфейса см. в `docs/05-common-patterns.md`, раздел «UI». Документация: `docs/external/tgstation-guides/tgui/`.

## 11. Макросы

Источник: `STYLE.md`, раздел «Macros».

- Макрос — это текст подстановки. Оберните аргументы в скобки: `#define X(a) ((a) * 2)`.
- Не вызывайте работу внутри макроса, который может быть вызван неожиданно (`STYLE.md`, «Don't perform work in an unsuspecting macro»).
- Удаляйте свои макросы через `#undef`, если они не нужны дальше (`STYLE.md`, «#undef any macros»).
- Используйте `##` для склейки имён, когда возможна неоднозначность (`STYLE.md`, «Use ## to help with ambiguities»).

## 12. Файлы, зависимости, конфиги

- Изменения в дереве `/config` должны сохранять поведение старых серверов (`STANDARDS.md`, «Other Notes»).
- Не меняйте схему БД без записи в SQL-changelog и без увеличения `schema_revision` (`STANDARDS.md`, «SQL»).
- PR делится на маленькие части, каждая по своей теме (`docs/external/tgstation-guides/guides/ATOMIZATION.md`).

## 13. Что не является стандартом (исправления в этой версии сводки)

Старая версия этого файла содержала правила, которых **нет** в руководствах или которые неверны для текущего tgstation:

- «`var/` обязателен в параметрах proc» — в tgstation параметры пишутся как `(mob/user, list/modifiers)`, без обязательного `var/`.
- «`global.` префикс для глобальных переменных» — в tgstation используется `GLOB.`.
- «Американское написание обязательно» — в руководствах такого пункта нет. Имена API в BYOND уже на американском (`color`, `center`).
- «`/const` запрещён, используйте `#define`» — в руководствах такого пункта нет. В tgstation `const` встречается: макрос `GLOBAL_VAR_CONST` (`code/__DEFINES/__globals.dm:38`, `GLOBAL_RAW(/const/##X)`) и `var/const/` (`code/__HELPERS/guid.dm:7`). Константы чаще всего — `#define` и `GLOBAL_VAR_INIT` (82 вхождения). Запрета на `/const` в проверенных руководствах (`docs/external/tgstation-guides`) нет.
- «Пробелы вызывают ошибки компиляции» — неверно: это нарушение стиля, не ошибка компилятора.
