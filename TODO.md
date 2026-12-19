# Lifetime Stat Tracker handoff

## 2.9.0 · stable Minecraft releases only

[PR 7](https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/pull/7) targets `main`. Three Fabric jars cover
26 stable games from 1.20 through 26.4.1. Two NeoForge jars cover 24 games
from 1.20.2 through 26.4.1. There are no candidate groups. See the
[exact compatibility table](COMPATIBILITY.md).

[Two-store dry run 50481666627](https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/actions/runs/50481666627)
passed all 27 jobs at `67e0085`. All 50 installed pairs passed on Windows
with three workers and again on GitHub Actions Ubuntu. Verified 100
hosted logs, five packaged and validated jar pairs, ten complete store
plans and 19 offline tests. The live upload step was skipped. See the
[verification record](gradle/verification/2.9.0.md) and [full hashes](gradle/smoke-tests.json).

## Windows 26.3 resolved

[Reproduced the crash in stock Minecraft](gradle/verification/2.9.0.md#windows-263-crash-investigation).
The shared test launcher now inherits Mojang's client stack setting.
All nine stock controls with the setting and 12 extra three-worker
tracker pairs passed. The local jars are unchanged. Keep the
[argument check](gradle/smoke-tests.md#client-jvm-arguments) when adding
games. Players and server operators need no configuration changes.

## Release in progress

The owner requested the full 2.9.0 release on 19 December 2026.
After PR 7 passes, merge into main and rehearse both stores on the
merged commit with blank profile and recovery inputs. Check all five
jars, 50 pairs and ten plans before dispatching live on that same SHA.
Inspect receipts before any retry. After Modrinth succeeds, annotate
`v2.9.0` on the publishing SHA and create one GitHub Release with
links to every Modrinth version. Record both stores' IDs and hashes.
Leave project listings unchanged. See the [runbook](gradle/modrinth-publishing.md).

## Local files

The ignored `build/verification-2.9.0` folder holds the evidence archives.
The temporary `%TEMP%\lst-matrix-b382c16` test workspace remains on the
original Windows machine. Automated approval blocked recursive cleanup.
Never use this test workspace as evidence for a new release.

## History

See [the engineering changelog](CHANGELOG.md), [porting notes](gradle/neoforge-porting.md),
[earlier migration checkpoints](https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/blob/2aa698d/TODO.md)
and the [pre-migration backlog](gradle/history/2.8.3-TODO.md).
