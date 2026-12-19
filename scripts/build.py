"""Build checked selectors using the shared wrapper and the appropriate independent project."""
import argparse
import json
import os
import subprocess

from matrix import profile
from runtime import ROOT, WINDOWS, properties


def selectors(candidates=False):
    config = properties(ROOT / "gradle.properties")
    fabric = config["supported_minecraft_version_profiles"].split(",")
    if candidates:
        fabric += config["candidate_minecraft_version_profiles"].split(",")
    neo = json.loads((ROOT / "modules/neoforge/profiles.json").read_bytes())
    return [p for p in fabric if p] + ["neoforge-" + p for p, row in neo.items() if candidates or row["release"]]


def compile_profile(name, release):
    if name not in selectors(not release):
        raise ValueError(f"Unavailable profile {name}")
    loader, _, path = profile(name, release)
    if loader == "fabric":
        args = ["buildRelease", f"-Pminecraft_version_profile={name}"]
    else:
        args = ["-p", "modules/neoforge", "build", "-Pneo_profile=" + name.removeprefix("neoforge-"),
                "-Pneo_release=" + str(release).lower()]
    wrapper = ROOT / ("gradlew.bat" if WINDOWS else "gradlew")
    subprocess.run([wrapper, *args, "--no-daemon", "--console=plain"], check=True, cwd=ROOT)
    if not path.is_file():
        raise FileNotFoundError(path)


def checks(profiles, games):
    available = selectors(True)
    names = [name.strip() for name in profiles.split(",")] if profiles.strip() else available
    labels = {v.strip() for v in games.split(",")} if games.strip() else set()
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


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("selector", nargs="?")
    cli.add_argument("--release", action="store_true")
    cli.add_argument("--checks", action="store_true")
    options = cli.parse_args()
    if options.checks:
        print(json.dumps(checks(os.environ["PROFILES"], os.environ["GAMES"])))
    elif options.selector:
        compile_profile(options.selector, options.release)
    else:
        print(json.dumps(selectors(not options.release)))
