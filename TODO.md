# Lifetime Stat Tracker handoff

## 2.10.0 released · 26 December 2026

[Modrinth](https://modrinth.com/mod/lifetime-stat-tracker/versions) and
[CurseForge](https://www.curseforge.com/minecraft/mc-mods/lifetime-stat-tracker/files/all)
each returned seven file IDs. The annotated [`v2.10.0` tag and GitHub Release](https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/releases/tag/v2.10.0)
point to `a2b6ad8`, the exact [publishing commit](https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/commit/a2b6ad8cf0723786793553b04cb991fc5516cd18).
See [receipts and verification](gradle/verification/2.10.0.md) and
[full file hashes and pins](gradle/verification/2.10.0-release.json).

- [PR 12](https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/pull/12),
  [main CI](https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/actions/runs/51948231733) and the
  [full rehearsal](https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/actions/runs/51948255139) passed.
  In the [live run](https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/actions/runs/51950072308) a Maven 429
  stopped one build before delivery. Retried that build, then verified
  74 installed pairs, 148 logs, all 14 plans and 14 receipts. Every
  public download matched its tested file. Use the live Fabric 26.x
  digest because Loom reordered its client entries between builds.
- The three Fabric files cover 26 stable games, two NeoForge files
  cover 24 and two Forge files cover 24. There was no Forge installer
  for 1.20.5 or 1.21.2. See the [exact coverage](COMPATIBILITY.md).
- The shared profile kept its totals across a Fabric to Forge switch.
  Both Forge jars matched across Windows and Linux. Keep both Forge
  namespace targets and retest the entire group whenever a file changes.
  Keep the test-only shutdown helper confined to 51.0.33 and 59.0.5.
- Pre-release [listing checks](gradle/modrinth-project-pages.md#live-update-record)
  matched the live 2.9.0 copy. The proposed 2.10.0 wording sits outside
  the synchronized sections. The separate listing guide PR remains
  independent.

The [download guide](README.md#downloads) and [compatibility table](COMPATIBILITY.md#exact-installed-games)
link to the two stores' files for each tested range.

## Next task

Confirm all seven entries on the public CurseForge Files page. All
seven direct downloads passed. Do not repeat the uploads.
Keep the [proposed listing text](gradle/modrinth-project-pages.md#proposed-2100-wording-for-review)
separate until a listing update is requested. For the next stable
game, use the [patch playbook](gradle/compatibility-release-playbook.md)
and [Forge extension steps](gradle/forge-porting.md#add-the-next-stable-game).

## Local evidence

The ignored `build/verification-2.10.0` folder holds both main runs and
public downloads. `build/forge-audit` holds branch runs and Windows logs.
The isolated game cache is `D:\lst-forge-matrix`.
Keep these away from player data and release jars. The signed-in
launcher and real profiles are unnecessary for the suite.

## Published history

[2.9.0](gradle/verification/2.9.0.md) shipped five files on both stores.
Its tag and GitHub Release point to `d532a73`. The
[previous checkpoint](https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/blob/5a4ab560069eb4e46945080cd0ceba67633d3fbe/TODO.md)
includes store delivery and recovery, local evidence paths and the
Windows 26.3 crash investigation. Preserve Mojang's
[client stack setting](gradle/smoke-tests.md#client-jvm-arguments).

See [the changelog](CHANGELOG.md), [NeoForge porting notes](gradle/neoforge-porting.md)
and [pre-migration backlog](gradle/history/2.8.3-TODO.md).
