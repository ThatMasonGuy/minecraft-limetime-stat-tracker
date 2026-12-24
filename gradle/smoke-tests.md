# Installed gameplay validation

## What counts as a pass

A fresh client connects to a disposable dedicated server using the same
packaged file. Neither process uses a development classpath. Each worker
copies the jar, checks SHA-512 before and after use, and requires both
processes to exit cleanly. A successful compile, a title screen or a player
joining alone is insufficient.

1. The console runs `lstserver identity`. The server reports `lstworld`,
   advertises it and the client confirms its world handle. A modded client
   on a vanilla server instead uses `aggregate`.
2. The separate [input probe](../scripts/probe/ClientInput.java) presses jump
   for one tick, releases it, invokes `lst current` and `lifetimestats` and
   checks both replies. It does not write stats or synthesize their packets.
3. The server grants Stone Age and gives an oak log. The client requests
   stats after joining and again on the periodic tick. The test waits for
   the actual game events and checks one jump in totals, snapshots and
   per-world stats. The same profile must have one Stone Age entry, no
   recipes and no additive death/rest timers.
4. The client shuts down through Minecraft. The server records the player
   leaving and receives `stop`. Read the four files again. Independently
   confirm one jump, Stone Age and a real recipe unlock in the world save.
5. The runner rejects missing markers, Mixin errors, wrong pins, changed
   bytes, failed assertions and missing games. Failures retain diagnostics.
   Offline Realms authentication warnings are expected for the synthetic
   player. Never supply a real user's session or launcher credentials.

## Local setup

Use x64 Windows or Linux, Python 3.11+, JDK 17, 21 and 25 and a display
or Xvfb. Set the three `JAVA_HOME_<major>_X64` variables and launch Gradle
with 25. Set `LST_EULA` to an accepted disposable server eula.txt or use
`--eula <path>`. The runner requires a literal eula=true line. Keep at
least several GB free for a focused game and ample space for a full run.
Use `LST_MATRIX` for a dedicated, writable workspace on a disk supporting
hard links. The default is build/matrix. Never use a live Minecraft folder.

[scripts/runtime.py](../scripts/runtime.py) requires a stable release entry in
Mojang's manifest before installation. It verifies the game jars, libraries,
assets and runtime Java major. It resolves Fabric Meta profiles and checks
Maven artifacts or installs the pinned Forge or NeoForge server and client in the
isolated cache. The batch runs on ephemeral loopback
ports with offline test accounts. Both JVMs have isolated user.home,
APPDATA, HOME and XDG_DATA_HOME. Each process also has a private OS temp
folder and LWJGL extraction path to prevent concurrent native library writes. Separate clients share only the disposable
profile within their test. World directories and launch arguments stay
inside the test workspace. Game installs are reusable. Close clients and
servers before clearing any disposable run directories.

## Client JVM arguments

