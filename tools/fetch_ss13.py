#!/usr/bin/env python3
"""
fetch_ss13.py - download a BYOND/SS13 codebase from GitHub into a local cache.

Only the GitHub codeload host is needed (no git, no API token).

  python3 tools/fetch_ss13.py tgstation/tgstation            # default branch (master)
  python3 tools/fetch_ss13.py tgstation/tgstation --ref master
  python3 tools/fetch_ss13.py BeeStation/BeeStation-Hornet --dest /tmp/bee

Prints the directory that contains the extracted source (the directory with `code/`).
The default cache is ~/.cache/ss13/ (outside the repository, so nothing large is committed).
"""

import argparse
import os
import sys
import tarfile
import urllib.request

CACHE = os.path.join(os.path.expanduser("~"), ".cache", "ss13")


def fetch(repo: str, ref: str, dest: str) -> str:
    owner, _, name = repo.partition("/")
    if not owner or not name:
        raise SystemExit("repo must look like owner/name")
    os.makedirs(dest, exist_ok=True)
    out_dir = os.path.join(dest, f"{owner}__{name}__{ref.replace('/', '_')}")
    if os.path.isdir(out_dir) and os.path.isdir(os.path.join(out_dir, "code")):
        return out_dir
    url = f"https://codeload.github.com/{owner}/{name}/tar.gz/refs/heads/{ref}"
    tmp = out_dir + ".tar.gz"
    with urllib.request.urlopen(url, timeout=300) as resp, open(tmp, "wb") as fh:
        while True:
            chunk = resp.read(1 << 20)
            if not chunk:
                break
            fh.write(chunk)
    os.makedirs(out_dir, exist_ok=True)
    with tarfile.open(tmp, "r:gz") as tf:
        for member in tf.getmembers():
            # strip the top-level "<name>-<ref>/" directory
            parts = member.name.split("/", 1)
            if len(parts) < 2 or not parts[1]:
                continue
            member.name = parts[1]
            if member.issym() or member.islnk():
                continue
            tf.extract(member, out_dir, filter="data") if sys.version_info >= (3, 12) else tf.extract(member, out_dir)
    os.remove(tmp)
    sha = _commit_sha(owner, name, ref)
    with open(os.path.join(out_dir, "SOURCE.txt"), "w", encoding="utf-8") as fh:
        fh.write(f"repo: {owner}/{name}\nref: {ref}\nsha: {sha}\n")
    return out_dir


def _commit_sha(owner: str, name: str, ref: str) -> str:
    """Commit SHA of the branch head via the GitHub API (public, no token needed)."""
    import json
    try:
        req = urllib.request.Request(f"https://api.github.com/repos/{owner}/{name}/commits/{ref}",
                                     headers={"Accept": "application/vnd.github+json"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.load(resp)["sha"]
    except Exception:
        return "unknown"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repo", help="GitHub repo, e.g. tgstation/tgstation")
    ap.add_argument("--ref", default="master", help="branch name (default: master)")
    ap.add_argument("--dest", default=CACHE, help=f"cache directory (default: {CACHE})")
    ns = ap.parse_args(argv)
    print(fetch(ns.repo, ns.ref, ns.dest))
    return 0


if __name__ == "__main__":
    sys.exit(main())
