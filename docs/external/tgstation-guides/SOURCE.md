# /tg/station guides (mirrored copy)

- Upstream: https://github.com/tgstation/tgstation (commit 56281fc52251a2db221f25a70bf87d1e6ce3dd9b, branch master)
- License: GNU Affero General Public License v3 (see LICENSE in this folder). These files are
  copied unchanged from the upstream repository, so the same license applies to them.
- Files:
  - `CONTRIBUTING.md` — contribution workflow (from `.github/`)
  - `guides/STANDARDS.md` — code standards (OOP, PROC_REF, signals, process/delta-time, DM quirks, SQL)
  - `guides/STYLE.md` — style guide (tabs, operators, naming, early returns, macros)
  - `guides/ATOMIZATION.md`, `HARDDELETES.md`, `TICK_ORDER.md`, `MC_tab.md`, `EZDB.md`, `AUTODOC.md`, `CI.md`, `VISUALS.md`, `ISSUE_MANAGER.md`, `POLICYCONFIG.md`, `RUNNING_A_SERVER.md`, `DOWNLOADING.md`, `MAPS_AND_AWAY_MISSIONS.md`
  - `tgui/README.md` and `tgui/*.md` — TGUI architecture, tutorial, migration notes (v3 -> v4), state usage, custom HTML popups

Read `STANDARDS.md` and `STYLE.md` before writing code for /tg/station. Where they and an older
guide disagree, these files (current master) win.
