#!/usr/bin/env python3
"""
dm_check.py - эвристическая «проверка синтаксиса» DM-кода (BYOND / SS13).

ЭТО НЕ КОМПИЛЯТОР. Инструмент не выполняет препроцессор и не знает типов.
Он ловит то, что уже проверено по базе знаний этого репозитория:

  * структурные ошибки, которые компилятор выдаст наверняка
    (незакрытая строка, несовпадающие скобки, незакрытый #if);
  * конструкции, которых нет в заданной версии BYOND (--target), например
    `::` до 515.1590 или `sign()`/`alist()` до 516.1648;
  * конструкции, удалённые или изменённые в новых сборках (`call("lib", ...)`
    с 515.1590, `static`-переменные с src/usr с 515.1590);
  * несуществующие идентификаторы из проверенного списка (`ALL_DIRS`, `CLONE`...);
  * литеральные пути типов, которых нет в дереве (только с --tree);
  * нарушения стандартов tgstation (walk(), пробельные отступы, `if(x) return`).

Каждое правило имеет уровень и ссылку на источник (см. --rules). Уровни:
  ERROR   - почти наверняка ошибка компиляции или рантайма для данной версии;
  WARNING - вероятная ловушка;
  INFO    - заметка для проверки человеком;
  STYLE   - нарушение стандарта кодстайла, не компилятора.

Ложные срабатывания возможны: код анализируется построчно, макросы не раскрываются.
Эталон проверки: tgstation master (компилируется; ERROR при --target 516.1659 быть не должно).

Использование:
    python3 parser/dm_check.py FILE_OR_DIR [...] [--target 516.1659] [--tree CODE_DIR] [--json]
    python3 parser/dm_check.py --rules

Код возврата: 0 - нет ERROR, 1 - есть ERROR, 2 - ошибка использования.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import asdict, dataclass
from typing import Dict, List, Optional, Set, Tuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dm_parser  # noqa: E402  (stdlib-парсер того же каталога)

Build = Tuple[int, int]

DEFAULT_TARGET: Build = (516, 1659)  # минимальная сборка tgstation master (docs/07, docs/06 §10)

LEVEL_RANK = {"ERROR": 0, "WARNING": 1, "INFO": 2, "STYLE": 3}

# Встроенные корни типов из справки (docs/02-builtin-api.md, раздел «Иерархия»).
# Дополнительно: /database, /database/query (docs/12, строки 178-180), /regex (docs/12, строка 527).
BUILTIN_TYPES = {
    "/datum", "/atom", "/atom/movable", "/area", "/turf", "/obj", "/mob",
    "/image", "/icon", "/matrix", "/filter", "/particle", "/generator",
    "/sound", "/savefile", "/list", "/client", "/world",
    "/database", "/database/query", "/regex",
    "/mutable_appearance",  # встроенный тип; справка, docs/12 (info 51-58, mutable_appearance)
}

# Слова, после которых путь /type - это тип (new /x, return /x, as /x ...); иначе ` /x` - деление.
PATH_CONTEXT_WORDS = {"new", "return", "as", "in", "else", "del", "if", "while", "until", "switch", "case",
                      "set", "list", "typesof", "typecacheof", "istype", "ispath", "text2path", "call",
                      "is", "to", "and", "or", "not", "then", "step", "locate", "ref", "initial", "of"}

# Ключевые слова, которые заканчивают путь типа (/datum/x/var/y, /datum/x/proc/y).
PATH_KEYWORDS = {"var", "proc", "verb", "static", "global", "const", "tmp", "final", "protected", "private", "set"}


@dataclass(frozen=True)
class Rule:
    id: str
    level: str
    title: str
    ref: str


@dataclass
class Issue:
    file: str
    line: int
    rule: str
    level: str
    message: str
    ref: str
    snippet: str = ""


# ---------------------------------------------------------------------------
# Каталог правил (то, что видно через --rules)
# ---------------------------------------------------------------------------

_STRUCT_RULES = [
    Rule("S001", "ERROR", "незакрытая строковая константа",
         "наблюдение по коду tgstation/Baystation12: строковый литерал в одной строке; перенос — только "
         "`{\"...\"}` (`\\` в конце строки продолжает определение #define); в справке отдельно не проверено"),
    Rule("S002", "ERROR", "незакрытая многострочная строка {\"...\"}",
         "наблюдение по коду tgstation (_js/byjax.dm: `#define js_byjax {\"` ... `\"}`); в справке отдельно не проверено"),
    Rule("S003", "ERROR", "несовпадающие или незакрытые скобки",
         "структурная проверка по телу кода (директивы #define пропускаются)"),
    Rule("S004", "ERROR", "несовпадение #if/#endif (или #else/#elif без #if)",
         "структурная проверка препроцессорных директив"),
]

# Правила версий: (id, kind, since, name, pattern, mode, title, ref)
#   kind "needs"   - ERROR, если цель ранее since (конструкция отсутствует в сборке);
#   kind "removed" - ERROR, если цель не ранее since (конструкция удалена/изменена);
#   kind "deprecated" - WARNING, если цель не ранее since (компилятор помечает как устаревшее, но код собирается);
#   mode "masked"  - поиск по коду без содержимого строк; "keep" - с содержимым строк.
_VERSION_RULES = [
    ("V001", "needs", (515, 1590), None, r"::", "masked",
     "оператор `::` (`::var`, `type::var`)", "docs/07 §3.1 (515.1590)"),
    ("V002", "needs", (515, 1590), None, r"%%", "masked",
     "оператор `%%` (модуль с дробными операндами)", "docs/07 §3.1 (515.1590)"),
    ("V003", "needs", (515, 1594), "nameof", r"(?<![\w.])nameof\s*\(", "masked",
     "`nameof()`", "docs/07 §3.1 (515.1594)"),
    ("V004", "needs", (515, 1602), None, r"\b__(?:TYPE|PROC)__\b", "masked",
     "`__TYPE__` / `__PROC__`", "docs/07 §3.1 (515.1602)"),
    ("V005", "needs", (515, 1607), None, r"\b__IMPLIED_TYPE__\b", "masked",
     "`__IMPLIED_TYPE__`", "docs/07 §3.1 (515.1607)"),
    ("V006", "needs", (515, 1602), None, r"#\s*pragma\b", "masked",
     "директива `#pragma`", "docs/07 §3.1 (515.1602)"),
    ("V007", "needs", (515, 1590), "trimtext", r"(?<![\w.])trimtext\s*\(", "masked",
     "`trimtext()`", "docs/07 §3.1 (515.1590)"),
    ("V008", "needs", (515, 1590), "refcount", r"(?<![\w.])refcount\s*\(", "masked",
     "`refcount()`", "docs/07 §3.1 (515.1590)"),
    ("V009", "needs", (515, 1590), "get_steps_to", r"(?<![\w.])get_steps_to\s*\(", "masked",
     "`get_steps_to()`", "docs/07 §3.1 (515.1590)"),
    ("V010", "needs", (515, 1590), "call_ext", r"(?<![\w.])call_ext\s*\(", "masked",
     "`call_ext()` (вызов библиотек с 515)", "docs/07 §2.1 (515.1590)"),
    ("V011", "needs", (515, 1590), "isnan", r"(?<![\w.])(?:isnan|isinf)\s*\(", "masked",
     "`isnan()` / `isinf()`", "docs/07 §3.1 (515.1590)"),
    ("V012", "needs", (516, 1648), "sign", r"(?<![\w.])sign\s*\(", "masked",
     "`sign()`", "docs/07 §3.2 (516.1648)"),
    ("V013", "needs", (516, 1648), "lerp", r"(?<![\w.])lerp\s*\(", "masked",
     "`lerp()`", "docs/07 §3.1 (516.1648)"),
    ("V014", "needs", (516, 1648), "alist", r"(?<![\w.])alist\s*\(", "masked",
     "`alist()`", "docs/07 §3.2 (516.1648)"),
    ("V015", "needs", (516, 1648), "vector", r"(?<![\w.])vector\s*\(", "masked",
     "`vector()`", "docs/07 §3.2 (516.1648)"),
    ("V016", "needs", (516, 1648), "pixloc", r"(?<![\w.])(?:bound_)?pixloc\s*\(", "masked",
     "`pixloc()` / `bound_pixloc()`", "docs/07 §3.2 (516.1648)"),
    ("V017", "needs", (516, 1648), "astype", r"(?<![\w.])astype\s*\(", "masked",
     "`astype()`", "docs/07 §3.1 (516.1648)"),
    ("V018", "needs", (516, 1648), None,
     r"(?<![\w.])values_(?:sum|product|dot|cut_under|cut_over)\s*\(", "masked",
     "`values_*()`", "docs/07 §3.2 (516.1648)"),
    ("V019", "needs", (516, 1648), None, r"\bfilter\s*\([^()]*\bname\s*=", "masked",
     "`filter()` с именем фильтра (`name=`)", "docs/07 §3.1 (516.1648)"),
    ("V020", "needs", (516, 1648), None, r"#\s*pragma\s+syntax\b", "masked",
     "`#pragma syntax C` (case с fall-through)", "docs/07 §3.1 (516.1648)"),
    ("V021", "needs", (516, 1648), None,
     r"\bfor\s*\(\s*(?:var/[\w/]+\s+)?\w+\s*,\s*(?:var/[\w/]+\s+)?\w+\s+in\b", "masked",
     "`for(item, value in list)`", "docs/07 §3.2 (516.1648)"),
    ("V022", "needs", (516, 0), None, r"<=>", "masked",
     "оператор `<=>`", "docs/12 (ключевые результаты, 516+; точная сборка не указана)"),
    ("V023", "needs", (516, 0), "load_ext", r"(?<![\w.])load_ext\s*\(", "masked",
     "`load_ext()`", "docs/12 (ключевые результаты, 516+)"),
    ("V024", "needs", (516, 0), None, r"byond,await:", "keep",
     "`call_ext(\"...\", \"byond,await:...\")` (строка функции)", "docs/12 (release notes 516)"),
    ("V026", "deprecated", (515, 1590), None, r"(?<![\w.])call\s*\(\s*([\"'])(?!/)[^\"']*\1\s*,", "keep",
     "`call(\"lib\", \"fn\")` для внешней библиотеки (вызов proc по пути `call(\"/proc/...\")` не затрагивается)",
     "docs/07 §2.1 (515.1590: использовать call_ext)"),
]

# Стиль и ловушки: (id, level, pattern, mode, title, ref)
_PATTERN_RULES = [
    ("W001", "WARNING", r"(?<![\w.])walk\s*\(", "masked",
     "`walk()`: объект попадает во внутреннюю очередь BYOND; в tgstation запрещён, используйте SSmove_manager",
     "docs/06 §2, docs/04 (walk)"),
    ("W002", "WARNING", r"\bEDGE_PERSPECTIVE\b", "masked",
     "`EDGE_PERSPECTIVE`: в tgstation не используется; ловушка при переносе кода из BeeStation",
     "docs/11 (readme tg, ловушки), docs/12 (справка: прокрутка ограничена границами карты)"),
    ("W003", "WARNING", r"\bSEE_(?:PIXELS|BLACKNESS)\b", "masked",
     "`SEE_PIXELS` / `SEE_BLACKNESS` (флаги зрения): в tgstation их макросы закомментированы (sight.dm); "
     "SEE_BLACKNESS не работает с SIDE_MAP. Проверьте, что это не случайная ссылка",
     "docs/11 §7, tgstation __DEFINES/sight.dm:48,54"),
    ("I001", "INFO", r"(?<![\w.])sleep\s*\(\s*[1-9]\s*\)", "masked",
     "`sleep(N)` с малым N: единица - 1/10 секунды; в tgstation пишут `N SECONDS`",
     "docs/02 (sleep), docs/12 (sleep 1/10 с)"),
    ("T001", "STYLE", r"^\s*if\s*\(.*\)\s*(?:return|continue|break)\b", "masked",
     "`if(x) return` в одной строке запрещён стандартом",
     "docs/04 §6 (STYLE.md, Control statements)"),
]

_NONEXISTENT = {
    "SSmicromanagement": "в tgstation не существует (UI через SStgui; см. docs/05, docs/06 §6)",
    "ALL_DIRS": "не определён в tgstation master (docs/05)",
    "CARDINAL_DIRS": "не определён в tgstation master (docs/05)",
    "CLONE": "не определён в tgstation master (docs/05; CLONER_* - другой макрос)",
    "STATE_ON": "не определён в tgstation master (docs/05)",
}

RULE_TABLES = {}  # id -> Rule, заполняется ниже


def _fmt_build(b: Build) -> str:
    return str(b[0]) if b[1] == 0 else f"{b[0]}.{b[1]}"


def parse_target(text: str) -> Build:
    m = re.fullmatch(r"\s*(\d+)(?:\.(\d+))?\s*", text)
    if not m:
        raise ValueError(f"некорректная версия BYOND: {text!r} (ожидается 516 или 516.1659)")
    return (int(m.group(1)), int(m.group(2) or 0))


def _build_catalog() -> None:
    for r in _STRUCT_RULES:
        RULE_TABLES[r.id] = r
    for rid, kind, since, _name, _pat, _mode, title, ref in _VERSION_RULES:
        level = "WARNING" if kind == "deprecated" else "ERROR"
        if kind == "needs":
            t = f"{title}: нужна BYOND {_fmt_build(since)}+"
        elif kind == "deprecated":
            t = f"{title}: устарело с BYOND {_fmt_build(since)} (компилятор предупреждает, код собирается)"
        else:
            t = f"{title}: изменено/удалено с BYOND {_fmt_build(since)}"
        RULE_TABLES[rid] = Rule(rid, level, t, ref)
    for rid, level, _pat, _mode, title, ref in _PATTERN_RULES:
        RULE_TABLES[rid] = Rule(rid, level, title, ref)
    RULE_TABLES["V030"] = Rule(
        "V030", "ERROR",
        "`static`-переменная ссылается на src/usr (кроме NAMEOF*): ошибка компиляции с BYOND 515.1590",
        "docs/07 §2.1 (515.1590)")
    RULE_TABLES["N001"] = Rule(
        "N001", "WARNING",
        "идентификатор не определён в проверенном коде (несуществующий макрос/переменная)",
        "список `_NONEXISTENT` в dm_check.py; основания в указанных ссылках")
    RULE_TABLES["TP001"] = Rule(
        "TP001", "WARNING",
        "литеральный путь типа не найден в дереве (`undefined type path`, если путь - выражение)",
        "docs/06 §4; требует --tree. Путь в объявлении var/аргументе макроса может быть только подсказкой типа "
        "(пример tg: GLOBAL_DATUM(crew_manifest_tgui, /datum/crew_manifest) в _globalvars/tgui.dm)")
    RULE_TABLES["I002"] = Rule(
        "I002", "INFO",
        "`usr` в proc (не verb): значение null, если proc вызвана самой игрой",
        "docs/01 (usr is null, при вызове игрой)")
    RULE_TABLES["T002"] = Rule(
        "T002", "STYLE", "отступ пробелами (в стандарте только табы)",
        "docs/04 / STYLE.md «Tabs, not spaces» (через docs/06 §4)")


_build_catalog()


# ---------------------------------------------------------------------------
# Маскирование строк и комментариев
# ---------------------------------------------------------------------------

# {"..."} - многострочная строка; сырые строки @@...@, @"...", @'...', @/.../ (без экранирования).
_SPECIAL = re.compile(r"\{\"|@[@\"'/]|[\"']")


def _blank(s: str) -> str:
    return re.sub(r"[^\n]", " ", s)


def _mask_marked(seg: str, pre: int, suf: int) -> str:
    """Маскирует литерал seg (открывающий маркер длиной pre, закрывающий длиной suf).

    Содержимое заменяется пробелами, маркеры - одной кавычкой '\"' с каждой стороны.
    Длина сохраняется, поэтому номера строк совпадают. Так `}` из `\"}` не попадает в подсчёт скобок.
    """
    body = seg[pre:len(seg) - suf]
    tail = _blank(seg[len(seg) - (suf - 1):]) if suf > 1 else ""
    return _blank(seg[:pre - 1]) + '"' + _blank(body) + '"' + tail


_WS = " \t\r\n"


def _find_string_end(text: str, i: int) -> Tuple[int, bool]:
    """(индекс за концом строки, закрыта ли). Учитывает вложенные [..] и строки внутри них.

    `\\` перед переводом строки продолжает строку; пробелы и пустые строки после
    такого продолжения тоже входят в строку (tgstation: __DEFINES/..., fishing_equipment.dm).
    """
    quote = text[i]
    n = len(text)
    j = i + 1
    depth = 0
    while j < n:
        ch = text[j]
        if ch == "\\":
            k = j + 1
            while k < n and text[k] in " \t":
                k += 1
            if k < n and text[k] == "\n":
                j = k + 1
                while j < n and text[j] in _WS:
                    j += 1
                continue
            j += 2
            continue
        if ch == "\n" and depth == 0:
            return j, False
        if depth == 0 and ch == quote:
            return j + 1, True
        if ch == "[":
            depth += 1
        elif ch == "]" and depth > 0:
            depth -= 1
        elif depth > 0 and ch in "\"'":
            e, ok = _find_string_end(text, j)
            if not ok:
                return e, False
            j = e
            continue
        j += 1
    return n, False


def scan_source(clean: str) -> Tuple[str, str, List[Tuple[int, str, str]]]:
    """Вход: текст без комментариев (dm_parser.clean_source).

    Возвращает (keep, masked, issues):
      keep   - текст со строками как есть;
      masked - то же, но содержимое строк заменено пробелами (кавычки остаются);
      issues - (line, rule_id, message) для незакрытых строк.
    Длина и число переводов строк сохраняются, номера строк совпадают.
    """
    keep: List[str] = []
    masked: List[str] = []
    issues: List[Tuple[int, str, str]] = []
    pos = 0
    line = 1
    n = len(clean)
    while pos < n:
        m = _SPECIAL.search(clean, pos)
        if not m:
            chunk = clean[pos:]
            keep.append(chunk)
            masked.append(chunk)
            break
        s = m.start()
        chunk = clean[pos:s]
        keep.append(chunk)
        masked.append(chunk)
        line += chunk.count("\n")
        tok = m.group()
        if tok == '{"':
            e = clean.find('"}', s + 2)
            if e < 0:
                seg, end = clean[s:], n
                issues.append((line, "S002", "незакрытая многострочная строка {\" ... \"}"))
                masked_seg = _blank(seg)
            else:
                seg, end = clean[s:e + 2], e + 2
                masked_seg = _mask_marked(seg, 2, 2)
        elif len(tok) == 2 and tok[0] == "@":
            q = tok[1]
            pre = 2
            e = clean.find(q, s + pre)
            if e < 0:
                seg, end = clean[s:], n
                issues.append((line, "S001", "незакрытая сырая строка"))
                masked_seg = _blank(seg)
            else:
                seg, end = clean[s:e + 1], e + 1
                masked_seg = _mask_marked(seg, pre, 1)
        else:
            end, ok = _find_string_end(clean, s)
            seg = clean[s:end]
            if ok:
                masked_seg = _mask_marked(seg, 1, 1)
            else:
                masked_seg = _blank(seg)
                issues.append((line, "S001", "незакрытая строковая константа"))
        keep.append(seg)
        masked.append(masked_seg)
        line += seg.count("\n")
        pos = end
    return "".join(keep), "".join(masked), issues


# ---------------------------------------------------------------------------
# Структура
# ---------------------------------------------------------------------------

_PAIR = {")": "(", "]": "[", "}": "{"}


def _directive_flags(lines: List[str]) -> Tuple[List[bool], List[bool]]:
    """(flags, starts): flags - строка относится к директиве (включая продолжения через `\\`),
    starts - строка начинает директиву. Вход - исходные строки (не маскированные):
    маскирование строк может скрыть `\\` в конце строки.
    """
    flags: List[bool] = []
    starts: List[bool] = []
    cont = False
    for raw in lines:
        if cont:
            flags.append(True)
            starts.append(False)
            cont = raw.rstrip().endswith("\\")
        elif raw.lstrip().startswith("#"):
            flags.append(True)
            starts.append(True)
            cont = raw.rstrip().endswith("\\")
        else:
            flags.append(False)
            starts.append(False)
    return flags, starts


def _structure_issues(masked_lines: List[str], flags: List[bool], starts: List[bool],
                      keep_lines: List[str]) -> List[Tuple[int, str, str]]:
    """Скобки и #if/#endif. Ветки условной компиляции не выполняются, поэтому:
    на #if запоминаем состояние стека скобок, на #else/#elif возвращаемся к нему,
    на #endif берём состояние первой ветки (tgstation: time_track.dm, ветки с разным числом ')')."""
    out: List[Tuple[int, str, str]] = []
    stack: List[Tuple[str, int]] = []
    cond: List[dict] = []   # {"line", "snap", "ends"}
    for no, text in enumerate(masked_lines, 1):
        if starts[no - 1]:
            m = re.match(r"#\s*(\w+)", keep_lines[no - 1].lstrip())
            d = m.group(1) if m else ""
            if d in ("if", "ifdef", "ifndef"):
                cond.append({"line": no, "snap": list(stack), "ends": []})
            elif d in ("else", "elif"):
                if not cond:
                    out.append((no, "S004", f"#{d} без #if"))
                else:
                    top = cond[-1]
                    top["ends"].append(list(stack))
                    stack = list(top["snap"])
            elif d == "endif":
                if not cond:
                    out.append((no, "S004", "#endif без #if"))
                else:
                    top = cond.pop()
                    if top["ends"]:
                        stack = top["ends"][0]
            continue
        if flags[no - 1]:
            continue
        for ch in text:
            if ch in "([{":
                stack.append((ch, no))
            elif ch in ")]}":
                if stack and stack[-1][0] == _PAIR[ch]:
                    stack.pop()
                else:
                    out.append((no, "S003", f"несовпадающая закрывающая скобка '{ch}'"))
                    if stack:
                        stack.pop()
    for ch, no in stack:
        out.append((no, "S003", f"скобка '{ch}' не закрыта"))
    for top in cond:
        out.append((top["line"], "S004", "#if/#ifdef без #endif"))
    return out


