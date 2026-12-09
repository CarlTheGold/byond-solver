#!/usr/bin/env python3
"""
dm_parser.py - a stdlib-only, approximate parser for DM (BYOND / Dream Maker) source.

It does NOT compile DM. It extracts the structure an LLM agent usually needs:

  * type paths and their parents (from the path prefix, /obj/machinery/apc -> /obj/machinery)
  * var definitions          var/list/obj/items = list()
  * var overrides            name = "x" inside a type block, or /obj/foo/bar = 1
  * proc / verb definitions  with arguments, `set` attributes, return type and body lines
  * #define / #include and approximate #ifdef/#if context
  * top-level macro blocks   SUBSYSTEM_DEF(air) { ... }, GLOBAL_LIST_EMPTY(x)
  * problems                 space indentation, unrecognized lines

Syntax handled: // and /* */ comments, "strings" with [interpolation] nesting,
'resource' strings, {"multi-line strings"}, backslash line continuation, tab-indented blocks.

Library use:
    from dm_parser import parse_file, parse_text, ancestors
    res = parse_file("code/game/objects/items.dm")
    res.procs[0].body   # list of body lines

CLI use:
    python3 parser/dm_parser.py FILE.dm            # human-readable summary
    python3 parser/dm_parser.py FILE.dm --json     # JSON
    python3 parser/dm_parser.py FILE.dm --json --bodies
"""

from __future__ import annotations

import json
import re
import sys
from dataclasses import asdict, dataclass, field
from typing import Dict, List, Optional, Tuple

KEYWORDS = ("var", "proc", "verb")
VAR_MODIFIERS = {"static", "const", "global", "tmp", "final", "protected", "private"}

# сырые строки: @@...@, @"...", @'...', @/.../ (разделитель - символ после @, без экранирования)
_SPECIAL = re.compile(r'/\*|//|@[@"\'/]|"|\'|\{"')
_HEADER = re.compile(r"/?[A-Za-z_][A-Za-z0-9_]*(?:/[A-Za-z_][A-Za-z0-9_]*)*")
_ASSIGN = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)$")
_MACRO = re.compile(r"^([A-Z][A-Z0-9_]*)\s*\((.*)\)\s*$")
_DIRECTIVE = re.compile(r"^#\s*([A-Za-z_]+)\s*(.*)$")
_DEFINE = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)(\(([^)]*)\))?\s*(.*)$")


# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------

@dataclass
class TypeDef:
    path: str
    parent: Optional[str]
    file: str
    line: int
    cond: str = ""


@dataclass
class VarDef:
    owner: str            # type path, "" for global scope, or "NAME(args)" inside a macro block
    name: str
    decl_type: str        # "list/obj" for `var/list/obj/items`; "" if untyped
    value: str            # raw initializer text, "" if none
    modifiers: List[str]
    file: str
    line: int
    cond: str = ""


@dataclass
class VarOverride:
    owner: str            # the type whose block contains the override
    name: str
    value: str
    file: str
    line: int
    cond: str = ""


@dataclass
class ProcDef:
    owner: str            # type path, "" for a global proc, or "NAME(args)" inside a macro block
    name: str
    args: str             # raw argument text
    return_type: str      # text after `as` in the header, "" if none
    is_verb: bool
    attrs: Dict[str, str]  # `set` lines: {"category": "\"Admin\""}
    file: str
    line: int
    end_line: int
    body: List[str] = field(default_factory=list)  # body lines, tab indent relative to the header
    cond: str = ""


@dataclass
class Define:
    name: str
    args: str             # "" when object-like
    value: str
    file: str
    line: int
    cond: str = ""


@dataclass
class MacroBlock:
    name: str             # e.g. SUBSYSTEM_DEF
    args: str             # e.g. air
    line: int
    file: str
    vars: Dict[str, str]  # overrides inside the block
    procs: List[str]      # names of procs defined inside the block
    cond: str = ""


@dataclass
class ParseResult:
    file: str
    types: List[TypeDef] = field(default_factory=list)
    vars: List[VarDef] = field(default_factory=list)
    overrides: List[VarOverride] = field(default_factory=list)
    procs: List[ProcDef] = field(default_factory=list)
    defines: List[Define] = field(default_factory=list)
    includes: List[str] = field(default_factory=list)
    macros: List[MacroBlock] = field(default_factory=list)
    issues: List[str] = field(default_factory=list)

    def to_dict(self, bodies: bool = True) -> dict:
        d = asdict(self)
        if not bodies:
            for p in d["procs"]:
                p["body"] = []
        return d


