#!/usr/bin/env python3
"""
mine_ss13.py - mine an SS13 codebase for its real APIs and idioms.

It reads the source tree given as <root> (the directory that contains code/) and writes
Markdown reports into docs/generated/. Every number and example is produced by the
code itself, so re-running it after an upstream update refreshes the library.

  python3 tools/fetch_ss13.py tgstation/tgstation            # once
  python3 tools/mine_ss13.py ~/.cache/ss13/tgstation__tgstation__master --name tgstation

Outputs (name = value of --name, default "tgstation"):
  docs/generated/<name>-subsystems.md   every SUBSYSTEM_DEF with its vars
  docs/generated/<name>-signals.md      COMSIG_* defines with usage counts
  docs/generated/<name>-core-procs.md   signatures + real examples for core interaction procs
  docs/generated/<name>-idioms.md       frequency of macros, helpers and legacy/modern forms
  docs/generated/<name>-examples.md     real code snippets for common tasks (tgstation only:
                                        the CURATED list is tied to tgstation file/line positions)
"""

import argparse
import os
import re
import subprocess
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "parser"))
from analyze import Index, iter_dm_files  # noqa: E402

DEFAULT_OUT = os.path.join(HERE, "..", "docs", "generated")

CORE_PROCS = [
    "Initialize", "Destroy", "Entered", "Exited", "Crossed", "Uncrossed", "Bumped", "Bump",
    "attack_hand", "attack_paw", "attack_ai", "attackby", "attack_self", "attack",
    "examine", "ex_act", "emp_act", "blob_act", "bullet_act", "Topic",
    "ui_interact", "ui_data", "ui_static_data", "ui_act", "ui_state", "ui_status",
    "process", "Life", "death", "setup", "Click", "MouseDrop",
]

# Curated examples: (title, file relative to code/, line inside the proc, note).
# Each entry is looked up by file+line, so it always points at the real proc that
# contains that line. Re-check the lines when the upstream tree changes.
CURATED = [
    ("Initialize an atom or machine (parent first, then register)",
     "game/machinery/_machinery.dm", 174, "Parent Initialize first, then register with the subsystem."),
    ("Destroy: undo registrations and return the parent result",
     "game/machinery/_machinery.dm", 225, "Unregister, clean up, end with return ..()."),
    ("attack_hand override (return TRUE only when the event is handled)",
     "game/machinery/doors/airlock.dm", 883, "Call parent first; if it handled the event, return."),
    ("attackby override (parent first, then type check)",
     "game/objects/items/puzzle_pieces.dm", 377, "attackby receives the item as attacking_item."),
    ("attack_self on an item (signal, then default behavior)",
     "_onclick/item_attack.dm", 90, "COMSIG_ITEM_ATTACK_SELF can cancel the default chain."),
    ("examine: append to the returned list",
     "modules/power/apc/apc_main.dm", 344, "Parent first, then `. +=` messages with span_* helpers."),
    ("Component: register signals with the parent",
     "datums/components/acid.dm", 94, "RegisterWithParent is the hook for signal registration."),
    ("Component: signal handler (SIGNAL_HANDLER, appends to examine list)",
     "datums/components/acid.dm", 214, "The handler must not sleep."),
    ("Attach a component in Initialize",
     "game/objects/items/binoculars.dm", 15, "AddComponent passes extra arguments to the component."),
    ("TGUI: open the window (ui_interact)",
     "game/machinery/PDApainter.dm", 249, "SStgui.try_update_ui reuses an open window."),
    ("TGUI: data for the window (ui_data)",
     "game/machinery/PDApainter.dm", 255, "Return a list; keys are read by the front end."),
    ("TGUI: handle an action from the window (ui_act)",
     "game/machinery/bank_machine.dm", 109, "Return TRUE when the action was handled."),
    ("Timer with a callback (addtimer + CALLBACK + PROC_REF)",
     "game/atom/atom_act.dm", 149, "CALLBACK holds the proc reference and its arguments."),
    ("Resumable subsystem fire() with CHECK_TICK-style yielding",
     "controllers/subsystem/ambience.dm", 14, "Stores the unprocessed work in currentrun and resumes next tick."),
    ("Lazy list add (LAZYADD creates the list only when needed)",
     "__HELPERS/hearted.dm", 91, "Shows LAZYADD on a list that may be null."),
    ("Trait add on a datum",
     "game/machinery/civilian_bounty/bounty_cube.dm", 38, "ADD_TRAIT(target, TRAIT_X, source)."),
    ("Safe cleanup of a list in Destroy",
     "__HELPERS/heap.dm", 13, "qdel each element, clear the reference, return ..()."),
    ("Yield during a long loop (CHECK_TICK)",
     "__HELPERS/game.dm", 333, "CHECK_TICK after each expensive step."),
    ("Deferred deletion and timed effect",
     "__HELPERS/fade_into_nothing.dm", 2, "QDEL_IN schedules deletion; addtimer schedules the fade."),
    ("Run a proc asynchronously (INVOKE_ASYNC on an event control)",
     "__HELPERS/events.dm", 75, "INVOKE_ASYNC starts the proc without blocking the caller."),
]


