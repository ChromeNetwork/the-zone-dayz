"""Write start.bat for a Windows DayZ dedicated server."""
import pathlib

EXE_ARGS = ("DayZServer_x64.exe -config=serverDZ.cfg -port=2302 -profiles=profiles "
            "-cpuCount=4 -dologs -adminlog -netlog -freezecheck")


def make_launch(mods: list[dict], out: pathlib.Path, include_optional: bool = False) -> None:
    names = [m["name"] for m in mods if m["required"] or include_optional]
    if any(";" in n or '"' in n for n in names):
        raise ValueError("Mod folder names must not contain ';' or '\"'")
    mod_arg = '"-mod=' + ";".join(names) + '"'
    lines = [
        "@echo off",
        "title THE ZONE - DayZ Server",
        "cd /d \"%~dp0\"",
        ":start",
        "echo (%time%) Starting THE ZONE...",
        f"start \"DayZ Server\" /wait {EXE_ARGS} {mod_arg}",
        "echo (%time%) Server stopped (emission restart). Restarting in 10 seconds...",
        "timeout /t 10",
        "goto start",
    ]
    pathlib.Path(out).write_text("\r\n".join(lines) + "\r\n", encoding="utf-8", newline="")
