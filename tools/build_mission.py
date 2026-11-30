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


# Mission patch steps, run in order. Each takes the mission folder.
MISSION_STEPS = []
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
