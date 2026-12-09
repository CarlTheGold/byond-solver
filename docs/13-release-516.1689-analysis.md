# 13. Разбор официального архива BYOND 516.1689

Что проверено: архив `516.1689_byond.zip` (Windows), полученный из Google Drive пользователя.
Метод: распаковка, чтение ресурсов PE, строки и экспорты бинарников, сверка справки из архива с
`docs/`. **Программы из архива не запускались** (в песочнице нет Windows и Wine), поэтому поведение
компилятора здесь не проверено. Всё ниже — наблюдения по артефактам.

Воспроизвести разбор на другой сборке: `python3 tools/inspect_byond_build.py ARCHIVE.zip --docs docs`.

## 1. Происхождение и версия

| Что | Значение | Проверено как |
|---|---|---|
| Файл | `516.1689_byond.zip`, 8 621 952 байт | размер совпадает с Drive |
| sha256 | `71f2c5126acca0740832e72d739282696583095969953bfb840fcc476149ccce` | `sha256sum` |
| Версия бинарников | `5.0.516.1689 (5.0 Public)` у `dm.exe`, `dreammaker.exe`, `dreamdaemon.exe`, `dreamseeker.exe`, `byond.exe`, `byondcore.dll` и др. | ресурсы PE (`FileVersion`, `ProductVersion`) |
| Стабильность | стабильная сборка | страница загрузки byond.com/download: «Version 516.1689», Windows zip и Linux zip |

Не проверено: Linux-архив `516.1689_byond_linux.zip` (он не загружался). В нём может быть ELF-версия
`DreamMaker`, которую можно было бы запустить в Linux.

Заметка по номерам: в трекере (`docs/07`) есть исправления в 516.1690. Это более новая сборка, чем
стабильная 516.1689. В архиве и на странице загрузки её нет.

## 2. Состав архива

- `bin/`: `dm.exe` (компилятор, командная строка), `dreammaker.exe` (редактор), `dreamdaemon.exe`
  (сервер), `dreamseeker.exe` (клиент), `byond.exe`, `dd.exe`, `dreamdeploy.exe`, `byondcore.dll`
  (ядро и компилятор, 4,4 МБ), `byondext.dll`, `byondwin.dll`, `fmodex.dll`, `WebView2Loader.dll`.
- `help/`: `byond.chm`, `dreammaker.chm`, `dreamdaemon.chm`, `dreamseeker.chm`, `ref/` с
  `info.html` и `contents.html` (даты записей в архиве: 2026-11-10 и 2026-03-12). Полного сравнения с той версией справки,
  по которой написан `docs/12`, не делалось; проверены отдельные утверждения (раздел 6).
- `byondapi/`: `byondapi.h`, `byondapi.lib`, C++-обёртки, пример.
- `cfg/`: `byond.dmf`, `irc.dms`, `telnet.dms`, `stub.dm`, `joysticks.txt`.

**Архитектура компилятора** (по строкам бинарников): `dm.exe` ссылается на методы класса
`DungBuilder`, который находится в `byondcore.dll`. Проверенные имена методов в `byondcore.dll`:
`SetWarningLevel`, `AddCommandLineMacro`, `GetSourceFileList`, `LocateSourceFileHubPackage`, `GenDB`,
`LoadDB`, `LoadDMP`, `SaveDB`, `SaveDMP`, `ClearDB`, `GetErrorCounts`. Всего 102 упоминания
`DungBuilder@@` (символы и строки). Логика компиляции лежит в DLL; её устройство дальше не разбиралось.

## 3. Флаги командной строки `dm.exe`

Строка помощи из бинарника: `dm.exe [options] sourcefile[.dme]`.

| Флаг | Смысл (по строке помощи) |
|---|---|
| `-clean` | чистая сборка (`clean compile`) |
| `-dump_map` | вывод карты (есть в строке помощи; подробности не проверялись) |
| `-h` | справка |
| `-l` | список всех подключённых исходных файлов |
| `-o` | показать дерево объектов |
| `-code_tree` | показать дерево кода |
| `-max_errors N` | максимум ошибок (0 — без ограничения) |
| `-full_paths` | полные пути в сообщениях |
| `-verbose` | подробный вывод |
| `-D<name>[=value]` | макрос из командной строки, например `-DDEBUG` или `-DQUALITY=3` |
| `-ignore <w>` / `-warn <w>` / `-error <w>` | отключить / включить / сделать ошибкой предупреждение по имени |

Итоговая строка: `%s - %ld error%s, %ld warning%s (%s)`, затем время сборки и `Source Files:`.

Пример для CI: `dm.exe -error unused_var -max_errors 0 project.dme` (только синтаксис флагов; запуск не
проверен).

## 4. Предупреждения компилятора (`#pragma warn/ignore/error`)

В `byondcore.dll` есть 26 имён предупреждений, которые можно указать в `#pragma` или флагах `-warn`/`-ignore`/`-error`:

`bad_cache_file`, `value_changed`, `empty_expression`, `filter_rightmost`, `anything_no_list`,
`accidental_assign`, `list_without_filter`, `empty_else`, `list_double_init`, `override_before_def`,
`unknown_var`, `unused_label`, `unused_var`, `no_effect`, `set_at_top`, `call_by_ref`, `empty_switch`,
`var_before_def`, `no_parent`, `empty_parent`, `requires_version`, `old_new_syntax`,
`redundant_waitfor`, `new_name`, `init_proc`, `frequent_call`.

