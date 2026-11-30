"""Build the server package: vanilla mission + our patches -> build/."""
import json
import math
import pathlib
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
VANILLA = ROOT / "vanilla" / "dayzOffline.chernarusplus"
PATCHES = ROOT / "patches"
DEFAULT_OUT = ROOT / "build"

if __package__ in (None, ""):
    sys.path.insert(0, str(ROOT))
from tools.validate import validate_tree  # noqa: E402


def load_locations() -> dict[str, tuple[float, float]]:
    data = json.loads((PATCHES / "locations.json").read_text(encoding="utf-8"))
    return {k: (v["x"], v["z"]) for k, v in data.items()}


def dist2d(a: tuple, b: tuple) -> float:
    return math.hypot(a[0] - b[0], a[1] - b[1])


def _read_json(path: pathlib.Path):
    with open(path, encoding="utf-8-sig") as f:
        return json.load(f)


def _write_json(path: pathlib.Path, data) -> None:
    path.write_text(json.dumps(data, indent=4) + "\n", encoding="utf-8")


def apply_zones(mission: pathlib.Path) -> None:
    """Add our radiation hot zones to cfgEffectArea.json, cloned from vanilla Ship-Center."""
    path = mission / "cfgEffectArea.json"
    data = _read_json(path)
    template = next(a for a in data["Areas"] if a["AreaName"] == "Ship-Center")
    locs = load_locations()
    for z in _read_json(PATCHES / "zones.json")["zones"]:
        if "pos" in z:
            x, zz = z["pos"]
        else:
            x, zz = locs[z["at"]]
            dx, dz = z.get("offset", [0, 0])
            x, zz = x + dx, zz + dz
        entry = json.loads(json.dumps(template))
        entry["AreaName"] = z["name"]
        entry["Data"]["Pos"] = [x, 0, zz]
        entry["Data"]["Radius"] = z["radius"]
        data["Areas"].append(entry)
    _write_json(path, data)


# Mission patch steps, run in order. Each takes the mission folder.
MISSION_STEPS = [apply_zones]
# Package steps, run after mission steps. Each takes the package root (out_root).
PACKAGE_STEPS = []


def build(out_root: pathlib.Path = DEFAULT_OUT) -> pathlib.Path:
    out_root = pathlib.Path(out_root)
    if out_root.exists():
        shutil.rmtree(out_root)
    mission = out_root / "mpmissions" / "dayzOffline.chernarusplus"
    shutil.copytree(VANILLA, mission)
    for step in MISSION_STEPS:
        step(mission)
    for step in PACKAGE_STEPS:
        step(out_root)
    errors = validate_tree(out_root)
    if errors:
        raise RuntimeError("Build produced invalid files:\n" + "\n".join(errors))
    return mission


if __name__ == "__main__":
    out = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_OUT
    print(f"Built {build(out)}")