def read_text(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return ""


def md_table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(c).replace("|", "\\|") for c in r) + " |")
    return "\n".join(out)


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text.rstrip() + "\n")
    print(f"wrote {os.path.relpath(path)} ({len(text)} chars)")


def source_info(root):
    """Commit info written by fetch_ss13.py (SOURCE.txt), or git HEAD, or 'unknown'."""
    p = os.path.join(root, "SOURCE.txt")
    if os.path.exists(p):
        return " ".join(line.split(": ", 1)[1].strip() for line in read_text(p).splitlines()
                        if line.startswith(("repo:", "ref:", "sha:")))
    try:
        return "git " + subprocess.run(["git", "-C", root, "rev-parse", "HEAD"], capture_output=True,
                                       text=True, timeout=10).stdout.strip()
    except Exception:
        return "unknown"


# ---------------------------------------------------------------------------

def mine_subsystems(idx, name, out_dir, header):
    rows = []
    for m in idx.macros:
        if not m.name.endswith("SUBSYSTEM_DEF"):
            continue
        v = m.vars
        rows.append([f"SS{m.args}", m.name, v.get("name", "-"), v.get("ss_flags", v.get("flags", "-")),
                     v.get("wait", "-"), v.get("priority", "-"), v.get("init_order", "-"),
                     f"{m.file}:{m.line}"])
    rows.sort(key=lambda r: r[0].lower())
    text = header + f"# {name}: subsystems\n\n" \
        f"Every `SUBSYSTEM_DEF` found ({len(rows)}). Values are the raw right-hand sides.\n" \
        "Subsystems are globals named `SS<name>`. Declare your own with `SUBSYSTEM_DEF(myname)`.\n\n" \
        + md_table(["global", "macro", "name", "ss_flags", "wait", "priority", "init_order", "defined at"], rows)
    write(os.path.join(out_dir, f"{name}-subsystems.md"), text)


def mine_signals(root, name, out_dir, header):
    define_re = re.compile(r'^#define\s+(COMSIG_[A-Z0-9_]+)\s+"?([^"\s]*)"?', re.M)
    defines = {}
    usage = Counter()
    register = Counter()
    send = Counter()
    for path in iter_dm_files(root):
        txt = read_text(path)
        rel = os.path.relpath(path, root)
        for m in define_re.finditer(txt):
            defines.setdefault(m.group(1), (m.group(2), rel))
        for m in re.finditer(r"\bCOMSIG_[A-Z0-9_]+\b", txt):
            usage[m.group(0)] += 1
        for m in re.finditer(r"RegisterSignals?\([^;]*?(COMSIG_[A-Z0-9_]+)", txt):
            register[m.group(1)] += 1
        for m in re.finditer(r"SEND_SIGNAL\(\s*\w+\s*,\s*(COMSIG_[A-Z0-9_]+)", txt):
            send[m.group(1)] += 1
    rows = []
    for sig in sorted(defines):
        val, rel = defines[sig]
        rows.append([sig, val, rel, send.get(sig, 0), register.get(sig, 0), usage.get(sig, 0)])
    text = header + f"# {name}: signals (COMSIG_*)\n\n" \
        f"{len(rows)} signal defines. `sent` = SEND_SIGNAL call sites, `registered` = RegisterSignal call sites, " \
        "`refs` = all references.\n\n" \
        "Pattern: `RegisterSignal(src, COMSIG_X, PROC_REF(handler))` then `SEND_SIGNAL(src, COMSIG_X, ...)`. " \
        "Signals returning `COMPONENT_CANCEL_ATTACK_CHAIN` (and similar) stop the default behavior.\n\n" \
        + md_table(["signal", "value", "defined in", "sent", "registered", "refs"], rows)
    write(os.path.join(out_dir, f"{name}-signals.md"), text)


