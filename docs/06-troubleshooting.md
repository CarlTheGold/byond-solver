# 06. Troubleshooting: типичные ошибки DM / SS13

Этот файл — справочник по диагностике. Каждый пункт опирается на проверяемый источник:
руководства `docs/external/tgstation-guides/` (зеркало tgstation, AGPL-3.0) или код tgstation master.
Если ваш проект (BeeStation, Paradise и др.) отличается, сверяйтесь с его кодом.

---

## 1. Runtime errors и `CRASH()`

- `CRASH("msg")` выбрасывает runtime-ошибку. Выполнение текущей proc прекращается, но вызывающий код продолжается (это особенность DM).
- Если proc должна вернуть значение и при ошибке безопасно продолжить, задайте `. = <значение>` **до** возможного `CRASH`. Тогда вызывающий получит `.` (см. `STANDARDS.md`, раздел «Exception: Runtime resilience»).
- `stack_trace(message)` (макрос в `code/__DEFINES/stack_trace.dm`, вызывает `_stack_trace`) пишет трассировку без остановки proc.
- Ошибки в `/datum` или `/atom` часто возникают из-за `null`. Проверяйте входы `if(!thing) return` в ранней части proc (см. `STYLE.md`, «Use early returns»).

Практика: читайте первую строку runtime-лога, а не последнюю. Имя proc и строка указывают, где именно упало.

---

## 2. Hard deletes (утечки ссылок в сборщике мусора)

Источник: `docs/external/tgstation-guides/guides/HARDDELETES.md`.

Что такое: объект, который должен быть удалён через `qdel()`, остаётся в памяти, потому что на него держится ссылка. Сборщик мусора (`SSgarbage`) ждёт, потом делает «жёсткое» удаление, что дорого.

Частые причины, которые перечисляет руководство:

- Объект хранится в переменной, в списке, или связан с элементом списка.
- Объект находится в `contents` другого atom или в `vis_contents`.
- Объект имеет тег, или это моб с ключом.
- Во время работы proc есть временная ссылка на объект.
- **Спящие proc** (`sleep()`, `spawn()`) держат все переменные из своего стека, включая `src` и `usr`.
- **`/static` и `/global` переменные** держат ссылки так же, как обычные.
- **`walk()`** ставит объект во внутреннюю очередь BYOND, пока не вызван `walk(thing, 0)`. Не используйте `walk()`, используйте `SSmove_manager` (см. `STANDARDS.md`, «The BYOND walk procs»).

Что делать:

1. Проверьте `Initialize()`: всё, что добавлено в списки или глобальные переменные, должно удаляться в `Destroy()`.
2. Используйте `qdel()` (`code/controllers/subsystem/garbage.dm:346`), а не `del`.
3. В `Destroy(force)` обязательно вызывайте `return ..()`, отписывайтесь от сигналов и убирайте объект из глобальных списков (пример: `docs/03-ss13-architecture.md`, раздел 9).
4. Для поиска: в `code/_compile_options.dm` раскомментируйте `//#define REFERENCE_TRACKING_STANDARD` (или `REFERENCE_TRACKING`). Тогда при harddel код ищет держащую ссылку и пишет результат в `harddels.log`. Это медленно: клиент может зависнуть на время поиска.

Значения hint из `code/__DEFINES/qdel.dm` (проверено): `QDEL_HINT_QUEUE 0`, `QDEL_HINT_LETMELIVE 1`, `QDEL_HINT_HARDDEL 3`, `QDEL_HINT_HARDDEL_NOW 4`. `Destroy()` возвращает такое значение, чтобы управлять удалением.

---

## 3. Сигналы: регистрация, отписка, повторная регистрация

Источники: `STANDARDS.md` («RegisterSignal()», «Signal Handlers»), код `code/__DEFINES/dcs/helpers.dm`.

| Симптом | Причина | Решение |
|---------|---------|---------|
| Runtime при `RegisterSignal()`: сигнал уже зарегистрирован | На одном объекте один сигнал можно зарегистрировать один раз | Проверьте, не регистрируете ли вы его дважды. Если повтор задуман, используйте `override = TRUE` с комментарием почему |
| Обработчик не вызывается | Имя proc задано строкой, или сигнал не отправляется | Используйте `PROC_REF(name)`. Убедитесь, что в родителе есть `SEND_SIGNAL` |
| Сигнал падает после `qdel` | Обработчик вызывается на удалённом объекте | Вызывайте `UnregisterSignal()` в `Destroy()` |
| Обработчик «спит» и ломает tick | В `SIGNAL_HANDLER` вызывается sleep | Вынесите sleep в `INVOKE_ASYNC()` |

