# Smoke Test Matrix

Stable Minecraft 26.3 and 26.4 passed exact packaged client and dedicated-server validation on 2026-12-11. Promoted 26.3-26.4 to supported release profiles for 2.8.3; scoped publish validation and upload remain pending. Evidence: 26.3: https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/actions/runs/48721587078; 26.4: https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/actions/runs/48721587078.

`gradle/smoke-tests.json` records historical client launch smoke-test status for
each release compatibility profile. Live validation now also runs a dedicated
server smoke install set before CI validation or publishing can pass.

Status meanings:

- `pass`: this exact profile jar has launched on this exact Minecraft version.
- `pending`: the profile builds, but this Minecraft version still needs a
  client launch smoke test.
- `fail`: this Minecraft version has been tested and currently fails.

Only profiles listed in `supported_minecraft_version_profiles` are publishable.
`verifySmokeTestMatrix` fails if any supported profile/version is missing a
passing smoke record. Profiles listed in `candidate_minecraft_version_profiles`
must be present in the matrix, but may stay `pending` or `fail` while they are
not publishable.

## Current Status

All four release profiles have passing packaged-jar client smoke records:

- `1.20-1.20.4`
- `1.20.5-1.21.10`
- `1.21.11`
- `26.1-26.3-snapshot-1`

GitHub Actions candidate smoke run `26934205756` passed the original promoted
`26.1-26.2-pre-3` exact runtimes after focused run `26935246770` fixed the
prerelease dependency metadata. On 2026-06-24, local
`smokeTestSelected -Plifetimestattracker_smoke_profiles=26.1-26.3-snapshot-1`
passed both client and dedicated-server launches for `26.1`, `26.1.1`,
`26.1.2`, stable `26.2`, and `26.3-snapshot-1`. GitHub Actions Modrinth
publish run `28090254589` repeated the full supported-profile client and
dedicated-server smoke gate before uploading `2.8.2`.

Each recorded pass used install set `lifetime-stat-tracker-client-only`, reached
the client tick loop, force-loaded `ClientPacketListener` and
`ClientAdvancements`, printed `LIFETIMESTATTRACKER_SMOKE_TEST_PASS`, and exited
cleanly.

Dedicated server smoke is a live Gradle gate: `ciValidation` and
`publishValidation` run the server launch tasks as well as the client launch
tasks. GitHub Actions Modrinth publish run `26943407860` proved this gate for
release `2.7.1`, and the 2026-06-24 `2.8.2` publish run `28090254589`
validated the active `26.1-26.3-snapshot-1` profile in GitHub Actions before
upload.

The `26.3-26.4` profile is now supported after both exact packaged runtime checks passed.

## Runtime Profiles

Every supported compatibility-group profile must have passing launcher smoke
records for every exact Minecraft version listed in that profile's
`modrinth_game_versions`.

The exact runtime profiles, such as `gradle/version-profiles/1.20.1.properties`,
are smoke-launch inputs only. They are not extra Modrinth release artifacts and
must not be added to `supported_minecraft_version_profiles` or
`candidate_minecraft_version_profiles` unless we intentionally change the
release artifact map.

## Smoke Invariant

For Lifetime Stat Tracker, the matrix is simpler than Inventory Sort's matrix
because there is one public mod jar. Each automated client smoke launch must:

- install the packaged release jar
- launch the exact Minecraft runtime
- reach the client tick loop
- force-load the stat and advancement mixin target classes
- log a clear pass marker
- exit cleanly

The current smoke hook force-loads these mixin target classes:

- `net.minecraft.client.multiplayer.ClientPacketListener`
- `net.minecraft.client.multiplayer.ClientAdvancements`

Each automated dedicated server smoke launch must:

- install the packaged release jar
- launch the exact dedicated Minecraft server runtime
- use an isolated smoke run directory with accepted EULA and low-cost
  `server.properties`
- reach the server tick loop
- execute the registered `/lstserver identity` command using the server console command source and assert result 1
- resolve the advertised world identity through the server identity code path, asserting that both id and display name match the isolated configured smoke world
- log `LIFETIMESTATTRACKER_SERVER_SMOKE_TEST_PASS`
- exit cleanly

## Smoke Coverage

Current install sets:

- `lifetime-stat-tracker-client-only`: client jar installed in the client mods
  folder, no server-side jar.
- `lifetime-stat-tracker-server-only`: jar installed on a dedicated Fabric
  server, no client connection.

Later optional install set:

- `lifetime-stat-tracker-client-server`: client jar plus a local integrated or
  dedicated Fabric server path that verifies the world identity payload.

The client-only smoke test should still cover the most important launch risks:
Mixin target method names, Mixin compatibility level, Fabric client commands,
stat request packet availability, Fabric networking registration, and JSON
initialization.