The stock, Fabric, NeoForge and Forge clients inherit the unconditional
`-XX:StackShadowPages` value from Mojang's verified `game.json`.
On 26.3, 26.4 and 26.4.1 this is `32`. With the Windows HotSpot default
of 8, even a stock 26.3 client can exit with `0xC0000005`. See the
[crash investigation](verification/2.9.0.md#windows-263-crash-investigation).
Do not add the flag to mod jars, server launches or global Java options.

When adding a game, compare `vanilla/<game>/game.json` under `LST_MATRIX`
with the generated `<run>/<game>/client/launch.args`. Check the JVM
arguments before `-cp`. Preserve the isolation paths and the installed
loader classpath. If a loader supplies a conflicting stack value, check
its metadata before changing the launcher. Re-run both affected profiles
at the original concurrency after any failure.

## Local commands

From the repo root, choose one existing supported selector or candidate.
The examples use PowerShell. Use python3 and ./gradlew on Linux. Set
SDL_VIDEO_FORCE_EGL=1 and LIBGL_ALWAYS_SOFTWARE=1 with Xvfb on headless
Linux. See [the runner setup](../.github/actions/setup/action.yml).

```powershell
python -B scripts/build.py 1.20.5-1.21.11
python -B scripts/matrix.py 1.20.5-1.21.11 --games 1.20.5 1.21.11 --jobs 2
python -B scripts/build.py forge-1.20.6-26.4.1
python -B scripts/matrix.py forge-1.20.6-26.4.1 --games 1.20.6 26.4.1
python -B scripts/build.py neoforge-1.20.5-26.4.1
python -B scripts/matrix.py neoforge-1.20.5-26.4.1 --games 1.21.1
python -B scripts/matrix.py neoforge-1.20.5-26.4.1 --games 1.21.1 --side client
python -B scripts/matrix.py neoforge-1.20.5-26.4.1 --games 1.21.1 --side server
```

Omit `--games` for every game. Omit `--side` for paired gameplay. Client
only means a modded client and an unmodified server. Server only means
command and shutdown checks without a client. `--installed` is a shortcut
for local troubleshooting after preparing the exact games. A side,
game filter or cached-only shortcut cannot produce release evidence.

For the exact release files use the same selector in both commands.

```powershell
python -B scripts/build.py neoforge-1.20.2-1.20.4 --release
python -B scripts/matrix.py neoforge-1.20.2-1.20.4 --release --jobs 2
```

Gradle's Fabric-only `smokeTestSelected` understands the
`lifetimestattracker_smoke_profiles` and `lifetimestattracker_smoke_game_versions`
comma-separated properties. Use `smokeTestSelectedClients` or
`smokeTestSelectedServers` for focused sides. The two install set labels
are `lifetime-stat-tracker-client-only` and `lifetime-stat-tracker-server-only`.
`ciValidation` includes candidates on Fabric. `publishValidation` exercises
supported Fabric profiles and never uploads. The manual candidate workflow
supports all three loaders, accepts exact game and profile filters and
archives its logs. Only the two-store workflow can deliver artifacts.

## Forge candidates

The full workflow builds each jar once and distributes it to workers in
batches of up to four games. A Forge pair must also show a denied player
command before operator access, the successful command after promotion,
a client request and a delayed response with the level ID from storage.
On 51.0.33 and 59.0.5 check the [shutdown helper and limitation](forge-porting.md#runtime-boundaries).
Only the dedicated server on those pins gets the extra test jar.

```powershell
$branch = git branch --show-current
gh workflow run candidate-smoke-validation.yml --ref $branch -f smoke_profiles=forge -f smoke_install_sets=both
gh run list --workflow candidate-smoke-validation.yml --branch $branch --limit 3
$run = Read-Host 'Completed candidate run ID'
gh run view $run --json headSha,conclusion,event,attempt,url
gh run download $run -p 'candidate-forge-*' -p 'logs-forge-*' -D "build/forge-audit/$run"
python -B scripts/check_candidates.py "build/forge-audit/$run"
```

Match the run to the intended commit before using its results. Use a
fresh directory per attempt. For one selector, set `smoke_profiles`
and `--profiles` to the same full selector. Compare the reported jar
digests and exact games to [the profile map](../modules/forge/profiles.json).
Review the [example candidate record](verification/2.10.0-candidates.json).
Keep the separate release workflow mandatory after promotion.

## Independent controls

After preparing the game, launch a second fresh JVM against the same
running server and check one jump remains one. With `--stock` a separate
unmodified Mojang client must appear in the server's player list. This
client has no input mod and is terminated after the connection check.
It cannot prove client tracking. On NeoForge add `--neo <pin>`. On Forge use `--forge <pin>`.

```powershell
$jar = (Get-ChildItem build/release/1.20.5-1.21.11/*-fabric-mc*.jar).FullName
python -B scripts/gameplay.py 1.20.5 $jar --vanilla --restart
python -B scripts/gameplay.py 1.20.5 $jar --stock
```

## Evidence and failure triage

- `build/smoke-logs/<selector>` holds per-game console logs and report.json.
  Hosted full-matrix workers write report-N.json for deterministic batches of
  up to four games. The whole set must cover the exact ordered list once.
  Each record identifies the jar, its SHA-512, runtime, Java, API where
  relevant, probe and log hashes. Partial runs write to focused/ and the
  disposable run directory. Preserve logs before rerunning a failed game.
- [smoke-tests.json](smoke-tests.json) records historical promotion evidence.
  The release validator accepts only freshly assembled reports and logs.
  [scripts/evidence.py](../scripts/evidence.py) independently checks jar
  contents and log markers again before planning and before delivery.
- On failure, record the first error and the side. Inspect client and
  server console.log, crash reports, installer logs and runtime pins. Retry
  a fresh isolated game without the tracker to separate a loader failure
  from a tracker failure. Compare the staged hash, mappings, mixin targets,
  loader-only callbacks and stack trace before splitting a profile.

## NeoForge vanilla logins

The optional controls use prepared runtimes and built files. First run
the normal gameplay test for each loader and game. Use the same selector
and release flag as the file you want to inspect. These diagnostics use
fresh directories. They cannot write successful release evidence.

```powershell
python -B scripts/controls.py neoforge-1.20.5-26.4.1 26.4.1 --release
python -B scripts/controls.py neoforge-1.20.5-26.4.1 26.4.1 --release --after-loader
python -B scripts/controls.py neoforge-1.20.5-26.4.1 26.4.1 --release --after-loader --clean
python -B scripts/controls.py 1.20.5-1.21.11 1.21.1 --release --switch-to neoforge-1.20.5-26.4.1
```

The first command uses a stock client and a tracker server. The second
requires a successful vanilla login after a loader client has connected
and left. The third runs the same sequence with an empty NeoForge server
mods directory and only the input probe on the first client. Every stock
client uses Mojang's main class, stock libraries and an empty mods folder.
Use --count N to require N consecutive stock logins. A failure ends the
test. Never count a subsequent diagnostic as a pass for a failed sequence.
The last command tests a change of loader across two client JVMs using
the same isolated player profile and unmodified dedicated server.