CANONICAL_OWNERS = {
    "/datum", "/atom", "/atom/movable", "/obj", "/obj/item", "/obj/item/clothing", "/obj/machinery",
    "/obj/structure", "/mob", "/mob/living", "/mob/living/carbon", "/mob/living/carbon/human",
    "/turf", "/turf/open", "/turf/closed", "/area", "/client", "/datum/component", "/datum/reagent",
    "/datum/action", "/datum/status_effect", "/datum/antagonist", "/datum/controller/subsystem",
}


def _is_canonical(owner):
    """Prefer examples defined on the main base types (exact match, one-off types excluded)."""
    return owner in CANONICAL_OWNERS


def mine_core_procs(idx, name, out_dir, header):
    sections = [header, f"# {name}: core interaction procs\n",
                "Signatures as declared in the source, grouped by proc name. Examples are real bodies from "
                "the codebase (first few short implementations, sorted by path). Use them as templates; "
                "always call the parent with `..()` in the same signature.\n"]
    for proc in CORE_PROCS:
        defs = [p for p in idx.all_procs() if p.name == proc and not p.is_verb]
        if not defs:
            continue
        sigs = Counter(f"{p.owner or '<global>'}/proc/{p.name}({p.args})" for p in defs)
        sections.append(f"## `{proc}` ({len(defs)} definitions)\n")
        sections.append("Most common signatures:\n")
        for sig, n in sigs.most_common(4):
            sections.append(f"- `{sig}` x{n}")
        examples = [p for p in sorted(defs, key=lambda p: (p.file, p.line))
                    if 4 <= len(p.body) <= 12 and _is_canonical(p.owner)]
        for p in examples[:2]:
            sections.append(f"\nExample from `{p.file}:{p.line}` (`{p.owner}`):\n")
            sections.append("```dm\n" + f"{p.owner}/proc/{p.name}({p.args})\n" +
                            "\n".join("\t" + b for b in p.body) + "\n```\n")
    write(os.path.join(out_dir, f"{name}-core-procs.md"), "\n".join(sections))


def mine_idioms(root, idx, name, out_dir, header):
    counts = Counter()
    patterns = {
        "PROC_REF(...) (modern proc reference)": r"PROC_REF\(",
        "legacy .proc/ reference": r"\.proc/",
        "legacy .verb/ reference": r"\.verb/",
        "to_chat(...)": r"\bto_chat\(",
        "span_* helpers": r"\bspan_\w+\(",
        "SEND_SIGNAL(...)": r"SEND_SIGNAL\(",
        "RegisterSignal(...)": r"RegisterSignal\(",
        "AddComponent(...)": r"AddComponent\(",
        "addtimer(...)": r"addtimer\(",
        "INVOKE_ASYNC(...)": r"INVOKE_ASYNC\(",
        "LAZYADD/LAZYREMOVE": r"LAZY(ADD|REMOVE)\w*\(",
        "ADD_TRAIT/REMOVE_TRAIT": r"(ADD|REMOVE)_TRAIT\(",
        "qdel(...)": r"\bqdel\(",
        "QDEL_NULL(...)": r"QDEL_NULL\(",
        "CHECK_TICK": r"CHECK_TICK",
        "stack_trace(...)": r"\bstack_trace\(",
        "CRASH(...)": r"\bCRASH\(",
        "GLOB. globals": r"\bGLOB\.",
        "SS subsystem access (SSname.)": r"\bSS[a-z_]+\.",
        "src. prefix": r"\bsrc\.",
        "'in world' loops": r"in world\)",
        "istype(...)": r"\bistype\(",
        "type path in string (\"/obj/...\")": r'"/(obj|mob|turf|area|datum)/',
        "list() literal": r"\blist\(",
        "tab-indented lines": r"^\t",
        "space-indented lines": r"^ {2,}\S",
        "set waitfor = FALSE": r"set waitfor\s*=\s*FALSE",
        "return ..() / . = ..() super call": r"\.\s*=\s*\.\.\(\)|return \.\.\(\)",
        "Invoke Topic href_list": r"href_list\[",
        "tgui ui_act": r"ui_act\(",
    }
    compiled = {k: re.compile(v, re.M) for k, v in patterns.items()}
    files = list(iter_dm_files(root))
    for path in files:
        txt = read_text(path)
        for k, rx in compiled.items():
            counts[k] += len(rx.findall(txt))
    globs = Counter()
    ss = Counter()
    for path in files:
        txt = read_text(path)
        globs.update(re.findall(r"\bGLOB\.([a-zA-Z_]+)", txt))
        ss.update(re.findall(r"\b(SS[a-zA-Z_]+)\.", txt))
    rows = [[k, counts[k]] for k in patterns]
    text = header + f"# {name}: idioms and frequency\n\n" \
        f"Counts across {len(files)} `.dm` files. Use the most frequent modern forms; treat "\
        "legacy forms as things to avoid writing in new code.\n\n" \
        + md_table(["pattern", "occurrences"], rows) \
        + "\n\n## Most used GLOB lists\n\n" + md_table(["GLOB member", "uses"], globs.most_common(40)) \
        + "\n\n## Most used subsystems\n\n" + md_table(["subsystem", "uses"], ss.most_common(30))
    write(os.path.join(out_dir, f"{name}-idioms.md"), text)


