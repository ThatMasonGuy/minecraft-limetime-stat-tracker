# Lifetime Stat Tracker

A Minecraft Java Edition mod for Fabric and NeoForge that tracks lifetime stats across worlds, servers, Realms, and deleted saves.

Lifetime Stat Tracker keeps cumulative totals in
a shared per-user Tempest Studios data folder, separated by player profile, so
one Minecraft account keeps one running total across launchers while
singleplayer worlds from different game directories still stay distinct.

## Downloads

- **Lifetime Stat Tracker:** [Modrinth](https://modrinth.com/mod/lifetime-stat-tracker/versions) · [CurseForge](https://www.curseforge.com/minecraft/mc-mods/lifetime-stat-tracker/files)

Choose the file for your exact game version and loader on the store.
This branch prepares **2.9.0**. NeoForge and Minecraft 26.4.1 are additions
in this branch. A file is available for download once it appears on the store.

## Features

- Lifetime totals for key stats like play time, distance walked, jumps, mob kills, and deaths
- Per-world and per-server breakdowns
- Advancement tracking across tracked worlds, with recipe unlocks excluded
- Safe support for singleplayer, modded servers, unmodded servers, and Realms
- Manual seed/remove tools for correcting unavoidable unmodded server ambiguity
- Persistent JSON storage in a launcher-agnostic shared data directory, scoped
  by player profile with instance-aware singleplayer world handles

## Supported Environment

| Minecraft Java Edition | Loader choices for 2.9.0 | Runtime Java |
| --- | --- | --- |
| 1.20 and 1.20.1 | Fabric | 17 |
| 1.20.2 through 1.20.4 | Fabric or NeoForge | 17 |
| 1.20.5 through 1.21.11 | Fabric or NeoForge | 21 |
| 26.1 through 26.4.1 | Fabric or NeoForge | 25 |

For [exact versions and dependency pins](COMPATIBILITY.md), including the
older Fabric 26.3 snapshot and NeoForge beta builds, check the compatibility
table. Use Java 25 on 26.x even when your NeoForge file also works on 1.21.

## Installation

1. Set up Fabric Loader or NeoForge for your game version.
2. On Fabric, install the matching Fabric API. NeoForge requires no additional mod.
3. Put one matching Lifetime Stat Tracker jar in your client's `mods` folder.
   Remove the old jar when upgrading or changing loaders.
4. Launch Minecraft and run `/lst` after joining a world.
5. For a reliable world identity on multiplayer, the server owner can install
   the matching server loader's jar and its dependencies. An unmodified server
   still works. Players without the mod can normally join.

**NeoForge server caveat.** On Minecraft 26.4 and 26.4.1, a vanilla
client can get a Network Protocol Error after a NeoForge player has
joined. We reproduced the filter failure with no tracker installed on
26.4.1. A client-only installation on a vanilla server still tracks
stats. See the [connection checks](gradle/smoke-tests.md#neoforge-vanilla-logins).

Both loaders use the same profile data. Keep your existing JSON files and
backups. Some older Fabric builds recorded several counters under a single
unknown key. The fix separates new updates. The original counters cannot
be recovered from that combined value.

## How Tracking Works

The mod reads Minecraft's stat packets and stores local lifetime totals in a
shared per-user Tempest Studios folder outside `.minecraft`:

```text
Windows: %APPDATA%\TempestStudios\Lifetime-Stat-Tracker\
macOS:   ~/Library/Application Support/TempestStudios/Lifetime-Stat-Tracker/
Linux:   $XDG_DATA_HOME/tempest-studios/lifetime-stat-tracker/ or ~/.local/share/tempest-studios/lifetime-stat-tracker/
```

Inside that shared root, JSON files live under `profiles/<player profile>/`,
using the current Minecraft profile id when available. Singleplayer world
handles include the active game directory namespace, so two different
instances with a world named `world` do not collide inside the shared profile
totals.

Stats are tracked by world/server handle inside that player-profile namespace,
then rolled into lifetime totals for that profile across launchers and
instances.

On first run after upgrading, existing unnamespaced data is copied into the
active profile folder if that folder does not already contain tracker data. The
mod first checks for data already at the shared root, then the previous `2.8.0`
app-data folder, then the current launcher's older
`.minecraft/config/lifetime-stat-tracker/` folder. Each legacy source is
auto-imported only once, and legacy files are left untouched as a safety backup.

Singleplayer worlds use a stable local save identity where possible, so renaming a world should not create a duplicate entry.

Modded servers can identify their current world to the client. When the mod is installed on both client and server, the server sends a world identity packet and the client tracks that server world separately.

Unmodded servers and Realms cannot reliably expose their backend world identity to the client. For safety, those are tracked as one aggregate server entry using high-water marks:

- If a stat rises above the stored server value, only the increase is added.
- If a stat is lower than the stored server value, nothing is added and the stored value is not lowered.
- This prevents double counting when proxy servers redirect you between game modes or worlds with separate stat files.

For lower-stat redirected worlds on unmodded servers, use manual seeding.

## Commands

Both command roots are equivalent:

```text
/lifetimestats
/lst
```

Subcommands:

```text
/lst
```

Shows a summary of lifetime totals.

```text
/lst time
```

Shows total play time and per-world play time.

```text
/lst worlds
```

Lists all tracked worlds and servers.

```text
/lst world <name>
```

Shows details for a matching tracked world/server.

```text
/lst advancements
```

Shows unique advancement counts, excluding recipe unlocks.

```text
/lst current
```

Shows the current tracking handle.

```text
/lst debug
```

Shows request/packet/debug counters, including high-water skips for unmodded server aggregates.

```text
/lst seed world <name>
```

Manually seeds the current unmodded server/Realm world into a named entry.

Use this when a server redirects you to a different game mode/world with lower stats than the aggregate server high-water value. The first seed adds the current additive stats. Running the same seed name later adds only positive deltas since the last seed.

```text
/lst remove world <name>
```

Removes a tracked world/manual seed after creating a backup. The removed world's additive stats are subtracted from lifetime totals and clamped at zero. Ambiguous names are rejected so you can use a more specific name or handle.

```text
/lst clear
```

Backs up all tracker JSON files, then clears stored tracker data.

## Server Support

Client-only install works for:

- Singleplayer
- LAN/integrated play
- Unmodded multiplayer servers
- Realms

Installing the matching mod on a Fabric or NeoForge server improves tracking.

- The server sends a world identity on join.
- The server resends identity shortly after join.
- The client can request identity if it did not receive it yet.
- The identity payload has a versioned v2 channel while preserving the older v1 packet shape for compatibility.

Server command:

```text
/lstserver identity
```

Prints the world identity the server is advertising to clients, including the identity source and protocol version. This is useful when debugging multi-world or proxy setups.

## Data Files

Data is stored outside `.minecraft` under:

```text
Windows: %APPDATA%\TempestStudios\Lifetime-Stat-Tracker\
macOS:   ~/Library/Application Support/TempestStudios/Lifetime-Stat-Tracker/
Linux:   $XDG_DATA_HOME/tempest-studios/lifetime-stat-tracker/ or ~/.local/share/tempest-studios/lifetime-stat-tracker/
```

Actual JSON files are stored in the active profile namespace:

```text
<shared root>/profiles/<player profile>/
```

Files:

- `totals.json` - lifetime cumulative stat totals
- `snapshots.json` - last absolute snapshot per handle for delta calculation
- `world_stats.json` - per-world/per-server cumulative stats and metadata
- `advancements.json` - advancement IDs earned per handle

Commands that remove or clear data create backups under:

```text
<data folder>/backups/
```

## Counting Notes

The tracker only adds positive deltas for additive stats.

Non-additive stats such as `time_since_death` and `time_since_rest` are excluded from lifetime totals because adding them across worlds would overcount.

Recipe advancements are ignored so recipe unlock spam does not inflate advancement counts.

Automatic per-world detection for unmodded proxy servers is out of scope. The safe model is:

- automatic high-water aggregate tracking for the server
- manual `/lst seed world <name>` for known lower-stat redirected worlds
- `/lst remove world <name>` for correcting accidental duplicate seeds

## Development

Start Gradle with JDK 25 and install the 17 and 21 toolchains. Use Python
3.11 or newer. From the repo root in PowerShell, run the supported builds
and offline checks together.

```powershell
.\gradlew.bat buildAllVersions --no-daemon --console=plain
python -B scripts/build.py neoforge-1.20.2-1.20.4 --release
python -B scripts/build.py neoforge-1.20.5-26.4.1 --release
python -B -m unittest discover -s scripts
```

On Linux use `./gradlew` and python3. Built files go to build/release under
their profile selectors. These commands build local files only.

## Project Docs

- [Contributor workflow](AGENTS.md), [current checkpoint](TODO.md) and [engineering history](CHANGELOG.md)
- [Compatibility table](COMPATIBILITY.md) and [profile reference](gradle/version-profiles/README.md)
- [Porting decisions](gradle/neoforge-porting.md) and [installed gameplay tests](gradle/smoke-tests.md)
- [Adding a patch](gradle/compatibility-release-playbook.md) and [store workflow](gradle/modrinth-publishing.md)
- [Proposed store copy](gradle/modrinth-project-pages.md) and [2.9.0 notes](gradle/release-notes/2.9.0.md)

## License

LGPL-3.0-or-later. See [LICENSE](LICENSE) and
[LICENSE-GPL-3.0](LICENSE-GPL-3.0).
