import json
import re
from tools.build_mission import build, ROOT
from tools.make_mod_installer import make_mod_installer

MODS = json.loads((ROOT / "config" / "mods.json").read_text())


def _make(tmp_path, mods=MODS, **kw):
    out = tmp_path / "install_mods.bat"
    make_mod_installer(mods, out, **kw)
    return out.read_bytes().decode("utf-8")


def test_downloads_every_required_mod_with_id_in_order(tmp_path):
    text = _make(tmp_path)
    ids = re.findall(r"workshop_download_item 221100 (\d+) validate", text)
    want = [m["workshop_id"] for m in MODS if m["required"] and m["workshop_id"]]
    assert ids == want and ids[0] == "1559212036"


def test_updates_server_app_first(tmp_path):
    text = _make(tmp_path)
    assert text.index("app_update 223350 validate") < text.index("workshop_download_item")


def test_copies_each_mod_folder_and_keys_with_quotes(tmp_path):
    text = _make(tmp_path)
    for m in MODS:
        if m["required"] and m["workshop_id"]:
            assert f'"%CONTENT%\\{m["workshop_id"]}" "%SERVER%\\{m["name"]}"' in text
            assert f'"%SERVER%\\{m["name"]}"' in text
    assert '*.bikey' in text and '"%SERVER%\\keys\\"' in text


def test_mods_without_id_are_skipped_and_reported(tmp_path):
    text = _make(tmp_path)
    for m in MODS:
        if m["required"] and not m["workshop_id"]:
            assert f"MISSING ID: {m['name']}" in text
            assert f'"%SERVER%\\{m["name"]}"' not in text


def test_optional_mods_excluded_unless_asked(tmp_path):
    text = _make(tmp_path)
    assert "2525642572" not in text            # XZone Mutants (optional)
    assert "2525642572" in _make(tmp_path, include_optional=True)


def test_no_password_stored_and_crlf(tmp_path):
    out = tmp_path / "install_mods.bat"
    make_mod_installer(MODS, out)
    raw = out.read_bytes()
    assert b"\r\n" in raw and b"\n" not in raw.replace(b"\r\n", b"")
    text = raw.decode()
    assert not re.search(r'(?i)set\s+"?\w*pass', text)          # never stores a password
    assert re.search(r"(?m)^login %STEAM_USER%$", open_script(text))  # SteamCMD asks for it


def test_build_writes_installer(tmp_path):
    build(tmp_path / "out")
    assert "workshop_download_item" in (tmp_path / "out" / "install_mods.bat").read_text()


def open_script(text):
    """The SteamCMD script lines the .bat writes out with echo."""
    return "\n".join(re.findall(r"^\s*echo (.*?)\s*$", text, flags=re.M))


def test_no_brackets_inside_echo_in_blocks(tmp_path):
    # A ')' inside an echo within an if ( ... ) block ends the block early in cmd.exe.
    text = _make(tmp_path)
    depth = 0
    for line in text.splitlines():
        s = line.strip()
        if depth and s.startswith("echo"):
            assert ")" not in s and "(" not in s, line
        if s.endswith("("):
            depth += 1
        if s.startswith(")"):
            depth -= 1 if not s.endswith("(") else 0
