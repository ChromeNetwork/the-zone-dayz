import json
import re
import xml.etree.ElementTree as ET
import pytest
import tools.build_mission as bm
from tools.build_mission import build, load_locations, dist2d


def _types(mission):
    return {t.get("name"): t for t in ET.parse(mission / "db" / "types.xml").getroot()}


def _val(t, tag):
    return int(t.find(tag).text)


@pytest.fixture(scope="module")
def mission(tmp_path_factory):
    return build(tmp_path_factory.mktemp("e") / "out")


@pytest.fixture(scope="module")
def vanilla():
    return _types(bm.VANILLA)


def test_filter_nominal_doubled(mission):
    t = _types(mission)["GasMask_Filter"]
    assert (_val(t, "nominal"), _val(t, "min")) == (40, 30)


def test_nbc_multiplied(mission, vanilla):
    built = _types(mission)
    nbc = [n for n in vanilla if n.startswith("NBC")]
    assert len(nbc) == 17
    for n in nbc:
        v = _val(vanilla[n], "nominal")
        expected = max(1, int(v * 1.5 + 0.5)) if v > 0 else 0
        assert _val(built[n], "nominal") == expected


def test_mil_guns_reduced(mission, vanilla):
    built = _types(mission)
    assert _val(vanilla["AK74"], "nominal") == 6
    assert _val(built["AK74"], "nominal") == 4   # 6 * 0.7 = 4.2 -> 4
    assert _val(built["M4A1"], "nominal") == 1   # floor of 1 kept


def test_unknown_class_fails(tmp_path, monkeypatch):
    p = tmp_path / "patches"
    p.mkdir()
    for f in bm.PATCHES.iterdir():
        (p / f.name).write_bytes(f.read_bytes())
    (p / "types.json").write_text(json.dumps({"multiply": {"NotARealGun": 0.5}, "set": {}}))
    monkeypatch.setattr(bm, "PATCHES", p)
    with pytest.raises(ValueError, match="NotARealGun"):
        build(tmp_path / "out")


def test_no_spawn_near_reactor(mission):
    text = (mission / "cfgplayerspawnpoints.xml").read_text()
    pts = [(float(x), float(z)) for x, z in re.findall(r'<pos x="([\d.]+)" z="([\d.]+)"', text)]
    reactor = load_locations()["reactor"]
    assert all(dist2d(p, reactor) >= 800 for p in pts)
    assert len(pts) >= 100
    root = ET.parse(mission / "cfgplayerspawnpoints.xml").getroot()
    assert all(len(g.findall("pos")) > 0 for g in root.iter("group"))


def test_messages_has_shutdown_240(mission):
    root = ET.parse(mission / "db" / "messages.xml").getroot()
    shut = [m for m in root if m.findtext("shutdown") == "1"]
    assert len(shut) == 1 and shut[0].findtext("deadline") == "240"
    assert "EMISSION" in shut[0].findtext("text")
