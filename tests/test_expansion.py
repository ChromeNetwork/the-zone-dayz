import json
import pytest
from tools import expansion as ex
from tools.build_mission import build, load_locations, dist2d
from tools.validate import validate_tree


@pytest.fixture(scope="module")
def out(tmp_path_factory):
    root = tmp_path_factory.mktemp("x") / "out"
    build(root)
    return root


def test_safezones_match_locations():
    zones = ex.safezone_entries()
    locs = load_locations()
    centres = [(z["Center"][0], z["Center"][2]) for z in zones]
    assert centres == [locs["the_bar"], locs["rostok"]]


def test_safezone_radius_300():
    assert [z["Radius"] for z in ex.safezone_entries()] == [300.0, 300.0]


def test_monolith_at_reactor_and_nwaf():
    pats = {p["Name"]: p for p in ex.patrol_entries()}
    locs = load_locations()
    for name, key in (("Monolith-Reactor", "reactor"), ("Monolith-NWAF", "nwaf")):
        p = pats[name]
        wp = p["Waypoints"][0]
        assert (wp[0], wp[2]) == locs[key]
        assert p["Faction"] == "Mercenaries" and p["NumberOfAI"] == 8 and p["Behaviour"] == "HALT"
        assert p["Loadout"] == "MonolithLoadout"


def test_bandits_not_near_safezones():
    locs = load_locations()
    for p in ex.patrol_entries():
        wp = (p["Waypoints"][0][0], p["Waypoints"][0][2])
        assert dist2d(wp, locs["the_bar"]) > 1000 and dist2d(wp, locs["rostok"]) > 1000, p["Name"]


def test_expansion_json_valid(out):
    snippets = out / "expansion-snippets"
    assert (snippets / "SafeZoneSettings.CircleZones.json").is_file()
    assert (snippets / "AIPatrolSettings.Patrols.json").is_file()
    assert validate_tree(snippets) == []


def test_kumyrna_ambush_removed(out):
    text = (out / "mpmissions" / "dayzOffline.chernarusplus" / "cfgeventspawns.xml").read_text()
    assert 'group="Ambush_Kumyrna"' not in text
    assert 'group="Ambush_Dubrovka"' in text


GENERATED_SZ = {"m_Version": 99, "Enabled": 0, "CircleZones": [{"Center": [1, 2, 3], "Radius": 500.0}],
                "CylinderZones": [], "PolygonZones": [], "ActorsPerTick": 5}
GENERATED_AI = {"m_Version": 99, "Enabled": 1, "Patrols": [
    {"Name": "Default", "Faction": "West", "Formation": "RANDOM", "Loadout": "HumanLoadout", "Units": [],
     "NumberOfAI": 3, "Behaviour": "LOOP", "Speed": "WALK", "Chance": 1.0, "Waypoints": [[0, 0, 0]],
     "SomeFutureField": 7}]}


def test_merge_is_idempotent_and_keeps_unknown_fields(tmp_path):
    settings = tmp_path / "expansion" / "settings"
    settings.mkdir(parents=True)
    (settings / "SafeZoneSettings.json").write_text(json.dumps(GENERATED_SZ))
    (settings / "AIPatrolSettings.json").write_text(json.dumps(GENERATED_AI))
    ex.merge(tmp_path)
    first = {f.name: f.read_text() for f in settings.iterdir()}
    ex.merge(tmp_path)
    assert {f.name: f.read_text() for f in settings.iterdir()} == first
    sz = json.loads(first["SafeZoneSettings.json"])
    assert sz["Enabled"] == 1 and sz["m_Version"] == 99 and sz["ActorsPerTick"] == 5
    assert len(sz["CircleZones"]) == 3   # unrelated [1,2,3] circle kept (review I-6)
    ai = json.loads(first["AIPatrolSettings.json"])
    names = [p["Name"] for p in ai["Patrols"]]
    assert names.count("Monolith-Reactor") == 1 and "Default" in names
    mono = next(p for p in ai["Patrols"] if p["Name"] == "Monolith-Reactor")
    assert mono["SomeFutureField"] == 7   # cloned from the generated template


def test_merge_missing_files_explains(tmp_path):
    with pytest.raises(FileNotFoundError, match="first boot"):
        ex.merge(tmp_path)
