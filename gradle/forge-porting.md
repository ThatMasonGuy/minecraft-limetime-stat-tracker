# Forge maintenance

Use the [exact games](../COMPATIBILITY.md), [Forge pins](../modules/forge/profiles.json)
and [2.10.0 candidates](verification/2.10.0-candidates.json) together. A selector names a
file. Its ordered `runtimes` keys are the complete compatibility claim.

## Build and test on Windows

From the repository root, use Python 3.11 or later and x64 JDKs 17, 21
and 25. Set `JAVA_HOME_17_X64`, `JAVA_HOME_21_X64` and `JAVA_HOME_25_X64`
to their JDK roots first. Use a dedicated folder on a hard-link capable
drive and point `LST_EULA` at an already accepted disposable server
eula.txt. Never reuse a launcher or player folder.

```powershell
$env:JAVA_HOME = $env:JAVA_HOME_25_X64
$env:PATH = "$env:JAVA_HOME\bin;$env:PATH"
$env:LST_MATRIX = 'D:\lst-forge-matrix'
$env:LST_EULA = "$env:LST_MATRIX\eula.txt"
python -B -m unittest discover -s scripts
python -B scripts/build.py
python -B scripts/build.py forge-1.20-1.20.4
python -B scripts/build.py forge-1.20.6-26.4.1
python -B scripts/matrix.py forge-1.20-1.20.4 --games 1.20.1 1.20.2
python -B scripts/matrix.py forge-1.20.6-26.4.1 --games 1.21.1 26.4.1
```

The runner verifies the stable Mojang game, Java major and Forge installer
SHA-1. It keeps game files, libraries and installer logs under `LST_MATRIX`.
The 1.20.3 installer uses `1.20.3-forge49.0.2` and a server shim. Keep
the installed launch arguments and library directory. Run two pairs at
most on a machine with limited memory, or use the default single worker.
Linux CI uses Xvfb and software rendering.

```powershell
python -B scripts/matrix.py forge-1.20-1.20.4 --jobs 2
python -B scripts/matrix.py forge-1.20.6-26.4.1 --jobs 2
python -B scripts/controls.py forge-1.20.6-26.4.1 26.4.1 --after-loader
python -B scripts/controls.py forge-1.20.6-26.4.1 26.4.1 --after-loader --clean
$jar = (Get-Item modules/forge/build/1.20.6-26.4.1/candidates/*.jar).FullName
python -B scripts/gameplay.py 26.4.1 $jar --forge 68.0.2 --vanilla --restart
python -B scripts/build.py 1.20.5-1.21.11
python -B scripts/matrix.py 1.20.5-1.21.11 --games 1.21.1
python -B scripts/controls.py 1.20.5-1.21.11 1.21.1 --switch-to forge-1.20.6-26.4.1
```

These controls use prepared games. Check for the stock join marker,
`aggregate` on a vanilla server and a single jump after reconnect.
The loader switch reuses one disposable profile on one stock server.
See [the assertions and failure paths](smoke-tests.md). Never submit
a focused run as complete evidence.

## Why two jars

- **1.20 through 1.20.4** uses SRG names in production. The root wrapper
  runs the independent `modules/forge` project. ForgeGradle 7.0.42 on
  1.20.4 and Renamer 1.1.8 produce a renamed jar with a Mixin 0.8.5
  refmap. Stage only the renamed output. Check `m_7271_` and `m_104399_`
  for the stats and advancements injections. Forge 46 and 47 use the old
  SimpleChannel and the original connection field `f_9742_`. Only this
  jar includes `EarlyTransport`. The 1.20.1 universal jar precedes the
  anchor on the compile classpath for that API. Forge 48 onwards takes
  the `ChannelBuilder` path.
- **1.20.6 through 26.4.1** uses official names. Compile against the
  installed 1.21.1 Forge 52.1.22 client classpath using JDK 21. Target
  Java 17 bytecode so Forge 50's Mixin can load the same classes.
  Launch with the game's own Java 21 or 25. SRG call sites and refmap
  targets from the older jar would point to absent names here. No
  Minecraft, Forge or test library is bundled.