# ---------------------------------------------------------------------------
# Индекс дерева (для --tree)
# ---------------------------------------------------------------------------

@dataclass
class TreeIndex:
    types: Set[str]
    defines: Set[str]
    procs: Set[str]


def iter_dm_files(root: str):
    if os.path.isfile(root):
        yield root
        return
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if not d.startswith("."))
        for fn in sorted(filenames):
            if fn.endswith(".dm"):
                yield os.path.join(dirpath, fn)


def _read(path: str) -> str:
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        return fh.read()


# Макрос создаёт типы из параметров:
#   /prefix/##X        -> тип /prefix/<аргумент X>       (ADMIN_VERB, SUBSYSTEM_DEF)
#   ##X/suffix         -> тип <аргумент X>/suffix       (MAPPING_DIRECTIONAL_HELPERS)
_MACRO_PATH = re.compile(r"(/[A-Za-z_][\w/]*?)/##(\w+)|##(\w+)((?:/[A-Za-z_]\w*)+)")
_DECL_LINE = re.compile(r"\s*/[A-Za-z_][\w/]*/?\s*\(")  # объявление proc по полному пути: /type/name(args)
# Строки, которые неявно создают тип-владельца (без отдельного заголовка типа):
#   /type/var/x            - объявление переменной;      /type/proc/x() - процедуры;
#   /type/name = value     - переопределение var (name) у /type;
#   /type/name(args)       - процедура name у /type (владелец - путь без последнего сегмента).
_IMPLICIT_OWNER = re.compile(
    r"(?m)^[ \t]*(/[A-Za-z_][\w/]*?)/(?:var|proc|verb)/"
    r"|^[ \t]*(/[A-Za-z_][\w/]*?)/\w+[ \t]*=(?!=)"
    r"|^[ \t]*(/[A-Za-z_][\w/]*?)/?\s*\("
)


