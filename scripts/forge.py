"""Read Forge groups without accepting duplicate pins or accidental loader fallbacks."""
import json
import re

from runtime import ROOT, fabric


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate Forge key")
    return result


def groups():
    data = json.loads((ROOT / "modules/forge/profiles.json").read_bytes(), object_pairs_hook=unique)
    validate(data)
    return data


def validate(data):
    # An unpublished extension may retest the whole enabled range.
    seen = {True: set(), False: set()}
    for label, group in data.items():
        if set(group) != {"anchor", "java", "release", "pack", "runtimes"} or type(group["release"]) is not bool:
            raise ValueError(f"Invalid Forge keys or release flag for {label}")
        pins = group["runtimes"]
        covered = seen[group["release"]]
        if not pins or group["anchor"] not in pins or covered.intersection(pins):
            raise ValueError(f"Missing Forge anchor or overlapping games for {label}")
        covered.update(pins)
        games = list(pins)
        if (any(not re.fullmatch(r"[0-9]+(?:\.[0-9]+){1,2}", g) for g in games)
                or any(not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", pin) for pin in pins.values())):
            raise ValueError(f"Invalid Forge runtime in {label}")
        for values in [games, list(pins.values())]:
            if values != sorted(values, key=lambda s: tuple(map(int, s.split(".")))):
                raise ValueError(f"Unordered games or pins for {label}")
        if label != (games[0] if len(games) == 1 else games[0] + "-" + games[-1]):
            raise ValueError(f"Wrong Forge selector endpoints for {label}")
        if len({fabric(g)["java_version"] == "17" for g in games}) != 1:
            raise ValueError("SRG and named runtimes need separate jars")
        floor = int(pins[games[0]].split(".")[0])
        if group["java"] != (17 if floor <= 50 else 21):
            raise ValueError(f"Incompatible Forge Mixin bytecode for {label}")
        low, high = group["pack"]
        if type(low) is not int or type(high) is not int or not 0 < low <= high:
            raise ValueError(f"Invalid resource formats for {label}")


def loader_range(pins):
    floors = {}
    for pin in pins.values():
        major = int(pin.split(".")[0])
        floors.setdefault(major, pin)
    return ",".join(f"[{pin},{major + 1})" for major, pin in floors.items())
