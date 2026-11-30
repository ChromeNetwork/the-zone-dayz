# Expansion setup (THE ZONE)

Expansion creates its own settings files the first time the server boots. Each file carries an internal
`m_Version`, and guessing those files is how servers break. So we let Expansion create its own files and then
merge our values into them.

Source: the official Expansion wiki, https://github.com/salutesh/DayZ-Expansion-Scripts/wiki (checked
2026-11-30, last wiki update 2026-09-01). The pages used are SafeZoneSettings, How-to-create-AI-Patrols,
How-to-create-AI-Loadouts, Setting-up-Custom-Market-Currencies and How-to-assign-a-player-to-a-faction.

## Step 1: First boot
1. Upload `build/` to the server: `serverDZ.cfg`, `start.bat` and `mpmissions/`.
2. Set a server password in `serverDZ.cfg` (private testing).
3. Start the server once and wait until the console says the server is up. Then stop it.
4. Expansion has now created:
   - `mpmissions/dayzOffline.chernarusplus/expansion/settings/`, which includes `SafeZoneSettings.json` and
     `AIPatrolSettings.json`
   - `profiles/ExpansionMod/`, with Settings, Market, Traders, Loadouts and more

## Step 2: Merge THE ZONE values
On a PC with Python 3 and this project:

```bash
python tools/expansion.py merge "<server>/mpmissions/dayzOffline.chernarusplus"
```

The merge makes these changes:
- **SafeZoneSettings.json:** sets `Enabled` to 1. It replaces any circle within 100 m of our two centres and
  keeps every other circle, cylinder and polygon zone you have.
  - The Bar, Green Mountain: 3714, 425, 5985, radius 300
  - Rostok, Kumyrna: 8387, 292, 5988, radius 300
- **AIPatrolSettings.json:** adds 6 patrols. Each one is cloned from Expansion's own generated entry, so every
  field Expansion expects is present. The merge never clones a wreck or object patrol. It also forces
  `ObjectClassName` to empty, `Chance` to 1, `RespawnTime` to global and `CanSpawnInContaminatedArea` to 1.
  Running it again replaces our patrols instead of duplicating them.
- **AI patrols need the `@DayZ-Expansion-AI` mod.** If `AIPatrolSettings.json` is missing, the merge still does
  the safe zones and tells you.

| Patrol | Faction | Loadout | AI | Behaviour | Where |
|---|---|---|---|---|---|
| Bandits-Dolina | Raiders | BanditLoadout | 4 | ROAMING | 10784, 6684 |
| Bandits-Dubrovka | Raiders | BanditLoadout | 4 | ROAMING | 9779, 10973 |
| Bandits-Grishino | Raiders | BanditLoadout | 4 | ROAMING | 5768, 10208 |
| Bandits-Metalurg | Raiders | BanditLoadout | 4 | ROAMING | 1204, 7975 |
| Monolith-Reactor | Mercenaries | MonolithLoadout | 8 | HALT | Elektro power plant 10382, 2546 |
| Monolith-NWAF | Mercenaries | MonolithLoadout | 8 | HALT | NWAF 4850, 10360 |

The bandit start points are vanilla DayZ's own road ambush spots. `Raiders` are hostile to everyone, and
`Mercenaries` are hostile to everyone except other Mercenaries.

**No Python?** Open `build/expansion-snippets/`. It holds the same entries, ready to paste by hand:
- Paste `CircleZones` over the one in `SafeZoneSettings.json` and set `"Enabled": 1`.
- For each patrol in `AIPatrolSettings.Patrols.json`, copy an existing patrol in `AIPatrolSettings.json`, then
  change its `Name`, `Faction`, `Loadout`, `NumberOfAI`, `Behaviour` and `Waypoints` to ours.
- Copy a patrol whose `ObjectClassName` is empty. Then set `"ObjectClassName": ""`, `"Chance": 1.0`,
  `"Persist": 0`, `"RespawnTime": -2`, `"UseRandomWaypointAsStartPoint": 0`, `"Units": []` and
  `"CanSpawnInContaminatedArea": 1`. Monolith stands inside the radiation zones, so without that last setting they
  never spawn.

## Step 3: Monolith loadout (by hand)
1. In `profiles/ExpansionMod/Loadouts/`, copy `BanditLoadout.json` to `MonolithLoadout.json`.
2. Swap its weapons for the rare guns we made scarcer in world loot: M4A1, AKM, SVD, VSS, FAL, AK101, AK74, Aug,
   AugShort, ASVAL, FAMAS and Scout. Give them NBC or gas mask gear and dark clothing.

Monolith is the main way to get those guns now.

## Step 4: Traders
- Expansion's default Chernarus traders include Green Mountain and Kumyrna. Keep those two as **The Bar** and
  **Rostok**.
- Other default trader zones keep whatever safe zone Expansion gave them. Remove the ones you don't want.
- **The Bar** sells all categories and buys artifacts from the anomaly mod. Add the artifact class names from the
  Ibourbon mod's docs to a new market category (wiki: Adding-a-new-Category-to-the-market).
- **Rostok** sells basics: food, medical, gas mask filters and NBC gear.

## Step 5: Currency ("Rubles")
Expansion's currency is the gold/silver bars and nuggets from Expansion Core, set in
`profiles/ExpansionMod/Market/Exchange.json`. Real ruble notes would need a custom item mod, so we keep the
default currency and call it "Rubles" in the rules, Discord and trader names.

## Step 6: Player factions
- Loners, Order and Liberty are Expansion **groups** (parties) that players create and join. They're for identity
  and quest lines only.
- Leave `PlayerFactions` in `profiles/ExpansionMod/Settings/AISettings.json` empty. That way bandit and Monolith AI
  treat every player the same.

## Step 7: PvE damage
The Expansion wiki has no setting that turns off player-vs-player damage, so the `@NoPvP` mod in
`config/mods.json` stays required. Pick a maintained one on the Workshop and update `mods.json`.
