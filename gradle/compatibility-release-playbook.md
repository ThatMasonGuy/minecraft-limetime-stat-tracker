# Adding a Minecraft patch

Start with [the current support table](../COMPATIBILITY.md), the latest
checkpoint in [TODO](../TODO.md) and the [NeoForge](neoforge-porting.md) and [Forge](forge-porting.md) guides.
Check the current branch, default remote branch, uncommitted files and
recent CI before changing support. Keep existing enabled selectors intact
while experimenting.

1. Check [Mojang's manifest](https://piston-meta.mojang.com/mc/game/version_manifest_v2.json)
   and require `type=release` before adding the game. Check its version
   JSON for the game ID and runtime JDK. Verify
   [Fabric Loader](https://meta.fabricmc.net/v2/versions/loader),
   [Fabric API](https://maven.fabricmc.net/net/fabricmc/fabric-api/fabric-api/maven-metadata.xml),
   [NeoForge](https://maven.neoforged.net/releases/net/neoforged/neoforge/maven-metadata.xml),
   [Forge](https://maven.minecraftforge.net/net/minecraftforge/forge/maven-metadata.xml)
   and both store labels. Record a beta-only loader explicitly. Do not
   infer matches from similar filenames. If a dependency is unavailable,
   leave that loader pending and keep the other loaders independent.
2. Add the exact game's `gradle/version-profiles/<game>.properties`. Keep
   the nearest working group anchor, class target, Loom mode and source
   overlay. A game runtime can require a newer Java than the compiled mod.
   For Fabric copy the existing group to a candidate with a broadened ID,
   append the game to `modrinth_game_versions` and use exact predicates.
   Add the group to the candidate list and pending records to smoke-tests.json.
   For NeoForge copy the closest range in `modules/neoforge/profiles.json`,
   set `release` false and extend `runtimes`. For Forge use the same
   approach in `modules/forge/profiles.json` and verify `pack` against
   game data. See [exact local and hosted commands](forge-porting.md#add-the-next-stable-game).
3. Use `python -B scripts/build.py <selector>` then
   `python -B scripts/matrix.py <selector> --games <game>`. Run
   `--side client` against a stock server and repeat the vanilla connection
   and reconnect controls for changed transports. A startup pass alone is
   insufficient. See [the exact assertions](smoke-tests.md).
4. If the new game fails, reproduce on a clean pinned installation. Compare
   the loader log, class descriptors and packaging. Try a compatible pin,
   another existing anchor or a narrow adapter first. Keep one gameplay
   implementation. A different runtime JDK or changed command builder is
   insufficient by itself to justify a new public jar. Record evidence
   when bytecode, remapping, binary APIs or dependencies require a split.
5. Rebuild once and run the candidate without game or side filters across
   its entire list. Archive the files, hashes and logs. A metadata-only
   change still changes jar bytes. Replace the old enabled range only after
   a complete pass. Remove overlapping active selectors. Record the pass
   date, exact games, method and SHA-512 in smoke-tests.json. Refresh
   COMPATIBILITY.md, README, TODO, CHANGELOG and the player notes as needed.
6. Run the supported Fabric build, the enabled NeoForge and Forge builds
   and offline tests. Commit a focused checkpoint. Push and inspect CI. Open a draft PR
   and run the manual [store rehearsal](modrinth-publishing.md). Confirm the
   two downloaded plans reference identical tested hashes. For a patch
   affecting just one loader or range, explicitly select those profiles.
   Leave unchanged published files available at their previous version.
   Use one mod version across any new files.

## Review before any later public release

Confirm the user requested release, the targets are on the intended commit,
the notes are current and the workflow rehearsal is green. Run the guarded
workflow on main only when authorized. Keep the source SHA, store IDs and
receipts. Follow [the repository rules](../AGENTS.md) for the exact release
tag and one GitHub Release. Do not update store listings as a side effect.
