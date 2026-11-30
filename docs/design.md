# Server Design: Chernarus Exclusion Zone (STALKER PvPvE)

Status: DRAFT, awaiting owner approval
Game version: 1.30 (PC, Steam Workshop mods)

## 1. Intent
A public DayZ server that plays like S.T.A.L.K.E.R. on Chernarus. After a nuclear incident the map is an exclusion
zone. Players are "stalkers": they gear up at a safe trader base, head into radiation and anomaly fields for
artifacts and loot, and come back alive to sell. Success means a full server that people come back to, because
the risk-and-reward loop is fun for new and veteran players alike.

The owner handed design calls to Claude with the brief "do what's best for the whole server, copy others."
Everything below is modelled on what the busiest STALKER-style DayZ servers do: X-Ray Zone, Rassvet STALKER RP
and Last Zone all run STALKER RP on Chernarus with traders, quests, AI bots and factions. Popular Chernarus
servers also put a safe-zone trader at Green Mountain, plus a second one at Kumyrna.

## 2. Goals / Non-goals / Anti-goals
**Goals**
- A strong STALKER atmosphere: radiation, anomalies, artifacts, factions, a "Bar" hub.
- A clear gameplay loop: gear up, go into the Zone, find loot and artifacts, sell at the trader, upgrade.
- New players can learn the game without being farmed on day 1.
- Stable through DayZ updates, with a small, well-maintained mod list.

**Non-goals**
- Strict, enforced roleplay with whitelists and character applications. Strict RP shrinks the player pool.
  Light RP is encouraged, not required.
- Custom maps (needs extra downloads; Nasdara may need DLC).
- Custom-coded mods by us at launch.

**Anti-goals (a failure even if the server technically works)**
- The Zone being too easy. PvE only works if the AI, radiation and anomalies are a real threat.
- A mod pack so big that players give up during the download, or that breaks on every DayZ patch.
- Loot so generous that the radiation zones stop mattering.

## 3. Approaches considered
**STALKER depth.** The owner picked **B**: vanilla contaminated zones and custom loot, plus one anomaly/artifact mod.
The alternatives were A (vanilla only, no anomalies or artifacts) and C (a full overhaul like Exiled, heavier and
more fragile).

**Player-vs-player model.** The owner chose **PvE**: no player-on-player damage. Claude had proposed factions PvPvE.
- The danger comes from the Zone itself: radiation, anomalies, zombies, plus hostile AI stalkers and bandits
  (Expansion AI), with optional mutants.
- This matches the market: PvE community servers are the busiest DayZ servers right now.

**Trader and gameplay framework.** Claude's call: **DayZ Expansion**.
- Expansion bundles traders (Market), safe zones, groups/parties, quests, AI bots and missions in one suite.
  These are exactly the features the top STALKER servers advertise.
