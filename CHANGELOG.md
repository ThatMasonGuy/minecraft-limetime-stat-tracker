# Changelog

All notable project changes will be documented here.

## Unreleased

- Record production checksums and batch evidence separately from candidate results. Pin the previous 2.9.0 evidence link to that version's smoke records.

- Document Forge build setup, installed controls, profile extension, evidence downloads and two-store rehearsal alongside the existing workflows.

- Allow only unpublished Forge extensions to repeat enabled games. Test duplicate promotion and keep future loader availability independent.

- Enable the two exact Forge groups on complete paired gameplay evidence. Save candidate pins, run, SHA-256 and SHA-512 separately from production evidence.

- Draft Forge installation and summary text for review while retaining the active synced fields. Both read-only CLI checks passed.

- Allow independent local verification of unmerged Forge candidate artifacts, including batch boundaries, gameplay markers and SHA-256 and SHA-512 digests.

- Extend both guarded planners and offline delivery tests to Forge, including unique CurseForge labels and exact loader dependencies.

- Checked profile keys, pin ordering, SRG targets, loader intervals,
  resources and the two sides' logs. Verified the exact Forge game set
  against the stable Fabric list with two documented exclusions.

- Bound separate test-only cleanup to ServerStoppedEvent on Forge 51.0.33
  and 59.0.5. Require the stopped marker and a clean exit. The tracker
  jars neither depend on nor contain the helper.

- Separated candidate packaging from installed workers. Retained the
  focused side and game paths. Check player permissions and reject
  outbound identity traffic in the stock peer controls.

- Reserved 2.10.0 for Forge support and added the shared player notes.
  The existing five groups remain enabled.

- Added Forge 46 through 49 input, tick, quit and command names to the
  disposable probe. Kept all probe code out of production jars.

- Compiled the original Forge channel bridge against the 1.20.1 universal
  API on the compile classpath only. Shared the same request and v1/v2
  codecs with the newer channel implementation.

- Reused NeoForge's CommandBox-compatible suggestions on Forge and retained
  the execution guard. Resolved the SRG registry, advancement, op and save
  names alongside the official and intermediary names.

- Added ForgeGradle, the renamer and Mixin processing for the five
  Java 17 games. Only the remapped jar goes to candidate or release staging.

- Extended the unpublished named candidate to 19 pins. Bind event handlers
  once for Forge's two bus APIs and keep the Mixin level usable on Forge 50.

- Connected the existing trackers to Forge. Kept client classes behind the
  physical side check and negotiated three directional, optional messages.

- Added the independent Forge project, installed compile classpath, native
  metadata and candidate selectors. Kept the Fabric and NeoForge builds independent.

- Added an isolated Forge installer and client and server launch paths,
  including the 49.0.2 shim, verified downloads and the input probe manifest.

- Verified the 2.9.0 baseline before adding Forge. Checked the 26 stable
  manifests and their JDKs, Modrinth labels and 24 Forge installer checksums.
  The Maven index omits 1.20.5 and 1.21.2.

- Added a separate [manual listing workflow](.github/workflows/sync-store-pages.yml)
  for either or both stores. It defaults to read-only checks and restricts
  writes to a fresh manual dispatch on the current main commit.