Правила из руководства:

- Для ссылок на proc используйте `PROC_REF` (текущий тип или предок), `TYPE_PROC_REF(/type, proc)` (несвязанный тип), `GLOBAL_PROC_REF` (глобальная proc). Для verb — `VERB_REF` / `TYPE_VERB_REF`. Это макросы времени компиляции: при переименовании proc код не скомпилируется, а не упадёт в рантайме.
- Строковые имена (`"proc_name"`) в `RegisterSignal` и `CALLBACK` являются legacy-кодом, новый код их не использует.
- Каждый proc-обработчик начинается с `SIGNAL_HANDLER`. Этот макрос включает линт, который запрещает sleep (`code/__DEFINES/dcs/helpers.dm`).
- `SHOULD_CALL_PARENT(TRUE)` ставят над root-proc, которая отправляет сигнал, чтобы потомки обязательно вызывали `..()`.

---

## 4. Ошибки компиляции и совместимости

- **Версия BYOND.** tgstation master требует BYOND 516 build 1659 и выше. Сборка 516.1660 заблокирована `#error` в `code/__byond_version_compat.dm` из-за регрессии `(var in vars)` (исправлена в 516.1661). Если компилятор выдаёт странные ошибки на новых proc, проверьте версию BYOND.
- **`undefined type path`** — тип не существует в дереве, или его нет в `.dme`, если файл не подключён. Проверьте, что файл есть в проекте.
- **Строковые пути не проверяются компилятором.** Если тип переименовали, строка молча перестанет работать (`STANDARDS.md`, «Do not use text/string based type paths»). Используйте `/obj/item/example` без кавычек.
- **Двоеточие `:` для обхода проверки типа.** В зеркале руководств tgstation (`docs/external/tgstation-guides/guides/`) такого правила нет; это не стандарт. Для ясности приводите тип явно (`var/obj/item/I = thing`) или проверяйте `istype()`.
- **Отступы.** Только табы (`STYLE.md`, «Tabs, not spaces»).
- **Макросы.** Если макрос вызывает другой, который определён позже, ошибка появится только при использовании. Следите за `#undef` (`STYLE.md`, «`#undef` any macros you create»).

---

## 5. Ошибки времени выполнения, связанные с BYOND

Из форумных баг-репортов, которые сверены со статусом в трекере BYOND (см. `docs/07-patches-and-versions.md`):

- **`bad list` / «Out of resources» при обращении к глобальным спискам.** Форумный тред `byond.com/forum?post=1852790` описывает такой случай. Причина обычно в утечках ссылок или повреждённом индексе списка. Ошибку может исправить сборка BYOND. Проверьте версию, обновите BYOND и посмотрите, закрыт ли баг.
- **Bad refs** в `DecRefCount` / `IncRefCount` (форум, `post/2348509`, `overlays.Cut()` с `MutableAppearance`): исправлено в 512.1412. Если видите подобные ошибки на современном BYOND, это новый баг, сообщайте в трекер.
- **Список повреждается после `Cut()`** (форум, `post/1713463`, баг 506.1245): исправлено в 507.1265. Такие баги часто возникают после обновлений BYOND.

Общее правило: если ошибка связана с работой движка, а не с вашим кодом, проверьте, есть ли она в трекере BYOND (`byond.com/forum`, раздел Bug Reports). Там же смотрите статус «Resolved (версия)».

---

## 6. Проблемы с UI (TGUI)

Источники: `docs/external/tgstation-guides/tgui/` и код `code/modules/tgui/`.

