# Build profiles and exact installations

Read [the compatibility table](../../COMPATIBILITY.md) for the current jars.
The root `gradle.properties` owns the archive name, project IDs and one
`mod_version`. Always launch Gradle with Java 25. Set `JAVA_HOME_17_X64`,
`JAVA_HOME_21_X64` and `JAVA_HOME_25_X64` to installed JDK homes. The one
wrapper drives two independent Gradle projects. Python 3.11+ uses only the
standard library. Windows uses `gradlew.bat` and Linux uses `./gradlew`.

## Fabric

`supported_minecraft_version_profiles` and `candidate_minecraft_version_profiles`
contain comma-separated group filenames without extensions. Keep these sets
disjoint. For publishing, make `profile_id` match the selector. The group
owns one compile target (`minecraft_version`), a source overlay (`compat_group`),
toolchain and compile pins. Its ordered `modrinth_game_versions` is the exact
game list for the installed test, both store plans and `minecraft_dependency=exact`.
Use only stable Minecraft IDs. Each Fabric predicate is `=` followed by
the unchanged game ID. Every requested store must match the entire list.

Each listed game also has a properties file named after that game. It
provides the installed Java, loader and Fabric API versions independently
of the group anchor. An exact file alone never enables an upload. The
1.21.11 default is for development. Use the group selector when checking
release bytes. Loom remaps 1.x and uses a normal jar on 26.x. The main
source set has no loader imports in common code. Keep client classes in
the client source set. Use a source overlay only for an observed break.

`buildAllVersions` builds supported Fabric groups, `buildValidationVersions`
includes candidates. `buildRelease -Pminecraft_version_profile=<group>`
collects one file under `build/release/<group>`. Gradle verifies metadata,
licenses and mixins. `verifySmokeTestMatrix` reads historical promotion
records. Fresh installed tests still gate every store plan.

## NeoForge

[profiles.json](../../modules/neoforge/profiles.json) is the authority.
Each key is a jar range. Prefix it with `neoforge-` outside ModDevGradle.
The anchor must be present in `runtimes`. That object maps exact game labels
to full loader pins. `java` is the class target. `compat` selects `legacy`
or `typed`. Change `release` to true only with a complete gameplay pass.
Use the corresponding exact game properties for runtime Java on both loaders.

`modules/neoforge` builds independently of Loom using ModDevGradle. Its
candidate files go to `modules/neoforge/build/<range>/libs` with a
`-candidate` suffix even for an enabled group. `-Pneo_release=true` requires
an enabled group and collects the real version under `build/release/neoforge-<range>`.
The old loader reads `META-INF/mods.toml`. The typed loader reads
`META-INF/neoforge.mods.toml`. Both require exact Minecraft entries and
the matching NeoForge version intervals. The public NeoForge identifier
uses underscores. Keep the shared profile paths and protocol IDs unchanged.

## Examples

```powershell
python -B scripts/build.py
python -B scripts/build.py --release
python -B scripts/build.py 1.20.5-1.21.11 --release
python -B scripts/build.py neoforge-1.20.5-26.4.1
.\gradlew.bat -p modules/neoforge build "-Pneo_profile=1.20.5-26.4.1" -Pneo_release=true --no-daemon --console=plain
```

Without a selector, the Python helper lists profiles. With a selector it
builds one jar. `--release` selects enabled builds only and performs no
network upload. Follow [the patch procedure](../compatibility-release-playbook.md)
and [gameplay guide](../smoke-tests.md) before changing support.
