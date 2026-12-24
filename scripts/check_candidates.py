"""Check unmerged candidate artifacts downloaded by gh against this checkout."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import tempfile

from build import candidate_jobs
from evidence import check_jar, check_logs, require
import forge
from matrix import batches, profile
from runtime import ROOT, properties


def assemble(root, output, selector, pins):
    logs = output / "smoke-logs" / selector
    logs.mkdir(parents=True)
    groups = batches(pins)
    expected = {root / f"logs-{selector}-{i}" for i in range(len(groups))}
    require(set(root.glob(f"logs-{selector}-*")) == expected, f"Missing or extra batches for {selector}")
    for i, games in enumerate(groups):
        folder = root / f"logs-{selector}-{i}"
        names = {f"{g}-{side}.log" for g in games for side in ("client", "server")}
        names.add(f"report-{i}.json")
        require({p.name for p in folder.iterdir()} == names, f"Incomplete batch {selector}-{i}")
        for name in names:
            shutil.copyfile(folder / name, logs / name)
    return logs


def audit(root, selector):
    loader, pins, path = profile(selector)
    require(loader == "forge", "Select a Forge profile")
    group = forge.groups()[selector.removeprefix("forge-")]
    folder = root / ("candidate-" + selector)
    require(list(folder.iterdir()) == [folder / path.name], f"Expected only {path.name}")
    jar = (folder / path.name).read_bytes()
    version = properties(ROOT / "gradle.properties")["mod_version"] + "-candidate"
    check_jar(jar, loader, selector, pins, group["java"], version)
    digest = hashlib.sha512(jar).hexdigest()
    with tempfile.TemporaryDirectory() as temp:
        logs = assemble(root, Path(temp), selector, pins)
        check_logs(Path(temp), selector, loader, path.name, digest, pins, release=False)
        reports = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(logs.glob("report-*.json"))}
    return dict(file=path.name, sha256=hashlib.sha256(jar).hexdigest(), sha512=digest,
                runtimes=pins, reports_sha256=reports)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("directory", type=Path)
    cli.add_argument("--profiles", default="forge", help="forge or comma-separated Forge selectors")
    args = cli.parse_args()
    builds, _ = candidate_jobs(args.profiles, "", "both")
    print(json.dumps({b["profile"]: audit(args.directory, b["profile"]) for b in builds}, indent=2))
