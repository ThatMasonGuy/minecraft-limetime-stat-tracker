# Lifetime Stat Tracker project listings

Keep the summary and description in sync on [Modrinth](https://modrinth.com/mod/lifetime-stat-tracker)
(`rJCvFZKh`) and [CurseForge](https://www.curseforge.com/minecraft/mc-mods/lifetime-stat-tracker)
(`1866989`). The [file workflow](modrinth-publishing.md) publishes jars
and version notes. Edit the two listings separately when requested.
Check [supported games](../COMPATIBILITY.md) before changing a range.

The project icon is
`src/main/resources/assets/lifetime-stat-tracker/icon.png`.

## Sync the listings

1. Edit the Summary and Description below. Keep the three section markers
   Summary, Description and Live Update Record intact. Review the diff
   and commit the copy to this repository.
2. From the repo root run `python -B scripts/sync_modrinth_page.py`.
   This public check needs no token. It exits zero on a match and reports
   which fields differ otherwise.
3. For a requested change, run `python -B scripts/sync_modrinth_page.py --apply`.
   The command checks the project ID and slug, [patches the changed text](https://docs.modrinth.com/api/operations/modifyproject/)
   and checks the public result. It reads `MODRINTH_TOKEN` from the
   environment or the ignored root `.env` only when writing. If the public
   page lags, repeat the read-only check before deciding whether to retry.
4. In the [CurseForge author portal](https://authors.curseforge.com/#/projects/1866989/general),
   use General for the summary and Description for the formatted body.
   Copy only the text between Description and Live Update Record, including
   the links. Check the rendered headings, commands and links.
5. Compare both public listings with the file on GitHub and record the
   result below. The release workflow and normal CI leave listings alone.

## Summary

Track play time, deaths, distance walked and mob kills across Minecraft worlds, servers and Realms on Fabric or NeoForge.

## Description

How much time have you spent in each survival world? Run `/lst time` to see your total play time and a breakdown by world. Lifetime Stat Tracker also counts your jumps, deaths, mob kills and distance walked. Even if you delete a save, the stats you've tracked stay in your lifetime totals.

## Install Lifetime Stat Tracker

Choose the **2.9.0** file for your loader and Minecraft Java Edition version. These ranges cover stable releases only.

- **Fabric** supports Minecraft 1.20 through 26.4.1. Install Fabric Loader and the matching version of Fabric API.
- **NeoForge** supports Minecraft 1.20.2 through 26.4.1. You only need NeoForge and Lifetime Stat Tracker.

Put one tracker jar in your client's `mods` folder. If you switch loaders, replace the old jar. Your history carries over when you use the same Minecraft profile on the same computer.

## Check your stats

Join a world and type a command in chat.

- `/lst` shows your lifetime totals.
- `/lst worlds` lists the worlds and servers you've tracked.
- `/lst advancements` counts unique advancements and skips recipe unlocks.

## Multiplayer and Realms

The client mod works in singleplayer, on LAN, on multiplayer servers and on Realms. On a Realm or a server without the mod, the tracker keeps one combined record for that Realm or server.

For separate totals across server worlds or resets, the server owner can also install the file that matches the server's loader and Minecraft version. Fabric servers need Fabric API too. Other players can join without the mod.

## Your history

The tracker saves your stats locally outside `.minecraft`. Each player profile has its own history across launchers. The [command and storage guide](https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker#commands) explains how to correct a server entry and find your data files and backups.

## Feedback and feature requests

Missing a Minecraft version or have an idea for Lifetime Stat Tracker? [Open a GitHub issue](https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/issues/new) and include your Minecraft version and loader.

## Live Update Record

- 2026-12-20. Updated both summaries and descriptions for Fabric and
  NeoForge. Verified the public Modrinth API returned the exact summary
  and Markdown above. Checked the rendered CurseForge summary, body,
  headings, commands and links against the same copy.
- 2026-12-19. [Released 2.9.0](verification/2.9.0.md) on both stores.
  The five files cover 26 stable games on Fabric and 24 on NeoForge.
