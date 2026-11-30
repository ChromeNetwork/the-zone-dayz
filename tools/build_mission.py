"""Build the server package: vanilla mission + our patches -> build/."""
import json
import math
import pathlib
import re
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


def _scale(value: int, factor: float) -> int:
    if value <= 0:
        return value
    return max(1, int(value * factor + 0.5))


def apply_types(mission: pathlib.Path) -> None:
    """Scale nominal/min in db/types.xml. Text edits keep vanilla formatting and comments."""
    path = mission / "db" / "types.xml"
    text = path.read_text(encoding="utf-8")
    names = re.findall(r'<type name="([^"]+)">', text)
    rules = _read_json(PATCHES / "types.json")
    factors: dict[str, float] = {}
    for pattern, factor in rules.get("multiply", {}).items():
        if pattern.endswith("*"):
            hits = [n for n in names if n.startswith(pattern[:-1])]
        else:
            hits = [n for n in names if n == pattern]
        if not hits:
            raise ValueError(f"types.json: no class in types.xml matches {pattern!r}")
        for n in hits:
            factors[n] = factor
    fixed = {n: v for n, v in rules.get("set", {}).items()}
    for n in fixed:
        if n not in names:
            raise ValueError(f"types.json: no class in types.xml matches {n!r}")

    def edit(block: re.Match) -> str:
        name, body = block.group(1), block.group(0)
        for tag in ("nominal", "min"):
            if name in fixed and tag in fixed[name]:
                new = fixed[name][tag]
            elif name in factors:
                old = int(re.search(rf"<{tag}>(-?\d+)</{tag}>", body).group(1))
                new = _scale(old, factors[name])
            else:
                continue
            body = re.sub(rf"<{tag}>-?\d+</{tag}>", f"<{tag}>{new}</{tag}>", body, count=1)
        return body

    text = re.sub(r'<type name="([^"]+)">.*?</type>', edit, text, flags=re.S)
    path.write_text(text, encoding="utf-8")


SPAWN_EXCLUSION_M = 800


def apply_spawns(mission: pathlib.Path) -> None:
    """Remove player spawn points near the reactor; drop any group left empty."""
    path = mission / "cfgplayerspawnpoints.xml"
    text = path.read_text(encoding="utf-8")
    reactor = load_locations()["reactor"]

    def near(m: re.Match) -> bool:
        return dist2d((float(m.group(1)), float(m.group(2))), reactor) < SPAWN_EXCLUSION_M

    pos_re = r'[ \t]*<pos x="([-\d.]+)" z="([-\d.]+)"[^>]*/>[ \t]*\r?\n?'

    def edit_group(g: re.Match) -> str:
        body = re.sub(pos_re, lambda m: "" if near(m) else m.group(0), g.group(0))
        return body if "<pos " in body else ""

    text = re.sub(r'[ \t]*<group name="[^"]*"[^>]*>.*?</group>[ \t]*\r?\n?', edit_group, text, flags=re.S)
    text = re.sub(pos_re, lambda m: "" if near(m) else m.group(0), text)
    path.write_text(text, encoding="utf-8")


def apply_messages(mission: pathlib.Path) -> None:
    shutil.copyfile(PATCHES / "messages.xml", mission / "db" / "messages.xml")


def apply_events(mission: pathlib.Path) -> None:
    """Remove vanilla event spawn points that would sit inside our safe zones."""
    path = mission / "cfgeventspawns.xml"
    text = path.read_text(encoding="utf-8")
    for group in _read_json(PATCHES / "expansion.json").get("remove_vanilla_events", []):
        pattern = rf'[ \t]*<pos [^>]*group="{re.escape(group)}"[^>]*/>[ \t]*\r?\n?'
        if not re.search(pattern, text):
            raise ValueError(f"expansion.json: vanilla event group {group!r} not found")
        text = re.sub(pattern, "", text)
    path.write_text(text, encoding="utf-8")


# Mission patch steps, run in order. Each takes the mission folder.
MISSION_STEPS = [apply_zones, apply_types, apply_spawns, apply_messages, apply_events]
CONFIG = ROOT / "config"


def package_config(out_root: pathlib.Path) -> None:
    from tools.make_launch import make_launch
    shutil.copyfile(CONFIG / "serverDZ.cfg", out_root / "serverDZ.cfg")
    make_launch(_read_json(CONFIG / "mods.json"), out_root / "start.bat")


def package_expansion(out_root: pathlib.Path) -> None:
    from tools.expansion import write_snippets
    write_snippets(out_root)


# Package steps, run after mission steps. Each takes the package root (out_root).
PACKAGE_STEPS = [package_config, package_expansion]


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
