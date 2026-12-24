"""Provision isolated, checksum-verified stock game and Fabric launch classpaths."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import subprocess
import time
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
WORK = Path(os.environ.get("LST_MATRIX", ROOT / "build/matrix")).resolve()
WINDOWS = sys.platform == "win32"
LOOM = Path(os.environ.get("GRADLE_USER_HOME", Path.home() / ".gradle")) / "caches/fabric-loom"
MAVEN = "https://maven.fabricmc.net/"


def properties(path):
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    return dict(line.strip().split("=", 1) for line in lines
                if "=" in line and not line.lstrip().startswith(("#", "!")))


def fabric(game):
    return properties(ROOT / f"gradle/version-profiles/{game}.properties")


def java_for(game):
    version = fabric(game)["java_version"]
    home = os.environ.get(f"JAVA_HOME_{version}_X64") or os.environ["JAVA_HOME"]
    return Path(home) / ("bin/java.exe" if WINDOWS else "bin/java")


def wanted(lib):
    system = "windows" if WINDOWS else "linux"
    if lib.get("rules") and {"action": "allow", "os": {"name": system}} not in lib["rules"]:
        return False
    return not lib["name"].endswith(("windows-arm64", "windows-x86"))


def download(url):
    if not url.startswith("https://"):
        raise ValueError(url)
    for attempt in range(4):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": "LifetimeStatTracker (github.com/ThatMasonGuy/minecraft-limetime-stat-tracker)"})
            with urllib.request.urlopen(request, timeout=90) as response:
                return response.read()
        except OSError:
            if attempt == 3:
                raise
            time.sleep(2 ** attempt)


def fetch(path, url, digest, algorithm="sha1", cache=None):
    for source in [path, cache]:
        if source and source.is_file() and hashlib.new(algorithm, source.read_bytes()).hexdigest() == digest:
            if source != path:
                path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, path)
            return path
    data = download(url)
    if hashlib.new(algorithm, data).hexdigest() != digest:
        raise ValueError(f"Checksum mismatch for {url}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path


def maven(coord, base=MAVEN, digest=None):
    group, name, version = coord.split(":")
    key = f"{group.replace('.', '/')}/{name}/{version}/{name}-{version}.jar"
    path = WORK / "fabric" / key
    url = base.rstrip("/") + "/" + key
    if not digest:
        digest = download(url + ".sha1").decode().strip().split()[0]
    return fetch(path, url, digest)


def prepare_fabric(game):
    profile = fabric(game)
    loader = profile["loader_version"]
    api = profile["fabric_api_version"]
    home = WORK / "fabric" / game
    for side, kind in [("client", "profile"), ("server", "server")]:
        meta = json.loads(download(f"https://meta.fabricmc.net/v2/versions/loader/{game}/{loader}/{kind}/json"))
        libs = [str(maven(lib["name"], lib["url"], lib.get("sha1"))) for lib in meta["libraries"]]
        home.mkdir(parents=True, exist_ok=True)
        (home / f"{side}.json").write_text(json.dumps(dict(libs=libs, main=meta["mainClass"], loader=loader)))
    maven(f"net.fabricmc.fabric-api:fabric-api:{api}")


def forge_id(game, pin):
    separator = "" if game == "1.20.3" else "-"
    return f"{game}-forge{separator}{pin}"


def native_paths(base, game, pin, forge):
    label = forge_id(game, pin) if forge else f"neoforge-{pin}"
    meta = json.loads((base / f"versions/{label}/{label}.json").read_bytes())
    if (meta["inheritsFrom"], meta["id"]) != (game, label):
        raise ValueError(f"Wrong native installation for {label}")
    libs = base / "libraries"
    paths = [str(libs / lib["downloads"]["artifact"]["path"]) for lib in meta["libraries"]]
    replaced = {tuple(lib["name"].split(":")[:2]) for lib in meta["libraries"]}
    return meta, paths, replaced


def install(mc, nf, entry=None, compile_only=False):
    forge = entry is not None
    directory = WORK / ("forge" if forge else "installed") / mc
    directory.mkdir(parents=True, exist_ok=True)
    if forge:
        coord = f"{mc}-{nf}"
        label = forge_id(mc, nf)
        artifact = f"net/minecraftforge/forge/{coord}"
        url = f"https://maven.minecraftforge.net/{artifact}/forge-{coord}-installer.jar"
        algorithm = "sha1"
        meta = directory / f"versions/{mc}/{mc}.json"
        info = json.loads(fetch(meta, entry["url"], entry["sha1"]).read_bytes())
        if info["id"] != mc or info["type"] != "release":
            raise ValueError(f"Wrong game for {label}")
        client = info["downloads"]["client"]
        fetch(meta.with_suffix(".jar"), client["url"], client["sha1"],
              cache=WORK / "vanilla" / mc / f"{mc}-client.jar")
    else:
        label = f"neoforge-{nf}"
        artifact = f"net/neoforged/neoforge/{nf}"
        url = f"https://maven.neoforged.net/releases/{artifact}/{label}-installer.jar"
        algorithm = "sha256"
    digest = download(url + "." + algorithm).decode().split()[0]
    fetch(directory / "installer.jar", url, digest, algorithm)
    # Redirect the installer's launcher profile update to an isolated throwaway profile.
    profiles = directory / "launcher_profiles.json"
    if not profiles.exists():
        profiles.write_text('{"profiles":{}}')
    args = "win_args.txt" if WINDOWS else "unix_args.txt"
    outputs = {
        "Server": directory / f"libraries/{artifact}/{args}",
        "Client": directory / f"versions/{label}/{label}.json",
    }
    if forge and mc == "1.20.3":
        outputs["Server"] = directory / f"forge-{coord}-shim.jar"
    if compile_only:
        del outputs["Server"]
    for side, target in outputs.items():
        log = directory / (side + ".log")
        if target.exists() and log.exists() and "successfully" in log.read_bytes()[-500:].decode(errors="replace").lower():
            continue
        with log.open("wb") as out:
            subprocess.run([java_for(mc), "-XX:ActiveProcessorCount=4", "-Djava.awt.headless=true",
                            "-jar", "installer.jar", "--install" + side, "."], cwd=directory,
                           stdout=out, stderr=subprocess.STDOUT, timeout=600, check=True)
        if not target.exists():
            raise RuntimeError(f"Missing {target}. Check {log}")
    print(f"Installed {mc} with {label}", flush=True)


def prepare(games, loader="fabric", jobs=2, compile_only=False):
    manifest = json.loads(download("https://piston-meta.mojang.com/mc/game/version_manifest_v2.json"))
    catalog = {entry["id"]: entry for entry in manifest["versions"] if entry["type"] == "release"}
    missing = set(games) - catalog.keys()
    if missing:
        raise ValueError(f"Expected stable Minecraft releases, unknown or unstable games {sorted(missing)}")
    checked = set()
    for game in games:
        major = fabric(game)["java_version"]
        if major in checked:
            continue
        settings = subprocess.check_output([java_for(game), "-XshowSettings:properties", "-version"],
                                           stderr=subprocess.STDOUT, text=True)
        if f"java.specification.version = {major}" not in settings:
            raise ValueError(f"Set JAVA_HOME_{major}_X64 to JDK {major} for {game}")
        checked.add(major)
    if loader in ("forge", "neoforge"):
        def provision(game):
            install(game, games[game], catalog[game] if loader == "forge" else None, compile_only)
        with ThreadPoolExecutor(max_workers=jobs) as pool:
            list(pool.map(provision, games))
    downloads = {}
    for game in games:
        if loader == "fabric":
            prepare_fabric(game)
        entry = catalog[game]
        version = WORK / "vanilla" / game
        data = json.loads(fetch(version / "game.json", entry["url"], entry["sha1"]).read_bytes())
        if data["id"] != game or str(data["javaVersion"]["majorVersion"]) != fabric(game)["java_version"]:
            raise ValueError(f"Wrong game or JDK for {game}")
        for side in (["client"] if compile_only else ["client", "server"]):
            item = data["downloads"][side]
            downloads[version / f"{game}-{side}.jar"] = (item["url"], item["sha1"], LOOM / game / f"minecraft-{side}.jar")
        if not compile_only:
            index = data["assetIndex"]
            key = f"assets/indexes/{index['id']}.json"
            assets = json.loads(fetch(WORK / key, index["url"], index["sha1"], cache=LOOM / key).read_bytes())
            for obj in assets["objects"].values():
                digest = obj["hash"]
                suffix = digest[:2] + "/" + digest
                key = "assets/objects/" + suffix
                downloads[WORK / key] = ("https://resources.download.minecraft.net/" + suffix, digest, LOOM / key)
        for lib in data["libraries"]:
            if wanted(lib):
                item = lib["downloads"]["artifact"]
                downloads[WORK / "mc-libs" / item["path"]] = (item["url"], item["sha1"], None)
        print("Resolved", game, flush=True)
    with ThreadPoolExecutor(max_workers=8) as pool:
        list(pool.map(lambda p: fetch(p, *downloads[p][:2], cache=downloads[p][2]), downloads))
    print(f"Verified {len(downloads)} game files.", flush=True)


if __name__ == "__main__":
    import argparse
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("games", nargs="*")
    cli.add_argument("--neo", help="NeoForge profile to prepare")
    args = cli.parse_args()
    if args.neo:
        pins = json.loads((ROOT / "modules/neoforge/profiles.json").read_bytes())[args.neo]["runtimes"]
        prepare({g: pins[g] for g in args.games or pins}, "neoforge")
    elif args.games:
        prepare(args.games)
    else:
        cli.error("Choose a NeoForge profile or supply exact Fabric games")