- TraderX (TraderPlus's successor) is lighter, but it would need extra mods for quests, AI and safe zones, which
  makes the mod list longer.
- Trade-off: Expansion needs much more RAM (guides say 10GB+ for a heavy modded server). This is a step up from
  "lightweight B", accepted because it replaces several separate mods.

## 4. The design

### Mode & rules
- **PvE.** Players can't damage players or their bases, enforced by a no-PvP mod. Traders are still safe zones,
  which stops zombies and AI there.
- **Player factions** (Expansion groups, for identity and quest lines, not for fighting each other):
  - **Loners**: the default.
  - **Order**: Duty-style.
  - **Liberty**: Freedom-style.
- **Hostile AI factions** (Expansion AI):
  - **Bandits** patrol the roads and the edges of the Zone.
  - **"Monolith"**: heavily armed AI that guards the reactor (Elektro power station) and the NWAF hot zone. They
    are the endgame threat.
- **Light rules:** no griefing, blocking or trolling, no exploiting, and only light RP encouraged. Full rules go
  in `docs/rules.md`.
- **3rd person: ON.** Most populated servers run 3PP. **Crosshair: OFF.**

### Map layout (Chernarus)
- **The Bar** (main hub, safe zone): Green Mountain. It holds the main traders, a bank/ATM and a faction board.
- **Rostok** (second safe zone, smaller trader): Kumyrna.
- **Radiation hot zones** (static `ContaminatedArea_Static` entries in `cfgEffectArea.json`):
  - The vanilla static zones are kept.
  - Added: the NWAF hangars, the Tisy military base, and the Elektro power station as the "reactor".
  - The dynamic gas-zone event (`StaticContaminatedArea`) ships with `nominal 0` in vanilla 1.30, and we keep it
    off so gas never lands on players' bases. Its spawn points near the safe zones are removed anyway.
- **Anomaly fields:** placed with the anomaly mod near the hot zones and in a few roadside "surprise" spots.
  Artifacts spawn there.

### Economy & loot (`types.xml`)
- Gas masks, filters and NBC gear spawn at a common-but-not-guaranteed rate. Filters are a regular expense.
- Top-tier military loot is concentrated in the hot zones. General military loot outside them is cut.
- Artifacts sell for good money at the traders. They are the main money-maker, which drives players into the Zone.
- The currency is themed as "Rubles". This is a rename of the Expansion currency, and how to do it is left to
  the builder.

### Server settings (`serverDZ.cfg`)
- 60 slots at launch, raised once the population proves it.
- Restarts every 4 hours with in-game warnings, themed as "Emission incoming".
- Day/night: a slightly faster day and a much faster night. The exact values are left to the builder.

### Mod list (load order)
**Core**
1. CF, Community Framework (1559212036)
2. DabsFramework (an Expansion dependency)
3. DayZ Expansion bundle: core, market/traders, safe zones, quests, missions, groups, base building, map,
   vehicles. **Plus `@DayZ-Expansion-AI`, a separate Workshop item.**
4. VPPAdminTools: admin tools

**PvE & theme**
5. A no-PvP damage mod (pick the best-maintained one on the Workshop, e.g. "NoPvP"), unless Expansion's own
   settings can block player damage cleanly.
6. Stalker Anomaly and Detectors by Ibourbon (3716633669): anomalies, artifacts, detectors.

**Quality of life**
7. BaseBuildingPlus (1710977250): more base pieces. PvE players build a lot.
8. DayZ-Dog: companion dogs, very popular on PvE servers. Themed as tamed "blind dogs".
9. Server_Information_Panel: an in-game panel with rules, the Discord link and faction info.

**Optional, test first**
10. XZone STALKER Mutants: bloodsuckers, pseudodogs and other mutants. It's older and comments report spawn
    problems, so test it on a private server before it goes live. Drop it if it's broken on 1.30.

**STALKER extras (turned on by the owner):**
11. StalkerEmission2.0 (3745458573): real blowouts with shelter checks, in the middle of play
12. STALKER Armor Pack (3259346686): SEVA, exoskeletons, NBC and faction armbands

**Suggested extras, off by default** (copied from what other servers run; turn on with `"required": true`):
- WindstridesClothingPack: about 3M subscribers
- FlipTransport: about 3M subscribers
- CarCover: about 1.5M subscribers

**Not added (Expansion already covers these):** Code Lock (Expansion has code locks), VanillaPlusPlusMap
(Expansion has its own map), and TraderPlus/TraderX.

Every mod must show an update for 1.30 before it goes live.

### Branding
- Working name: **"THE ZONE | Chernarus Exclusion | STALKER PvE | AI | Anomalies | Traders | 1.30"**
- Discord with a status bot, rules, faction sign-up and restart times.

## 5. Constraints
- PC only (Workshop mods).
- The server cannot run in this cloud session. Files are built here and copied to the real server machine or host.
- That machine needs enough RAM for Expansion (plan for 10GB+ free for the server).
- steamcommunity.com is blocked from this session, so Workshop IDs and dependencies have to be checked by the
  owner, or by allowing that host.

## 6. Left to the builder
- Exact coordinates for each zone and trader, and the zone radii.
- Exact trader item lists and prices.
- The day/night acceleration values.
- The Expansion config file structure for the current Expansion version.
- How to theme the currency.

## 7. Open, owner to answer
- Where it will be hosted, and how much RAM that machine has. This affects whether Expansion is viable.
