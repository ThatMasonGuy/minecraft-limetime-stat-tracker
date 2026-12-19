# Lifetime Stat Tracker handoff

## 2.9.0 · stable Minecraft releases only

[Draft PR 7](https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/pull/7) targets `main`. Three Fabric jars cover
26 stable games from 1.20 through 26.4.1. Two NeoForge jars cover 24 games
from 1.20.2 through 26.4.1. There are no candidate groups. See the
[exact compatibility table](COMPATIBILITY.md).

Removed the Fabric snapshot, an unused pre-release profile and the
CurseForge exception. Every selected store must recognize every game.
Both loaders built locally. All 15 offline publisher tests passed,
including simulated two-store uploads and the manual main-branch guard.
A fresh Windows run passed all seven stable Fabric 26.x games after a
26.3 client exit on the first attempt. The jar hash stayed the same.

## Next steps

1. Run [the two-store workflow](.github/workflows/modrinth-publish.yml)
   on the stable-only commit with `dry_run=true`, `destination=both`
   and blank profile and recovery inputs. Check 50 installed pairs,
   100 logs, five jars and ten plans. Record the run and hashes in
   [verification](gradle/verification/2.9.0.md) and [the matrix](gradle/smoke-tests.json).
2. Recheck the [vanilla login sequence](gradle/smoke-tests.md#neoforge-vanilla-logins)
   when newer NeoForge 26.4 and 26.4.1 builds become available.
3. Keep the PR in draft pending a separate release decision. Follow the
   [release guide](gradle/modrinth-publishing.md) for a fresh rehearsal at
   the intended release commit. Do not merge, publish, tag or edit listings
   without authorization.

## History

See [the engineering changelog](CHANGELOG.md), [porting notes](gradle/neoforge-porting.md),
[earlier migration checkpoints](https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/blob/2aa698d/TODO.md)
and the [pre-migration backlog](gradle/history/2.8.3-TODO.md).
