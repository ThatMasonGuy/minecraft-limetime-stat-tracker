# Lifetime Stat Tracker handoff

## 2.9.0 · stable Minecraft releases only

[Draft PR 7](https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/pull/7) targets `main`. Three Fabric jars cover
26 stable games from 1.20 through 26.4.1. Two NeoForge jars cover 24 games
from 1.20.2 through 26.4.1. There are no candidate groups. See the
[exact compatibility table](COMPATIBILITY.md).

[Two-store dry run 50423380968](https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/actions/runs/50423380968) passed at `40c6ed8` after one
Maven Central rate limit. All 50 installed client and server pairs passed
on both Windows and GitHub Actions Ubuntu. Verified all five packaged jars,
100 hosted logs and ten complete store plans. All 15 offline tests passed.
The live upload step was skipped. See [the verification record](gradle/verification/2.9.0.md)
and [full hashes](gradle/smoke-tests.json). This commit records evidence.

## 26.3 client launcher fixed, validation in progress

[Isolated the Windows fault](gradle/verification/2.9.0.md#windows-263-crash-investigation)
without the tracker. Stock, Fabric and NeoForge clients now inherit
Mojang's stack setting. All nine stock controls using that setting,
19 offline tests and all 50 installed command checks passed. The first
three simultaneous tracker pairs passed on the same jars across both
loaders. Finish the repeated 26.3 pairs, full three-worker Windows
groups and both-store rehearsal. Verify the actual logs and hashes.

## Next steps

1. Keep the PR in draft pending a separate release decision. No merge,
   upload, tag, GitHub Release or listing edit is authorized.
2. Recheck the [vanilla login sequence](gradle/smoke-tests.md#neoforge-vanilla-logins)
   when newer NeoForge 26.4 and 26.4.1 builds become available.
3. At the intended release commit, repeat the [two-store rehearsal](gradle/modrinth-publishing.md)
   with `dry_run=true`, `destination=both` and blank profile and recovery
   inputs. Inspect the plans and confirm every stable game on both stores
   before any authorized deployment.

## Local files

The ignored `build/verification-2.9.0` folder holds the evidence archives.
The temporary `%TEMP%\lst-matrix-b382c16` test workspace remains on the
original Windows machine. Automated approval blocked recursive cleanup.
Never use this test workspace as evidence for a new release.

## History

See [the engineering changelog](CHANGELOG.md), [porting notes](gradle/neoforge-porting.md),
[earlier migration checkpoints](https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/blob/2aa698d/TODO.md)
and the [pre-migration backlog](gradle/history/2.8.3-TODO.md).