def _add_prefixes(types: Set[str], path: str) -> None:
    parts = [p for p in path.split("/") if p]
    for k in range(1, len(parts) + 1):
        types.add("/" + "/".join(parts[:k]))


_MACRO_CALL = re.compile(r"\b([A-Z_][A-Z0-9_]*)\s*\(([^()]*)\)")


def _expand_templates(define_info: Dict[str, Tuple[List[str], str]],
                      templates: Dict[str, List[Tuple[str, str, int]]]) -> None:
    """Транзитивно: если ADMIN_VERB(...) раскрывается в _ADMIN_VERB(...), переносим шаблоны вызываемого
    макроса на вызывающий, пересчитывая индекс параметра. До 4 проходов (глубина цепочки)."""
    for _ in range(4):
        changed = False
        for name, (params, value) in define_info.items():
            for m in _MACRO_CALL.finditer(value):
                inner = m.group(1)
                if inner == name or inner not in templates:
                    continue
                inner_args = [a.strip() for a in m.group(2).split(",")]
                for kind, text, idx in list(templates[inner]):
                    if idx >= len(inner_args) or inner_args[idx] not in params:
                        continue
                    t = (kind, text, params.index(inner_args[idx]))
                    bucket = templates.setdefault(name, [])
                    if t not in bucket:
                        bucket.append(t)
                        changed = True
        if not changed:
            break