def _enclosing_proc(idx, rel_file, line):
    """Return the proc whose definition spans `line` in `rel_file`, or None."""
    for p in idx.all_procs():
        if p.file == rel_file and p.line <= line <= max(p.end_line, p.line):
            return p
    return None


MAX_EXAMPLE_LINES = 40


def mine_examples(idx, name, out_dir, header):
    sections = [header, f"# {name}: curated examples\n",
                "Each snippet is a real proc from the codebase, located by file and line "
                "(see the list in `tools/mine_ss13.py`, `CURATED`). Read the file for full context. "
                "Long procs are cut after "
                f"{MAX_EXAMPLE_LINES} lines.\n"]
    missing = []
    for title, rel_file, line, note in CURATED:
        p = _enclosing_proc(idx, rel_file, line)
        sections.append(f"## {title}\n")
        if p is None:
            missing.append(f"{rel_file}:{line}")
            sections.append(f"_Not found at `{rel_file}:{line}` in this tree._\n")
            continue
        body = p.body[:MAX_EXAMPLE_LINES]
        sections.append(f"From `{p.file}:{p.line}` — `{p.owner}/proc/{p.name}({p.args})`. {note}\n")
        sections.append("```dm\n" + "\n".join(body) + "\n```\n")
        if len(p.body) > MAX_EXAMPLE_LINES:
            sections.append(f"_(cut: {len(p.body) - MAX_EXAMPLE_LINES} more lines in the file)_\n")
    found = len(CURATED) - len(missing)
    out_path = os.path.join(out_dir, f"{name}-examples.md")
    if found == 0:
        # CURATED is tied to tgstation file/line positions; another codebase gets no examples file
        # rather than a file full of "not found" sections.
        print(f"note: no curated examples match this codebase; {name}-examples.md not written",
              file=sys.stderr)
        return
    write(out_path, "\n".join(sections))
    if missing:
        print(f"warning: curated examples not found: {', '.join(missing)}", file=sys.stderr)


# ---------------------------------------------------------------------------

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("root", help="codebase root (the directory that contains code/)")
    ap.add_argument("--name", default="tgstation", help="prefix for output files")
    ap.add_argument("--out", default=DEFAULT_OUT, help="output directory")
    ns = ap.parse_args(argv)

    if not os.path.isdir(ns.root):
        sys.exit(f"error: {ns.root} is not a directory (run tools/fetch_ss13.py first, or check the path)")
    code_dir = os.path.join(ns.root, "code") if os.path.isdir(os.path.join(ns.root, "code")) else ns.root
    if not any(f.endswith(".dm") for _, _, fs in os.walk(code_dir) for f in fs):
        sys.exit(f"error: no .dm files under {code_dir}; refusing to overwrite reports with empty ones")
    idx = Index(code_dir, keep_bodies=True)
    header = (f"<!-- Generated by tools/mine_ss13.py from {ns.name} @ {source_info(ns.root)}. "
              "Do not edit by hand; re-run the script. -->\n\n")
    mine_subsystems(idx, ns.name, ns.out, header)
    mine_signals(code_dir, ns.name, ns.out, header)
    mine_core_procs(idx, ns.name, ns.out, header)
    mine_idioms(code_dir, idx, ns.name, ns.out, header)
    # CURATED entries are file/line positions in tgstation only. Other codebases have different
    # lines, so the examples report is produced only for tgstation (checked via SOURCE.txt).
    if "tgstation/tgstation" in header:
        mine_examples(idx, ns.name, ns.out, header)
    else:
        print(f"note: {ns.name}-examples.md skipped: CURATED is tied to tgstation/tgstation", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
