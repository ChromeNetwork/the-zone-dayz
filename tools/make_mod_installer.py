"""Write install_mods.bat: downloads/updates the DayZ server and every Workshop mod with SteamCMD,
copies each mod into the server folder as @Name, and copies every .bikey into keys/.

DayZ Workshop items can't be downloaded with an anonymous login: SteamCMD needs a Steam account
that owns DayZ. The .bat asks for the username; SteamCMD itself asks for the password and Steam
Guard code the first time, then remembers the login. No password is ever written to disk.
"""
import pathlib

DAYZ_APP = "221100"          # the game: Workshop items are published under this
SERVER_APP = "223350"        # DayZ dedicated server


def make_mod_installer(mods: list[dict], out: pathlib.Path, include_optional: bool = False) -> None:
    chosen = [m for m in mods if m["required"] or include_optional]
    have = [m for m in chosen if m.get("workshop_id")]
    missing = [m for m in chosen if not m.get("workshop_id")]
    for m in chosen:
        if any(c in m["name"] for c in '"%&|<>^'):
            raise ValueError(f"Mod folder name has a character .bat files can't handle: {m['name']!r}")

    L = [
        "@echo off",
        "setlocal",
        "title THE ZONE - install/update server and mods",
        "rem ===== Edit these two paths if yours are different. No brackets in the paths, so not Program Files x86 =====",
        'set "STEAMCMD=C:\\steamcmd\\steamcmd.exe"',
        'set "SERVER=C:\\DayZServer"',
        "rem =======================================================",
        "",
        'if not exist "%STEAMCMD%" (',
        "  echo SteamCMD not found at %STEAMCMD%",
        "  echo Download it from https://developer.valvesoftware.com/wiki/SteamCMD and unzip it to C:\\steamcmd",
        "  pause & exit /b 1",
        ")",
        'if not exist "%SERVER%" mkdir "%SERVER%"',
        'if not exist "%SERVER%\\keys" mkdir "%SERVER%\\keys"',
        "",
        "echo DayZ mods need a Steam account that owns DayZ. Anonymous login does not work.",
        'set /p "STEAM_USER=Steam username: "',
        'if "%STEAM_USER%"=="" (echo No username given. & pause & exit /b 1)',
        "echo SteamCMD will ask for your Steam password and Steam Guard code the first time.",
        "",
        'set "SCRIPT=%TEMP%\\the_zone_steamcmd.txt"',
        "(",
        '  echo force_install_dir "%SERVER%"',
        "  echo login %STEAM_USER%",
        f"  echo app_update {SERVER_APP} validate",
    ]
    for m in have:
        L.append(f"  echo workshop_download_item {DAYZ_APP} {m['workshop_id']} validate")
    L += [
        "  echo quit",
        ') > "%SCRIPT%"',
        "",
        "echo.",
        f"echo Updating the DayZ server and downloading {len(have)} mods. This can take a while...",
        '"%STEAMCMD%" +runscript "%SCRIPT%"',
        'del "%SCRIPT%" >nul 2>&1',
        "",
        f'set "CONTENT=%SERVER%\\steamapps\\workshop\\content\\{DAYZ_APP}"',
        "set FAILED=0",
        "echo.",
        "echo Copying mods into the server folder and their keys into keys\\ ...",
    ]
    for m in have:
        src = f'"%CONTENT%\\{m["workshop_id"]}"'
        dst = f'"%SERVER%\\{m["name"]}"'
        L += [
            f"if exist {src} (",
            f"  robocopy {src} {dst} /MIR /NFL /NDL /NJH /NJS /NP >nul",
            f"  for /r {dst} %%K in (*.bikey) do copy /y \"%%K\" \"%SERVER%\\keys\\\" >nul",
            f"  echo   OK  {m['name']}",
            ") else (",
            f"  echo   FAILED  {m['name']} - ID {m['workshop_id']} did not download",
            "  set FAILED=1",
            ")",
        ]
    L += ["", "echo."]
    if missing:
        L.append("echo These mods have no Workshop ID yet. Add the ID in config/mods.json and rebuild:")
        for m in missing:
            L.append(f"echo   MISSING ID: {m['name']}")
        L.append("echo.")
    L += [
        'if "%FAILED%"=="1" (echo Some mods failed. Check the SteamCMD output above, then run this again.) else (echo All downloaded mods are installed.)',
        "echo Run this again any time to update the server and all mods. Then start the server with start.bat.",
        "pause",
        "endlocal",
    ]
    pathlib.Path(out).write_text("\r\n".join(L) + "\r\n", encoding="utf-8", newline="")
