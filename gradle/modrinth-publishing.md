# Preparing files for Modrinth and CurseForge

[The manual workflow](../.github/workflows/modrinth-publish.yml) owns both
stores. It defaults to **dry_run=true** and **destination=both**. Running
it on a branch can validate files. A real upload requires a separate
release request and manual dispatch against main with dry_run=false.
No local Gradle task publishes. Do not paste credentials into a command,
artifact, log, issue, document or PR.

## Run the full matrix in GitHub Actions

After the workflow is on `main`, open **Actions → Publish Modrinth and
CurseForge → Run workflow**. Select `main`, leave `destination` at `both`,
and keep `release_profiles` and `modrinth_run_id` empty. The default run
builds all supported jars, tests every game and saves both sets of plans.
Check the run summary and `release-report-*` artifact before release.

Once a release is authorized, use the same inputs on the reviewed commit
with `dry_run` unchecked. This runs the full validation again and uploads
the jars tested in that run. A failed check blocks delivery to both stores.
Push and PR checks run offline tests and build all supported jars.

## Inputs and prerequisites

| Input | Meaning |
| --- | --- |
| `dry_run` | Leave true for every rehearsal. No upload requests are made. |
| `destination` | `both`, `modrinth` or `curseforge` |
| `release_profiles` | Empty for all enabled ranges. Use `fabric`, `neoforge`, `forge` or a comma-separated list of exact selectors. |
| `version_type` | `release`, `beta` or `alpha` |
| `requested_status` | `listed` for either store. `draft` and `unlisted` work only with Modrinth alone. |
| `modrinth_run_id` | Empty for normal validation. Use the prior manual main run only for the CurseForge recovery described below. |