def build_tree_index(root: str) -> TreeIndex:
    """Индекс типов, макросов и proc по всему дереву.

    Типы, которые DM создаёт неявно: родитель объявления proc по полному пути
    (`/datum/hud/x/proc_name()` без отдельного заголовка `/datum/hud/x`); tg компилируется,
    значит такие пути существуют. Типы из макросов: `SUBSYSTEM_DEF(mapping)` и т.п.
    """
    types: Set[str] = set(BUILTIN_TYPES)
    defines: Set[str] = set()
    procs: Set[str] = set()
    templates: Dict[str, List[Tuple[str, str, int]]] = {}  # имя макроса -> (вид, текст пути, индекс параметра)
    define_info: Dict[str, Tuple[List[str], str]] = {}     # макрос с параметрами -> (параметры, тело)
    calls: List[Tuple[str, List[str]]] = []                # вызовы макросов: (имя, аргументы)
    for path in iter_dm_files(root):
        text = _read(path)
        res = dm_parser.parse_text(text, path)
        for t in res.types:
            _add_prefixes(types, t.path)
        for pr in res.procs:
            if pr.owner.startswith("/"):
                _add_prefixes(types, pr.owner)
        for m in _IMPLICIT_OWNER.finditer(dm_parser.clean_source(text)):
            if m.group(1):
                _add_prefixes(types, m.group(1))
            elif m.group(2):
                _add_prefixes(types, m.group(2))
            else:
                owner = m.group(3).rsplit("/", 1)[0]   # /type/name( -> /type
                if owner:
                    _add_prefixes(types, owner)
        for d in res.defines:
            if not d.args:
                continue
            params = [a.strip() for a in d.args.split(",")]
            define_info[d.name] = (params, d.value or "")
            for m in _MACRO_PATH.finditer(d.value or ""):
                if m.group(1):
                    kind, text, pname = "pre", m.group(1), m.group(2)
                else:
                    kind, text, pname = "suf", m.group(4), m.group(3)
                if pname in params:
                    templates.setdefault(d.name, []).append((kind, text, params.index(pname)))
            # простая подстановка параметра как сегмента пути: /prefix/PARAM (PRODUCE_SEED, без ##)
            for idx, pname in enumerate(params):
                if not pname:
                    continue
                for m in re.finditer(r"(/[A-Za-z_][\w/]*?)/" + re.escape(pname) + r"(?!\w)", d.value or ""):
                    templates.setdefault(d.name, []).append(("pre", m.group(1), idx))
        for mb in res.macros:
            calls.append((mb.name, [a.strip() for a in mb.args.split(",")]))
        defines.update(d.name for d in res.defines)
        procs.update(p.name for p in res.procs)
    _expand_templates(define_info, templates)
    for name, args in calls:
        for kind, text, idx in templates.get(name, []):
            if idx >= len(args) or not args[idx]:
                continue
            arg = args[idx]
            if kind == "pre":
                _add_prefixes(types, text + "/" + arg)
            elif arg.startswith("/"):
                _add_prefixes(types, arg + text)
    return TreeIndex(types, defines, procs)


