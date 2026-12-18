"""Independent checks on the contents and installed-game evidence for each release file."""

import hashlib
import io
import json
import re
import tomllib
import zipfile

from matrix import batches, profile
from runtime import fabric

MOD = "lifetime-stat-tracker"
NEO = "lifetime_stat_tracker"
PACKAGE = "tempeststudios.lifetimestattracker"
MIXIN = MOD + ".client.mixins.json"
MARKERS = {
    "client": ["LST_INPUT_JUMP", "Current World Handle: server:", "Lifetime Stats",
               "Requested stats (periodic)", "Server world identity received: lstworld",
               "Advancement earned: minecraft:story/mine_stone", "Delta-flush"],
    "server": ["LifetimeStatTracker identity: lstworld (lstworld)", "StatTest joined the game",
               "Sent world identity to StatTest: lstworld", "StatTest left the game"],
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def check_neo(archive, version, pins):
    old = {"1.20.2", "1.20.3", "1.20.4"}
    for legacy, path in [(True, "META-INF/mods.toml"), (False, "META-INF/neoforge.mods.toml")]:
        games = [game for game in pins if (game in old) == legacy]
        require(bool(games) == (path in archive.namelist()), "Wrong NeoForge metadata file")
        if not games:
            continue
        data = tomllib.loads(archive.read(path).decode())
        [mod] = data["mods"]
        require(mod["modId"] == NEO and mod["version"] == version and data["license"] == "LGPL-3.0-or-later"
                and data["mixins"] == [{"config": MIXIN}] and data["modLoader"] == "javafml"
                and data["loaderVersion"] == ("[1,3)" if legacy else "[3,)"), "Wrong NeoForge identity")
        deps = data["dependencies"][NEO]
        require(len(deps) == 2 and all(d["side"] == "BOTH" and d["type"] == "required"
                                      and (not legacy or d["mandatory"]) for d in deps), "Invalid dependencies")
        ranges = {d["modId"]: d["versionRange"] for d in deps}
        require(sorted(ranges["minecraft"].split(",")) == sorted(f"[{v}]" for v in games),
                "NeoForge game list drifted")
        intervals = []
        for game in games:
            pin = pins[game]
            line = pin.split(".")[:-1]
            line[-1] = str(int(line[-1]) + 1)
            end = ".".join(line)
            end = next((pins[g] for g in games if pins[g].startswith(end + ".0-")), end)
            intervals.append(f"[{pin},{end})")
        require(ranges["neoforge"] == ",".join(intervals), "Unexpected NeoForge loader range")


def check_fabric(archive, version, java, selector, games):
    data = json.loads(archive.read("fabric.mod.json"))
    require(data["id"] == MOD and data["version"] == version and data["environment"] == "*"
            and data["license"] == "LGPL-3.0-or-later"
            and data["entrypoints"] == {"client": [PACKAGE + ".LifetimeStatTrackerClient"],
                                        "server": [PACKAGE + ".LifetimeStatTracker"]}
            and data["mixins"] == [{"config": MIXIN, "environment": "client"}], "Wrong Fabric identity")
    predicates = ["=" + ("26.3-alpha.1" if v == "26.3-snapshot-1" else v) for v in games]
    require(data["depends"] == {"minecraft": predicates, "fabric-api": "*", "java": f">={java}",
                                "fabricloader": ">=" + fabric(selector)["loader_version"]},
            "Unexpected Fabric dependencies")


def check_jar(jar, loader, selector, pins, java, version):
    is_fabric = loader == "fabric"
    suffix = "_" + MOD if is_fabric else ""
    classes = ["LifetimeStatsManager", "ServerTracker", "ClientTracker",
               "mixin/ClientPacketListenerMixin", "mixin/ClientAdvancementsMixin"]
    classes.extend(["LifetimeStatTracker", "LifetimeStatTrackerClient"] if is_fabric else ["TrackerNeoForge"])
    with zipfile.ZipFile(io.BytesIO(jar)) as archive:
        names = archive.namelist()
        expected = {MIXIN, "LICENSE" + suffix, "LICENSE-GPL-3.0" + suffix, f"assets/{MOD}/icon.png"}
        expected.update(f"{PACKAGE.replace('.', '/')}/{c}.class" for c in classes)
        require(expected <= set(names) and len(set(names)) == len(names), "Incomplete or duplicate jar entries")
        banned = ["SmokeTest", "lstprobe", "lst_input", ".jar", ".log", "launcher_profiles.json"]
        banned.extend(["mods.toml", "TrackerNeoForge"] if is_fabric else ["fabric.mod.json"])
        require(not any(term in n for n in names for term in banned), "Test, nested or wrong-loader files")
        for path in names:
            if path.endswith(".class"):
                header = archive.read(path)[:8]
                require(header[:4] == b"\xca\xfe\xba\xbe" and int.from_bytes(header[6:], "big") == java + 44,
                        f"Wrong bytecode in {path}")
        mix = json.loads(archive.read(MIXIN))
        require(mix["required"] is True and mix["minVersion"] == "0.8" and mix["injectors"]["defaultRequire"] == 1
                and mix["package"] == PACKAGE + ".mixin" and mix["compatibilityLevel"] == f"JAVA_{java}"
                and mix["client"] == ["ClientPacketListenerMixin", "ClientAdvancementsMixin"]
                and not mix.get("mixins") and not mix.get("server"), "Wrong client mixins")
        if is_fabric:
            check_fabric(archive, version, java, selector, pins)
        else:
            check_neo(archive, version, pins)


def check_logs(folder, selector, loader, filename, digest, pins):
    logs = folder / "smoke-logs" / selector
    groups = {None: list(pins)} if (logs / "report.json").exists() else dict(enumerate(batches(pins)))
    paths = {i: logs / ("report.json" if i is None else f"report-{i}.json") for i in groups}
    require(set(logs.glob("report*.json")) == set(paths.values()), f"Incomplete or mixed reports for {selector}")
    for index, games in groups.items():
        report = json.loads(paths[index].read_bytes())
        rows = report.pop("checks")
        require(report == dict(profile=selector, loader=loader, file=filename, sha512=digest, release=True, batch=index)
                and [r["game"] for r in rows] == games, f"Wrong smoke coverage for {selector}")
        for row in rows:
            game = row["game"]
            runtime = fabric(game)
            require(row["passed"] is True and row["pin"] == pins[game] and row["java"] == int(runtime["java_version"])
                    and re.fullmatch("[a-f0-9]{128}", row["probe"])
                    and row.get("api") == (runtime["fabric_api_version"] if loader == "fabric" else None),
                    f"Runtime mismatch on {game}")
            for side, markers in MARKERS.items():
                raw = (logs / f"{game}-{side}.log").read_bytes()
                require(hashlib.sha512(raw).hexdigest() == row[side] and all(s.encode() in raw for s in markers),
                        f"Unverified {side} evidence on {game}")


def artifact(config, record, folder):
    selector = record["profile_id"]
    loader, pins, path = profile(selector, release=True)
    java = int(record["java_version"] if loader == "fabric" else record["java"])
    require(record["modrinth_game_versions"].split(",") == list(pins) and loader == record["loader"],
            "Release inputs changed")
    directory = folder / "release" / selector
    require(list(directory.glob("*.jar")) == [directory / path.name], f"Expected exactly {path.name}")
    jar = (directory / path.name).read_bytes()
    digest = hashlib.sha512(jar).hexdigest()
    check_jar(jar, loader, selector, pins, java, config["mod_version"])
    check_logs(folder, selector, loader, path.name, digest, pins)
    return path.name, digest, jar
