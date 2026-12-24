"""Offline checks for native profiles and the installed candidate workflow."""
import json
from pathlib import Path
import tempfile
import unittest

from check_candidates import assemble

import forge

import build
from matrix import batches, profile
from runtime import forge_id


class ForgeCandidates(unittest.TestCase):
    def test_candidate_matrix_builds_once_and_covers_each_game_once(self):
        builds, workers = build.candidate_jobs("forge", "", "both")
        self.assertEqual(len(builds), len({b["profile"] for b in builds}))
        self.assertTrue(builds)
        for row in builds:
            key = row["profile"]
            loader, pins, jar = profile(key)
            self.assertEqual(loader, "forge")
            self.assertTrue(jar.name.endswith("-candidate.jar"))
            self.assertTrue(row["folder"].endswith("/candidates"))
            self.assertEqual([int(w["batch"]) for w in workers if w["profile"] == key],
                             list(range(len(batches(pins)))))
            if key not in build.selectors():
                with self.assertRaises(ValueError):
                    profile(key, release=True)

    def test_only_complete_separate_batches_can_be_audited(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            pins = {str(i): "1" for i in range(5)}
            for i, games in enumerate(batches(pins)):
                folder = root / f"logs-forge-test-{i}"
                folder.mkdir()
                for game in games:
                    for side in ("client", "server"):
                        (folder / f"{game}-{side}.log").touch()
                (folder / f"report-{i}.json").touch()
            logs = assemble(root, root / "ok", "forge-test", pins)
            self.assertEqual(len(list(logs.iterdir())), 12)
            with self.assertRaisesRegex(ValueError, "extra batches"):
                assemble(root, root / "partial", "forge-test", {"0": "1"})
            (folder / "4-server.log").unlink()
            with self.assertRaisesRegex(ValueError, "Incomplete batch"):
                assemble(root, root / "missing", "forge-test", pins)

    def test_focused_and_invalid_selections(self):
        builds, workers = build.candidate_jobs("forge", "1.20.3", "client")
        self.assertEqual(len(builds), 1)
        self.assertEqual(workers, [dict(**builds[0], batch="", games="1.20.3")])
        key = builds[0]["profile"]
        for profiles, games in [("forge", "1.21.2"), ("forge", "1.20.5"),
                                ("forge", "1.20.3,1.20.3"), (key + "," + key, ""),
                                ("forge-unknown", ""), ("forge", "26.4-rc1")]:
            with self.assertRaises(ValueError):
                build.candidate_jobs(profiles, games, "both")

    def test_forge_installer_labels(self):
        self.assertEqual(forge_id("1.20.3", "49.0.2"), "1.20.3-forge49.0.2")
        self.assertEqual(forge_id("1.20.4", "49.2.13"), "1.20.4-forge-49.2.13")

    def test_coverage_matches_stable_catalog_except_documented_gaps(self):
        # Freeze the port baseline without requiring future loaders to
        # release together. A candidate can repeat an enabled group's pins.
        available = {p.stem for p in Path("gradle/version-profiles").glob("*.properties")
                     if p.stem.replace(".", "").isdigit() and (1, 20) <= tuple(map(int, p.stem.split("."))) <= (26, 4, 1)}
        games = {g for group in forge.groups().values() for g in group["runtimes"]}
        self.assertEqual(games & available, available - {"1.20.5", "1.21.2"})

    def test_candidate_can_recheck_a_published_range_without_double_promotion(self):
        group = forge.groups()["1.20-1.20.4"]
        earlier = dict(group, release=True, anchor="1.20.1", runtimes={"1.20.1": "47.4.32"})
        groups = {"1.20.1": earlier, "1.20-1.20.4": dict(group, release=False)}
        forge.validate(groups)
        groups["1.20-1.20.4"]["release"] = True
        with self.assertRaisesRegex(ValueError, "overlapping"):
            forge.validate(groups)

    def test_invalid_profiles_and_duplicate_keys(self):
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            json.loads('{"g": 1, "g": 2}', object_pairs_hook=forge.unique)
        label, group = next(iter(forge.groups().items()))
        for change in [dict(anchor="missing"), dict(publish=True), dict(release="true"), dict(java=25),
                       dict(runtimes={"1.20-rc1": "46.0.14"}, anchor="1.20-rc1")]:
            with self.assertRaises(ValueError):
                forge.validate({label: {**group, **change}})
        with self.assertRaises(ValueError):
            forge.validate({label: group, "other": group})

    def test_shared_forge_major_has_one_interval(self):
        self.assertEqual(forge.loader_range({"1.20.3": "49.0.2", "1.20.4": "49.2.13"}), "[49.0.2,50)")
