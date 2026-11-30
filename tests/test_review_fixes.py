"""Tests for findings from the final whole-branch review."""
import json
import re
import pytest
from tools import expansion as ex
import tools.build_mission as bm
from tools.build_mission import build, load_locations, dist2d

OBJECT_PATROL = {"Name": "HeliCrash", "Faction": "West", "Loadout": "HumanLoadout", "Units": ["eAI_X"],
                 "NumberOfAI": 3, "Behaviour": "ROAMING", "Chance": 0.25, "Persist": 0, "RespawnTime": 600,
                 "UseRandomWaypointAsStartPoint": 1, "CanSpawnInContaminatedArea": 0,
                 "ObjectClassName": "Wreck_UH1Y", "Waypoints": [[0, 0, 0]]}
POS_PATROL = {"Name": "Pos", "Faction": "East", "Loadout": "HumanLoadout", "Units": [], "NumberOfAI": 2,
              "Behaviour": "LOOP", "Chance": 0.5, "ObjectClassName": "", "Waypoints": [[1, 2, 3]],
              "FutureField": 9}


def _settings(tmp_path, patrols, sz_circles=None, ai=True):
    s = tmp_path / "expansion" / "settings"
    s.mkdir(parents=True)
    (s / "SafeZoneSettings.json").write_text(json.dumps(
        {"m_Version": 9, "Enabled": 0, "CircleZones": sz_circles or [], "CylinderZones": [], "PolygonZones": []}))
    if ai:
        (s / "AIPatrolSettings.json").write_text(json.dumps({"m_Version": 9, "Patrols": patrols}))
    return s


def _ours(s):
    ai = json.loads((s / "AIPatrolSettings.json").read_text())
    names = {p["Name"] for p in ex.patrol_entries()}
    return [p for p in ai["Patrols"] if p["Name"] in names]


# C-1
def test_merge_skips_object_patrol_template(tmp_path):
    s = _settings(tmp_path, [OBJECT_PATROL, POS_PATROL])
    ex.merge(tmp_path)
    for p in _ours(s):
        assert p["ObjectClassName"] == ""
        assert p["FutureField"] == 9            # cloned from the position patrol
        assert p["Chance"] == 1.0 and p["RespawnTime"] == -2 and p["UseRandomWaypointAsStartPoint"] == 0
        assert p["Units"] == []


def test_merge_with_only_object_patrols_still_clears_object(tmp_path):
    s = _settings(tmp_path, [OBJECT_PATROL])
    ex.merge(tmp_path)
    for p in _ours(s):
        assert p["ObjectClassName"] == "" and p["Chance"] == 1.0 and p["Persist"] == 0


# I-1
def test_patrols_can_spawn_in_contaminated_area():
    for p in ex.patrol_entries():
        assert p["CanSpawnInContaminatedArea"] == 1


# I-2
def test_expansion_ai_mod_listed_after_bundle():
    names = [m["name"] for m in json.loads((bm.ROOT / "config" / "mods.json").read_text())]
    assert names.index("@DayZ-Expansion-AI") == names.index("@DayZ-Expansion-Bundle") + 1


def test_merge_safezones_without_ai_file(tmp_path):
    s = _settings(tmp_path, [], ai=False)
    with pytest.raises(FileNotFoundError, match="AIPatrolSettings"):
        ex.merge(tmp_path)
    sz = json.loads((s / "SafeZoneSettings.json").read_text())
    assert sz["Enabled"] == 1 and len(sz["CircleZones"]) == 2


# I-3
@pytest.fixture(scope="module")
def mission(tmp_path_factory):
    return build(tmp_path_factory.mktemp("r") / "out")


def test_no_event_spawns_near_safezones(mission):
    text = (mission / "cfgeventspawns.xml").read_text()
    locs = load_locations()
    pts = [(float(x), float(z)) for x, z in re.findall(r'<pos x="([-\d.]+)" z="([-\d.]+)"', text)]
    assert len(pts) > 500
    for p in pts:
        for safe in ("the_bar", "rostok"):
            assert dist2d(p, locs[safe]) >= 400, (p, safe)


# I-4
def test_zone_heights_cover_slopes(mission):
    areas = {a["AreaName"]: a for a in json.loads((mission / "cfgEffectArea.json").read_text())["Areas"]}
    for name in ("Zone-Reactor-Core", "Zone-Reactor-Yard", "Zone-NWAF-Hangars", "Zone-NWAF-Radar", "Zone-Tisy-Base"):
        assert areas[name]["Data"]["PosHeight"] == 50 and areas[name]["Data"]["NegHeight"] == 50


# I-5
def test_local_overrides_applied(tmp_path, monkeypatch):
    local = tmp_path / "local.json"
    local.write_text(json.dumps({"passwordAdmin": "s3cret", "password": "test", "discord_link": "discord.gg/zone"}))
    monkeypatch.setattr(bm, "LOCAL_OVERRIDES", local)
    build(tmp_path / "out")
    cfg = (tmp_path / "out" / "serverDZ.cfg").read_text()
    assert 'passwordAdmin = "s3cret";' in cfg and 'password = "test";' in cfg
    msgs = (tmp_path / "out" / "mpmissions" / "dayzOffline.chernarusplus" / "db" / "messages.xml").read_text()
    assert "discord.gg/zone" in msgs and "DISCORD_LINK" not in msgs


def test_local_overrides_file_is_gitignored():
    assert "config/local.json" in (bm.ROOT / ".gitignore").read_text().split()


# I-6
def test_merge_keeps_unrelated_circles(tmp_path):
    other = {"Center": [11000.0, 0.0, 14000.0], "Radius": 200.0}
    near_bar = {"Center": [3728.0, 403.0, 6003.0], "Radius": 500.0}
    s = _settings(tmp_path, [POS_PATROL], sz_circles=[other, near_bar])
    ex.merge(tmp_path)
    ex.merge(tmp_path)
    circles = json.loads((s / "SafeZoneSettings.json").read_text())["CircleZones"]
    assert other in circles and near_bar not in circles and len(circles) == 3
