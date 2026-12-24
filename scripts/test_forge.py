"""Offline checks for native profiles and the installed candidate workflow."""
import unittest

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
