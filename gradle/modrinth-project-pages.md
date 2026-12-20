# Lifetime Stat Tracker project listings

Keep the summary and description in sync on [Modrinth](https://modrinth.com/mod/lifetime-stat-tracker)
(`rJCvFZKh`) and [CurseForge](https://www.curseforge.com/minecraft/mc-mods/lifetime-stat-tracker)
(`1866989`). The [file workflow](modrinth-publishing.md) publishes jars
and version notes. Edit the two listings separately when requested.
Check [supported games](../COMPATIBILITY.md) before changing a range.

The project icon is
`src/main/resources/assets/lifetime-stat-tracker/icon.png`.

## Sync the listings

Edit the Summary and Description below first. Keep the three section markers
Summary, Description and Live Update Record intact. Review and commit the
copy. The GitHub workflow reads the committed file on `main`. Local commands
read your working tree, including uncommitted edits.

From the repository root, check both listings with Python 3.11 or newer.
These checks need no author token. Each exits zero on a match and reports
which fields differ otherwise.

```powershell
python -B scripts/sync_modrinth_page.py
python -B scripts/sync_curseforge_page.py
```

### Push the CurseForge description

Use the [manual listing workflow](../.github/workflows/sync-store-pages.yml)
with the GitHub CLI signed in to this repository. It uses the existing
`CURSEFORGE_TOKEN` Actions secret. A push to Git, a pull request or a jar
release leaves the listing alone.

**Check first.** Once the reviewed copy is on `main`, compare it with
CurseForge project `1866989` without writing anything.

```powershell
gh workflow run sync-store-pages.yml --ref main -f destination=curseforge -f apply=false
```

Inspect the [run result](#verify-the-result) before proceeding. Stop on
a match. For a requested change to the short summary, use
[General in the author portal](https://authors.curseforge.com/#/projects/1866989/general).
Resolve any identity or read error before trying to write.

**Write only for a requested description change.** If the long description
differs as expected, send the Markdown between Description and Live Update
Record to CurseForge. This leaves Modrinth, the short summary, jars and
version notes untouched.

```powershell
gh workflow run sync-store-pages.yml --ref main -f destination=curseforge -f apply=true
```

**Local alternative.** For the same authorized update from a clean checkout
matching `origin/main`, use `python -B scripts/sync_curseforge_page.py --apply`
instead of dispatching the workflow. The command reads `CURSEFORGE_TOKEN`
from the environment or ignored root `.env` only if the body differs.
Keep credentials out of arguments, logs and source control.

### Run both commands from GitHub

Check both stores together, or use `destination=modrinth` for Modrinth alone.

```powershell
gh workflow run sync-store-pages.yml --ref main -f destination=both -f apply=false
```

For a requested update to the selected stores, change `apply=false` to
`apply=true`. Each write needs a fresh dispatch on the current `main`
commit. The workflow uses separate author secrets and updates Modrinth
first. A failed Modrinth write stops the CurseForge step. Locally,
`python -B scripts/sync_modrinth_page.py --apply` uses `MODRINTH_TOKEN`
from the environment or ignored root `.env`.

### Verify the result

Use the numeric ID from the URL printed by `gh workflow run`. Follow that
exact run with `gh run watch <run-id> --exit-status`, then inspect
`gh run view <run-id> --log` even if the check failed. Confirm the
expected commit with `gh run view <run-id> --json headSha,conclusion,url`.

- **Verified.** Look for `CurseForge 1866989 summary and rendered description match modrinth-project-pages.md`.
  Confirm each selected store ran. After an update, recheck both listings
  with `apply=false` and record the date, commit, run link and result below.
- **Summary differs.** An authorized body change can succeed while the
  check still fails on the summary. Recheck before taking further action.
- **Timeout, rejection or unverified body.** Never replay a write to check
  its status. Allow for moderation and up to an hour of CFWidget caching.
  Repeat the read-only check or use the direct read key below. If a fresh
  result still shows a difference, investigate before a new authorized
  dispatch targeting only the affected store.

### What the commands cover

| Store | Checked | Writable with `--apply` | Author token |
| --- | --- | --- | --- |
| [Modrinth](https://docs.modrinth.com/api/operations/modifyproject/) | Exact summary and Markdown | Changed summary and body | `MODRINTH_TOKEN` |
| CurseForge | Summary and rendered description | Changed long description only | `CURSEFORGE_TOKEN` |

CurseForge's [author API guide](https://support.curseforge.com/support/solutions/articles/9000197321-curseforge-upload-api)
omits the [community-tested description endpoint](https://github.com/btwonion/mc-readme-sync/actions/runs/34520295906).
The [CurseForge helper](../scripts/sync_curseforge_page.py) sends one
`POST` to `https://minecraft.curseforge.com/api/projects/1866989/update-project`.
It uses the `X-Api-Token` header and one multipart field named `metadata`.
The JSON contains the body in `description` and sets `descriptionType` to
`markdown`. The helper refuses redirects and checks the rendered result
after submission.

By default [CFWidget](https://cfwidget.com/) supplies the public CurseForge
data and can cache it for an hour. It receives no credentials. For direct
[CurseForge reads](https://docs.curseforge.com/rest-api/#get-mod-description),
set `CURSEFORGE_CORE_API_KEY` as an environment variable or GitHub Actions
secret with a separate read key. The comparison handles level-two headings,
paragraphs, bullets, bold text, inline code and link destinations. Keep
each paragraph on one line and check any new formatting in the comparison
tests before using it.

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

- 2026-12-20. On `5a4ab56`, the [two-store check](https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/actions/runs/50604403954)
  and [CurseForge-only check](https://github.com/ThatMasonGuy/minecraft-limetime-stat-tracker/actions/runs/50604980984)
  passed all 13 listing tests and matched the selected listings. The second
  run skipped Modrinth. Both used `apply=false`. The first live CLI write
  remains to be verified during a requested description change.
- 2026-12-20. Both CLI checks matched the shared text using Modrinth's
  public API and CFWidget. Exercised the CurseForge write and direct read
  contracts offline. No author request was sent during these checks.
- 2026-12-20. Updated both summaries and descriptions for Fabric and
  NeoForge. Verified the public Modrinth API returned the exact summary
  and Markdown above. Checked the rendered CurseForge summary, body,
  headings, commands and links against the same copy.
- 2026-12-19. [Released 2.9.0](verification/2.9.0.md) on both stores.
  The five files cover 26 stable games on Fabric and 24 on NeoForge.