Что подтверждено справкой (`info.html`):
- `init_proc` и `frequent_call` выключены по умолчанию и нужны для линтинга (справка перечисляет
  только эти два);
- `unused_var` — официальный пример в описании `#pragma ignore`.

Остальные имена есть в строках `byondcore.dll`, но их назначение и уровень по умолчанию в справке не описаны. Не выдавайте их описание как официальное, пока не проверено на запуске.

Примеры текстов ошибок и предупреждений компилятора (из `byondcore.dll`): `duplicate definition`,
`undefined proc`, `undefined type path`, `undefined var`, `statement has no effect`,
`static proc calls need to use the :: operator`, `re-initialization of static var`,
`Procedure is too large; break it into multiple sub-procedures`,
`call() for external libraries has been deprecated; Use call_ext() instead`.

Есть текст предупреждения «Disabling loop_checks is dangerous and should only be used as a temporary
debugging measure» (в `byondcore.dll`). То есть отключать проверки циклов можно только временно, для отладки.
Как именно это включается (pragma или флаг), не проверено.

## 5. Встроенные имена: сверка со справкой 516.1689

Имена, которые есть в `info.html` и `contents.html` этой сборки: `sign`, `lerp`, `alist`, `vector`,
`pixloc`, `bound_pixloc`, `isnan`, `isinf`, `trimtext`, `refcount`, `get_steps_to`, `astype`,
`values_sum`, `values_cut_under`, `nameof`, `filter`, `call_ext`, `load_ext`, `walk`, `walk_to`,
`walk_towards`, `prob`, `sleep`, `sin`, `cos`, `tan`, `arcsin`, `text2path`, `splittext`,
`time2text`, `text2num`, `mutable_appearance`, `json_encode`, `hascall`, `rand_seed`, `noise_hash`.

Этих имён в справке нет: `CLONE`, `ALL_DIRS`, `CARDINAL_DIRS`, `TURN_LEFT`, `SECONDS`, `TOX`, `OXY`.
Это совпадает с `docs/04`, `docs/05`: такие константы в tgstation задаются макросами, а не встроенными
именами.

Отдельно: `SEE_PIXELS`, `SEE_BLACKNESS`, `EDGE_PERSPECTIVE` описаны в справке. Текст справки для
`SEE_PIXELS`: «if an object is located on an unlit area, but some of its pixels are in a lit area (via
pixel_x,y or smooth movement), can see those pixels». `SEE_BLACKNESS`: «render dark tiles as blackness».
Поэтому закомментированные в tgstation макросы (`docs/11`) — решение кодбазы, а не несуществующие
имена. `EDGE_PERSPECTIVE` в справке — флаг `client.perspective`, который ограничивает прокрутку границами
`edge_limit`.

Имя `make_generator` есть в таблице имён DLL, но в справке отсутствует. Назначение не проверено.

## 6. Проверка утверждений `docs/12` по тексту справки 516.1689

| Утверждение | Результат |
|---|---|
| `prob(P)` — P в процентах | подтверждено: «Returns: 1 with probability P percent» |
| `sin`/`cos`/`tan` в градусах | подтверждено: «BYOND uses degrees for its angles» |
| `sleep` и тики в 1/10 с | подтверждено: сервер-тик по умолчанию 1/10 с |
| `copytext` в байтах | подтверждено: «The text byte position» |
| `cmptext` без учёта регистра | подтверждено: «The case-insensitive version is cmptext()» |
| `findtext` без учёта регистра | подтверждено: «When Needle is text, this instruction is NOT sensitive to the case»; чувствительная версия — `findtextEx` |
| `text2path` возвращает null, если типа нет | подтверждено: «Returns: a type path or null» |
| оператор `<=>` | подтверждено: есть в таблице операторов |
| оператор `%%` | подтверждено: есть в таблице операторов |

## 7. Найденные расхождения и исправления

1. **`call()` с библиотекой — предупреждение, а не ошибка.** Линтер `parser/dm_check.py` (правило V026)
   ставил ERROR. Компилятор в 516.1689 выдаёт текст «deprecated; Use call_ext() instead», а
   `docs/07` (раздел 2.1) уже писал «предупреждение компилятора». Исправлено: новый вид правила
   `deprecated`, уровень WARNING, тест в `test_dm_check.py`.
2. **`ByondValue_DecTempRef` — удалена в 516.1674.** В `byondapi.h` остались три упоминания в
   комментариях. Функции нет ни в заголовке как объявления, ни в `byondapi.lib`, ни в экспортах DLL.
   `docs/07` (строка 66) верна. Устаревшие комментарии в заголовке — отдельная проблема самого SDK.
3. **Линтер и `EDGE_PERSPECTIVE`.** Правило W002 называет его «ловушкой». Справка описывает его как
   значение `client.perspective`, то есть флаг существует. Формулировка «в tgstation не используется»
   верна; в `docs/11` уже сказано, что это флаг справки. Правило не менялось.

## 8. Ограничения

- Программы из архива не запускались. Поэтому компилятор не использован как оракул для линтера.
  Чтобы это сделать, нужен Linux-архив (`DreamMaker` ELF) или Windows-окружение с Wine.
- Декомпиляция ограничена: PE-метаданные, импорты, экспорты, строки и текст справки. Полная
  декомпиляция `byondcore.dll` (4,4 МБ) в песочнице невозможна.
- Архив не добавлен в репозиторий (бинарник 8,6 МБ). Скрипт `tools/inspect_byond_build.py` позволяет
  повторить разбор на любой сборке.