- [The Forge catalog](https://files.minecraftforge.net/net/minecraftforge/forge/)
  and [Maven metadata](https://maven.minecraftforge.net/net/minecraftforge/forge/maven-metadata.xml)
  had no 1.20.5 or 1.21.2 build in this window. Neither appears in the
  Minecraft predicates or either store plan. The two packs cover resource
  and data formats 15–26 and 32–129. Newer formats also use explicit
  minimum and maximum versions.

## Runtime boundaries

`TrackerForge` registers `lifetime_stat_tracker` and loads `ForgeClient`
only on the physical client. Both jars use the existing shared trackers,
storage and backups, commands, stats overlay and two client mixins.
Keep the client-facing Fabric ID and the shared data path unchanged.
`META-INF/mods.toml` declares BOTH for both required dependencies and
uses `IGNORE_ALL_VERSION` so vanilla peers can join. Register optional
channels only with the expected direction. Keep v1 world and display
strings bounded to 256 characters each. The v2 message prefixes the
version VarInt. The request carries a VarInt and takes the player from
the server context. Check remote presence before sending.

The initial named build reached 1.21.6 but 26.4.1 lacked the old
`MinecraftForge.EVENT_BUS`. `ForgeEvents` binds listeners once using
the event's `BUS` on EventBus 7 and the nested `Post` type for ticks.
The older bus uses its END phase. On 26.4.1 the command builder rejected
the ordinary suggestion predicate. Forge and NeoForge now share the
visibility policy. The execution check still requires an operator for
player sources. The test runs `execute as StatTest run lstserver identity`
before and after granting operator status, then removes that status.

On Forge 51.0.33 and 59.0.5 a headless server could save and stop yet
leave a config watcher alive. This also occurred on 59.0.5 with an empty
mods folder. On those two pins only, the runner installs a separate
[shutdown probe](../scripts/probe/StopWatcher.java) that closes the
watcher at ServerStoppedEvent. Require `LST_TEST_WATCHER_STOPPED` and
a clean exit. An empty-server control omits the probe. Neither this helper
nor the client input probe ships. Unassisted headless shutdown on these
builds remains a limitation.

## Add the next stable game

Check the remote and working tree, then use a fresh `codex/` branch. For a patch extending the second group,
run these commands from the root with the setup above. Verify the new
release and exact runtime JDK before editing.

```powershell
$manifest = Invoke-RestMethod 'https://piston-meta.mojang.com/mc/game/version_manifest_v2.json'
$game = $manifest.latest.release
$entry = $manifest.versions | Where-Object { $_.id -eq $game -and $_.type -eq 'release' }
if (!$entry -or [version]$game -le [version]'26.4.1') { throw 'No newer stable game selected' }
(Invoke-RestMethod $entry.url).javaVersion
$label = "1.20.6-$game"
$profile = "forge-$label"
Write-Output $label
$branch = git branch --show-current
if (!$branch.StartsWith('codex/')) { throw 'Use the focused port branch' }
```

1. Verify the exact installer, its checksum, the game's Java and pack
   versions and both store labels. If Forge has no build, leave the game
   out. If it has a build, add the exact runtime file under
   `gradle/version-profiles/` following [the playbook](compatibility-release-playbook.md).
   Keep each loader's availability independent.
2. Copy the named group to `1.20.6-<game>`, keep the existing 1.21.1
   anchor and class target, set `release` to false and append the exact
   game and loader pin. Use the printed `$label` as the group key.
   Adjust `pack` from game data. Add pending rows to `smoke-tests.json`. Do not remove the enabled group yet. If a new
   namespace or API appears, try a small adapter first.

```powershell
python -B -m unittest discover -s scripts
python -B scripts/build.py $profile
python -B scripts/matrix.py $profile --games $game
python -B scripts/matrix.py $profile --games $game --side client
python -B scripts/controls.py $profile $game --after-loader
python -B scripts/matrix.py $profile --jobs 2
```

Commit the candidate checkpoint and push the focused branch. The full
dispatch must have no game filter. Use the ID printed by the dispatch
or select the matching commit from the list.

```powershell
git push -u origin $branch
gh workflow run candidate-smoke-validation.yml --ref $branch -f "smoke_profiles=$profile" -f smoke_install_sets=both
gh run list --workflow candidate-smoke-validation.yml --branch $branch --limit 3
$run = Read-Host 'Candidate run ID'
gh run watch $run --exit-status
if ($LASTEXITCODE -or (gh run view $run --json headSha --jq '.headSha') -ne (git rev-parse HEAD)) { throw 'Check candidate source and result' }
$folder = "build/forge-audit/$run"
gh run download $run -p "candidate-$profile" -p "logs-$profile-*" -D $folder
python -B scripts/check_candidates.py $folder --profiles $profile
```

Compare the jar and each batch report with the hosted logs. Record the
commit, URL, pins, digests and pass date. Only after the full pass,
replace the old group with the tested group, set `release` true and
refresh the exact smoke records, compatibility table, handoff and player
notes. Commit after verification. Repeat the full candidate pass for
any changed candidate bytes.

```powershell
python -B -m unittest discover -s scripts
python -B scripts/build.py $profile --release
python -B scripts/matrix.py $profile --release --jobs 2
```

After committing promotion, run the complete rehearsal. The empty profile
selection includes every enabled file, including the other loaders.

```powershell
git push origin $branch
gh workflow run modrinth-publish.yml --ref $branch -f dry_run=true -f destination=both
gh run list --workflow modrinth-publish.yml --branch $branch --limit 3
$run = Read-Host 'Rehearsal run ID'
gh run watch $run --exit-status
gh run view $run --json headSha,conclusion,jobs
gh run download $run -p 'validated-*' -p 'release-report-*' -D "build/forge-audit/$run"
```

Check the [release procedure](modrinth-publishing.md) and compare
each store plan with its validated jar, logs and exact game list.
Keep publishing and listing changes separate and subject to approval.
