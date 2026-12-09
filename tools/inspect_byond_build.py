#!/usr/bin/env python3
"""Разбор официального архива BYOND (zip) без запуска программ.

Что делает (только stdlib, Linux/macOS/Windows):
  1. Распаковывает архив в каталог (по умолчанию /tmp/byond_build/<имя_архива>).
  2. Печатает sha256, размер, список файлов.
  3. Читает версию из ресурсов PE (FileVersion / ProductVersion) у всех .exe и .dll.
  4. Берёт имена из справки help/ref/contents.html и, если задан --docs, показывает,
     какие имена не упомянуты ни в одном .md файле каталога документации.
  5. Считает экспорты класса компилятора DungBuilder в byondcore.dll.

Чего НЕ делает: не запускает dm.exe и другие программы, не декомпилирует, не проверяет
поведение. Это разбор артефактов, а не проверка компилятора.

Пример:
  python3 tools/inspect_byond_build.py ~/Downloads/516.1689_byond.zip --docs docs
"""
from __future__ import annotations

import argparse
import hashlib
import html
import os
import re
import sys
import zipfile
from pathlib import Path


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def pe_versions(path: Path) -> dict[str, str]:
    """Ищет строки версии в UTF-16LE рядом с ключами VS_VERSION_INFO (без pefile)."""
    data = path.read_bytes()
    out: dict[str, str] = {}
    for key in ("FileVersion", "ProductVersion", "ProductName", "FileDescription"):
        pat = re.escape(key.encode("utf-16-le"))
        m = re.search(pat + rb"\x00\x00(?:\x00\x00)?((?:[\x20-\x7e]\x00){1,120})\x00\x00", data)
        if m:
            try:
                out[key] = m.group(1).decode("utf-16-le")
            except UnicodeDecodeError:
                pass
    return out


def contents_names(ref_html: Path) -> set[str]:
    raw = ref_html.read_text(encoding="utf-8", errors="replace")
    return set(re.findall(r">\s*([A-Za-z_][A-Za-z0-9_]{2,})\s*<", raw))


def docs_text(docs: Path) -> str:
    return "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in docs.glob("*.md"))


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("zip", type=Path, help="архив сборки BYOND (например 516.1689_byond.zip)")
    ap.add_argument("--out", type=Path, default=None, help="каталог для распаковки")
    ap.add_argument("--docs", type=Path, default=None, help="каталог docs/ для сверки имён из справки")
    args = ap.parse_args(argv)

    if not args.zip.is_file():
        print(f"нет файла: {args.zip}", file=sys.stderr)
        return 2
    out = args.out or Path("/tmp/byond_build") / args.zip.stem
    out.mkdir(parents=True, exist_ok=True)

    print(f"архив:   {args.zip}")
    print(f"размер:  {args.zip.stat().st_size} байт")
    print(f"sha256:  {sha256(args.zip)}")

    with zipfile.ZipFile(args.zip) as zf:
        names = zf.namelist()
        zf.extractall(out)
    print(f"файлов:  {len(names)} (распаковано в {out})")

    print("\n== версии PE ==")
    for p in sorted(out.rglob("*")):
        if p.suffix.lower() in (".exe", ".dll"):
            v = pe_versions(p)
            rel = p.relative_to(out)
            print(f"  {rel}: {v.get('FileVersion', '?')} | {v.get('ProductVersion', '?')} | {v.get('ProductName', '?')}")

    ref = next(out.rglob("help/ref/contents.html"), None)
    if ref is not None:
        names_ref = contents_names(ref)
        print(f"\n== справка: имён в contents.html = {len(names_ref)}")
        if args.docs and args.docs.is_dir():
            text = docs_text(args.docs)
            missing = sorted(n for n in names_ref
                             if not re.search(r"(?<![A-Za-z0-9_])" + re.escape(n) + r"(?![A-Za-z0-9_])", text))
            print(f"   не упомянуты в {args.docs}/*.md: {len(missing)}")
            if missing:
                print("   " + " ".join(missing))
    else:
        print("\n== справка: help/ref/contents.html не найден")

    core = next(out.rglob("byondcore.dll"), None)
    if core is not None:
        blob = core.read_bytes()
        exports = len(set(re.findall(rb"\?[A-Za-z0-9_@]*DungBuilder@@[A-Za-z0-9_@?$]*", blob)))
        print(f"\n== byondcore.dll: символов DungBuilder@@ = {exports} (класс компилятора)")

    print("\nПримечание: это разбор артефактов. Поведение компилятора проверяется только запуском")
    print("на той же платформе (dm.exe нужен Windows или Wine).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
