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
Maven artifacts or installs the pinned NeoForge server and client in the
isolated cache. The batch runs on ephemeral loopback
ports with offline test accounts. Both JVMs have isolated user.home,
APPDATA, HOME and XDG_DATA_HOME. Each process also has a private OS temp
folder and LWJGL extraction path to prevent concurrent native library writes. Separate clients share only the disposable
profile within their test. World directories and launch arguments stay
inside the test workspace. Game installs are reusable. Close clients and
servers before clearing any disposable run directories.

## Client JVM arguments

The stock, Fabric and NeoForge clients inherit the unconditional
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
supports both loaders, accepts exact game and profile filters and archives
its logs. Only the two-store workflow can deliver artifacts.

## Independent controls

After preparing the game, launch a second fresh JVM against the same
running server and check one jump remains one. With `--stock` a separate
unmodified Mojang client must appear in the server's player list. This
client has no input mod and is terminated after the connection check.
It cannot prove client tracking. On NeoForge add `--neo <pin>`.

```powershell
$jar = (Get-ChildItem build/release/1.20.5-1.21.11/*-fabric-mc*.jar).FullName
python -B scripts/gameplay.py 1.20.5 $jar --vanilla --restart
python -B scripts/gameplay.py 1.20.5 $jar --stock
```

## Evidence and failure triage

- `build/smoke-logs/<selector>` holds per-game console logs and report.json.
  Hosted release workers write report-N.json for deterministic batches of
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

On Windows, 2026-12-18, a fresh stock login passed on 26.4.1 with the
tracker. After a NeoForge session, the vanilla client failed before joining
on 26.4.0.34-beta and 26.4.1.0-beta, including with a different second
player. Version 26.3.0.119 passed that control. The 26.4.1 empty server
also failed during the configuration transition. The two observed errors
were a duplicate neoforge:vanilla_filter or a missing
VanillaConnectionNetworkFilter in NetworkFilters.cleanIfNecessary.
They occur in NeoForge before the tracker join event. Keep this limitation
visible until a new pin passes both sequences. Do not add a tracker mixin
to change the loader's network pipeline. Recheck after upstream updates.
