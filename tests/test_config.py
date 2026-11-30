import json
import re
import pytest
from tools.build_mission import build, ROOT
from tools.make_launch import make_launch

CFG = ROOT / "config" / "serverDZ.cfg"
MODS = json.loads((ROOT / "config" / "mods.json").read_text())


def _cfg():
    vals = {}
    for line in CFG.read_text().splitlines():
        m = re.match(r'\s*(\w+)\s*=\s*("[^"]*"|[^;]+);', line)
        if m:
            vals[m.group(1)] = m.group(2).strip().strip('"')
    return vals


def test_cfg_required_keys():
    v = _cfg()
    assert v["hostname"] == "THE ZONE | Chernarus Exclusion | STALKER PvE | AI | Anomalies | Traders | 1.30"
    expected = {"password": "", "passwordAdmin": "CHANGE_ME", "maxPlayers": "60", "verifySignatures": "2",
                "forceSameBuild": "1", "disable3rdPerson": "0", "disableCrosshair": "1",
                "disablePersonalLight": "1", "serverTimeAcceleration": "3",
                "serverNightTimeAcceleration": "6", "serverTimePersistent": "1"}
    for k, want in expected.items():
        assert v[k] == want, k


def test_cfg_template():
    assert 'template = "dayzOffline.chernarusplus";' in CFG.read_text()


def _mod_arg(path):
    m = re.search(r'"-mod=([^"]*)"', path.read_text())
    assert m, "-mod= argument must be wrapped in one pair of quotes"
    return m.group(1).split(";")


def test_launch_mod_order_cf_first(tmp_path):
    make_launch(MODS, tmp_path / "start.bat")
    mods = _mod_arg(tmp_path / "start.bat")
    assert mods[0] == "@CF"
    assert mods == [m["name"] for m in MODS if m["required"]]


def test_launch_mod_arg_quoted(tmp_path):
    make_launch(MODS, tmp_path / "start.bat")
    assert "@Dabs Framework" in _mod_arg(tmp_path / "start.bat")


def test_optional_mod_excluded_by_default(tmp_path):
    make_launch(MODS, tmp_path / "a.bat")
    make_launch(MODS, tmp_path / "b.bat", include_optional=True)
    assert "@XZone STALKER Mutants" not in _mod_arg(tmp_path / "a.bat")
    assert _mod_arg(tmp_path / "b.bat")[-1] == "@XZone STALKER Mutants"


def test_build_outputs_cfg_and_launch(tmp_path):
    build(tmp_path / "out")
    assert (tmp_path / "out" / "serverDZ.cfg").read_text() == CFG.read_text()
    assert _mod_arg(tmp_path / "out" / "start.bat")[0] == "@CF"


def test_suggested_mods_not_loaded_by_default(tmp_path):
    make_launch(MODS, tmp_path / "start.bat")
    loaded = _mod_arg(tmp_path / "start.bat")
    suggested = [m["name"] for m in MODS if m.get("suggested")]
    assert suggested and not set(suggested) & set(loaded)
    assert all(not m["required"] for m in MODS if m.get("suggested"))