# ---------------------------------------------------------------------------
# Lexing
# ---------------------------------------------------------------------------

def _string_end(text: str, i: int) -> int:
    """Index just past the string literal that starts at text[i]."""
    quote = text[i]
    n = len(text)
    j = i + 1
    depth = 0  # nesting inside [ ... ] interpolation
    while j < n:
        ch = text[j]
        if ch == "\\":
            j += 2
            continue
        if ch == "\n" and depth == 0:
            return j  # unterminated string: stop at end of line
        if depth == 0 and ch == quote:
            return j + 1
        if ch == "[":
            depth += 1
        elif ch == "]" and depth > 0:
            depth -= 1
        elif depth > 0 and ch in "\"'":
            j = _string_end(text, j)
            continue
        j += 1
    return n


def clean_source(text: str) -> str:
    """Blank out comments. Strings and newlines are kept so line numbers stay correct."""
    out: List[str] = []
    pos = 0
    n = len(text)
    while True:
        m = _SPECIAL.search(text, pos)
        if not m:
            out.append(text[pos:])
            break
        s = m.start()
        out.append(text[pos:s])
        tok = m.group()
        if tok == "/*":
            e = text.find("*/", s + 2)
            e = n if e < 0 else e + 2
            out.append(re.sub(r"[^\n]", " ", text[s:e]))
            pos = e
        elif tok == "//":
            e = text.find("\n", s)
            pos = n if e < 0 else e
        elif len(tok) == 2 and tok[0] == '@':
            q = tok[1]
            e = text.find(q, s + 2)
            e = n if e < 0 else e + 1
            out.append(text[s:e])
            pos = e
        elif tok == '{"':
            e = text.find('"}', s + 2)
            e = n if e < 0 else e + 2
            out.append(text[s:e])
            pos = e
        else:
            e = _string_end(text, s)
            out.append(text[s:e])
            pos = e
    return "".join(out)


