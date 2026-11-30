import json
import pytest
from tools.build_mission import build, load_locations, dist2d

VANILLA_NAMES = ["Ship-Bow", "Ship-Center", "Ship-Stern", "Ship-East", "Pavlovo-North-Uphill",
                 "Pavlovo-South-Building1", "Pavlovo-South-Building2", "Pavlovo-South-Downhill",
                 "Pavlovo-West-Uphill"]
NEW = {"Zone-Reactor-Core": 150, "Zone-Reactor-Yard": 100, "Zone-NWAF-Hangars": 150,
       "Zone-NWAF-Radar": 100, "Zone-Tisy-Base": 150}


@pytest.fixture(scope="module")
def areas(tmp_path_factory):
    mission = build(tmp_path_factory.mktemp("z") / "out")
    return {a["AreaName"]: a for a in json.loads((mission / "cfgEffectArea.json").read_text())["Areas"]}


def test_vanilla_zones_kept(areas):
    assert all(n in areas for n in VANILLA_NAMES)


def test_new_zones_added(areas):
    for name, r in NEW.items():
        assert areas[name]["Data"]["Radius"] == r


def test_reactor_core_position(areas):
    assert areas["Zone-Reactor-Core"]["Data"]["Pos"] == [10382, 0, 2546]
    assert areas["Zone-Reactor-Yard"]["Data"]["Pos"] == [10502, 0, 2546]


def test_no_zone_near_safezone(areas):
    locs = load_locations()
    for a in areas.values():
        p = (a["Data"]["Pos"][0], a["Data"]["Pos"][2])
        for safe in ("the_bar", "rostok"):
            assert dist2d(p, locs[safe]) > 1000, (a["AreaName"], safe)


def test_zone_entry_shape(areas):
    ref = areas["Ship-Center"]
    for name in NEW:
        assert areas[name].keys() == ref.keys()
        assert areas[name]["Data"].keys() == ref["Data"].keys()
        assert areas[name]["PlayerData"] == ref["PlayerData"]