# ---------------------------------------------------------------------------
# Проверка одного текста
# ---------------------------------------------------------------------------

_TYPEPATH = re.compile(r"(?:^|(?<=[\s(,=\[{!:&|+\-?<>]))/([A-Za-z_]\w*(?:/[A-Za-z_]\w*)*)")
_NAMEOF = re.compile(r"NAMEOF\w*\([^()]*\)")
_OVERRIDE = re.compile(r"\s*=(?!=)")


def _type_parts(group: str) -> List[str]:
    """Сегменты пути типа до первого ключевого слова (/datum/x/var/y -> datum, x)."""
    parts: List[str] = []
    for seg in group.split("/"):
        if seg in PATH_KEYWORDS:
            break
        parts.append(seg)
    return parts
_DECLARED_RE = [
    re.compile(r"\b(?:proc|verb)/(\w+)"),
    re.compile(r"#\s*define\s+(\w+)"),
]


def check_text(text: str, filename: str = "<text>", target: Build = DEFAULT_TARGET,
               tree: Optional[TreeIndex] = None) -> List[Issue]:
    res = dm_parser.parse_text(text, filename)
    clean = dm_parser.clean_source(text)
    # текст после #warn / #error - произвольная фраза, а не код: оставляем только имя директивы
    clean = re.sub(r"(?m)^([ \t]*#[ \t]*(?:warn|error|message|info)\b)[^\n]*",
                   lambda m: m.group(1) + " " * (len(m.group(0)) - len(m.group(1))), clean)
    keep, masked, str_issues = scan_source(clean)
    keep_lines = keep.split("\n")
    masked_lines = masked.split("\n")
    flags, starts = _directive_flags(keep_lines)

    raw: List[Tuple[int, str, str]] = list(str_issues)
    raw.extend(_structure_issues(masked_lines, flags, starts, keep_lines))

    local_declared: Set[str] = set()
    for rx in _DECLARED_RE:
        local_declared.update(rx.findall(masked))
    declared = local_declared | (tree.procs | tree.defines if tree else set())

    # 1) версии и изменения
    for rid, kind, since, name, pat, mode, title, ref in _VERSION_RULES:
        if name and name in declared:
            continue  # пользователь сам объявил такую proc/макрос
        rx = re.compile(pat)
        src_lines = keep_lines if mode == "keep" else masked_lines
        for no, text_line in enumerate(src_lines, 1):
            if not rx.search(text_line):
                continue
            if kind == "needs" and target < since:
                raw.append((no, rid, f"{title}: нужна BYOND {_fmt_build(since)}+, цель {_fmt_build(target)}"))
            elif kind == "removed" and target >= since:
                raw.append((no, rid, f"{title}: с BYOND {_fmt_build(since)} изменено, цель {_fmt_build(target)}"))
            elif kind == "deprecated" and target >= since:
                raw.append((no, rid, f"{title}: с BYOND {_fmt_build(since)} устарело, цель {_fmt_build(target)}"))

    # 2) паттерны стиля и ловушек
    for rid, level, pat, mode, title, ref in _PATTERN_RULES:
        rx = re.compile(pat)
        for no, text_line in enumerate(masked_lines, 1):
            if rx.search(text_line):
                raw.append((no, rid, title))

    # 3) отступы пробелами (код, без директив)
    for no, text_line in enumerate(keep_lines, 1):
        if flags[no - 1] or not text_line.strip():
            continue
        lead = text_line[: len(text_line) - len(text_line.lstrip(" \t"))]
        if " " in lead:
            raw.append((no, "T002", "отступ пробелами; в стандарте только табы"))

    # 4) несуществующие идентификаторы
    for name, why in _NONEXISTENT.items():
        if name in declared:
            continue
        rx = re.compile(r"\b" + re.escape(name) + r"\b")
        for no, text_line in enumerate(masked_lines, 1):
            if rx.search(text_line):
                raw.append((no, "N001", f"`{name}`: {why}"))
    tp = re.compile(r"\bTURN_[A-Z]+\b")
    for no, text_line in enumerate(masked_lines, 1):
        m = tp.search(text_line)
        if m and m.group() not in declared:
            raw.append((no, "N001", f"`{m.group()}`: префикс TURN_ не определён в tgstation master (docs/05)"))

    # 5) static-переменные с src/usr (ошибка компиляции с 515.1590)
    if target >= (515, 1590):
        for v in res.vars:
            if "static" not in v.modifiers or not v.value:
                continue
            val = _NAMEOF.sub("", scan_source(v.value)[1])
            if re.search(r"\b(?:src|usr)\b", val):
                raw.append((v.line, "V030", f"переменная `{v.name}` static ссылается на src/usr"))

    # 6) usr в proc (не verb)
    for p in res.procs:
        if p.is_verb:
            continue
        end = max(p.end_line, p.line)
        for no in range(p.line, end + 1):
            if no - 1 < len(masked_lines) and re.search(r"\busr\b", masked_lines[no - 1]):
                raw.append((no, "I002", f"`usr` в proc `{p.name}`"))
                break

    # 7) литеральные пути типов (только с --tree; #define и ## не проверяются)
    if tree is not None:
        for no, text_line in enumerate(masked_lines, 1):
            if flags[no - 1]:
                continue
            decl = bool(_DECL_LINE.match(text_line))
            for m in _TYPEPATH.finditer(text_line):
                rest = text_line[m.end():]
                if rest.startswith("##") or rest.startswith("/##"):
                    continue
                parts = _type_parts(m.group(1))
                if not parts or parts[0] in ("proc", "verb", "var"):
                    continue
                before = text_line[:m.start()].rstrip()
                if before.endswith(("var", "static", "global", "const", "tmp")):
                    continue  # `var /type/x` - объявление переменной, путь - подсказка типа
                prev = re.search(r"(\w+)$", before)
                if before.endswith((")", "]")) or (prev and prev.group(1) not in PATH_CONTEXT_WORDS
                                                   and not prev.group(1).isdigit()
                                                   and m.start() > 0 and text_line[m.start() - 1] == " "):
                    continue  # `(A /b)` - деление, а не путь типа (ключевые слова перед путём исключены)
                at_start = not text_line[:m.start()].strip()
                if len(parts) > 1 and at_start and (_OVERRIDE.match(rest) or rest.lstrip().startswith("(")
                                                    or rest.startswith("/(")):
                    # /type/var = value (переопределение var) или /type/proc(args) (объявление proc):
                    # проверяем тип-владелец
                    parts = parts[:-1]
                if len(parts) > 1 and parts[0] == "list":
                    parts = parts[1:]  # /list/datum/x - список элементов типа /datum/x
                path = "/" + "/".join(parts)
                if path not in tree.types:
                    raw.append((no, "TP001", f"тип `{path}` не найден в дереве"))
                if decl:
                    break  # в объявлении proc после имени идут типы параметров - это подсказки, не выражения

    issues: List[Issue] = []
    seen = set()
    for no, rid, msg in sorted(raw, key=lambda t: (t[0], t[1])):
        if (no, rid, msg) in seen:
            continue
        seen.add((no, rid, msg))
        rule = RULE_TABLES.get(rid)
        if rule is None:
            continue
        snippet = keep_lines[no - 1].strip() if 0 < no <= len(keep_lines) else ""
        issues.append(Issue(filename, no, rid, rule.level, msg, rule.ref, snippet[:160]))
    return issues