The server-only smoke test covers the optional server component: server
entrypoint loading, server payload registration, actual `/lstserver identity`
execution, server path/world identity reflection, isolated EULA-safe dedicated
launch, and clean shutdown. For 26.4's newer command box, the test uses the
normal command manager and asserts the result callback. On 2026-12-11 the
same 26.3-compiled diagnostic jar, assembled outside Loom solely to exercise
the runtime, passed these checks on official 26.3 and 26.4 Fabric dedicated
servers. The release matrix stays pending because this was not the exact
Loom-packaged release artifact and no client launch was performed. It does not yet prove a full client-to-dedicated-server identity
handshake.

## Commands

```powershell
.\gradlew.bat verifySmokeTestMatrix
.\gradlew.bat smokeTestSupportedClients
.\gradlew.bat smokeTestSupportedServers
.\gradlew.bat smokeTestSupported
.\gradlew.bat publishValidation
.\gradlew.bat buildValidationVersions
.\gradlew.bat smokeTestValidationClients
.\gradlew.bat smokeTestValidationServers
.\gradlew.bat smokeTestValidation
.\gradlew.bat ciValidation
```

For focused local checks, use `smokeTestSelectedClients`,
`smokeTestSelectedServers`, or aggregate `smokeTestSelected` with one or more
filters:

```powershell
.\gradlew.bat smokeTestSelectedClients "-Plifetimestattracker_smoke_profiles=1.20.5-1.21.10" "-Plifetimestattracker_smoke_game_versions=1.21.10"
.\gradlew.bat smokeTestSelectedServers "-Plifetimestattracker_smoke_profiles=1.21.11" "-Plifetimestattracker_smoke_game_versions=1.21.11"
.\gradlew.bat smokeTestSelected "-Plifetimestattracker_smoke_profiles=1.21.11" "-Plifetimestattracker_smoke_game_versions=1.21.11" "-Plifetimestattracker_smoke_install_sets=lifetime-stat-tracker-server-only"
```

Accepted install set ids are currently:

- `lifetime-stat-tracker-client-only`
- `lifetime-stat-tracker-server-only`

Nested smoke Gradle launches use `--no-daemon` by default. For local timing
experiments, pass `-Plifetimestattracker_smoke_nested_no_daemon=false`.

Smoke logs are written under `build/smoke-logs/<profile>/<game_version>/<install_set>.log`.
Run directories are isolated under `build/smoke-run/`.

For Linux/headless CI:

```bash
./gradlew ciValidation -Plifetimestattracker_smoke_xvfb=true --no-daemon --console=plain
```

## Headless compatibility probe (26.x)

`tools/HeadlessCompatibilityProbe.java` exercises actual Minecraft runtime
classes but does not start a world, run Fabric's mixin transformations, or
validate the packaged jar. It bootstraps Minecraft's vanilla registries and
checks the actual stat packet accessor, stable namespaced stat keys,
advancement ID extraction, and all three world-identity wire codecs.

Compile and run it with JDK 25 and trusted, version-matched official Minecraft
client/runtime libraries, Fabric Loader, Fabric API module jars, and Mixin.
Supply these colon-separated classpaths via `MC_263_CP` and `MC_264_CP` on
Linux. The same anchor-compiled classes can then be tested against both stable
runtimes without including both Minecraft jars simultaneously:

```bash
mkdir -p build/headless-probe
find src/main/java src/client/java src/compat/26.x -name '*.java' > build/headless-probe/sources.txt
printf '%s\n' tools/HeadlessCompatibilityProbe.java >> build/headless-probe/sources.txt
javac -proc:none --release 25 -cp "$MC_263_CP" -d build/headless-probe @build/headless-probe/sources.txt
java -cp "build/headless-probe:$MC_263_CP" HeadlessCompatibilityProbe
java -cp "build/headless-probe:$MC_264_CP" HeadlessCompatibilityProbe
```

Success requires `LIFETIMESTATTRACKER_HEADLESS_COMPAT_PROBE_PASS`. This
narrow probe is not a replacement for the packaged client and server smoke
gates, nor for real gameplay checks of stat tracking, persistence and
client/server identity handshake.

For full candidate verification using Gradle and a working Linux virtual
display:

```bash
./gradlew buildRelease -Pminecraft_version_profile=26.3-26.4 --no-daemon --console=plain
./gradlew smokeTestSelected -Plifetimestattracker_smoke_profiles=26.3-26.4 -Plifetimestattracker_smoke_xvfb=true --no-daemon --console=plain
```

## Promotion Rule

After a candidate profile passes client smoke testing on every version in
`modrinth_game_versions`, update its matrix records to `pass`. To make that
profile publishable, move it from `candidate_minecraft_version_profiles` to
`supported_minecraft_version_profiles`, then run the full release validation,
including live dedicated-server smoke coverage.
