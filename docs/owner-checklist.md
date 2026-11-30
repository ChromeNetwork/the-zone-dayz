# Owner checklist: things only you can do

Work through these in order. Tick them off as you go.

## Before first boot
1. [ ] **Pick where it runs.** A self-hosted Windows PC or VPS needs **8–12 GB of RAM free** for Expansion and AI,
   and a fast CPU (4+ cores). Hosts like Nitrado or GTXGaming work too, but check that they allow custom mods and
   mission files.
2. [ ] **Check every mod on the Steam Workshop** (this build session couldn't reach Steam). For each entry in
   `config/mods.json`:
   - [ ] The Workshop ID opens the right mod.
   - [ ] It was updated for **DayZ 1.30** (Oct 15 2026 or later).
   - [ ] Check its **Required items** and add any missing ones to `mods.json` in the right order.
   - [ ] Fill in the IDs still blank: **@NoPvP** (pick a maintained no-PvP mod), **@DayZ-Dog** and
     **@Server_Information_Panel**.
   - [ ] Set `"verified": true` once checked.
   - [ ] Make sure the folder name in `mods.json` matches the `@Folder` name on your server **exactly**. Rename
     the folders or edit `mods.json`.
3. [ ] **Rebuild:**
   ```bash
   python tools/build_mission.py
   ```
   ```bash
   python -m pytest
   ```
4. [ ] **Upload** `build/serverDZ.cfg`, `build/start.bat` and `build/mpmissions/` into the server folder, next to
   `DayZServer_x64.exe`. Copy every mod's `.bikey` from its `keys` folder into the server `keys/` folder.
5. [ ] **Edit `serverDZ.cfg`:**
   - Set `passwordAdmin`.
   - Set a temporary `password` for private testing.
6. [ ] **Edit `mpmissions/.../db/messages.xml`:** replace `<DISCORD_LINK>`.

## First boot (private)
7. [ ] Run `start.bat`. Let it boot fully, join it yourself, then stop it.
8. [ ] Follow `docs/expansion-setup.md` steps 2–7 (merge safe zones and AI, Monolith loadout, traders, factions).
9. [ ] Boot again and test:
   - [ ] Safe zones at The Bar and Rostok work.
   - [ ] Radiation hurts without a mask at the reactor, NWAF and Tisy.
   - [ ] Anomalies spawn.
   - [ ] Bandits and Monolith spawn and fight.
   - [ ] You can't damage a friend (PvE).
   - [ ] The "EMISSION INCOMING" countdown appears and the server restarts.
10. [ ] Optional: add `@XZone STALKER Mutants` by setting `"required": true` and rebuilding. Test it, and drop it if
    it throws errors.

## Go public
11. [ ] Set `password = "";` in `serverDZ.cfg`.
12. [ ] Set up Discord from `docs/discord.md`.
13. [ ] List the server on dayz-servers.org, top-games.net and BattleMetrics.
14. [ ] Post the launch in #announcements.

## When DayZ updates
- Re-copy the vanilla mission into `vanilla/` from https://github.com/BohemiaInteractive/dayz-central-economy,
  rebuild, re-upload and re-merge Expansion. Your changes are re-applied automatically.
- Update the mods (see the Expansion wiki page "How to update mods on a DayZ server CORRECTLY").
