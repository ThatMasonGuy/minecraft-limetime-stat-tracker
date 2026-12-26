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
2. Run both checks from the repo root. The default checks need no token.
   Each returns zero on a match and reports which fields differ otherwise.

   ```powershell
   python -B scripts/sync_modrinth_page.py
   python -B scripts/sync_curseforge_page.py
   ```

3. For an authorized change only, append `--apply` to the relevant command.
   The scripts check the project identity and use the matching author token
   from the environment or ignored root `.env` only for a changed field.
   Keep tokens out of command arguments, logs and source control.
4. Verify both listings against the committed copy and record the result
   below. After a timeout or unverified write, run **only the checks**.
   Allow for caching and moderation before deciding whether to try again.

### Run both commands from GitHub

After the [manual workflow](../.github/workflows/sync-store-pages.yml)
lands on `main`, run it with the GitHub CLI. It checks both stores by
default. It has no push, PR or release trigger. To check a single store,
replace `both` with `modrinth` or `curseforge`.

```powershell
gh workflow run sync-store-pages.yml --ref main -f destination=both -f apply=false
gh run list --workflow sync-store-pages.yml --limit 1
```

Inspect the run with `gh run view <run-id> --log`. A difference makes
the check fail. For a **requested update** of the reviewed copy on
`main`, use a fresh dispatch with `-f apply=true`. The workflow checks
the commit against current `main`, refuses write reruns and uses the
existing GitHub author secrets in separate steps. The optional direct
read key below can also be configured as a repository secret.

The stores update independently. After a failure, check both stores again
with `apply=false`. A stale CurseForge read can fail verification after a
successful submission. Wait for fresh data before deciding on another
write. If needed, target only the store that still needs a change.

### What the commands cover

| Store | Checked | Writable with `--apply` | Author token |
| --- | --- | --- | --- |
| [Modrinth](https://docs.modrinth.com/api/operations/modifyproject/) | Exact summary and Markdown | Changed summary and body | `MODRINTH_TOKEN` |
| CurseForge | Summary and rendered description | Changed long description only | `CURSEFORGE_TOKEN` |

CurseForge's [author API guide](https://support.curseforge.com/support/solutions/articles/9000197321-curseforge-upload-api)
omits the [community-tested description endpoint](https://github.com/btwonion/mc-readme-sync/actions/runs/34520295906).
The script sends the Markdown body as multipart metadata to
`/api/projects/1866989/update-project` on `minecraft.curseforge.com` once.
It checks the result even after a successful HTTP response. A differing
short summary still fails verification. Use [General in the author portal](https://authors.curseforge.com/#/projects/1866989/general)
for that field only when a summary change is requested.

By default [CFWidget](https://cfwidget.com/) supplies the public CurseForge
data and can cache it for an hour. It receives no credentials. For direct
[CurseForge reads](https://docs.curseforge.com/rest-api/#get-mod-description),
set the optional environment variable `CURSEFORGE_CORE_API_KEY` to a separate
read API key. The comparison handles the formatting used below, including
level-two headings, paragraphs, bullets, bold text, inline code and link
destinations. Keep each paragraph on one line and check any new formatting
in the comparison tests before using it.

## Proposed 2.10.0 wording for review

Keep the active copy below until the files are available and an update
is requested. Then replace the one-line summary with the following text.
The CurseForge summary needs a separate edit in General.

> Track play time, deaths, distance walked and mob kills across Minecraft worlds, servers and Realms on Fabric, NeoForge or Forge.

In the install section, replace the first paragraph and loader list with
the following Markdown. Keep the rest of the description unchanged.

> Choose the **2.10.0** file for your loader and Minecraft Java Edition version. These ranges cover stable releases only.
>
> - **Fabric** supports Minecraft 1.20 through 26.4.1. Install Fabric Loader and the matching version of Fabric API.
> - **NeoForge** supports Minecraft 1.20.2 through 26.4.1. You only need NeoForge and Lifetime Stat Tracker.
> - **Forge** supports Minecraft 1.20 through 26.4.1 except 1.20.5 and 1.21.2. Install Forge and the tracker. No extra library mod is needed.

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

- 2026-12-25. Both read-only CLI checks matched the active 2.9.0 summary
  and description after adding the proposed wording outside the parsed
  fields. The CurseForge check used CFWidget. No changes were submitted.

- 2026-12-24. Before the Forge port, the local commands and the
  [hosted check](https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/actions/runs/51491402767)
  matched both summaries and descriptions on main at 5a4ab56. Both
  destinations ran with `apply=false`. No live fields changed.

- 2026-12-20. Both CLI checks matched the shared text using Modrinth's
  public API and CFWidget. Exercised the CurseForge write and direct read
  contracts offline. No author request was sent during these checks.
- 2026-12-20. Updated both summaries and descriptions for Fabric and
  NeoForge. Verified the public Modrinth API returned the exact summary
  and Markdown above. Checked the rendered CurseForge summary, body,
  headings, commands and links against the same copy.
- 2026-12-19. [Released 2.9.0](verification/2.9.0.md) on both stores.
  The five files cover 26 stable games on Fabric and 24 on NeoForge.
