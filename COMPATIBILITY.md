# Lifetime Stat Tracker 2.10.0 compatibility

All [seven published files](gradle/verification/2.10.0.md#published-files)
passed installed client and dedicated server tests on the games listed
below. See the [test instructions](gradle/smoke-tests.md) and
[per-game results](gradle/smoke-tests.json).

## Exact installed games

| Loader and selector | Compile game | Class Java | Games run with this file |
| --- | --- | --- | --- |
| Fabric `1.20-1.20.4` | 1.20 | 17 | 1.20, 1.20.1, 1.20.2, 1.20.3, 1.20.4 |
| Fabric `1.20.5-1.21.11` | 1.21.10 | 21 | 1.20.5, 1.20.6, 1.21, 1.21.1, 1.21.2, 1.21.3, 1.21.4, 1.21.5, 1.21.6, 1.21.7, 1.21.8, 1.21.9, 1.21.10, 1.21.11 |
| Fabric `26.1-26.4.1` | 26.2 | 25 | 26.1, 26.1.1, 26.1.2, 26.2, 26.3, 26.4, 26.4.1 |
| NeoForge `neoforge-1.20.2-1.20.4` | 1.20.4 | 17 | 1.20.2, 1.20.3, 1.20.4 |
| NeoForge `neoforge-1.20.5-26.4.1` | 1.21.1 | 21 | 1.20.5, 1.20.6, 1.21, 1.21.1, 1.21.2, 1.21.3, 1.21.4, 1.21.5, 1.21.6, 1.21.7, 1.21.8, 1.21.9, 1.21.10, 1.21.11, 26.1, 26.1.1, 26.1.2, 26.2, 26.3, 26.4, 26.4.1 |
| Forge `forge-1.20-1.20.4` | 1.20.4 | 17 | 1.20, 1.20.1, 1.20.2, 1.20.3, 1.20.4 |
| Forge `forge-1.20.6-26.4.1` | 1.21.1 | 17 | 1.20.6, 1.21, 1.21.1, 1.21.3, 1.21.4, 1.21.5, 1.21.6, 1.21.7, 1.21.8, 1.21.9, 1.21.10, 1.21.11, 26.1, 26.1.1, 26.1.2, 26.2, 26.3, 26.4, 26.4.1 |

Runtime Java follows the game. Use 17 through 1.20.4, 21 through 1.21.11
and 25 for 26.x. The broad NeoForge file retains Java 21 class version 65
when launched on Java 25. There are no pending profiles at this checkpoint.
NeoForge 1.20 and 1.20.1 are outside the target. Both stores use the same
stable Minecraft releases for each jar. The 74 tested pairs cover 26
games on Fabric, 24 on NeoForge and 24 on Forge. Snapshots, pre-releases and release candidates are excluded.

## Dependencies and sides

- Install the tracker on the client. The dedicated server entry point is
  optional and identifies worlds. It stores no client history. Vanilla
  players need no tracker packets.
  A client on a stock server uses the existing high-water aggregate.
- Fabric Loader minima are 0.18.4 on 1.x and 0.19.2 on 26.x. Use a loader
  that also meets the matching Fabric API requirements. The actual tested
  loader, API and JDK for each game are in its [runtime properties](gradle/version-profiles/).
- NeoForge needs no Fabric API or extra library mod. See
  [exact loader pins](modules/neoforge/profiles.json). Only beta builds were
  available for 1.20.3, 1.20.5, 1.21.2, 1.21.6, 1.21.7, 1.21.9, 26.1,
  26.1.1, 26.4 and 26.4.1 at the audit. The pinned loader was tested on
  each game. Other loader patches have no independent test claim.
- Forge needs no extra library mod. Use the [pinned versions](modules/forge/profiles.json).
  There is no Forge build for 1.20.5 or 1.21.2. The two files cover five
  and nineteen games respectively. On Forge 51.0.33 and 59.0.5 a headless
  server may linger after saving. The [shutdown test](gradle/forge-porting.md#runtime-boundaries)
  used a separate helper on those two versions only.

## Why seven files

The 1.20.5 transition changed Java, packet access and networking.
1.20.4 lacks RegistryFriendlyByteBuf, StreamCodec and the modern typed
payload registrar. The early packet exposes getStats(). Fabric 1.x ships
intermediary names. A Fabric 1.x remap cannot run as a 26.x Mojang-named
jar. The same 1.21.10 remap did work through 1.21.11 and the 26.2 normal
jar did work through 26.4.1. The old 1.21.11 development overlay is
retained for direct builds. It needs no extra release.

NeoForge 1.20.2 and .3 use SimpleChannel. Version .4 needs PlayNetwork.
The legacy jar chooses at runtime. The later named API spans 26.x with
small adapters for identifiers, network direction, commands and feedback.
See the [NeoForge porting record](gradle/neoforge-porting.md).

Forge through 1.20.4 needs SRG names and a Mixin refmap. From 1.20.6
the game runs with official names. A [small adapter](gradle/forge-porting.md)
handles the networking and event bus transitions within each group.
The later jar targets Java 17 bytecode while the games run on 21 or 25.
All three loaders share storage, delta counting, backups, commands and
two client mixins.

A paired gameplay pass proves client tracking with the optional server
installed on that exact game. The separate vanilla and reconnect controls
are sampled. No claim is made for mixed-loader connections, live Realms,
every proxy, other mods, or every operating system.