- **Интерфейс не открывается.** Проверьте, что `ui_interact` вызывает `SStgui.try_update_ui(user, src, ui)`, а при `null` создаёт `new /datum/tgui(user, src, "Name")` и вызывает `ui.open()`. `SSmicromanagement.open_ui` в этом коде не существует.
- **Данные не обновляются.** Для данных, которые меняются, используйте `ui_data()`. Для постоянных данных — `ui_static_data()` (клиент кеширует). Если меняется `ui_static_data`, вызовите `update_static_data()`.
- **Действие от клиента не выполняется.** Проверяйте `action` в `ui_act()` и возвращайте `TRUE`, если обработали. Не доверяйте клиенту: проверяйте права и состояние (см. `STANDARDS.md`, «Develop Secure Code», про topic-вызовы).
- **Состояние UI.** `ui_state()` возвращает `GLOB.default_state`. Более строгие состояния см. в `code/modules/tgui/states.dm` (`ui_status`).

Правило из стандартов: новые игровые интерфейсы делаются на TGUI, кроме критичных (чат, stat panel, observe, chat input). Они должны работать без TGUI (HTML или `interface.dmf`).

---

## 7. Таймеры и асинхронность

- `addtimer()` с `TIMER_UNIQUE` без `TIMER_OVERRIDE` игнорирует повторный вызов. Если таймер не срабатывает, проверьте, не стоит ли уже такой же.
- `TIMER_STOPPABLE` нужен, если таймер надо отменить через `deltimer(id)`.
- `TIMER_DELETE_ME` (`code/__DEFINES/subsystems.dm`) задаёт служебный флаг для таймера, который должен удаляться после выполнения. Ставьте его, только если понимаете, что делает таймерная подсистема (`controllers/subsystem/timer.dm`).
- Если callback ссылается на удалённый объект, таймер вызовет runtime. Отмените таймер в `Destroy()`.
- Длинные циклы делите через `CHECK_TICK` (`code/__DEFINES/_tick.dm`) или `MC_TICK_CHECK` в `fire()` (`code/__DEFINES/MC.dm:1`).
- Если proc вызывает `sleep()` и вы не ждёте результата, оберните вызов в `INVOKE_ASYNC()`.

---

## 8. Производительность и `process()`

Источник: `STANDARDS.md`, «All process procs need to make use of delta-time».

- Значения в `process()` должны учитывать интервал вызова подсистемы. Пишите `health -= loss_per_second * seconds_per_tick`, а не фиксированное число.
- Не используйте `walk*` (см. пункт 2).
- Не пишите `world.time` и `sleep()` в циклах без нужды. Для повторяющейся работы используйте подсистему (`docs/03-ss13-architecture.md`, раздел 3).
- Ассоциативные списки дороже обычных. Перед тем как использовать `list[key] = value`, подумайте над `vars`/нумерованными списками (`STANDARDS.md`, «Do not abuse associated lists»).
- Для `for` по списку, элементы которого известного типа, используйте `for(var/x as anything in list)`. Так пропускается неявная проверка `istype()` (`STANDARDS.md`, «Avoid unnecessary type checks»). Для `for` по `1 to length` см. `STANDARDS.md`, «In-To for-loops».

---

## 9. Списки и `null`

- `LAZYINITLIST(L)` (`code/__HELPERS/_lists.dm:52`) создаёт список, если его нет. `LAZYADD(L, I)` добавляет элемент, создавая список при необходимости. `LAZYREMOVE(L, I)` удаляет элемент и ставит `L = null`, когда список пуст (`_lists.dm:62`).
- Поэтому проверка `if(!L)` или `length(L)` работает на lazy-списке, который может быть `null`.
- Нули в списке — признак плохой очистки ссылок (см. пункт 2). `for(var/x as anything in list)` пропускает проверку типа, поэтому `null` в списке даёт runtime при обращении к нему. Это задумано, чтобы ошибка была видна (`STANDARDS.md`, «Avoid unnecessary type checks and obscuring nulls»).

---

## 10. Что проверить первым (чек-лист)

1. Версия BYOND совпадает с требуемой проектом (для tgstation: 516.1659+).
2. Первая строка runtime-ошибки: proc, файл, строка.
3. Свежая сборка: `Build → Compile` без предупреждений.
4. Поиск по коду: `python3 parser/analyze.py find-proc <code_dir> <name>` и `python3 parser/analyze.py resolve <code_dir> <type> <proc>`.
5. Для harddel: `REFERENCE_TRACKING_STANDARD` и `harddels.log`.
6. Есть ли этот баг в трекере BYOND (см. `docs/07-patches-and-versions.md`).
