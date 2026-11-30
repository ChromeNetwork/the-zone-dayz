# THE ZONE Server Build: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Produce a ready-to-upload DayZ 1.30 server package for a STALKER-themed PvE Chernarus server:
the mission files, the server config, the launch script, the Expansion configs and the docs.

**Architecture:** The pristine vanilla mission (Bohemia's official Central Economy repo) is copied into
`vanilla/`. Small data files in `patches/` describe our changes. `tools/build_mission.py` applies them and writes
`build/mpmissions/dayzOffline.chernarusplus/`. When Bohemia updates vanilla, we re-copy it and rebuild, and our
changes survive. All shared coordinates live in one file, `patches/locations.json`.

**Tech Stack:** Python 3.13 (stdlib only: `json`, `xml.etree.ElementTree`, `shutil`, `math`) and pytest 9.
The output is DayZ config formats (XML, JSON, `.cfg`, `.bat`).

**Spec:** `docs/design.md`

## Global Constraints
- Game version 1.30, PC, map Chernarus (`template="dayzOffline.chernarusplus";`).
- PvE: no player-vs-player damage.
- Mod load order: CF, then DabsFramework, then the Expansion modules, then VPPAdminTools, then no-PvP, then Ibourbon
  Anomalies (3716633669), then BaseBuildingPlus (1710977250), then DayZ-Dog, then Server_Information_Panel. XZone
  Mutants is optional and goes last.
- 60 slots, `disable3rdPerson = 0`, `disableCrosshair = 1`.
- Restarts every 4 hours, with warnings themed as "Emission incoming".
- Server name: `THE ZONE | Chernarus Exclusion | STALKER PvE | AI | Anomalies | Traders | 1.30`
- Never edit files in `vanilla/`. Every change goes through `patches/` and the build.
- Vanilla source: `https://github.com/BohemiaInteractive/dayz-central-economy`, folder `dayzOffline.chernarusplus`.

## Locations (verified from vanilla `mapgrouppos.xml`)
| Key | What | x, z | Source |
|---|---|---|---|
| `the_bar` | Main safe zone | 3714, 5985 | Land_Tower_TC2_Base (Green Mountain) |
| `rostok` | Second safe zone | **verify on iZurvive (Kumyrna)** | Kumyrna village centre |
| `reactor` | Hot zone + Monolith | 10382, 2546 | Land_Smokestack_Big (Elektro power plant) |
| `nwaf` | Hot zone + Monolith | 4850, 10360 | Mil_Airfield_HQ / ServiceHangars |
| `tisy` | Hot zone | 1611, 14074 | Mil_ building centroid (16 buildings) |

## Review Focus
1. **Fresh spawns next to the reactor.** Elektro is a coastal spawn town. Any player spawn within 800 m of
   `reactor` must be removed, or new players walk straight into radiation and Monolith (Task 4).
2. **A radiation zone overlapping a safe zone.** No hot zone may be within 1000 m of `the_bar` or `rostok`
   (Task 3).
3. **Broken XML after loot edits.** One bad `types.xml` makes the server start with no loot at all. Every
   build output must parse (Task 1 validator, run in Task 2).
4. **The mod line in the launch script.** Mod folder names contain `@` and spaces, so the `-mod=` value must be
   quoted and `;`-separated with CF first. Otherwise the server starts without mods or crashes (Task 5).
5. **Rebuilding twice.** Running the build twice must give an identical output, with no duplicate zones or
   double-multiplied loot (Task 2).

---

### Task 1: Project setup and validator

**Files:**
- Create: `vanilla/dayzOffline.chernarusplus/` (a full copy from the cloned repo at
  `/home/user/bohemiainteractive/dayz-central-economy/dayzOffline.chernarusplus`)
- Create: `vanilla/SOURCE.md` (repo URL and the commit hash it was copied from)
- Create: `tools/validate.py`, `tests/test_validate.py`, `.gitignore` (ignores `build/` and `__pycache__/`)

**Interfaces:**
- Produces: `validate_tree(root: pathlib.Path) -> list[str]`. It parses every `*.json` (with `json.load`) and every
  `*.xml` (with ElementTree) under `root` and returns error strings `"<relpath>: <message>"`. An empty list means
  OK. CLI: `python tools/validate.py <dir>` exits with code 1 if there are errors.

- [ ] Step 1: Run `git init` in `/home/user/DayZ` and copy vanilla in.
- [ ] Step 2: Write the failing tests:
  - `test_valid_tree_has_no_errors`: vanilla returns `[]`
  - `test_bad_json_reported`: a tmp file `{"a":` gives one error naming the file
  - `test_bad_xml_reported`: `<a><b></a>` gives one error naming the file
- [ ] Step 3: Run `pytest tests/test_validate.py -v`. Expect FAIL (module missing).
- [ ] Step 4: Implement `validate_tree`.
- [ ] Step 5: Run `pytest tests/test_validate.py -v`. Expect PASS.
- [ ] Step 6: Commit: `feat: vanilla 1.30 Chernarus mission + config validator`.

### Task 2: Mission builder skeleton

**Files:**
- Create: `tools/build_mission.py`, `patches/locations.json`, `tests/test_build.py`

**Interfaces:**
- Consumes: `validate_tree`.
- Produces: `load_locations() -> dict[str, tuple[float, float]]`, read from `patches/locations.json`.
  Its format is `{"the_bar": {"x": 3714, "z": 5985, "label": "The Bar"}, ...}`.
- Produces: `build(out_root: Path) -> Path`. It deletes `out_root`, copies vanilla to
  `out_root/mpmissions/dayzOffline.chernarusplus`, runs each `apply_*` step from later tasks in order, validates
  the result, and returns the mission path. It raises `RuntimeError` if validation fails.
- Produces: `dist2d(a: tuple, b: tuple) -> float`.

- [ ] Step 1: Write the failing tests:
  - `test_build_creates_valid_mission`
  - `test_build_is_idempotent`: build twice, and every file is byte-identical
  - `test_locations_have_all_keys`: `the_bar`, `rostok`, `reactor`, `nwaf` and `tisy` are all present
- [ ] Step 2: Run the tests. Expect FAIL.
- [ ] Step 3: Implement. Look up the `rostok` coordinates for Kumyrna on iZurvive or from the Chernarus wiki. If
  you can't reach either, use the centroid of the vanilla buildings within the Kumyrna village area, and note the
  source in the `label`.
- [ ] Step 4: Run the tests. Expect PASS.
- [ ] Step 5: Commit: `feat: mission build pipeline`.

### Task 3: Radiation hot zones

**Files:**
- Create: `patches/zones.json`, `tests/test_zones.py`
- Modify: `tools/build_mission.py`, adding `apply_zones(mission: Path)`

**Interfaces:**
- Consumes: `load_locations`, `dist2d`.
- Produces: `apply_zones(mission: Path) -> None`. It appends the zones from `patches/zones.json` to the `Areas`
  list in `cfgEffectArea.json`. Each new entry copies all the fields of the vanilla `Ship-Center` entry and
  overrides only `AreaName`, `Data.Pos` (`[x, 0, z]`) and `Data.Radius`.

**Values:**
- `Zone-Reactor-Core` at `reactor`, r=150
- `Zone-Reactor-Yard` at `reactor` +120 x, r=100
- `Zone-NWAF-Hangars` at `nwaf`, r=150
- `Zone-NWAF-Radar` at 4142, 11764, r=100
- `Zone-Tisy-Base` at `tisy`, r=150
- All 9 vanilla zones are kept.

- [ ] Step 1: Write the failing tests:
  - `test_vanilla_zones_kept`: the 9 vanilla names are present
  - `test_new_zones_added`: the 5 new names are present, with the radii above
  - `test_no_zone_near_safezone`: every zone centre is more than 1000 m from `the_bar` and `rostok`
  - `test_zone_entry_shape`: each new entry has the same keys as the vanilla `Ship-Center`
- [ ] Step 2: Run the tests. Expect FAIL.
- [ ] Step 3: Implement it and add it to `build`.
- [ ] Step 4: Run the tests, plus `test_build_is_idempotent`. Expect PASS.
- [ ] Step 5: Commit: `feat: STALKER radiation hot zones`.

### Task 4: Loot, spawns and emission messages

**Files:**
- Create: `patches/types.json`, `patches/messages.xml`, `tests/test_economy.py`
- Modify: `tools/build_mission.py`, adding `apply_types`, `apply_spawns` and `apply_messages`

**Interfaces:**
- `apply_types(mission: Path) -> None`. It reads `patches/types.json` in the format
  `{"multiply": {"<pattern>": factor}, "set": {"<ClassName>": {"nominal": n, "min": m}}}`. A pattern is a class name,
  or a prefix ending in `*`. It multiplies `nominal` and `min` (rounded, with a floor of 1 if the vanilla value was
  above 0) in `db/types.xml`. It always reads from vanilla, which keeps it idempotent.
- `apply_spawns(mission: Path) -> None`. It removes every `<pos>` in `cfgplayerspawnpoints.xml` that is within
  800 m of `reactor`.
- `apply_messages(mission: Path) -> None`. It replaces `db/messages.xml` with `patches/messages.xml`.

**Values (`types.json`):**
- Multiply:
  - `GasMask_Filter` ×2.0
  - `GasMask` ×1.5
  - `GP5GasMask` ×1.5
  - `AirborneMask` ×1.5
  - `NBC*` ×1.5
- High-tier military guns are ×0.7: `M4A1`, `AKM`, `SVD`, `VSS`, `FAL`, `AK101`, `AK74`, `Aug`, `LAR`,
  `SVAL`, `Scout`. Check each name in vanilla `types.xml`, and fail the build on any name not found.
- These guns come back in the Zone as Monolith AI loadouts (Task 6).

**Messages (`messages.xml`):**
- `<deadline>240</deadline><shutdown>1</shutdown>` with the text
  `EMISSION INCOMING. Find cover, stalker. Server restart in #tmin minutes.`
- `<repeat>30</repeat>` with the text
  `THE ZONE | PvE | Discord: <DISCORD_LINK> | Traders at The Bar (Green Mountain) & Rostok (Kumyrna)`
- `<delay>2</delay><onConnect>1</onConnect>` with the text
  `Welcome to the Zone, stalker. Radiation kills - carry filters.`

- [ ] Step 1: Write the failing tests:
  - `test_filter_nominal_doubled`: vanilla 20 becomes 40, vanilla min 15 becomes 30
  - `test_nbc_multiplied`
  - `test_mil_guns_reduced`
  - `test_unknown_class_fails`
  - `test_no_spawn_near_reactor`: no spawn within 800 m, and at least 100 spawns remain
  - `test_messages_has_shutdown_240`
- [ ] Step 2: Run the tests. Expect FAIL.
- [ ] Step 3: Implement all three and add them to `build`.
- [ ] Step 4: Run the full `pytest -v`. Expect PASS.
- [ ] Step 5: Commit: `feat: zone loot economy, safe spawns, emission restarts`.

### Task 5: Server config, mod list and launch script

**Files:**
- Create: `config/mods.json`, `config/serverDZ.cfg`, `tools/make_launch.py`, `tests/test_config.py`
- Output: `build/start.bat`

**Interfaces:**
- `mods.json` format: `[{"name": "@CF", "workshop_id": "1559212036", "required": true, "verified": false}, ...]`
  in the Global Constraints order. Mark each Workshop ID that hasn't been checked as `"verified": false`.
- `make_launch(mods: list[dict], out: Path, include_optional: bool=False) -> None`. It writes `start.bat`:
  `DayZServer_x64.exe -config=serverDZ.cfg -port=2302 -profiles=profiles -cpuCount=4 -dologs -adminlog -netlog -freezecheck "-mod=@CF;@Dabs Framework;..."`
  - The whole `-mod=` argument is in one pair of quotes.
  - Only mods with `required: true` are included, unless `include_optional` is set.
  - `-servermod=` is only for server-side-only mods.

**`serverDZ.cfg` values:**
- `hostname` is the Global Constraints name.
- `password = ""`, `passwordAdmin = "CHANGE_ME"`, `maxPlayers = 60`
- `verifySignatures = 2`, `forceSameBuild = 1`
- `disable3rdPerson = 0`, `disableCrosshair = 1`, `disablePersonalLight = 1`
- `serverTimeAcceleration = 3`, `serverNightTimeAcceleration = 6`
- `serverTimePersistent = 1`
- `class Missions { class DayZ { template = "dayzOffline.chernarusplus"; }; };`

- [ ] Step 1: Write the failing tests:
  - `test_cfg_required_keys`: parse the `key = value;` lines and check every value above
  - `test_cfg_template`
  - `test_launch_mod_order_cf_first`
  - `test_launch_mod_arg_quoted`
  - `test_optional_mod_excluded_by_default`
- [ ] Step 2: Run the tests. Expect FAIL.
- [ ] Step 3: Implement, and have `build` also copy `serverDZ.cfg` and write `start.bat` into `build/`.
- [ ] Step 4: Run the full `pytest -v`. Expect PASS.
- [ ] Step 5: Commit: `feat: server config, mod list, launch script`.

### Task 6: Expansion configs (safe zones, traders, AI)

**Files:**
- Create: `config/expansion/` (JSON files named exactly as Expansion expects under
  `profiles/ExpansionMod/Settings/` and the AI/market folders), `tests/test_expansion.py`
- Create: `docs/expansion-setup.md`

**Interfaces:**
- Consumes: `load_locations`.
- Produces: a `build` step that writes the Expansion configs into `build/profiles/ExpansionMod/...`. Safe zone and
  trader positions come from `locations.json`, never typed in by hand.

**Research first:** read the Expansion wiki on GitHub
(`github.com/salutesh/DayZ-Expansion-Scripts/wiki`, with `CommanderBeelo/DayZ-Expansion-Scripts/wiki` as a mirror)
for the current schemas of SafeZoneSettings, Market/Trader zones and traders, AI patrols, and the PvE/damage
settings. Generate only files whose schema you confirmed. For anything you can't confirm, write the values into
`docs/expansion-setup.md` for the owner to set after the first boot. Expansion generates default settings files on
first launch.

**Values:**
- Circle safe zones of radius 300 m at `the_bar` and `rostok`.
- Trader categories:
  - The Bar: all categories, with artifacts sold here.
  - Rostok: basics, food, medical and filters.
- AI factions:
  - Bandits: roaming patrols of 3–4 on main roads, medium gear.
  - Monolith: static guards of 6–8 at `reactor` and `nwaf`, high-tier military gear (the guns from Task 4).
- Currency: theme the Expansion market currency as "Rubles" (display name), only if the confirmed schema
  allows renaming without a custom mod. Otherwise note it in `expansion-setup.md`.
- Player factions (Loners, Order, Liberty) are Expansion groups. Write the setup steps in `expansion-setup.md`.
- If Expansion has a PvP-damage-off setting, use it and mark the no-PvP mod as optional in `mods.json`.

- [ ] Step 1: Do the research and record the confirmed schemas, with links, in `docs/expansion-setup.md`.
- [ ] Step 2: Write the failing tests:
  - `test_safezones_match_locations`
  - `test_safezone_radius_300`
  - `test_monolith_at_reactor_and_nwaf`
  - `test_expansion_json_valid`
- [ ] Step 3: Run the tests. Expect FAIL.
- [ ] Step 4: Implement.
- [ ] Step 5: Run the full `pytest -v`. Expect PASS.
- [ ] Step 6: Commit: `feat: Expansion safe zones, traders, AI factions`.

### Task 7: Docs and owner checklist

**Files:**
- Create: `docs/rules.md`, `docs/discord.md`, `docs/owner-checklist.md`
- Modify: `README.md`, adding how to build and how to install

**Content:**
- **`rules.md`:**
  - PvE: no damaging players or bases
  - No griefing, blocking or trolling
  - No exploits
  - Light RP is welcome
  - How to join a faction: Loners, Order, Liberty
- **`discord.md`:** the channel list (rules, announcements, server-status, faction-signup, trading, bug-reports,
  suggestions) and a welcome post in the Zone voice.
- **`owner-checklist.md`:** the numbered steps only the owner can do:
  - Check every `verified: false` Workshop ID and its 1.30 update date.
  - Confirm the hosting machine has 8–12 GB of RAM free.
  - Upload `build/` to the server.
  - Set `passwordAdmin` and the Discord link.
  - Test the boot on a private password first. Remove XZone Mutants if it errors.
  - Make it public.
- **`README.md`:** `python tools/build_mission.py` builds the package, and `pytest` checks it.

- [ ] Step 1: Write the docs.
- [ ] Step 2: Run `python tools/build_mission.py`, then `python tools/validate.py build`. Expect no errors.
- [ ] Step 3: Commit: `docs: rules, discord, owner checklist`.
