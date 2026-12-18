# Lifetime Stat Tracker TODO

### Record the verified 2.9.0 two-store rehearsal and remaining limits

[Draft PR 7](https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/pull/7) is ready for review. [Run 50257832557](https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/actions/runs/50257832557) passed 27 jobs at 65da639. Verified five packaged jars, 51 paired games, 102 logs and ten plans. Replayed full and selective plans locally. The live upload step was skipped. See [the evidence](gradle/verification/2.9.0.md) for hashes and [the NeoForge beta limitation](gradle/smoke-tests.md#neoforge-vanilla-logins). No pending targets or release actions. Local links, verifySmokeTestMatrix, 11 offline tests and diff checks passed.

Next step at this checkpoint is to keep the PR in draft for a separate release decision, recheck the beta vanilla login sequence on newer pins and repeat the two-store dry run at the intended release SHA.

## Checkpoint history, newest first

### Make stock login and cross-loader save controls reproducible

A fresh vanilla client joined a 26.4.1 tracker server. After a NeoForge session the 26.4 and 26.4.1 beta servers can fail vanilla configuration. A second run on 26.4.1 reproduced the same duplicate vanilla_filter exception with an empty server mods directory. Recorded this upstream limitation in player notes. The 26.3 mixed session passed. Cross-loader reconnects preserved one jump and Stone Age on 1.20.2, 1.21.1 and 26.4.1. Rechecked the new control CLI, the focused 1.20.2 server Gradle task and 11 offline tests.

Next step at this checkpoint is to confirm the final rehearsal uses the revised release notes.

### Isolate native extraction and temporary files for parallel game launches

Hosted run 50255276388 failed during native library loading in three concurrent batches. Fabric 1.20 and NeoForge 1.21.11 logged SIGBUS in ld-linux and Fabric 1.21.3 failed to locate liblwjgl_opengl.so. Each JVM now has a separate native extraction directory, OS temp, XDG cache and java.io.tmpdir. Verified separate native files, parallel 1.20 and 1.20.1 gameplay and 11 offline tests. No production code changed.

Next step at this checkpoint is to repeat hosted validation on all profiles and inspect the plans.

### Document two-loader installation, maintenance and store recovery

Replaced obsolete single-loader guidance with exact games, pins, cut points, candidate builds, gameplay assertions, release inputs, recovery and a new-patch checklist. Archived the earlier backlog and preserved player commands, migration instructions and the listing feedback links. Verified local links and git diff --check. The hosted rehearsal and optional-client controls remain in progress.

Next step at this checkpoint is to isolate native library extraction in concurrent game JVMs and finish the hosted rehearsal.

### Account for the missing CurseForge snapshot label without dropping stable games

Hosted preflight 50255071319 found no CurseForge mod category for 26.3-snapshot-1. The public Modrinth catalog lists it. Keep this tested version on Modrinth and omit only that absent label from the CurseForge request. Report the omission, fail on any other missing version and check Modrinth labels before building. All 11 offline tests passed.

### Enable three Fabric and two NeoForge profiles after installed gameplay passes

Recorded 27 Fabric checks including 26.3-snapshot-1 and 24 NeoForge checks. Fabric 26.3 exited once with Windows code 0xC0000005 before periodic save and then passed a fresh eight-game run on identical bytes. NeoForge passed the shared packet change on 1.20.2–1.20.5, 1.21.1 and 26.4.1. buildAllVersions, both NeoForge release builds, ten offline tests and a full legacy NeoForge release plan passed. The historical digest table is never accepted in place of fresh workflow evidence.

### Separate supported builds and installed gameplay from guarded store delivery

Push and PR jobs select supported builds only and run offline tests. Manual candidate checks accept exact games and side filters. The dry-run-first workflow distributes identical jars to small game batches and collects validated artifacts before either store. YAML parsing, selector probes, git diff --check and all nine publisher tests passed locally. The hosted rehearsal remains required.

### Validate complete gameplay evidence before planning either store

Added a shared Python planner for both loaders and both stores. It rechecks every packaged file, class version, metadata, client and server log, game list and digest. Recovery requires a completed manual main run, successful validation and matching listed Modrinth file. Nine offline tests, a Modrinth preflight without credentials and jar inspection across all five candidates passed. Store project IDs were checked against the actual listings.

### Exercise packaged Fabric jars and fix production networking across API changes

Replaced embedded launch hooks and the old Loom-only smoke project with installed client/server gameplay. Trial profiles combine 1.20.5 through 1.21.11 and all retained 26.x games. buildValidationVersions and both NeoForge candidate builds passed. Both pre-change NeoForge gameplay sweeps passed (3 + 21). Fabric 1.20, 1.20.1, 1.20.5 and 1.20.6 passed after fixing the inherited classpath, stat request and server context. No new groups enabled yet. The old upload task is retired pending the shared publisher.

### Support both Java 17 NeoForge transports and stabilize client feedback

The 20.4.253 anchor passed 20.2.93, 20.3.8-beta and 20.4.253 gameplay. CommandSourceStack feedback fixed the 1.21.6 failure in a focused pair. Added the Mixin minimum version and rebuilt both candidates and all five Fabric profiles. Full NeoForge retests in progress.

### Probe a single typed NeoForge jar across Java 21 and 25

20.5 and 21.11 passed. On 26.4.1 CommandBox rejected arbitrary suggestion predicates and Gui.getChat changed. Keep the operator execution check, use the native visibility predicate there and send feedback through the client player. The 1.21.1 anchor now passes 26.4.1. Full candidate matrix running via scripts/matrix.py.

### Prove the independent NeoForge 1.21.1 port

NeoForge 21.1.268 candidate built and passed paired play, command aliases, identity, reconnect, stock server tracking and a real stock client connection. SHA-512 `496ba47eee88725a26e9aca86feec9bc5c0557d92bc891c74760073c64fed14030c3610eb08fad10c78fe8a9e8dd6edfc5ccacae46881090b2770a89e71dbb3f`.

### Share tracking, identity and commands across loader boundaries

Fabric buildAllVersions passed all five profiles. A production 1.21.1 pair passed identity, jump, advancement filtering and JSON checks. Chat showed both /lst current and /lifetimestats. Shared sources have no loader imports.

### Preserve real stat keys and early updates on remapped Fabric

Started 2.9.0. All five builds passed. Verified the 1.21.1 stock-server regression and 1.20 installed pair against independent server saves. A concurrent rebuild invalidated an extra paired test as expected when its source SHA-512 changed. Keep release artifacts immutable during runs.

### Exercise packaged Fabric gameplay on isolated loopback servers

Recorded the 2.8.3 baseline in gradle/neoforge-porting.md. Fabric 26.4 passed including a fresh client reconnect and vanilla login. Real 1.21.1 play against a stock server exposed collapsed stat keys despite a successful build.

## Earlier releases

The [pre-migration backlog](gradle/history/2.8.3-TODO.md) preserves the original notes through 2.8.3. Its old task names and compatibility targets are historical.
