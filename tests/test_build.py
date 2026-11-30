import hashlib
from tools.build_mission import build, load_locations, dist2d
from tools.validate import validate_tree


def _hashes(root):
    return {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(root.rglob("*")) if p.is_file()}


def test_build_creates_valid_mission(tmp_path):
    mission = build(tmp_path / "out")
    assert (mission / "db" / "types.xml").is_file()
    assert mission.name == "dayzOffline.chernarusplus"
    assert validate_tree(mission) == []


def test_build_is_idempotent(tmp_path):
    out = tmp_path / "out"
    build(out)
    first = _hashes(out)
    build(out)
    assert _hashes(out) == first


def test_locations_have_all_keys():
    locs = load_locations()
    assert set(locs) >= {"the_bar", "rostok", "reactor", "nwaf", "tisy"}
    assert all(isinstance(v, tuple) and len(v) == 2 for v in locs.values())


def test_dist2d():
    assert dist2d((0, 0), (3, 4)) == 5