def check_paths(paths: List[str], target: Build = DEFAULT_TARGET,
                tree: Optional[TreeIndex] = None) -> List[Issue]:
    issues: List[Issue] = []
    for root in paths:
        for path in iter_dm_files(root):
            issues.extend(check_text(_read(path), path, target, tree))
    return issues


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _print_rules() -> None:
    for rid in sorted(RULE_TABLES):
        r = RULE_TABLES[rid]
        print(f"{rid}  {r.level:<7}  {r.title}")
        print(f"       источник: {r.ref}")


def main(argv: List[str]) -> int:
    ap = argparse.ArgumentParser(description="Эвристическая проверка DM-кода по базе знаний репозитория.")
    ap.add_argument("paths", nargs="*", help="файлы .dm или каталоги")
    ap.add_argument("--target", default="516.1659", help="версия BYOND, для которой проверяем (по умолчанию 516.1659)")
    ap.add_argument("--tree", default=None, help="каталог всего дерева (для TP001, N001 и поиска объявлений)")
    ap.add_argument("--level", default="STYLE", choices=list(LEVEL_RANK), help="показывать уровни не ниже этого")
    ap.add_argument("--json", action="store_true", help="вывод в JSON")
    ap.add_argument("--rules", action="store_true", help="напечатать каталог правил и выйти")
    args = ap.parse_args(argv)

    if args.rules:
        _print_rules()
        return 0
    if not args.paths:
        ap.error("укажите файлы или каталоги")
    try:
        target = parse_target(args.target)
    except ValueError as exc:
        print(f"ошибка: {exc}", file=sys.stderr)
        return 2
    tree = build_tree_index(args.tree) if args.tree else None
    issues = check_paths(args.paths, target, tree)
    limit = LEVEL_RANK[args.level]
    shown = [i for i in issues if LEVEL_RANK[i.level] <= limit]

    if args.json:
        print(json.dumps({"target": _fmt_build(target), "issues": [asdict(i) for i in shown]},
                         ensure_ascii=False, indent=2))
    else:
        for i in shown:
            print(f"{i.file}:{i.line}: {i.level} {i.rule} {i.message}")
            print(f"    > {i.snippet}")
            print(f"    источник: {i.ref}")
        counts = {lvl: sum(1 for i in shown if i.level == lvl) for lvl in LEVEL_RANK}
        print(f"\nцель: BYOND {_fmt_build(target)}; " + ", ".join(f"{k}={v}" for k, v in counts.items()))
        print("Это эвристика, а не компилятор: проверяйте результат по исходнику и справке.")
    return 1 if any(i.level == "ERROR" for i in shown) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
