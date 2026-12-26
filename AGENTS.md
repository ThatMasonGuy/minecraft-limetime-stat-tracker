# AGENTS.md

## Fresh agent start

Read these files before making changes.

1. `AGENTS.md` for workflow, verification and release rules.
2. `TODO.md` for the current checkpoint and remaining work.
3. `README.md` for user features, installation and commands.
4. `COMPATIBILITY.md` for tested games, splits, sides and known limits.
5. `gradle/version-profiles/README.md` for builds, candidates, overlays and Java.
6. `gradle/smoke-tests.md` for installed gameplay and evidence.
7. `gradle/modrinth-publishing.md` for store plans, guarded delivery and recovery.
8. `gradle/modrinth-project-pages.md` for the shared public store copy.
9. `gradle/compatibility-release-playbook.md` for extending support.
10. `gradle/neoforge-porting.md` for implementation choices and proven regressions.
11. `gradle/forge-porting.md` for Forge runtimes, controls and candidate audits.

Then check `git status --short` before editing and before committing.
Preserve unrelated user changes. Check the default branch and remote state
before starting new work. Use a focused `codex/` branch. Treat historical
results as context and verify the current commit.

## Checkpoints

At every major boundary stop and update `TODO.md` with the completed
work, current state and next task. Update `CHANGELOG.md` for engineering
history. Update `gradle/release-notes/<mod_version>.md` only for
player-facing changes in the upcoming release. Verify and commit that
focused change before beginning the next major step. Keep gameplay fixes,
loader shims, build architecture, test infrastructure, store automation,
profile promotion and docs cleanup separate. Never stage unrelated files.

## Verification

Use JDK 25 to launch the wrapper and provide JDKs 17, 21 and 25 as
documented. Python helpers need 3.11+. Use the repo root and a disposable
game workspace. Never run a test against real player data.

- Docs only require `git diff --check`. Always check new staged files too.
- For quick Fabric work use `.\gradlew.bat build --no-daemon --console=plain`.
  To target a profile add `"-Pminecraft_version_profile=<profile>"`.
- Use `.\gradlew.bat buildAllVersions --no-daemon --console=plain` for
  all supported Fabric files. `buildValidationVersions` also includes
  candidates. Use `python -B scripts/build.py neoforge-<range>` or
  `python -B scripts/build.py forge-<range>` with `--release` only for
  an enabled profile. List selectors using the helper without a selector.
  Run all three loaders when shared code, build
  configuration, resources, metadata, packaging or shared overlays change.
- Run `python -B -m unittest discover -s scripts` for release automation,
  workflow, packaging and promotion changes. Keep push and PR checks fast.
- `smokeTestSelectedClients`, `smokeTestSelectedServers`, `smokeTestSelected`,
  `ciValidation` and `publishValidation` drive Fabric checks. For any
  loader use `python -B scripts/matrix.py <selector>` after building.
  `--games` and `--side` narrow local checks. See the gameplay guide.
- For release validation dispatch the manual two-store workflow with
  `dry_run=true`. Ensure all selected release jars have installed paired
  gameplay evidence for every advertised version. Inspect actual store
  plans, logs and SHA-512 values. No candidate, partial game selection,
  local shortcut or historical record substitutes for this gate.

## Compatibility rules

Keep one version and one gameplay implementation. Use the root Fabric
Loom build, ModDevGradle in modules/neoforge and the separate project
in modules/forge. Use the Forge helper to prepare the installed classpath
or select the remapped SRG output.
Compile common sources into each jar. Keep client classes isolated from
the dedicated server. Keep loader integration small. Preserve the public
Fabric, NeoForge and Forge IDs, v1 and v2 protocol, paths, profile handling,
on-disk JSON, backups and public APIs. Document any explicit migration.

One client file per loader and proven range also serves the optional
dedicated server. Preserve client-only tracking, reliable server identity
and access for players without the mod. Test real gameplay, a negative
case and reconnects. Confirm vanilla support using stock game processes.
Check production namespaces, command permissions, packet shapes, mixins,
networking, registry lookups, advancement keys and world identity.

Fabric group properties and the NeoForge and Forge runtime maps own
exact game lists. Check downloaded Forge candidates with
`python -B scripts/check_candidates.py <directory>` before promotion.
Use stable Minecraft releases only. Both stores must match the full game
list for each jar. Do not infer a range from a filename. Prefer extending
a working anchor. Split only with a demonstrated binary, metadata, toolchain or installed
runtime boundary. Keep unproven additions in candidate groups and outside
publish selection. Re-test the entire group on a single packaged file.
Keep developer probes and disposable game files out of the release jar.

## Releases

Do not merge, publish, change listings, tag or create a GitHub Release
without a separate release request. For every new mod version create the
concise per-version notes before any store dry run or publish. Keep build,
CI, shim and migration details out of those notes. Keep store description
copy in `gradle/modrinth-project-pages.md`. The guarded workflow handles
files and version notes only. Use GitHub Actions for real uploads. Never
print secret values. Check partial delivery before retrying.

For an authorized project description update, edit the shared Markdown
first. Follow the [store CLI procedure](gradle/modrinth-project-pages.md#sync-the-listings).
Run `python -B scripts/sync_modrinth_page.py` and
`python -B scripts/sync_curseforge_page.py` from the repository root.
For GitHub's store tokens use [the manual listing workflow](gradle/modrinth-project-pages.md#run-both-commands-from-github).
Use `--apply` locally or `apply=true` on main only for requested changes.
CurseForge's short summary is check-only. Verify both listings against
GitHub and record the date and result in the same file. Allow for cached
reads before considering a retry.

After an authorized successful Modrinth publish, create an annotated
`v<mod_version>` tag on the exact publishing workflow commit. Do not tag
a later docs or metadata change. Push the tag and create a single GitHub
Release per mod version. Link to the Modrinth project and the published
version IDs. Keep GitHub secondary to the stores for downloads.