The shared version, artifact name and store IDs live in
[gradle.properties](../gradle.properties). Confirm the
[Modrinth tracker](https://modrinth.com/mod/lifetime-stat-tracker) `rJCvFZKh`
and [CurseForge tracker](https://www.curseforge.com/minecraft/mc-mods/lifetime-stat-tracker)
`1866989` before release. Fabric files require Fabric API (Modrinth
`P7dR8mSH`, CurseForge integer `306612`, slug `fabric-api`). NeoForge and Forge have
no Fabric dependency. Client tracking is required for that player. The
optional server integration supports both sides, so include the Client
and Server category IDs. Keep installation requirements in the
[project copy](modrinth-project-pages.md). Uploading a file does not edit
a listing, gallery, icon, summary, categories or project settings.

Before a dry run set `mod_version` and create
`gradle/release-notes/<mod_version>.md` containing only player-facing
changes. For `forge` or `neoforge`, add a loader override at
`gradle/release-notes/<loader>/<mod_version>.md` if needed. Keep CI and porting details
in CHANGELOG and TODO. Verify the names of the GitHub Actions secrets
`MODRINTH_TOKEN` and `CURSEFORGE_TOKEN` without inspecting their values.
Only the catalog lookup needs a CurseForge token during a dry run.
Modrinth version labels are public. No build, installed test or validation
job receives a store credential.

## Rehearsal examples

Run locally first.

```powershell
python -B -m unittest discover -s scripts
python -B scripts/build.py --release
.\gradlew.bat buildAllVersions --no-daemon --console=plain
python -B scripts/build.py neoforge-1.20.2-1.20.4 --release
python -B scripts/build.py neoforge-1.20.5-26.4.1 --release
python -B scripts/build.py forge-1.20-1.20.4 --release
python -B scripts/build.py forge-1.20.6-26.4.1 --release
```

Choose the matching manual run from these examples. Replace the branch as needed.

```powershell
gh workflow run modrinth-publish.yml --ref codex/lst-forge-support -f dry_run=true -f destination=both
gh workflow run modrinth-publish.yml --ref codex/lst-forge-support -f dry_run=true -f destination=both -f release_profiles=forge
gh workflow run modrinth-publish.yml --ref codex/lst-forge-support -f dry_run=true -f destination=modrinth -f release_profiles=neoforge
gh workflow run modrinth-publish.yml --ref codex/lst-forge-support -f dry_run=true -f destination=both -f "release_profiles=26.1-26.4.1,neoforge-1.20.5-26.4.1"
```

The first example tests all seven files and prepares fourteen plans. The others limit scope. A patch
release can select only one loader or one range. Never rely on the blank
default to recover a partially completed release.

## What the workflow proves

1. **Plan** runs the offline tests and validates selections and catalog
   labels. Unknown, repeated and candidate selectors fail. The release
   workflow requires stable Minecraft releases and resolves the complete
   list for each requested store before building. Missing or ambiguous
   CurseForge labels and missing Modrinth release labels block the run.
   Both stores receive the same game list and tested bytes per file.
2. **Build** compiles each selected file exactly once. **Gameplay** downloads
   that file and tests batches of up to four games. See [assertions and
   local reproduction](smoke-tests.md). An incomplete batch blocks delivery.
   Use the per-batch logs and failure diagnostics to investigate.
3. **Validate** reassembles each profile without a Gradle invocation. It
   verifies jar identity, Java target, loaders, dependencies, exact game
   predicates, client mixins, required assets, SHA-512 and all runtime
   reports and logs. `validated-<selector>` contains release/, smoke-logs/
   and modrinth/upload-plan.json. The validation job name is part of
   recovery provenance.
4. **Release** downloads all selected validated archives and rechecks them
   against the current inputs. It prepares *every* request before the
   first possible upload. Compare `release-report-<attempt>` against the
   downloaded jars. For each loader and range, expect the same file and
   SHA-512 on both stores, the intended release channel, the correct ID,
   version labels, sides, notes and dependencies. The Modrinth number is
   `<version>+<loader>-mc<range>`. Filenames use
   `lifetime-stat-tracker-<loader>-mc<range>-<version>.jar`.
5. A dry run ends with plans. A real run checks credentials and duplicate
   Modrinth numbers, uploads sequentially and records each returned ID in
   the job summary and uploaded.txt. Store APIs do not provide an atomic
   two-store transaction. A timeout can occur after a store accepted a file.
   Inspect the store before any retry. Do not automatically retry a POST.

## Version limits

Modrinth [checks version title and number lengths](https://github.com/modrinth/code/blob/main/apps/labrinth/src/routes/v2/version_creation.rs).
The planner checks every selected file before building and again when
validating the packages. Titles over 64 characters drop the word
`Minecraft`. If a title still exceeds 64 characters or a version number
exceeds 32, fix the metadata before dispatch. Never truncate an identifier
or a game range. A dry run checks plans locally and does not submit a
version to either store.

## Retrying validation

If a dependency download returns HTTP 429 during a dry-run build, first
confirm the failure is in dependency resolution. Retry only the failed
GitHub jobs after the cooldown. The other packaged jars remain available
in that run. A native client crash requires checking the actual process
log and the private extraction directories before assuming a mod crash.
Never use this build retry procedure for an upload job.

## Recovery after a partial upload

Record the exact workflow SHA, attempt, selected profiles, successful IDs,
store visibility and hashes first. Verify pending or processing files in
the store dashboard too. If a whole profile failed before either store
accepted it, select only that missing profile in a new dry run. For a
missing Modrinth upload use `destination=modrinth` and only missing
profiles. Inspect any already delivered sibling's SHA-512 before proceeding.
Never replace or duplicate an existing file to work around a mismatch.

If Modrinth lists the correct file and CurseForge still needs it, select
`destination=curseforge`, `requested_status=listed`, the original channel,
the missing selectors and `modrinth_run_id=<source run>`. Leave dry_run
true for the rehearsal. The source must be a completed success or failure
of this repository's manual workflow on main with successful matching
validation jobs. Only limited publisher and release-documentation changes
are allowed. The workflow retrieves the original validated artifacts and
compares every selected primary filename, version, game set, loader and
hash with the listed Modrinth files. No rebuild occurs. A missing,
expired, unlisted or mismatched source stops recovery. Preserve validated
artifacts and receipts before retention expires.

## Later release housekeeping

After an explicitly authorized successful Modrinth publish, tag the exact
published commit with the annotated tag `v<mod_version>`. Push that tag
and create one GitHub Release for that version, linking the Modrinth
project and every published version ID. Preserve receipts for both stores.
Do not tag a later documentation change. A rehearsal alone never triggers
any of these actions.