- Added a [CurseForge project page command](gradle/modrinth-project-pages.md#sync-the-listings)
  using the same Markdown as Modrinth. It checks the summary, formatting
  and links, submits only the long description on request and reports an
  unconfirmed result without repeating a write.

- Added a [Modrinth project page command](gradle/modrinth-project-pages.md#sync-the-listings)
  to compare the public listing with the shared Markdown. An explicit
  `--apply` writes only changed summary or body text and verifies the result.

## 2.9.0 · 19 December 2026

- Updated the [project descriptions](gradle/modrinth-project-pages.md) on 20 December. Both stores now show the Fabric and NeoForge ranges, dependencies, client and server setup, profile continuity and in-game commands. Verified both public listings.

- Released five files on [Modrinth](https://modrinth.com/mod/lifetime-stat-tracker/versions) and [CurseForge](https://www.curseforge.com/minecraft/mc-mods/lifetime-stat-tracker/files/all). Confirmed five listed versions on Modrinth and five approvals on CurseForge. Verified all ten downloads against the tested jars and tagged [v2.9.0](https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/releases/tag/v2.9.0) at `d532a73`. [Release receipts and full verification](gradle/verification/2.9.0.md#published-files).

- The [initial publish](https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/actions/runs/50486105468) at `3335ce9` passed 50 installed pairs and delivered Fabric 1.20 through 1.20.4 to both stores. Modrinth rejected a 65-character title on the next file. Added preflight checks for its 64-character title and 32-character version number limits. The [new rehearsal](https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/actions/runs/50487411659) and [completion run](https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/actions/runs/50488201116) each passed 45 pairs for the other four files. Kept both original receipts and completed delivery without duplicates.

- Finalized the player notes and installation guidance for all five files. Retained both sets of upload plans, the tested artifacts and receipts.

- Verify the 26.3 client launcher fix on Fabric and NeoForge. All 12 stress pairs passed at three workers on the original Windows jars. All 50 pairs passed again on Windows and hosted Ubuntu. [Two-store dry run 50481666627](https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/actions/runs/50481666627) passed all 27 jobs at `67e0085`. Compared the original and validated files, 100 hosted logs and all ten dry-run plans. No live upload. [Evidence and controls](gradle/verification/2.9.0.md).

- Restore Mojang's `-XX:StackShadowPages` setting in the shared installed-client launcher. It applies to 26.3, 26.4 and 26.4.1 on both loaders and stock Minecraft. Nine stock controls passed at 32 pages. The default of 8 reproduced the Windows access violation. Verified all 50 installed command lines and 19 offline tests. No mod or server change.

- Reproduce the Windows 26.3 access violation in stock Minecraft and an isolated NeoForge client without Lifetime Stat Tracker. Map the native failure to a HotSpot stack probe and identify a difference between Mojang's client arguments and the test launcher. [Investigation record](gradle/verification/2.9.0.md#windows-263-crash-investigation).

- Verify all five stable-only jars for 2.9.0. [Dry run 50423380968](https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/actions/runs/50423380968) passed at `40c6ed8` after a selective retry for a Maven Central HTTP 429. Verified 50 installed pairs on Windows and again on Ubuntu, 100 hosted logs, ten complete plans and the original and validated file hashes. Both loaders passed full two-worker retests after Windows 26.3 exits. Stock and loader-only controls passed. Both stores list the same games per file. The real upload step was skipped. [Evidence and remaining limits](gradle/verification/2.9.0.md).

- Limit 2.9.0 to stable Minecraft releases. Remove the Fabric 26.3 snapshot, its loader alias, the unused 26.2 pre-release profile and conditional CurseForge omission. Resolve every game on each store and require Mojang release entries before installation. This supersedes the earlier 51-pair rehearsal. All five local builds and 15 offline tests passed, including simulated delivery of every file to both stores and rejection of unauthorized live dispatch. The revised Fabric jar passed all seven 26.x games on Windows after a 26.3 client exit during the first attempt.

- Record the verified 2.9.0 two-store rehearsal and remaining limits. [Draft PR 7](https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/pull/7) is ready for review. [Run 50257832557](https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/actions/runs/50257832557) passed 27 jobs at 65da639. Verified five packaged jars, 51 paired games, 102 logs and ten plans. Replayed full and selective plans locally. The live upload step was skipped. See [the evidence](gradle/verification/2.9.0.md) for hashes. No pending targets or release actions. Local links, verifySmokeTestMatrix, 11 offline tests and diff checks passed.

- Make stock login and cross-loader save controls reproducible. A fresh vanilla client joined a 26.4.1 tracker server. The 26.3 mixed session passed. Cross-loader reconnects preserved one jump and Stone Age on 1.20.2, 1.21.1 and 26.4.1. Rechecked the new control CLI, the focused 1.20.2 server Gradle task and 11 offline tests.

- Isolate native extraction and temporary files for parallel game launches. Hosted run 50255276388 failed during native library loading in three concurrent batches. Fabric 1.20 and NeoForge 1.21.11 logged SIGBUS in ld-linux and Fabric 1.21.3 failed to locate liblwjgl_opengl.so. Each JVM now has a separate native extraction directory, OS temp, XDG cache and java.io.tmpdir. Verified separate native files, parallel 1.20 and 1.20.1 gameplay and 11 offline tests. No production code changed.

- Document two-loader installation, maintenance and store recovery. Replaced obsolete single-loader guidance with exact games, pins, cut points, candidate builds, gameplay assertions, release inputs, recovery and a new-patch checklist. Archived the earlier backlog and preserved player commands, migration instructions and the listing feedback links. Verified local links and git diff --check. The hosted rehearsal and optional-client controls remain in progress.

- Account for the missing CurseForge snapshot label without dropping stable games. Hosted preflight 50255071319 found no CurseForge mod category for 26.3-snapshot-1. The public Modrinth catalog lists it. Keep this tested version on Modrinth and omit only that absent label from the CurseForge request. Report the omission, fail on any other missing version and check Modrinth labels before building. All 11 offline tests passed.

- Enable three Fabric and two NeoForge profiles after installed gameplay passes. Recorded 27 Fabric checks including 26.3-snapshot-1 and 24 NeoForge checks. Fabric 26.3 exited once with Windows code 0xC0000005 before periodic save and then passed a fresh eight-game run on identical bytes. NeoForge passed the shared packet change on 1.20.2–1.20.5, 1.21.1 and 26.4.1. buildAllVersions, both NeoForge release builds, ten offline tests and a full legacy NeoForge release plan passed. The historical digest table is never accepted in place of fresh workflow evidence.

- Separate supported builds and installed gameplay from guarded store delivery. Push and PR jobs select supported builds only and run offline tests. Manual candidate checks accept exact games and side filters. The dry-run-first workflow distributes identical jars to small game batches and collects validated artifacts before either store. YAML parsing, selector probes, git diff --check and all nine publisher tests passed locally. The hosted rehearsal remains required.

- Validate complete gameplay evidence before planning either store. Added a shared Python planner for both loaders and both stores. It rechecks every packaged file, class version, metadata, client and server log, game list and digest. Recovery requires a completed manual main run, successful validation and matching listed Modrinth file. Nine offline tests, a Modrinth preflight without credentials and jar inspection across all five candidates passed. Store project IDs were checked against the actual listings.

- Exercise packaged Fabric jars and fix production networking across API changes. Replaced embedded launch hooks and the old Loom-only smoke project with installed client/server gameplay. Trial profiles combine 1.20.5 through 1.21.11 and all retained 26.x games. buildValidationVersions and both NeoForge candidate builds passed. Both pre-change NeoForge gameplay sweeps passed (3 + 21). Fabric 1.20, 1.20.1, 1.20.5 and 1.20.6 passed after fixing the inherited classpath, stat request and server context. No new groups enabled yet. The old upload task is retired pending the shared publisher.

- Support both Java 17 NeoForge transports and stabilize client feedback. The 20.4.253 anchor passed 20.2.93, 20.3.8-beta and 20.4.253 gameplay. CommandSourceStack feedback fixed the 1.21.6 failure in a focused pair. Added the Mixin minimum version and rebuilt both candidates and all five Fabric profiles. Full NeoForge retests in progress.

- Probe a single typed NeoForge jar across Java 21 and 25. 20.5 and 21.11 passed. On 26.4.1 CommandBox rejected arbitrary suggestion predicates and Gui.getChat changed. Keep the operator execution check, use the native visibility predicate there and send feedback through the client player. The 1.21.1 anchor now passes 26.4.1. Full candidate matrix running via scripts/matrix.py.

- Prove the independent NeoForge 1.21.1 port. NeoForge 21.1.268 candidate built and passed paired play, command aliases, identity, reconnect, stock server tracking and a real stock client connection. SHA-512 `496ba47eee88725a26e9aca86feec9bc5c0557d92bc891c74760073c64fed14030c3610eb08fad10c78fe8a9e8dd6edfc5ccacae46881090b2770a89e71dbb3f`.

- Share tracking, identity and commands across loader boundaries. Fabric buildAllVersions passed all five profiles. A production 1.21.1 pair passed identity, jump, advancement filtering and JSON checks. Chat showed both /lst current and /lifetimestats. Shared sources have no loader imports.

- Preserve real stat keys and early updates on remapped Fabric. Started 2.9.0. All five builds passed. Verified the 1.21.1 stock-server regression and 1.20 installed pair against independent server saves. A concurrent rebuild invalidated an extra paired test as expected when its source SHA-512 changed. Keep release artifacts immutable during runs.

- Exercise packaged Fabric gameplay on isolated loopback servers. Recorded the 2.8.3 baseline in gradle/neoforge-porting.md. Fabric 26.4 passed including a fresh client reconnect and vanilla login. Real 1.21.1 play against a stock server exposed collapsed stat keys despite a successful build.

- Replace redundant version and download footers in Modrinth descriptions with a GitHub issue link for missing versions and feature requests.

- Updated the canonical Modrinth summary and opening copy, preserving the full storage paths and migration guidance.

- Record the shipped plain-type icon assets as the source for Modrinth project icons. Existing mod files and galleries are unchanged.

- Replace project and embedded icons with deterministic plain typography.

- Stable Minecraft 26.3 and 26.4 passed exact packaged client and dedicated-server validation on 2026-12-11. Promoted 26.3-26.4 to supported release profiles for 2.8.3; scoped publish validation and upload succeeded (run `48730884236`); the release is live on Modrinth and CurseForge. Evidence: 26.3: https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/actions/runs/48721587078; 26.4: https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/actions/runs/48721587078.

- Stabilize hosted client smoke launches with SDL3 EGL, Mesa software
  graphics, a longer live tick window, and bounded task execution.

### Added

- Adapt the server identity command permission to Fabric's newer custom
  permission-predicate API when available, retaining the same operator-list
  authorization rule and an execution-time check.
- Adapt the server smoke hook to Minecraft 26.4's command-box API and verify
  the command on actual isolated 26.3 and 26.4 Fabric diagnostic servers.

- Strengthen the dedicated-server smoke hook to execute the actual
  `/lstserver identity` command and assert the configured smoke-world identity.
  This is independent of client-side stat/advancement capture, which still
  requires a real client session to validate.

- Stage a non-publishable `26.3-26.4` release candidate and exact smoke
  profiles for the final 26.3 and 26.4 Minecraft releases, using Loader
  0.20.1, Loom 1.19.7, and Gradle 9.8.0. Complete source compilation passed
  against both exact runtimes. The same 26.3-compiled class files passed
  the new headless compatibility probe on both versions. Packaged client
  and server smoke gates remain pending.


- Added `gradle/release-notes/2.8.2.md` for the Minecraft `26.2` and
  `26.3-snapshot-1` support refresh.
- Added exact smoke runtime profiles for stable Minecraft `26.2` and
  `26.3-snapshot-1`.
- Added the initial Gradle version-profile foundation:
  - Dynamic active-profile loading from `gradle/version-profiles/*.properties`.
  - Supported profile `1.21.11` and candidate profiles `1.20-1.20.4`,
    `1.20.5-1.21.10`, and `26.1-26.2-pre-3`.
  - Active profile expansion for `fabric.mod.json` Minecraft/Java dependencies
    and client Mixin compatibility level.
  - `printVersionProfile`, `listVersionProfiles`, `buildAllVersions`, and
    `buildValidationVersions` Gradle tasks.
- Added the project documentation foundation for the upcoming multi-version
  compatibility pipeline:
  - Fresh-agent workflow and verification guidance in `AGENTS.md`.
  - Repo-facing history in `CHANGELOG.md`.
  - Migration roadmap and current checkpoint tracking in `TODO.md`.
  - Current and planned Minecraft compatibility notes in `COMPATIBILITY.md`.
  - Planned version-profile, smoke-test, Modrinth publishing, release-note, and
    compatibility-source documentation under `gradle/` and `src/compat/`.
- Documented that the current repo still targets Minecraft `1.21.11` only, and
  that the broader `1.20.x` through `26.2-pre-3` release lane must be earned by
  compile probes and launcher smoke tests before publishing.
- Documented the compatibility drift audit from Minecraft `1.20` through
  `26.2-pre-3`, including the proposed source compat groups and required shims
  for stat packets, advancement ids, registry keys, custom payload networking,
  client commands, server directory fallback, Java toolchains, and the `26.x`
  build lane.
- Added the first compatibility adapter layer:
  - Legacy `1.20-1.20.4` stat packet conversion and raw channel networking.
  - Modern typed payload overlays for `1.20.5-1.21.10` and `1.21.11`.
  - `26.x` overlays for `ClientCommands` and
    `PayloadTypeRegistry.clientboundPlay/serverboundPlay`.
  - Shared descriptor-safe helpers for advancement ids, registry keys, server
    paths, server op checks, and optional local seed migration.
- Added automated packaged-jar client smoke testing:
  - A no-source `smokelaunch` subproject launches exact Minecraft runtimes with
    the release jar injected through `fabric.addMods`.
  - `LifetimeStatTrackerSmokeTest` force-loads `ClientPacketListener` and
    `ClientAdvancements`, waits for the client tick loop, prints
    `LIFETIMESTATTRACKER_SMOKE_TEST_PASS`, and exits cleanly.
  - `verifySmokeTestMatrix`, `smokeTestSupportedClients`,
    `smokeTestSelectedClients`, `smokeTestValidationClients`,
    `publishValidation`, and `ciValidation` now exist.
  - Exact smoke runtime profiles cover every Minecraft version listed by the
    current supported and candidate release profiles without adding extra
    publishable release artifacts.
- Added dedicated-server packaged-jar smoke testing:
  - `LifetimeStatTrackerServerSmokeTest` launches only when the smoke-test
    system property is set, waits for the server tick loop, verifies
    `/lstserver` command registration, resolves the server world identity path,
    prints `LIFETIMESTATTRACKER_SERVER_SMOKE_TEST_PASS`, and stops the server.
  - Added `lifetime-stat-tracker-server-only`, `smokeTestSupportedServers`,
    `smokeTestValidationServers`, `smokeTestSelectedServers`, and aggregate
    `smokeTestSupported`, `smokeTestValidation`, and `smokeTestSelected` task
    roots.
  - Smoke tasks now capture `build/smoke-logs/` and require the expected pass
    marker instead of trusting process exit alone.
- Added guarded Modrinth publishing automation:
  - `prepareModrinthUploads` writes `build/modrinth/upload-plan.json`.
  - `publishModrinthDryRun` runs the full supported-profile build, smoke, and
    upload-plan path without calling the Modrinth API.
  - `publishModrinth` requires `-Pmodrinth_confirm_publish=true` and reads
    `MODRINTH_TOKEN` or `-Pmodrinth_token`.
  - `.github/workflows/modrinth-publish.yml` provides the manual dry-run or real
    publish path using the repository `MODRINTH_TOKEN` secret.
  - Added `gradle/release-notes/2.1.0.md` for the first Modrinth upload.
  - Added `gradle/release-notes/2.7.0.md` for the first live GitHub Actions
    publish test.
- Added a manual GitHub Actions `candidate smoke validation` workflow that can
  run the full supported-plus-candidate launcher smoke matrix or a focused
  profile/game-version subset.
- Added `gradle/modrinth-project-pages.md` as source-of-truth copy for the
  Modrinth project summary and description page.

### Changed

- Bumped the prepared Modrinth release version to `2.8.2`.
- Replaced the supported `26.1-26.2-pre-3` release profile with
  `26.1-26.3-snapshot-1`, compiled from stable Minecraft `26.2` and still using
  the existing `26.x` source compatibility overlays.
- Verified that no new `26.3-snapshot-1` Java shim is needed: local
  `smokeTestSelected` passed both client-only and dedicated-server packaged-jar
  launches for `26.1`, `26.1.1`, `26.1.2`, stable `26.2`, and
  `26.3-snapshot-1`.
- Verified all supported release profiles with
  `.\gradlew.bat buildAllVersions --no-daemon --console=plain`.
- Updated the `26.x` Fabric Loader dependency floor back to `0.19.2+` after
  smoke testing showed that requiring `0.19.3+` would unnecessarily drop the
  existing `26.1` runtimes.
- Published the validated `2.8.2+mc...` compatibility-group Modrinth versions
  through GitHub Actions run `28090254589`, after every exact supported runtime
  passed both client and dedicated-server packaged-jar smoke launches:
  - `2.8.2+mc1.20-1.20.4` as Modrinth version `J0G9eT5m`.
  - `2.8.2+mc1.20.5-1.21.10` as Modrinth version `4VbnWATi`.
  - `2.8.2+mc1.21.11` as Modrinth version `fid0xQll`.
  - `2.8.2+mc26.1-26.3-snapshot-1` as Modrinth version `Vu87ojpd`.
- Created annotated tag `v2.8.2` and GitHub Release
  `Lifetime Stat Tracker 2.8.2` at publish source commit
  `328beb7d454e9723351fe81989a89b56fa8fc378`.
- Bumped the prepared Modrinth release version to `2.8.1`.
- Moved runtime persistence from the standalone Lifetime Stat Tracker app-data
  folder into the shared Tempest Studios namespace:
  `%APPDATA%\TempestStudios\Lifetime-Stat-Tracker\` on Windows,
  `~/Library/Application Support/TempestStudios/Lifetime-Stat-Tracker/` on
  macOS, and `$XDG_DATA_HOME/tempest-studios/lifetime-stat-tracker/` or
  `~/.local/share/tempest-studios/lifetime-stat-tracker/` on Linux.
- Scoped active JSON files under `profiles/<player profile>/` inside the shared
  folder so a Minecraft account keeps one running total across launchers and
  instances without merging different player profiles.
- Namespaced singleplayer local-world handles by the active game directory so
  same-named worlds from different instances no longer collide inside the shared
  player-profile totals.
- Added guarded first-run migration into the active player-profile namespace
  from unnamespaced shared-folder data first, then instance-scoped `2.8.1`
  pre-release test data, then the `2.8.0` app-data folder, then older
  launcher-local `.minecraft/config/lifetime-stat-tracker/` data.
- Added migration claim markers so each unnamespaced legacy source is
  auto-imported into only one player-profile namespace.
- Verified the `2.8.1` storage namespace patch with `git diff --check` and
  `.\gradlew.bat buildAllVersions --no-daemon --console=plain`.
- Published the validated `2.8.1+mc...` compatibility-group Modrinth versions
  through GitHub Actions run `27427962037`, after every exact supported runtime
  passed both client and dedicated-server packaged-jar smoke launches:
  - `2.8.1+mc1.20-1.20.4` as Modrinth version `Liam40rI`.
  - `2.8.1+mc1.20.5-1.21.10` as Modrinth version `zudjY2Mu`.
  - `2.8.1+mc1.21.11` as Modrinth version `qviT48uq`.
  - `2.8.1+mc26.1-26.2-pre-3` as Modrinth version `3t8KoEjo`.
- Created annotated tag `v2.8.1` and GitHub Release
  `Lifetime Stat Tracker 2.8.1` at publish source commit
  `4156105756768e684889fd25a20dd3b8b3c5136a`.
- Updated the live Modrinth project-page copy from
  `gradle/modrinth-project-pages.md` with API readback verification.
- Bumped the prepared Modrinth release version to `2.8.0`.
- Moved runtime persistence from Fabric's launcher-local config directory to a
  fixed per-user app-data directory outside `.minecraft`, so multiple launchers
  and launcher instances can share one tracker history.
- Added guarded first-run migration from
  `.minecraft/config/lifetime-stat-tracker/` into the fixed app-data directory
  when the app-data directory does not already contain tracker data. Legacy
  launcher-local files are left untouched, and automatic import is skipped when
  global data already exists to avoid accidental duplicate counting.
- Verified the storage migration with `git diff --check` and
  `.\gradlew.bat buildAllVersions --no-daemon --console=plain`.
- Updated the Modrinth project-page Install note source copy and live project
  page to explain stat-packet tracking, fixed app-data storage, cross-launcher
  history, and the guarded legacy data copy.
- Published the validated `2.8.0+mc...` compatibility-group Modrinth versions
  through GitHub Actions run `27083542931`, after every exact supported runtime
  passed both client and dedicated-server packaged-jar smoke launches:
  - `2.8.0+mc1.20-1.20.4` as Modrinth version `V3VoLsSk`.
  - `2.8.0+mc1.20.5-1.21.10` as Modrinth version `dzqk8kHN`.
  - `2.8.0+mc1.21.11` as Modrinth version `CbC3i6YC`.
  - `2.8.0+mc26.1-26.2-pre-3` as Modrinth version `Jqbl1MUu`.
- Created annotated tag `v2.8.0` and GitHub Release
  `Lifetime Stat Tracker 2.8.0` at publish source commit
  `0856f289588256b2a68011c1eb3b64319bf2d96f`.
- Upgraded the Gradle wrapper to `9.4.0` so the `26.x` Loom `1.16` profile can
  configure.
- Configured Gradle Java toolchains from the active profile so Java 17, Java 21,
  and Java 25 profiles can compile in one validation matrix.
- Verified `buildValidationVersions` across supported `1.21.11` and candidate
  profiles `1.20-1.20.4`, `1.20.5-1.21.10`, and `26.1-26.2-pre-3`.
- Added release artifact collection and metadata verification:
  - `buildRelease` builds, collects, and verifies the active profile jar.
  - `buildAllVersions` and `buildValidationVersions` now collect release jars
    under `build/release/<profile_id>/`.
  - Packaged jar metadata checks cover expanded Minecraft/Java dependencies,
    Mixin compatibility level, icon path, mod id, version, Fabric API
    dependency, and required client mixins.
- Recorded Modrinth project id `rJCvFZKh` and documented the expected
  `MODRINTH_TOKEN` repository secret for future publishing automation.
- Recorded Fabric API's Modrinth project id `P7dR8mSH` so upload plans declare
  it as a required dependency.
- Bumped the Modrinth publish test version to `2.7.0`.
- Published `2.7.0` through the guarded GitHub Actions Modrinth workflow as
  Modrinth version `s24DbwkA`.
- Installed Java 17, Java 21, and Java 25 in the build, candidate smoke, and
  Modrinth publish workflows so GitHub can run the full profile matrix.
- Ran GitHub Actions candidate smoke run `26934205756`; all listed exact
  runtimes passed except `26.2-pre-3`, which exposed a Fabric Loader prerelease
  metadata mismatch rather than a source compatibility split.
- Updated the `26.1-26.2-pre-3` Minecraft dependency range to include Fabric
  Loader's `26.2-pre.3` runtime string while keeping Modrinth game version
  labels as `26.2-pre-3`.
- Ran focused GitHub Actions candidate smoke run `26935246770`, which passed
  `26.2-pre-3` after the prerelease dependency metadata fix.
- Promoted `1.20-1.20.4`, `1.20.5-1.21.10`, and `26.1-26.2-pre-3` from
  candidate to supported after every listed exact runtime had a passing
  packaged-jar client smoke record.
- Updated the user-facing README and `gradle/release-notes/2.7.0.md` for the
  full `1.20` through `26.2-pre-3` compatibility-group release.
- Published the promoted `2.7.0+mc...` compatibility-group Modrinth versions
  through GitHub Actions run `26935626612`:
  - `2.7.0+mc1.20-1.20.4` as Modrinth version `Jt9tTBaY`.
  - `2.7.0+mc1.20.5-1.21.10` as Modrinth version `W2Sk9t0L`.
  - `2.7.0+mc1.21.11` as Modrinth version `PErEJCCl`.
  - `2.7.0+mc26.1-26.2-pre-3` as Modrinth version `ZUmFCvMh`.
- Updated the Modrinth project-page copy and Fabric metadata summary to avoid
  overstating server-side behavior; client-only installs use safe server
  aggregates, while accurate reset/multi-world Fabric server tracking needs the
  optional server install.
- Updated the live Lifetime Stat Tracker Modrinth project summary and
  description page through the Modrinth API, with readback verification and
  ignored before/after snapshots under `build/modrinth/`.
- Documented the release checkpoint workflow for annotated `v<mod_version>` Git
  tags and one GitHub Release per mod version after successful Modrinth publish.
- Backfilled the `v2.7.0` release checkpoint to the all-profile publish commit
  from GitHub Actions run `26935626612`.
- Wired `ciValidation`, `publishValidation`, the manual candidate smoke workflow,
  and the Modrinth publish workflow artifact capture through the aggregate
  client-plus-server smoke gates.
- Ran focused GitHub Actions candidate smoke validation run `26942827630`, which
  passed the `1.21.11` `lifetime-stat-tracker-server-only` path and printed the
  dedicated-server pass marker.
- Bumped the Modrinth publish version to `2.7.1` and added release notes for a
  validation refresh that publishes every compatibility-group jar after the new
  dedicated-server smoke gate.
- Published the validated `2.7.1+mc...` compatibility-group Modrinth versions
  through GitHub Actions run `26943407860`, after every exact supported runtime
  passed both client and dedicated-server packaged-jar smoke launches:
  - `2.7.1+mc1.20-1.20.4` as Modrinth version `qYHIQ8Sd`.
  - `2.7.1+mc1.20.5-1.21.10` as Modrinth version `n6br1EMY`.
  - `2.7.1+mc1.21.11` as Modrinth version `zgxySlhY`.
  - `2.7.1+mc26.1-26.2-pre-3` as Modrinth version `b0rtBSzi`.
- Created annotated tag `v2.7.1` and GitHub Release
  `Lifetime Stat Tracker 2.7.1` at publish source commit
  `ea929a91e23fdaafbbeea19733a3136ad1a06b10`.
- Changed the project license metadata and bundled license files to
  `LGPL-3.0-or-later`, replacing the previous README/fabric metadata versus
  `LICENSE` mismatch.
- Recorded the supported `1.21.11` smoke launch as passing in
  `gradle/smoke-tests.json`; candidate smoke records remain pending and
  non-publishable.
- Wired `check` to `verifySmokeTestMatrix`, so supported profiles must keep
  passing smoke records while candidates can remain tracked as pending.
- Replaced the packaged mod icon with the new Lifetime Stat Tracker book/stat
  artwork.
- Replaced flat Minecraft/Fabric dependency properties with
  `minecraft_version_profile`, `supported_minecraft_version_profiles`, and
  `candidate_minecraft_version_profiles`.
- Linked the new project-process docs from `README.md` so future migration work
  can start from the repository instead of chat history.
- Tightened `TODO.md` and `AGENTS.md` around the compatibility drift audit:
  release profiles can be broader/narrower than source compat groups, this mod
  should not copy Inventory Sort's GUI-driven split points without compile
  evidence, and the next major step is the version-profile foundation.
- Matched the checkpoint/commit guidance to Inventory Sort: each major change
  should update docs, verify, and commit before the next major step.
- Corrected the profile plan so candidate release profiles align with source
  compatibility groups by default, splitting only when compile probes, runtime
  checks, dependency metadata, or smoke tests prove a broader jar cannot be
  published honestly.
- Clarified the core compatibility principle: prefer the fewest unique build
  artifacts possible, and split builds only when one jar cannot cover the
  combined range.

## 2.1.0 Current Baseline

### Current Behavior

- Tracks lifetime stat totals across worlds, servers, Realms, and deleted saves
  by persisting JSON under `config/lifetime-stat-tracker/`.
- Tracks per-world and per-server breakdowns, unique non-recipe advancements,
  additive stat deltas, and high-water snapshots for unmodded server aggregates.
- Provides client command roots `/lifetimestats` and `/lst`.
- Supports manual unmodded-server seeding through `/lst seed world <name>` and
  backup-backed data removal through `/lst remove world <name>` and `/lst clear`.
- Provides optional server-side world identity support through custom Fabric
  payloads and `/lstserver identity`.
- Includes `tools/rebuild_lifetime_stats.py` for rebuilding tracker JSON files
  from backed-up Minecraft world stats.

### Build

- Current Gradle setup builds one Fabric jar for Minecraft `1.21.11` with Java
  21, Fabric Loader `0.18.4`, Fabric API `0.140.2+1.21.11`, and Fabric Loom
  remap `1.14-SNAPSHOT`.
