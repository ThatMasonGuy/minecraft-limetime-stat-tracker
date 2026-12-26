"""Test the same packaged file on every selected installed game and archive evidence."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import shutil
import tempfile
import time
import traceback

import forge
from gameplay import exercise, sha
from runtime import ROOT, WORK, fabric, prepare, properties


def profile(selector, release=False):
    config = properties(ROOT / "gradle.properties")
    name = config["archives_base_name"]
    version = config["mod_version"]
    output = ROOT / "build/release" / selector
    if selector.startswith(("neoforge-", "forge-")):
        loader, _, label = selector.partition("-")
        module = ROOT / "modules" / loader
        groups = forge.groups() if loader == "forge" else json.loads((module / "profiles.json").read_bytes())
        if label not in groups:
            raise ValueError(f"Unknown {loader} profile {label}")
        data = groups[label]
        if release and data.get("release") is not True:
            raise ValueError(f"Candidate {label} cannot be released")
        if not release:
            output = module / "build" / label / ("candidates" if loader == "forge" else "libs")
            version += "-candidate"
        return loader, data["runtimes"], output / f"{name}-{loader}-mc{label}-{version}.jar"
    supported = config["supported_minecraft_version_profiles"].split(",")
    if not release:
        supported += config["candidate_minecraft_version_profiles"].split(",")
    if selector not in supported:
        raise ValueError(f"Profile unavailable for this operation: {selector}")
    data = fabric(selector)
    games = data["modrinth_game_versions"].split(",")
    return "fabric", {game: fabric(game)["loader_version"] for game in games}, output / f"{name}-fabric-mc{selector}-{version}.jar"


def runtime_pin(loader, pin):
    return {"fabric": "fabric", "forge": f"forge-{pin}", "neoforge": pin}[loader]


def batches(games, size=4):
    games = list(games)
    return [games[i:i + size] for i in range(0, len(games), size)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("selector")
    parser.add_argument("--release", action="store_true")
    parser.add_argument("--installed", action="store_true", help="Reuse already prepared local game files")
    parser.add_argument("--side", choices=["client", "server"])
    parser.add_argument("--games", nargs="+")
    parser.add_argument("--batch", type=int, help="Zero-based worker. Every batch is required for full evidence.")
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--eula", type=Path, default=os.environ.get("LST_EULA"), required="LST_EULA" not in os.environ)
    args = parser.parse_args()
    selector = args.selector
    loader, pins, jar = profile(selector, args.release)
    games = args.games or list(pins)
    if set(games) - pins.keys() or len(set(games)) != len(games):
        parser.error("Choose distinct games from the selected profile")
    if args.release and (args.games or args.installed or args.side):
        parser.error("Release checks require a verified installation and all games")
    if args.batch is not None:
        if args.games or args.installed or args.side or args.batch not in range(len(batches(pins))):
            parser.error("Batches require an unfiltered verified installation")
        games = batches(pins)[args.batch]
    digest = sha(jar)
    evidence = ROOT / "build/smoke-logs" / selector
    evidence.mkdir(parents=True, exist_ok=True)
    report = evidence / ("report.json" if args.batch is None else f"report-{args.batch}.json")
    if args.side or args.games or args.installed:
        evidence = evidence / "focused"
        evidence.mkdir(exist_ok=True)
    else:
        report.unlink(missing_ok=True)
    if not args.installed:
        prepare({g: pins[g] for g in games}, loader, args.jobs)
    run = Path(tempfile.mkdtemp(dir=WORK, prefix="matrix-"))
    print(run, selector, digest, flush=True)

    def check(game):
        folder = run / game
        result = dict(game=game, pin=pins[game], java=int(fabric(game)["java_version"]), passed=False)
        if loader == "fabric":
            result["api"] = fabric(game)["fabric_api_version"]
        try:
            exercise(folder, game, jar, args.eula, runtime_pin(loader, pins[game]),
                     vanilla=args.side == "client", server_only=args.side == "server")
            if sha(jar) != digest:
                raise ValueError("Jar changed during smoke")
            for side in [args.side] if args.side else ["client", "server"]:
                log = folder / side / "console.log"
                data = log.read_text(errors="replace")
                if any(marker in data for marker in ("Mixin apply failed", "InjectionError", "InvalidMixinException",
                       "Failed to select mixin config", "@Mixin target", "[LifetimeStatTracker] Failed to")):
                    raise RuntimeError(f"Rejected {side} log for {game}")
                result[side] = sha(log)
            if args.side != "server":
                result["probe"] = sha(folder / "client/mods/lst-input.jar")
            result["passed"] = True
        except Exception:
            traceback.print_exc()
        finally:
            for side in ["client", "server"]:
                log = folder / side / "console.log"
                if log.exists():
                    shutil.copyfile(log, evidence / f"{game}-{side}.log")
        print(time.strftime("%H:%M:%S"), game, "PASS" if result["passed"] else "FAIL", flush=True)
        return result

    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        results = list(pool.map(check, games))
    payload = dict(profile=selector, loader=loader, file=jar.name, sha512=digest, checks=results,
                   release=args.release, batch=args.batch)
    (run / "report.json").write_text(json.dumps(payload, indent=2) + "\n")
    if sha(jar) != digest or not all(row["passed"] for row in results):
        raise SystemExit(1)
    if not args.games and not args.side and not args.installed:
        shutil.copyfile(run / "report.json", report)


if __name__ == "__main__":
    main()
