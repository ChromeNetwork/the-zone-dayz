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
`build/` is the server package: `serverDZ.cfg`, `start.bat`, `install_mods.bat`, `mpmissions/` and `expansion-snippets/`.

**Hosting on your own PC:** install [SteamCMD](https://developer.valvesoftware.com/wiki/SteamCMD) to `C:\steamcmd`, then run `build/install_mods.bat`. It installs or updates the DayZ server (app 223350) in `C:\DayZServer`, downloads every mod that's on and has a Workshop ID, copies each one in as `@Name`, and copies their `.bikey` files into `keys\`. It needs a Steam account that owns DayZ, because anonymous login can't download DayZ mods. SteamCMD asks for your password itself, and the script never saves it. Forward UDP ports 2302–2305 on your router.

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