_STRING_RE = re.compile(r'@@[^@]*@|@/[^/]*/|@"[^"]*"|@\'[^\']*\'|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'')


def _bracket_depth(text: str) -> int:
    """Net count of open ( [ { minus closed, ignoring characters inside string literals."""
    bare = _STRING_RE.sub('""', text)
    return bare.count("(") + bare.count("[") + bare.count("{") \
        - bare.count(")") - bare.count("]") - bare.count("}")


_MAX_JOIN_LINES = 3000  # safety valve against unbalanced brackets; on tgstation 60 -> many issues, 400 -> 342 issues, 3000 -> 13


def logical_lines(clean: str) -> List[Tuple[int, str, str]]:
    """Return (start_line_no, leading_whitespace, text).

    Joins backslash continuations and {"multi-line strings"}. Line numbers
    stay physical (the number of the first physical line of the logical line).
    """
    result: List[Tuple[int, str, str]] = []
    buf: Optional[str] = None
    start_no = 0
    lead = ""
    in_multi = False  # inside a {" ... "} string spanning physical lines
    bracket_open = 0  # net unclosed brackets carried over from earlier physical lines
    joined = 0
    for no, raw in enumerate(clean.split("\n"), start=1):
        line = raw.rstrip("\r")
        if buf is None:
            start_no = no
            stripped = line.lstrip(" \t")
            lead = line[: len(line) - len(stripped)]
            body = stripped
        else:
            body = line.strip()
        if in_multi:
            buf = (buf or "") + " " + line.strip()
            if '"}' in line:
                in_multi = False
            else:
                continue
            body = ""
        elif bracket_open > 0:
            buf = (buf or "") + " " + body
            joined += 1
            bracket_open = _bracket_depth(buf)
            if bracket_open > 0 and joined < _MAX_JOIN_LINES:
                continue
            text = buf.strip()
            buf = None
            bracket_open = 0
            joined = 0
            body = ""
            if text:
                result.append((start_no, lead, text))
            continue
        elif body.endswith("\\"):
            body = body[:-1].rstrip()
            buf = (buf + " " if buf else "") + body
            continue
        else:
            # считаем маркеры вне строковых литералов: `{"` внутри сырой строки @'...' - не начало строки
            bare = _STRING_RE.sub('""', body)
            opens = bare.count('{"')
            closes = bare.count('"}')
            if opens > closes:
                in_multi = True
                buf = (buf + " " if buf else "") + body
                continue
            depth_after = _bracket_depth(body)
            if depth_after > 0 and not body.startswith("#"):
                bracket_open = depth_after
                joined = 0
                buf = body
                continue
        if buf is not None:
            text = (buf + " " + body).strip() if body else buf.strip()
            buf = None
        else:
            text = body.rstrip()
        if text:
            result.append((start_no, lead, text))
    if buf:
        result.append((start_no, lead, buf.strip()))
    return result


def _split_parens(s: str) -> Tuple[str, str]:
    """If s starts with '(' return (text inside the matching parens, text after them)."""
    if not s.startswith("("):
        return "", s
    depth = 0
    for i, ch in enumerate(s):
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                return s[1:i].strip(), s[i + 1:]
    return s[1:].strip(), ""


@dataclass
class _Header:
    abs: bool
    chunk: str
    segs: List[str]
    kw: Optional[str]          # "var" | "proc" | "verb" | None
    type_segs: List[str]       # path segments before the keyword (or whole path)
    after: List[str]           # segments after the keyword
    rest: str                  # text after the path chunk, left-stripped


def _parse_header(text: str) -> Optional[_Header]:
    m = _HEADER.match(text)
    if not m:
        return None
    chunk = m.group(0)
    rest = text[m.end():].lstrip()
    segs = [s for s in chunk.split("/") if s]
    kw_i = next((i for i, s in enumerate(segs) if s in KEYWORDS), None)
    if kw_i is None:
        return _Header(chunk.startswith("/"), chunk, segs, None, segs, [], rest)
    return _Header(chunk.startswith("/"), chunk, segs, segs[kw_i], segs[:kw_i], segs[kw_i + 1:], rest)


def _parent_of(path: str) -> Optional[str]:
    segs = [s for s in path.split("/") if s]
    if not segs:
        return None
    if len(segs) == 1:
        return None if segs[0] == "datum" else "/datum"
    return "/" + "/".join(segs[:-1])


# Built-in BYOND hierarchy above the types that SS13 code declares.
# /obj, /mob, /turf and /area are not children of each other in the source tree,
# so path-prefix logic alone would miss /atom procs such as attack_hand().
BUILTIN_PARENTS = {
    "/atom": ["/datum"],
    "/atom/movable": ["/atom", "/datum"],
    "/obj": ["/atom/movable", "/atom", "/datum"],
    "/mob": ["/atom/movable", "/atom", "/datum"],
    "/turf": ["/atom", "/datum"],
    "/area": ["/atom", "/datum"],
    "/image": ["/atom", "/datum"],
}


def ancestors(path: str) -> List[str]:
    """Inheritance chain for a type, most specific first, ending at /datum.

    Path prefixes give the declared chain (/obj/machinery/apc -> /obj/machinery -> /obj),
    then the built-in BYOND chain of the root type (/obj -> /atom/movable -> /atom -> /datum).
    Only an approximation: it ignores `parent_type` tricks and runtime changes.
    """
    segs = [s for s in path.split("/") if s]
    prefixes = ["/" + "/".join(segs[:i]) for i in range(len(segs), 0, -1)]
    out: List[str] = []
    for p in prefixes:
        if p not in out:
            out.append(p)
        for extra in BUILTIN_PARENTS.get(p, []):
            if extra not in out:
                out.append(extra)
    if "/datum" not in out:
        out.append("/datum")
    return out


# ---------------------------------------------------------------------------
# Parser
# ---------------------------------------------------------------------------

def parse_text(text: str, filename: str = "<string>") -> ParseResult:
    res = ParseResult(file=filename)
    clean = clean_source(text)
    total_lines = clean.count("\n") + 1
    cond_stack: List[str] = []
    stack: List[dict] = []   # entries: {"depth", "kind": type|proc|macro, "path", "rec"}

    for lineno, lead, line in logical_lines(clean):
        # ---- preprocessor ---------------------------------------------------
        if line.startswith("#"):
            dm = _DIRECTIVE.match(line)
            if dm:
                _handle_directive(res, dm.group(1), dm.group(2).strip(), lineno, filename, cond_stack)
                continue

        # ---- indentation ----------------------------------------------------
        depth = lead.count("\t")
        if " " in lead:
            res.issues.append(f"{filename}:{lineno}: space indentation")
            depth += lead.count(" ") // 4

        # close blocks this line is not part of
        while stack and depth <= stack[-1]["depth"]:
            popped = stack.pop()
            if popped["kind"] == "proc":
                popped["rec"].end_line = lineno - 1

        top = stack[-1] if stack else None
        cond = " && ".join(cond_stack)

        # ---- proc/verb body: everything deeper is body ------------------------
        if top and top["kind"] == "proc":
            rec: ProcDef = top["rec"]
            if depth == top["depth"] + 1 and re.match(r"^set\s", line):
                key, eq, val = line[4:].partition("=")
                rec.attrs[key.strip()] = val.strip() if eq else "1"
            else:
                rec.body.append("\t" * max(depth - top["depth"] - 1, 0) + line)
            continue

        # ---- macro blocks ----------------------------------------------------
        mm = _MACRO.match(line)
        if mm and not line.startswith("/") and (depth == 0 or (top and top["kind"] == "macro")):
            if top and top["kind"] == "macro" and depth > top["depth"]:
                _macro_member(res, top["rec"], line, lineno, filename, cond, top["path"], stack, depth)
                continue
            if depth == 0:
                block = MacroBlock(name=mm.group(1), args=mm.group(2).strip(), line=lineno,
                                   file=filename, vars={}, procs=[], cond=cond)
                res.macros.append(block)
                stack.append({"depth": depth, "kind": "macro",
                              "path": f"{block.name}({block.args})", "rec": block})
                continue

        if top and top["kind"] == "macro" and depth > top["depth"]:
            _macro_member(res, top["rec"], line, lineno, filename, cond, top["path"], stack, depth)
            continue

        # ---- type-level members ---------------------------------------------
        in_type = bool(top and top["kind"] == "type" and depth > top["depth"])
        if in_type:
            owner = top["path"]
            m_as = _ASSIGN.match(line)
            if m_as and not line.startswith("/"):
                res.overrides.append(VarOverride(owner, m_as.group(1), m_as.group(2).strip(),
                                                 filename, lineno, cond))
                continue

        hdr = _parse_header(line)
        if hdr is None:
            res.issues.append(f"{filename}:{lineno}: unrecognized line: {line[:60]!r}")
            continue

        # absolute path, no keyword: type header or `/type/name = value` override
        if hdr.abs and hdr.kw is None:
            segs = hdr.segs
            if hdr.rest.startswith("=") and len(segs) >= 2:
                res.overrides.append(VarOverride("/" + "/".join(segs[:-1]), segs[-1],
                                                 hdr.rest[1:].strip(), filename, lineno, cond))
            elif hdr.rest.startswith("(") and len(segs) >= 2:
                # shorthand proc definition without the keyword: /turf/Safe_COORD_Location()
                owner = "/" + "/".join(segs[:-1])
                fake = _Header(True, hdr.chunk, segs, "proc", segs[:-1], [segs[-1]], hdr.rest)
                _add_proc(res, fake, lineno, depth, filename, cond, stack, owner, False)
            elif hdr.rest == "" or hdr.rest.startswith("{"):
                path = "/" + "/".join(segs)
                res.types.append(TypeDef(path, _parent_of(path), filename, lineno, cond))
                stack.append({"depth": depth, "kind": "type", "path": path})
            else:
                res.issues.append(f"{filename}:{lineno}: unrecognized absolute line: {line[:60]!r}")
            continue

        # no keyword and relative: only meaningful as an override (handled above) or ignored
        if hdr.kw is None:
            continue

        # keyword forms: var/..., proc/..., verb/... (absolute or relative)
        if hdr.abs:
            owner = "/" + "/".join(hdr.type_segs) if hdr.type_segs else ""
        else:
            owner = top["path"] if (top and top["kind"] == "type") else ""

        if hdr.kw == "var":
            _add_var(res, hdr, line, lineno, filename, cond, owner)
        else:
            _add_proc(res, hdr, lineno, depth, filename, cond, stack, owner, hdr.kw == "verb")

    while stack:
        popped = stack.pop()
        if popped["kind"] == "proc":
            popped["rec"].end_line = total_lines
    return res


def _handle_directive(res, name, arg, lineno, filename, cond_stack):
    if name in ("ifdef", "ifndef", "if"):
        cond_stack.append(f"#{name} {arg}")
    elif name == "elif":
        if cond_stack:
            cond_stack.pop()
        cond_stack.append(f"#elif {arg}")
    elif name == "else":
        if cond_stack:
            cond_stack.append(f"!({cond_stack.pop()})")
    elif name == "endif":
        if cond_stack:
            cond_stack.pop()
    elif name == "include":
        res.includes.append(arg.strip().strip('"'))
    elif name == "define":
        dd = _DEFINE.match(arg)
        if dd:
            res.defines.append(Define(
                name=dd.group(1),
                args=(dd.group(3) or "").strip() if dd.group(2) else "",
                value=dd.group(4).strip(),
                file=filename, line=lineno, cond=" && ".join(cond_stack)))
    # #pragma, #undef, #error, #warn, #packed etc. are not interesting here


def _macro_member(res, block, line, lineno, filename, cond, owner, stack, depth):
    m_as = _ASSIGN.match(line)
    if m_as:
        block.vars[m_as.group(1)] = m_as.group(2).strip()
        res.overrides.append(VarOverride(owner, m_as.group(1), m_as.group(2).strip(),
                                         filename, lineno, cond))
        return
    hdr = _parse_header(line)
    if hdr and hdr.kw in ("proc", "verb"):
        _add_proc(res, hdr, lineno, depth, filename, cond, stack, owner, hdr.kw == "verb")
        names = [s for s in hdr.after if s not in VAR_MODIFIERS]
        if names:
            block.procs.append(names[-1])


def _add_var(res, hdr, line, lineno, filename, cond, owner):
    parts = [s for s in hdr.after if s]
    if not parts:
        res.issues.append(f"{filename}:{lineno}: var without name")
        return
    mods = [s for s in parts if s in VAR_MODIFIERS]
    names = [s for s in parts if s not in VAR_MODIFIERS]
    if not names:
        # the name itself may collide with a modifier word, e.g. `var/protected = FALSE`
        names, mods = parts[-1:], parts[:-1]
    name = names[-1]
    decl_type = "/".join(names[:-1])
    value = hdr.rest[1:].strip() if hdr.rest.startswith("=") else ""
    res.vars.append(VarDef(owner, name, decl_type, value, mods, filename, lineno, cond))


def _add_proc(res, hdr, lineno, depth, filename, cond, stack, owner, is_verb):
    names = [s for s in hdr.after if s not in VAR_MODIFIERS]
    if not names:
        res.issues.append(f"{filename}:{lineno}: proc/verb without a name")
        return
    args, tail = _split_parens(hdr.rest)
    m_as = re.search(r"\bas\s+(.+?)\s*$", tail)
    rec = ProcDef(owner=owner, name=names[-1], args=args,
                  return_type=m_as.group(1).strip() if m_as else "",
                  is_verb=is_verb, attrs={}, file=filename, line=lineno,
                  end_line=lineno, cond=cond)
    res.procs.append(rec)
    stack.append({"depth": depth, "kind": "proc", "path": owner, "rec": rec})


# ---------------------------------------------------------------------------
# CLI helpers
# ---------------------------------------------------------------------------

def parse_file(path: str) -> ParseResult:
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        return parse_text(fh.read(), filename=path)


def summary(res: ParseResult) -> str:
    out = [f"File: {res.file}",
           f"  types:     {len(res.types)}"]
    out += [f"    {t.path}  (parent {t.parent}, line {t.line})" for t in res.types]
    out.append(f"  vars:      {len(res.vars)}")
    out += [f"    {v.owner or '<global>'}: var/{v.name} ({v.decl_type or 'untyped'}) = {v.value or '<none>'}"
            for v in res.vars]
    out.append(f"  overrides: {len(res.overrides)}")
    out.append(f"  procs:     {len(res.procs)}")
    out += [f"    {p.owner or '<global>'}/{'verb' if p.is_verb else 'proc'}/{p.name}({p.args})"
            f" lines {p.line}-{p.end_line}, {len(p.body)} body lines" for p in res.procs]
    out.append(f"  defines:   {len(res.defines)}")
    out.append(f"  includes:  {len(res.includes)} {', '.join(res.includes[:10])}")
    out.append(f"  macros:    {len(res.macros)}")
    out += [f"    {m.name}({m.args}) line {m.line}" for m in res.macros]
    if res.issues:
        out.append(f"  issues:    {len(res.issues)}")
        out += [f"    {i}" for i in res.issues[:20]]
    return "\n".join(out)


def main(argv: List[str]) -> int:
    import argparse

    ap = argparse.ArgumentParser(description="Parse one DM source file.")
    ap.add_argument("file")
    ap.add_argument("--json", action="store_true", help="print JSON")
    ap.add_argument("--bodies", action="store_true", help="include proc body lines in JSON")
    ns = ap.parse_args(argv)
    res = parse_file(ns.file)
    if ns.json:
        print(json.dumps(res.to_dict(bodies=ns.bodies), indent=2))
    else:
        print(summary(res))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
