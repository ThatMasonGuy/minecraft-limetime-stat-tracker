"""Build checked selectors using the shared wrapper and the appropriate independent project."""
import argparse
import json
import os
import subprocess

import forge
from matrix import batches, profile
from runtime import ROOT, WINDOWS, WORK, fabric, native_paths, prepare, properties, wanted


def selectors(candidates=False):
    config = properties(ROOT / "gradle.properties")
    fabric = config["supported_minecraft_version_profiles"].split(",")
    if candidates:
        fabric += config["candidate_minecraft_version_profiles"].split(",")
    result = [p for p in fabric if p]
    for loader in ("neoforge", "forge"):
        groups = forge.groups() if loader == "forge" else json.loads((ROOT / "modules/neoforge/profiles.json").read_bytes())
        result.extend(f"{loader}-{p}" for p, row in groups.items() if candidates or row["release"] is True)
    return result


def forge_classpath(game, pin):
    prepare({game: pin}, "forge", compile_only=True)
    info = json.loads((WORK / "vanilla" / game / "game.json").read_bytes())
    _, paths, replaced = native_paths(WORK / "forge" / game, game, pin, True)
    paths.extend(str(WORK / "mc-libs" / lib["downloads"]["artifact"]["path"]) for lib in info["libraries"]
                 if wanted(lib) and tuple(lib["name"].split(":")[:2]) not in replaced)
    paths.append(str(WORK / "vanilla" / game / f"{game}-client.jar"))
    target = WORK / "forge" / game / "compile.txt"
    target.write_text("\n".join(dict.fromkeys(paths)), encoding="utf-8")
    return target


def compile_profile(name, release):
    if name not in selectors(not release):
        raise ValueError(f"Unavailable profile {name}")
    loader, _, path = profile(name, release)
    if loader == "fabric":
        args = ["buildRelease", f"-Pminecraft_version_profile={name}"]
    elif loader == "forge":
        label = name.removeprefix("forge-")
        data = forge.groups()[label]
        game = data["anchor"]
        args = ["-p", "modules/forge", "build", "-Pforge_profile=" + label,
                "-Pforge_release=" + str(release).lower(), "--max-workers=3"]
        if fabric(game)["java_version"] != "17":
            args.append("-Pforge_classpath=" + str(forge_classpath(game, data["runtimes"][game])))
    else:
        args = ["-p", "modules/neoforge", "build", "-Pneo_profile=" + name.removeprefix("neoforge-"),
                "-Pneo_release=" + str(release).lower()]
    wrapper = ROOT / ("gradlew.bat" if WINDOWS else "gradlew")
    env = dict(os.environ, JAVA_TOOL_OPTIONS="-XX:ActiveProcessorCount=4") if loader == "forge" else None
    subprocess.run([wrapper, *args, "--no-daemon", "--console=plain"], check=True, cwd=ROOT, env=env)
    if not path.is_file():
        raise FileNotFoundError(path)
    if loader == "forge":
        from evidence import check_jar
        version = properties(ROOT / "gradle.properties")["mod_version"] + ("" if release else "-candidate")
        if list(path.parent.glob("*.jar")) != [path]:
            raise ValueError(f"Expected only {path.name}")
        check_jar(path.read_bytes(), loader, name, data["runtimes"], data["java"], version)


def checks(profiles, games):
    available = selectors(True)
    names = [name.strip() for name in profiles.split(",")] if profiles.strip() else available
    if profiles.strip() == "forge":
        names = [name for name in available if name.startswith("forge-")]
    labels = {v.strip() for v in games.split(",")} if games.strip() else set()
    if games.strip() and ("" in labels or len(labels) != len(games.split(","))):
        raise ValueError("Choose distinct exact games")
    if not set(names) <= set(available) or len(set(names)) != len(names):
        raise ValueError(f"Choose unique profiles from {available}")
    rows, matched = [], set()
    for name in names:
        _, pins, _ = profile(name)
        subset = [v for v in pins if v in labels]
        if labels and not subset:
            continue
        rows.append(dict(profile=name, games=" ".join(subset)))
        matched.update(subset)
    if not rows or matched != labels:
        raise ValueError(f"Unmatched Minecraft versions {labels - matched}")
    return rows


def candidate_jobs(profiles, games, side):
    builds, workers = [], []
    for row in checks(profiles, games):
        name = row["profile"]
        _, pins, jar = profile(name)
        build = dict(profile=name, folder=jar.parent.relative_to(ROOT).as_posix())
        builds.append(build)
        # Always distribute a single build. Focused controls never create full reports.
        if side == "both" and not games.strip():
            workers.extend(dict(**build, games="", batch=str(i)) for i in range(len(batches(pins))))
        else:
            workers.append(dict(**build, games=row["games"], batch=""))
    return builds, workers


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("selector", nargs="?")
    cli.add_argument("--release", action="store_true")
    cli.add_argument("--checks", action="store_true")
    options = cli.parse_args()
    if options.checks:
        builds, workers = candidate_jobs(os.environ["PROFILES"], os.environ["GAMES"], os.environ.get("SIDE", "both"))
        print("builds=" + json.dumps(builds))
        print("checks=" + json.dumps(workers))
    elif options.selector:
        compile_profile(options.selector, options.release)
    else:
        print(json.dumps(selectors(not options.release)))
