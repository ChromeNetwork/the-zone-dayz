"""Expansion settings for THE ZONE.

Expansion writes its own settings files (with an internal m_Version) the first time the server boots,
into mpmissions/dayzOffline.chernarusplus/expansion/settings/. We don't guess those files. Instead:
  - `build` writes ready-to-paste snippets to build/expansion-snippets/
  - after first boot, `python tools/expansion.py merge <mission folder>` merges our values into the
    generated files, cloning Expansion's own entries as templates so any fields we don't know survive.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
if __package__ in (None, ""):
    sys.path.insert(0, str(ROOT))
from tools.build_mission import PATCHES, _read_json, _write_json  # noqa: E402


def _config() -> dict:
    return _read_json(PATCHES / "expansion.json")


def _pos3(key: str) -> list[float]:
    loc = _read_json(PATCHES / "locations.json")[key]
    return [float(loc["x"]), float(loc.get("y", 0.0)), float(loc["z"])]


def safezone_entries() -> list[dict]:
    return [{"Center": _pos3(z["at"]), "Radius": float(z["radius"])} for z in _config()["safezones"]]


def patrol_entries() -> list[dict]:
    out = []
    for p in _config()["patrols"]:
        pos = _pos3(p["at"]) if "at" in p else [float(v) for v in p["pos"]]
        out.append({
            "Name": p["name"],
            "Faction": p["faction"],
            "Loadout": p["loadout"],
            "NumberOfAI": p["count"],
            "Behaviour": p["behaviour"],
            "Waypoints": [pos],
            "CanSpawnInContaminatedArea": 1,   # Monolith stands inside radiation zones
        })
    return out


def write_snippets(out_root: pathlib.Path) -> None:
    d = pathlib.Path(out_root) / "expansion-snippets"
    d.mkdir(parents=True, exist_ok=True)
    _write_json(d / "SafeZoneSettings.CircleZones.json", {"CircleZones": safezone_entries()})
    _write_json(d / "AIPatrolSettings.Patrols.json", {"Patrols": patrol_entries()})


# Fields forced on our patrols so nothing odd is inherited from the cloned template
# (e.g. ObjectClassName from a heli-crash patrol would make waypoints relative to wrecks).
FORCED_PATROL_FIELDS = {
    "ObjectClassName": "",
    "Chance": 1.0,
    "Persist": 0,
    "RespawnTime": -2,                  # use the global RespawnTime at the top of the file
    "UseRandomWaypointAsStartPoint": 0,
    "Units": [],
}
OUR_ZONE_MATCH_M = 100  # existing circles this close to our centres are replaced by ours


def _merge_safezones(sz_path: pathlib.Path) -> None:
    sz = _read_json(sz_path)
    ours = safezone_entries()
    centres = [(z["Center"][0], z["Center"][2]) for z in ours]

    def is_ours(c: dict) -> bool:
        x, z = c["Center"][0], c["Center"][2]
        return any(((x - cx) ** 2 + (z - cz) ** 2) ** 0.5 < OUR_ZONE_MATCH_M for cx, cz in centres)

    sz["Enabled"] = 1
    sz["CircleZones"] = [c for c in sz.get("CircleZones", []) if not is_ours(c)] + ours
    _write_json(sz_path, sz)


def _merge_patrols(ai_path: pathlib.Path) -> None:
    ai = _read_json(ai_path)
    ours = patrol_entries()
    our_names = {p["Name"] for p in ours}
    existing = [p for p in ai.get("Patrols", []) if p.get("Name") not in our_names]
    positional = [p for p in existing if not p.get("ObjectClassName")]
    template = (positional or existing or [{}])[0]
    merged = []
    for p in ours:
        entry = json.loads(json.dumps(template))
        entry.update(FORCED_PATROL_FIELDS)
        entry.update(p)
        merged.append(entry)
    ai["Patrols"] = existing + merged
    _write_json(ai_path, ai)


def merge(mission: pathlib.Path) -> None:
    settings = pathlib.Path(mission) / "expansion" / "settings"
    sz_path, ai_path = settings / "SafeZoneSettings.json", settings / "AIPatrolSettings.json"
    if not sz_path.is_file():
        raise FileNotFoundError(f"{sz_path} not found. Start the server once (first boot) so Expansion "
                                "creates its settings, stop it, then run merge again.")
    _merge_safezones(sz_path)
    if not ai_path.is_file():
        raise FileNotFoundError(f"{ai_path} not found (safe zones were merged). Is @DayZ-Expansion-AI loaded? "
                                "Do a first boot with it, then run merge again.")
    _merge_patrols(ai_path)


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] != "merge":
        sys.exit("usage: python tools/expansion.py merge <path to mpmissions/dayzOffline.chernarusplus>")
    merge(pathlib.Path(sys.argv[2]))
    print("Merged THE ZONE safe zones and AI patrols into Expansion settings.")
