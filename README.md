# THE ZONE: DayZ Server Project

A STALKER-style PvE server on Chernarus for DayZ 1.30 (PC). It has radiation hot zones, anomalies and artifacts,
bandit and Monolith AI, and Expansion traders at The Bar (Green Mountain) and Rostok (Kumyrna).

**Start here:** `docs/owner-checklist.md`

## Build
```bash
python tools/build_mission.py
```
```bash
python -m pytest
```
`build/` is the server package: `serverDZ.cfg`, `start.bat`, `mpmissions/` and `expansion-snippets/`.

## How it's organised
| Path | What |
|---|---|
| `vanilla/` | Bohemia's official 1.30 Chernarus mission. **Never edit it.** See `vanilla/SOURCE.md` |
| `patches/` | Our changes as data: `locations.json` (every coordinate), `zones.json`, `types.json` (loot), `messages.xml`, `expansion.json` |
| `config/` | `serverDZ.cfg` and `mods.json` (load order and Workshop IDs) |
| `tools/` | `build_mission.py`, `validate.py`, `make_launch.py`, `expansion.py` (merges into Expansion settings after first boot) |
| `tests/` | Checks for every change (pytest) |
| `docs/` | Design, plan, rules, Discord layout, Expansion setup, owner checklist |

To tweak the server, edit the files in `patches/` or `config/`, then rebuild.
