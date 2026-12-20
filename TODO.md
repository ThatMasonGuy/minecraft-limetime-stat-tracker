# Lifetime Stat Tracker handoff

## Released 2.9.0 on 19 December 2026

The annotated [`v2.9.0` tag and GitHub Release](https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/releases/tag/v2.9.0)
point to publishing commit `d532a734b60cb9df5c339f0abbedaa21a3d7f49c`.
Three Fabric jars cover 26 stable Minecraft versions from 1.20 through
26.4.1. Two NeoForge jars cover 24 from 1.20.2 through 26.4.1.
There are no candidates. See the [exact version table](COMPATIBILITY.md).

The [first publish](https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/actions/runs/50486105468) at `3335ce9` passed
50 installed pairs and delivered Fabric 1.20 through 1.20.4 to both
stores. [PR 8](https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/pull/8) fixed and tested the Modrinth title limit.
The [four-file rehearsal](https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/actions/runs/50487411659) and
[final publish](https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/actions/runs/50488201116) each passed 45 pairs.
Modrinth lists all five files and CurseForge approved all five.
All ten downloads matched their tested jars. See the
[store IDs and release evidence](gradle/verification/2.9.0.md) and
[full hashes](gradle/smoke-tests.json).

## Store descriptions · 20 December 2026

Updated the [shared summary and description](gradle/modrinth-project-pages.md)
on both stores after the release. The public Modrinth API returned the
exact text from the file. CurseForge displayed the same summary, text,
commands and links. Both pages now explain the stable Minecraft ranges,
Fabric API, optional server support and switching loaders.

[PR 10](https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/pull/10)
merged at `5a4ab56`. All 35 offline tests and five builds passed. The
[two-store check](https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/actions/runs/50604403954)
matched the shared copy using Modrinth and CFWidget. The
[CurseForge-only check](https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/actions/runs/50604980984)
also passed and skipped Modrinth. Both runs used `apply=false`.

For the next requested update, follow the [CurseForge push guide](gradle/modrinth-project-pages.md#push-the-curseforge-description).
The author write and optional direct read have only been tested offline.
Verify the first live CLI write against fresh data and record the result
in the listing file. CurseForge's short summary is check-only.

## Windows 26.3 resolved

[Reproduced the crash in stock Minecraft](gradle/verification/2.9.0.md#windows-263-crash-investigation).
The shared test launcher now inherits Mojang's client stack setting.
All nine stock controls with the setting and 12 extra three-worker
tracker pairs passed. The local jars are unchanged. Keep the
[argument check](gradle/smoke-tests.md#client-jvm-arguments) when adding
games. Players and server operators need no configuration changes.

## Next release

No delivery or recovery is pending for 2.9.0. Keep both store receipts
for each file and leave the tag on the commit that completed delivery.
For the next change, follow the [patch playbook](gradle/compatibility-release-playbook.md)
and [publishing guide](gradle/modrinth-publishing.md). Use a new version,
new player notes and a fresh full rehearsal before publishing.

## Local files

The ignored `build/verification-2.9.0` folder holds the evidence archives.
The temporary `%TEMP%\lst-matrix-b382c16` test workspace remains on the
original Windows machine. Automated approval blocked recursive cleanup.
Never use this test workspace as evidence for a new release.

## History

See [the engineering changelog](CHANGELOG.md), [porting notes](gradle/neoforge-porting.md),
[earlier migration checkpoints](https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/blob/2aa698d/TODO.md)
and the [pre-migration backlog](gradle/history/2.8.3-TODO.md).
