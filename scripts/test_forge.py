"""Offline checks for native profiles and the installed candidate workflow."""
import json
import unittest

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
        available = {game for selector in build.selectors(True)
                     if profile(selector)[0] == "fabric" for game in profile(selector)[1]}
        games = [g for group in forge.groups().values() for g in group["runtimes"]]
        self.assertEqual(set(games), available - {"1.20.5", "1.21.2"})
        self.assertEqual(len(games), len(set(games)))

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
