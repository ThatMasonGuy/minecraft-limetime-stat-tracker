# Porting Lifetime Stat Tracker

## Starting point

The branch starts at `b382c16` on origin/main (2.8.3). Local main was ten
commits behind. The read-only [Bigger Boats checkpoint](https://github.com/ThatMasonGuy/minecraft-bigger-boats/tree/72a44bec3b013658fdb6361d9f0969b4c53578d0)
shows the full 1.2.0 rollout and a selective 1.2.1 patch. This mod reverses
the installation priorities. A client is required to collect data and an
optional server supplies world identity. Vanilla clients should still join.

Fabric Loom uses Mojang names, intermediary remapping before 26.x and a
plain jar thereafter. Two client mixins read awarded stats and advancement
progress. Client events request stats, negotiate world identity and register
commands. The dedicated entry point supplies the operator command, join
and delayed replies. There are no new registries, config switches or
gameplay assets. Keep the icon, LGPL files, both command aliases, v1/v2
identity formats, migration claims, snapshots, backups and rebuild tool.

## Baseline on 2026-12-18

Default build passed. The five release builds passed individually (the first
four in buildAllVersions under JDK 21, then 26.3–26.4 with JDK 25 because
Loom 1.19.7 requires it). Use JDK 25 to start Gradle with 17 and 21 available.

- Fabric 26.4 with 0.20.1, API 0.169.3+26.4 and JDK 25. The packaged
  26.3 anchor passed the console identity command, real client identity,
  jump, Stone Age advancement, recipe exclusion, persistence after a fresh
  JVM reconnect and a separate Mojang client login. SHA-512
  `67b8927a272753714aea356dac714c9ebb927e2b0230ec840be7df83aa331873fcdd8fda69d0d26f3d3cc7143e2db3c06b86ccd88f2096f297ce70a76f649b73`.
- Fabric 1.21.1 with 0.18.4, API 0.116.12+1.21.1 and JDK 21. The
  1.21.10 anchor joined a stock server, but registry reflection collapsed
  the stats to one unknown key. The first two responses were discarded
  during the three-second identity wait. SHA-512
  `88387baf3d6096f27788d231aa9cbc964d926fdcad1f0f3b40065b6f51bee0051e54a51f47f1a9b35bd52ed27b6fd062a7ba446d8dcbb117a1a91f7af5fe48d1`.

Use isolated data directories even for startup. The client normally imports
and writes shared per-user data on initialization. Never point a smoke test
at a real profile. The separate input mod presses the jump key for one tick
and stops the client. The server grants Stone Age and gives an oak log.
Check all four JSON files, the server command and both logs. A stock client
connection alone cannot verify tracking.

## Mapping regression

On 1.x the packaged Fabric jar runs in intermediary names. Resolve
Registry.getKey(Object) through the public interface with method_10221 as
the intermediary alias. General reflection on implementation names lost
the type and value. Resolve the two advancement key shapes, storage source,
server directory and operator identities in both namespaces too. Do not
infer the meaning of old unknown values or rewrite profiles on upgrade.
Read the integrated seed from the overworld because WorldData no longer
exposes worldGenOptions on 26.2.

On the 1.21.1 vanilla server the corrected jar counted one jump and one
Stone Age, excluded the real recipe unlocks, held the total at one on
reconnect and reported a high-water skip. The 1.20 Fabric pair passed
the same positive and negative checks with a named identity. The harness
also compares the independent server save with the four client files.

## Shared sources

Both builds compile `src/common/java` and `src/commonClient/java`.
ServerTracker owns the console command, permission guard, storage identity,
join, request and delayed sends. The loader supplies a transport and predicate.
ClientTracker builds one Brigadier tree for both aliases and accepts feedback
and identity request callbacks. LifetimeStatsManager retains the existing
package, public accessors, profile layout, instance namespace and migration
rules. Pass the actual game and config directories before first access.
The two vanilla mixins remain client-only. Fabric callbacks stay in
`src/main`, `src/client` and the version-selected payload adapters.

Keep server startup free of references to the client manager. When changing
a source shared by the loaders, build both and repeat the paired gameplay
checks. Use a fixed artifact directory throughout a test. Rebuilding to
the same file between server launch and client staging tripped the SHA-512
gate in a local negative control. Repeating from an immutable copy passed
1.21.1 gameplay and a separate stock login.

## First NeoForge overlap

Use the root wrapper with `-p modules/neoforge` to select ModDevGradle
2.0.150 before plugin resolution. The independent project reads the shared
group, version and archive base from the root. NeoForge requires an
underscore ID (`lifetime_stat_tracker`). The icon and paths retain hyphens.
Register only optional play messages. Bind calls to the manager on the
physical client only. Both the operator check at registration and the
execution guard delegate to the same policy as Fabric.

The first candidate targets 1.21.1, NeoForge 21.1.268 and Java 21. Candidate
filenames and embedded versions include `-candidate`. The server has no test
mod. The client has one test-only input mixin. The probe supplies the inputs
to both command aliases and a jump. All state assertions read actual files
or logs. For the stock control use Mojang's own main class with only the
official client libraries. Only that client is terminated after checking
the live player list. The installed client exits through Minecraft.stop and
the server receives stop on stdin. No player account or token is used.

## Why two NeoForge source groups

Minecraft 1.20.4 lacks the 1.20.5 typed play registrar, RegistryFriendlyByteBuf,
StreamCodec and packet.stats(). Its award packet exposes getStats(). Build
the legacy jar with the last Java 17 anchor, 20.4.253. Version 20.2.93 and
20.3.8-beta have no ModDevGradle module metadata. Resolve the 20.2.93
universal API on the compile classpath only for SimpleChannel. The 20.4
runtime removed that API. Select PlayNetwork on the presence of
RegisterPayloadHandlerEvent and keep missing classes off common entry points.
Both implementations negotiate optional messages before sending anything.

The 1.21.1 build uses StreamCodec and an optional registrar. Use tryBuild
on the payload ID constructor parameter to handle ResourceLocation and
Identifier. The 20.5 channel check has direction-specific listener types.
The client feedback probe detected missing LocalPlayer.sendSystemMessage
on 1.21.2 and missing Gui.getChat on 26.4.1. The command source keeps the
feedback separate from the changing HUD API. On NeoForge 26.4+ CommandBox
rejects the old suggestion predicate, so players can see the command.
ServerTracker still checks operator membership before returning identity.

### Exact runtime commands

Set JAVA_HOME_17_X64, JAVA_HOME_21_X64 and JAVA_HOME_25_X64 and point
LST_EULA at an accepted disposable server eula.txt. Use x64 Windows or
Linux, a graphics session or Xvfb and Python 3.11+. Keep the test workspace
on a filesystem supporting hard links. LST_MATRIX overrides build/matrix
for game caches and disposable worlds. No live launcher files are required.

From the repository root run these commands for each candidate. Use the
profile name without a prefix for ModDevGradle and the prefixed selector
for the installed test.

```powershell
.\gradlew.bat -p modules/neoforge build "-Pneo_profile=1.20.2-1.20.4" --project-cache-dir .gradle/neo-early --no-daemon --console=plain
python -B scripts/matrix.py neoforge-1.20.2-1.20.4 --jobs 2
.\gradlew.bat -p modules/neoforge build "-Pneo_profile=1.20.5-26.4.1" --project-cache-dir .gradle/neo-modern --no-daemon --console=plain
python -B scripts/matrix.py neoforge-1.20.5-26.4.1 --jobs 2
```

For an enabled release profile add `-Pneo_release=true` to Gradle and
`--release` to the Python launcher. Only complete, freshly prepared
runs qualify. The launcher stages a copy on each side and verifies the
SHA-512. Partial runs keep their diagnostics in the run directory.

## Version and dependency audit

On 2026-12-18 the [Mojang version manifest](https://piston-meta.mojang.com/mc/game/version_manifest_v2.json)
listed 26.4.1 as the newest stable game. Checked all 26 stable manifests
back to 1.20. Their javaVersion.majorVersion values are 17 through 1.20.4,
21 through 1.21.11 and 25 thereafter. The [Fabric catalog](https://meta.fabricmc.net/v2/versions/game)
agreed. All exact API pins exist on [Fabric Maven](https://maven.fabricmc.net/net/fabricmc/fabric-api/fabric-api/maven-metadata.xml).
Check [NeoForge Maven](https://maven.neoforged.net/releases/net/neoforged/neoforge/maven-metadata.xml)
per game line and prefer stable pins. For the audited lines
1.20.3, 1.20.5, 1.21.2, 1.21.6, 1.21.7, 1.21.9, 26.1, 26.1.1,
26.4 and 26.4.1 only had beta pins. The metadata uses exact Minecraft
versions and a Maven union of loader intervals starting at those pins.
Test only claims the pinned builds. When two adjacent lines meet at a
zero beta, use the beta as the exclusive upper bound for the earlier line.

## Fabric integration findings

Loom dev launches hid two real runtime breaks. On the 1.20 anchor,
ClientPacketListener.send remaps to method_2883, which disappears in
1.20.2. Connection.send (method_10743) and the listener getter
(method_48296) work across the move. Fabric API 0.97.8+1.20.5 provides
Context.player() but lacks Context.server(). Capture the server in the
connection INIT callback and register a receiver on that connection.
Test the actual request and response on the packaged jar.

Fabric Loader's profile inherits the Mojang classpath. Replace matching
group and artifact coordinates, including ASM, before appending base
libraries. A duplicate ASM error before mod discovery was a launcher
error. Keep the loader's newer ASM. Do not infer a new compatibility
boundary from that failure. Keep the exact game lists in the profiles,
including the historical snapshot label and its Fabric version alias.
