# Lifetime Stat Tracker handoff

## 2.10.0 rehearsed on main · 26 December 2026

The [Forge port](gradle/forge-porting.md) adds two files covering
24 stable Minecraft games from 1.20 to 26.4.1. Forge had no installer
for 1.20.5 or 1.21.2. The three Fabric files still cover 26 games and
the two NeoForge files cover 24. The [exact game lists](COMPATIBILITY.md)
and [Forge loader pins](modules/forge/profiles.json) are authoritative.
The seven groups are enabled. Nothing has been published for 2.10.0.

- [PR 12](https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/pull/12)
  merged at `a2b6ad8`. [Main CI](https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/actions/runs/51948231733)
  and the [full main rehearsal](https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/actions/runs/51948255139)
  passed. Verified 74 pairs, 148 logs and all 14 plans. The seven hashes
  matched the branch rehearsal. The upload was skipped.
- [Candidate workflow](https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/actions/runs/51625481602)
  passed 24 Forge pairs at `35bf7f1`. Audited both jars, seven batch
  reports and 48 logs before promotion in `be25049`.
- [Full two-store rehearsal](https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/actions/runs/51628111778)
  at `915904b` passed 44 offline tests, 74 installed pairs and seven
  production validations. Verified all 14 plans and the skipped upload.
  See [hashes, stock controls and limits](gradle/verification/2.10.0.md).
- The shared profile kept its totals across a Fabric to Forge switch.
  Both Forge jars matched across Windows and Linux. Keep both Forge
  namespace targets and retest the entire group whenever a file changes.
  Keep the test-only shutdown helper confined to 51.0.33 and 59.0.5.
- Both [listing checks](gradle/modrinth-project-pages.md#live-update-record)
  matched the live 2.9.0 copy. The proposed 2.10.0 wording sits outside
  the synchronized sections. The separate listing guide PR remains
  independent.

## Next task

Publish the authorized 2.10.0 files using the guarded workflow on
`a2b6ad8`. Audit store receipts and public downloads, tag that exact
commit and record the GitHub Release. Listing changes need their own
request. For another stable game, use the [patch playbook](gradle/compatibility-release-playbook.md)
and [next Forge commands](gradle/forge-porting.md#add-the-next-stable-game).

## Local evidence

The ignored `build/forge-audit` folder contains the downloaded runs
and Windows logs. The isolated game cache is `D:\lst-forge-matrix`.
Keep these away from player data and release jars. The signed-in
launcher and real profiles are unnecessary for the suite.

## Published history

[2.9.0](gradle/verification/2.9.0.md) remains the public release on
both stores. Its tag and GitHub Release point to `d532a73`. The
[previous checkpoint](https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/blob/5a4ab560069eb4e46945080cd0ceba67633d3fbe/TODO.md)
includes store delivery and recovery, local evidence paths and the
Windows 26.3 crash investigation. Preserve Mojang's
[client stack setting](gradle/smoke-tests.md#client-jvm-arguments).

See [the changelog](CHANGELOG.md), [NeoForge porting notes](gradle/neoforge-porting.md)
and [pre-migration backlog](gradle/history/2.8.3-TODO.md).
