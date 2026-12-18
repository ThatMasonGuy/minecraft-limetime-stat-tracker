# Lifetime Stat Tracker 2.9.0 compatibility

This branch prepares five files. Publication is separate. The supported
lists describe tested builds and the store workflow checks every game again.
See [results and hashes](gradle/verification/2.9.0.md), [test instructions](gradle/smoke-tests.md) and the [porting log](gradle/neoforge-porting.md).

## Exact installed games

| Loader and selector | Compile game | Class Java | Games run with this file |
| --- | --- | --- | --- |
| Fabric `1.20-1.20.4` | 1.20 | 17 | 1.20, 1.20.1, 1.20.2, 1.20.3, 1.20.4 |
| Fabric `1.20.5-1.21.11` | 1.21.10 | 21 | 1.20.5, 1.20.6, 1.21, 1.21.1, 1.21.2, 1.21.3, 1.21.4, 1.21.5, 1.21.6, 1.21.7, 1.21.8, 1.21.9, 1.21.10, 1.21.11 |
| Fabric `26.1-26.4.1` | 26.2 | 25 | 26.1, 26.1.1, 26.1.2, 26.2, 26.3-snapshot-1, 26.3, 26.4, 26.4.1 |
| NeoForge `neoforge-1.20.2-1.20.4` | 1.20.4 | 17 | 1.20.2, 1.20.3, 1.20.4 |
| NeoForge `neoforge-1.20.5-26.4.1` | 1.21.1 | 21 | 1.20.5, 1.20.6, 1.21, 1.21.1, 1.21.2, 1.21.3, 1.21.4, 1.21.5, 1.21.6, 1.21.7, 1.21.8, 1.21.9, 1.21.10, 1.21.11, 26.1, 26.1.1, 26.1.2, 26.2, 26.3, 26.4, 26.4.1 |

Runtime Java follows the game. Use 17 through 1.20.4, 21 through 1.21.11
and 25 for 26.x. The broad NeoForge file retains Java 21 class version 65
when launched on Java 25. There are no pending profiles at this checkpoint.
NeoForge 1.20 and 1.20.1 are outside the target. Only the listed historical
snapshot is covered, on Fabric. CurseForge lacked a matching snapshot label
at rehearsal. The same file there targets the seven stable games.

## Dependencies and sides

- Install the tracker on the client. The dedicated server entry point is
  optional and identifies worlds. It stores no client history. Vanilla
  players need no tracker packets. On NeoForge 26.4.0.34-beta and
  26.4.1.0-beta a vanilla login after a modded session can fail inside
  NetworkFilters during configuration. See [vanilla login evidence](gradle/smoke-tests.md#neoforge-vanilla-logins).
  A client on a stock server uses the existing high-water aggregate.
- Fabric Loader minima are 0.18.4 on 1.x and 0.19.2 on 26.x. Use a loader
  that also meets the matching Fabric API requirements. The actual tested
  loader, API and JDK for each game are in its [runtime properties](gradle/version-profiles/).
- NeoForge needs no Fabric API or extra library mod. See
  [exact loader pins](modules/neoforge/profiles.json). Only beta builds were
  available for 1.20.3, 1.20.5, 1.21.2, 1.21.6, 1.21.7, 1.21.9, 26.1,
  26.1.1, 26.4 and 26.4.1 at the audit. The pinned loader was tested on
  each game. Other loader patches have no independent test claim.

## Why five files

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
See [API evidence](gradle/neoforge-porting.md). Both loaders share storage,
delta counting, backups, command implementations and two client mixins.

A paired gameplay pass proves client tracking with the optional server
installed on that exact game. The separate vanilla and reconnect controls
are sampled. No claim is made for mixed-loader connections, live Realms,
every proxy, other mods, or every operating system.
