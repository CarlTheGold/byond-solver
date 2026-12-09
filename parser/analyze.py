#!/usr/bin/env python3
"""
analyze.py - index and query a whole DM codebase (BYOND / SS13) with dm_parser.

Pure Python 3 standard library. Works from bash:

  python3 parser/analyze.py summary  <DIR>
  python3 parser/analyze.py find-proc <DIR> attack_hand
  python3 parser/analyze.py find-type <DIR> /obj/machinery
  python3 parser/analyze.py subtypes <DIR> /obj/machinery/apc
  python3 parser/analyze.py resolve  <DIR> /obj/machinery/apc attackby
  python3 parser/analyze.py vars     <DIR> /obj/machinery/apc
  python3 parser/analyze.py grep-body <DIR> "SEND_SIGNAL\\(" [--limit 50]
  python3 parser/analyze.py defines  <DIR> COMSIG_ATOM_
  python3 parser/analyze.py macros   <DIR> SUBSYSTEM_DEF
  python3 parser/analyze.py json     <DIR> -o index.json [--no-bodies]

<DIR> is any directory with .dm files (the parser walks it recursively).
Results are approximate: the parser does not evaluate #ifdef, does not resolve
macros, and inherits by type-path prefix. Use `grep -rn` to confirm details.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import Counter, defaultdict
from typing import Dict, Iterable, List, Optional

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dm_parser import ParseResult, ancestors, parse_file  # noqa: E402


def iter_dm_files(root: str) -> Iterable[str]:
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if not d.startswith("."))
        for fn in sorted(filenames):
            if fn.endswith(".dm"):
                yield os.path.join(dirpath, fn)


CACHE_DIR = os.environ.get("DM_PARSER_CACHE", os.path.join(os.path.expanduser("~"), ".cache", "dm_parser"))


def _fingerprint(root: str) -> str:
    """Hash of parser version + every .dm path/mtime/size under root (cheap: stat only)."""
    import hashlib
    h = hashlib.sha1()
    h.update(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dm_parser.py"), "rb").read())
    for path in iter_dm_files(root):
        st = os.stat(path)
        h.update(f"{path}:{st.st_mtime_ns}:{st.st_size}".encode())
    return h.hexdigest()


class Index:
    def __init__(self, root: str, keep_bodies: bool = True, use_cache: bool = True):
        import pickle
        self.root = root
        cache_path = None
        if use_cache:
            try:
                key = hashlib_sha1(os.path.abspath(root))
                cache_path = os.path.join(CACHE_DIR, key + ".pkl")
                fp = _fingerprint(root)
                if os.path.exists(cache_path):
                    with open(cache_path, "rb") as fh:
                        cached_fp, cached = pickle.load(fh)
                    if cached_fp == fp:
                        self.__dict__.update(cached.__dict__)
                        return
            except Exception:
                cache_path = None
        self.files: List[ParseResult] = []
        self.types: Dict[str, dict] = {}
        self.procs: Dict[str, List] = defaultdict(list)       # owner -> [ProcDef]
        self.vars: Dict[str, List] = defaultdict(list)        # owner -> [VarDef]
        self.overrides: Dict[str, List] = defaultdict(list)   # owner -> [VarOverride]
        self.defines: List = []
        self.macros: List = []
        self.children: Dict[str, set] = defaultdict(set)
        self.issues = 0
        self.failed: List[str] = []
        for path in iter_dm_files(root):
            try:
                res = parse_file(path)
            except Exception as exc:  # keep indexing even if one file breaks the parser
                self.issues += 1
                self.failed.append(f"{path}: {exc!r}")
                continue
            rel = os.path.relpath(path, root)
            res.file = rel
            for t in res.types:
                t.file = rel
                self.types.setdefault(t.path, {"path": t.path, "parent": t.parent,
                                               "file": rel, "line": t.line})
                if t.parent:
                    self.children[t.parent].add(t.path)
            for p in res.procs:
                p.file = rel
                self.procs[p.owner].append(p)
                if not keep_bodies:
                    p.body = []
            for v in res.vars:
                v.file = rel
                self.vars[v.owner].append(v)
            for o in res.overrides:
                o.file = rel
                self.overrides[o.owner].append(o)
            for d in res.defines:
                d.file = rel
                self.defines.append(d)
            for m in res.macros:
                m.file = rel
                self.macros.append(m)
            self.issues += len(res.issues)
            self.files.append(res)
        if cache_path:
            try:
                os.makedirs(CACHE_DIR, exist_ok=True)
                with open(cache_path, "wb") as fh:
                    pickle.dump((fp, self), fh, protocol=pickle.HIGHEST_PROTOCOL)
            except Exception:
                pass

    # -- queries -----------------------------------------------------------
    def all_procs(self) -> Iterable:
        for lst in self.procs.values():
            yield from lst

    def find_proc(self, name: str) -> List:
        return [p for p in self.all_procs() if p.name == name]

    def resolve(self, type_path: str, proc_name: str) -> List:
        """Definitions of proc_name reachable from type_path, most specific first."""
        chain = []
        for anc in ancestors(type_path):
            for p in self.procs.get(anc, []):
                if p.name == proc_name:
                    chain.append(p)
        for p in self.procs.get("", []):          # global procs
            if p.name == proc_name and not chain:
                chain.append(p)
        return chain

    def effective_vars(self, type_path: str) -> List[tuple]:
        """(owner, name, value, file, line) for vars visible on type_path, child-first."""
        seen = {}
        for anc in ancestors(type_path):
            for v in self.vars.get(anc, []):
                seen.setdefault(v.name, (anc, v.name, v.value, v.file, v.line, "declared"))
            for o in self.overrides.get(anc, []):
                seen.setdefault(o.name, (anc, o.name, o.value, o.file, o.line, "override"))
        return list(seen.values())

    def subtypes(self, type_path: str, direct: bool = False) -> List[str]:
        if direct:
            return sorted(self.children.get(type_path, set()))
        out = []
        prefix = type_path.rstrip("/") + "/"
        for path in self.types:
            if path.startswith(prefix):
                out.append(path)
        return sorted(out)


def hashlib_sha1(text: str) -> str:
    import hashlib
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


def _loc(obj) -> str:
    return f"{obj.file}:{obj.line}"


def cmd_summary(idx: Index, args) -> None:
    procs = list(idx.all_procs())
    verbs = [p for p in procs if p.is_verb]
    print(f"root:        {idx.root}")
    print(f"files:       {len(idx.files)}")
    print(f"types:       {len(idx.types)}")
    print(f"procs:       {len(procs) - len(verbs)}")
    print(f"verbs:       {len(verbs)}")
    print(f"vars:        {sum(len(v) for v in idx.vars.values())}")
    print(f"overrides:   {sum(len(v) for v in idx.overrides.values())}")
    print(f"defines:     {len(idx.defines)}")
    print(f"macro blocks:{len(idx.macros)}")
    print(f"parse issues:{idx.issues}")
    for f in idx.failed[:10]:
        print(f"  FAILED: {f}")
    print("\nMost common proc names (top 40):")
    for name, n in Counter(p.name for p in procs).most_common(40):
        print(f"  {n:6d}  {name}")
    subs = [m for m in idx.macros if m.name == "SUBSYSTEM_DEF"]
    if subs:
        print(f"\nSUBSYSTEM_DEF blocks: {len(subs)}")


def cmd_find_proc(idx: Index, args) -> None:
    hits = idx.find_proc(args.name)
    for p in sorted(hits, key=lambda p: (p.owner, p.file, p.line)):
        kind = "verb" if p.is_verb else "proc"
        print(f"{p.owner or '<global>'}/{kind}/{p.name}({p.args})  {_loc(p)}  [{len(p.body)} body lines]")
    print(f"-- {len(hits)} definition(s)")


def cmd_find_type(idx: Index, args) -> None:
    n = 0
    for path in sorted(idx.types):
        if path.startswith(args.prefix):
            t = idx.types[path]
            print(f"{path}  parent={t['parent']}  {t['file']}:{t['line']}")
            n += 1
    print(f"-- {n} type(s)")


def cmd_subtypes(idx: Index, args) -> None:
    out = idx.subtypes(args.type, direct=args.direct)
    for p in out:
        print(p)
    print(f"-- {len(out)} {'direct ' if args.direct else ''}subtype(s)")


def cmd_resolve(idx: Index, args) -> None:
    print(f"Inheritance chain for {args.type} (path prefix + built-in BYOND chain):")
    for anc in ancestors(args.type):
        mark = " <-" if idx.procs.get(anc) and any(p.name == args.proc for p in idx.procs[anc]) else ""
        print(f"  {anc}{mark}")
    chain = idx.resolve(args.type, args.proc)
    print(f"\nDefinitions of '{args.proc}' (most specific first):")
    for p in chain:
        print(f"  {p.owner or '<global>'}/proc/{p.name}({p.args})  {_loc(p)}")
    if not chain:
        print("  (none found; it may come from a built-in DM proc or a parent type not in this tree)")
    if args.show and chain:
        p = chain[0]
        print(f"\n--- body of {p.owner}/{p.name} ---")
        print("\n".join(p.body))


def cmd_vars(idx: Index, args) -> None:
    rows = idx.effective_vars(args.type)
    for owner, name, value, f, line, kind in sorted(rows, key=lambda r: (r[1])):
        print(f"{name:28s} = {value or '<none>':30s} [{kind} on {owner} at {f}:{line}]")
    print(f"-- {len(rows)} var(s)")


def cmd_grep_body(idx: Index, args) -> None:
    pat = re.compile(args.pattern)
    hits = 0
    for p in idx.all_procs():
        if args.proc and p.name != args.proc:
            continue
        for i, line in enumerate(p.body):
            if pat.search(line):
                hits += 1
                print(f"{p.owner or '<global>'}/{p.name}  {p.file}:{p.line + i + 1}: {line.strip()}")
                if hits >= args.limit:
                    print(f"-- stopped at limit {args.limit}")
                    return
    print(f"-- {hits} match(es)")


def cmd_defines(idx: Index, args) -> None:
    n = 0
    for d in sorted(idx.defines, key=lambda d: d.name):
        if d.name.startswith(args.prefix):
            sig = f"({d.args})" if d.args else ""
            print(f"{d.name}{sig} {d.value}   [{d.file}:{d.line}]")
            n += 1
    print(f"-- {n} define(s)")


def cmd_macros(idx: Index, args) -> None:
    n = 0
    for m in idx.macros:
        if m.name.startswith(args.name):
            procs = ", ".join(m.procs) if m.procs else "-"
            vars_ = ", ".join(f"{k}={v}" for k, v in list(m.vars.items())[:6]) or "-"
            print(f"{m.name}({m.args})  {m.file}:{m.line}\n    vars: {vars_}\n    procs: {procs}")
            n += 1
    print(f"-- {n} macro block(s)")


def cmd_json(idx: Index, args) -> None:
    data = {
        "root": idx.root,
        "files": [r.to_dict(bodies=not args.no_bodies) for r in idx.files],
    }
    with open(args.output, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=1)
    print(f"wrote {args.output}")


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--no-cache", dest="no_cache", action="store_true",
                    help="ignore the on-disk index cache (~/.cache/dm_parser or $DM_PARSER_CACHE)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def add(name, fn, *extra):
        p = sub.add_parser(name)
        p.add_argument("root", help="directory with .dm files")
        for args_, kwargs in extra:
            p.add_argument(*args_, **kwargs)
        p.set_defaults(fn=fn)
        return p

    add("summary", cmd_summary)
    add("find-proc", cmd_find_proc, (["name"], {}))
    add("find-type", cmd_find_type, (["prefix"], {}))
    add("subtypes", cmd_subtypes, (["type"], {}), (["--direct"], {"action": "store_true"}))
    add("resolve", cmd_resolve, (["type"], {}), (["proc"], {}),
        (["--show"], {"action": "store_true", "help": "print body of the most specific definition"}))
    add("vars", cmd_vars, (["type"], {}))
    add("grep-body", cmd_grep_body, (["pattern"], {}),
        (["--proc"], {"default": "", "help": "restrict to this proc name"}),
        (["--limit"], {"type": int, "default": 100}))
    add("defines", cmd_defines, (["prefix"], {}))
    add("macros", cmd_macros, (["name"], {}))
    add("json", cmd_json, (["-o", "--output"], {"required": True}),
        (["--no-bodies"], {"action": "store_true"}))
    return ap


def main(argv: Optional[List[str]] = None) -> int:
    ns = build_parser().parse_args(argv)
    if not os.path.isdir(ns.root):
        print(f"error: {ns.root} is not a directory", file=sys.stderr)
        return 2
    keep = ns.cmd != "summary"
    idx = Index(ns.root, keep_bodies=True, use_cache=not getattr(ns, "no_cache", False))
    ns.fn(idx, ns)
    return 0


if __name__ == "__main__":
    sys.exit(main())
