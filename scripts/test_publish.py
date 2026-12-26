"""Run with python -B -m unittest discover -s scripts. No live stores or Gradle needed."""

import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import evidence
import publish
from runtime import fabric

CONFIG = publish.properties("gradle.properties")
FAB = CONFIG["supported_minecraft_version_profiles"].split(",")[0]
NEO = "neoforge-1.20.2-1.20.4"
FORGE = "forge-1.20-1.20.4"
GAMES = ["1.20.2", "1.20.3", "1.20.4"]
IDS = {name: i + 1 for i, name in enumerate([*GAMES, "Fabric", "NeoForge", "Forge", "Client", "Server"])}
HASH = hashlib.sha512(b"jar").hexdigest()


def sample(loader):
    return {"loader": loader, "profile_id": {"fabric": FAB, "neoforge": NEO, "forge": FORGE}[loader],
            "modrinth_game_versions": ",".join(GAMES)}


def make_plan(loader):
    with patch.object(publish, "artifact", return_value=(loader + ".jar", HASH, b"jar")):
        return publish.plan(CONFIG, sample(loader), Path("build"), "release", "listed")[0]


class ReleaseTests(unittest.TestCase):
    def test_supported_records(self):
        import build
        import matrix
        records = json.loads(Path("gradle/smoke-tests.json").read_bytes())["profiles"]
        selected = publish.profiles(CONFIG, "")
        self.assertEqual(set(selected), set(build.selectors()))
        claimed = set()
        for pid, config in selected.items():
            loader, games, _ = matrix.profile(pid, release=True)
            record = records[pid]
            self.assertRegex(record["sha512"], "^[0-9a-f]{128}$")
            self.assertEqual(list(games), config["modrinth_game_versions"].split(","))
            self.assertEqual(list(games), list(record["game_versions"]))
            for game, status in record["game_versions"].items():
                self.assertEqual(status["status"], "pass")
                self.assertNotIn((loader, game), claimed)
                claimed.add((loader, game))

    def test_selection(self):
        current = publish.profiles(CONFIG, "")
        self.assertEqual(set(publish.profiles(CONFIG, "fabric")),
                         set(CONFIG["supported_minecraft_version_profiles"].split(",")))
        if NEO in current:
            self.assertEqual(list(publish.profiles(CONFIG, f"{FAB}, {NEO}")), [FAB, NEO])
            self.assertEqual(set(publish.profiles(CONFIG, "neoforge")),
                             {pid for pid, row in current.items() if row["loader"] == "neoforge"})
        for bad in ["unknown", FAB + ",", FAB + "," + FAB, "fabric," + NEO, "neoforge-unknown"]:
            with self.assertRaises(ValueError):
                publish.profiles(CONFIG, bad)
        with self.assertRaises(ValueError):
            publish.profiles(dict(CONFIG, candidate_minecraft_version_profiles=FAB), FAB)

    def test_modrinth_lengths_for_all_supported_files(self):
        for pid, profile in publish.profiles(CONFIG, "").items():
            with self.subTest(pid=pid), patch.object(publish, "artifact", return_value=("file.jar", HASH, b"jar")):
                data = publish.plan(CONFIG, profile, Path("build"), "release", "listed")[0]["metadata"]
                self.assertLessEqual(len(data["name"]), 64)
                self.assertLessEqual(len(data["version_number"]), 32)
                self.assertIn(pid.removeprefix(profile["loader"] + "-"), data["name"])
                self.assertIn(publish.LOADERS[profile["loader"]], data["name"])

    def test_modrinth_title_and_number_boundaries(self):
        profile = dict(sample("fabric"), profile_id="1.20-1.20.4")
        title, number = publish.version_fields("2.9.0", profile)
        self.assertEqual(title, "Lifetime Stat Tracker 2.9.0 for Minecraft 1.20-1.20.4 (Fabric)")
        self.assertEqual(number, "2.9.0+fabric-mc1.20-1.20.4")
        title, _ = publish.version_fields("2.9.100", profile)
        self.assertEqual(len(title), 64)
        title, _ = publish.version_fields("2.9.1000", profile)
        self.assertEqual(title, "Lifetime Stat Tracker 2.9.1000 for 1.20-1.20.4 (Fabric)")
        _, number = publish.version_fields("2.9.0" + "0" * 6, profile)
        self.assertEqual(len(number), 32)
        with self.assertRaisesRegex(ValueError, "version number"):
            publish.version_fields("2.9.0" + "0" * 7, profile)

    @patch.object(publish, "preflight")
    def test_preflight_checks_every_version_before_contacting_stores(self, catalogs):
        # The first selector fits. A later number is too long, so no file should proceed.
        config = dict(CONFIG, mod_version="2.9.00000")
        with patch.object(publish, "properties", return_value=config), \
                patch.object(publish, "profiles", return_value={"short": sample("fabric"),
                            "long": dict(sample("neoforge"), profile_id="neoforge-1.20.5-26.4.1")}), \
                patch.dict(os.environ, RELEASE_PROFILES="", DESTINATION="both", MODRINTH_RUN_ID="",
                           VERSION_TYPE="release", REQUESTED_STATUS="listed"), \
                patch("sys.argv", ["publish.py", "preflight"]):
            with self.assertRaisesRegex(ValueError, "version number"):
                publish.main()
        catalogs.assert_not_called()

    def test_forge_requires_promotion_and_preserves_gaps(self):
        groups = publish.forge.groups()
        pending = {k: dict(v, release=False) for k, v in groups.items()}
        with patch("publish.forge.groups", return_value=pending):
            for key in ("forge", FORGE, "forge-unknown"):
                with self.assertRaises(ValueError):
                    publish.profiles(CONFIG, key)
        enabled = {k: dict(v, release=True) for k, v in groups.items()}
        with patch("publish.forge.groups", return_value=enabled):
            selected = publish.profiles(CONFIG, "forge")
            self.assertEqual(list(selected), ["forge-" + k for k in groups])
            for key, group in selected.items():
                with patch("publish.artifact", return_value=("tracker.jar", HASH, b"jar")):
                    plan, _ = publish.plan(CONFIG, group, Path("build"), "release", "listed")
                data = plan["metadata"]
                self.assertEqual(data["loaders"], ["forge"])
                self.assertEqual(data["version_number"], CONFIG["mod_version"] + "+forge-mc" + group["range"])
                self.assertEqual(data["game_versions"], list(group["runtimes"]))
                self.assertTrue({"1.20.5", "1.21.2"}.isdisjoint(data["game_versions"]))
                self.assertEqual(data["dependencies"], [])
                self.assertNotIn("forge-", data["name"])

    def test_catalog(self):
        items = [dict(name=k, id=str(v), gameVersionTypeID=40) for k, v in IDS.items()]
        items.append(dict(name=GAMES[0], id=234, gameVersionTypeID=615))
        self.assertEqual(publish.curseforge_ids(items, GAMES, publish.LOADERS), IDS)
        for invalid in [items[1:], items + [items[0]], [dict(items[0], id=items[1]["id"]), *items[1:]]]:
            with self.assertRaises(ValueError):
                publish.curseforge_ids(invalid, GAMES, publish.LOADERS)

    def test_release_profiles_reject_prereleases(self):
        config = dict(CONFIG, supported_minecraft_version_profiles=FAB)
        profile = fabric(FAB)
        for label in ("26.5-snapshot-1", "26.5-pre-1", "26.5-rc-1"):
            games = profile["modrinth_game_versions"] + "," + label
            with self.subTest(label=label), patch("publish.properties", return_value=dict(
                    profile, modrinth_game_versions=games)):
                with self.assertRaisesRegex(ValueError, "stable Minecraft"):
                    publish.profiles(config, "")

    @patch("runtime.install")
    @patch("runtime.download")
    def test_require_mojang_release_before_install(self, download, install):
        import runtime
        download.return_value = json.dumps({"versions": [{"id": "26.5", "type": "snapshot"}]})
        for loader in publish.LOADERS:
            with self.assertRaisesRegex(ValueError, "stable Minecraft"):
                runtime.prepare({"26.5": "pin"}, loader)
        install.assert_not_called()

    @patch("publish.request")
    def test_modrinth_requires_stable_game_labels(self, request):
        request.return_value = [dict(version=game, version_type="release") for game in GAMES]
        request.return_value[-1]["version_type"] = "snapshot"
        with self.assertRaisesRegex(ValueError, "Missing stable Modrinth games"):
            publish.preflight({FAB: sample("fabric")}, ["modrinth", "curseforge"])
        request.assert_called_once_with("modrinth", "/v2/tag/game_version", public=True)

    def test_stores_and_multipart(self):
        for loader in publish.LOADERS:
            row = make_plan(loader)
            data = row["metadata"]
            self.assertEqual(data["project_id"], "rJCvFZKh")
            self.assertIn(loader, data["version_number"])
            self.assertEqual(data["loaders"], [loader])
            self.assertEqual(data["game_versions"], GAMES)
            cf = publish.curseforge_metadata(data, IDS, CONFIG["curseforge_fabric_api_project_id"], row["profile_id"])
            self.assertEqual(cf["gameVersions"], [IDS[k] for k in [*GAMES, publish.LOADERS[loader], "Client", "Server"]])
            self.assertEqual(cf["changelog"], data["changelog"])
            if loader == "fabric":
                self.assertEqual(data["dependencies"], [dict(project_id="P7dR8mSH", dependency_type="required")])
                self.assertEqual(cf["relations"]["projects"], [dict(projectID=306612, slug="fabric-api",
                                                                   type="requiredDependency")])
            else:
                self.assertEqual(data["dependencies"], [])
                self.assertNotIn("relations", cf)
            content, body = publish.multipart("metadata", cf, row["file"], b"bytes")
            self.assertIn("multipart/form-data", content)
            self.assertIn(b'name="metadata"', body)
            self.assertIn(b"\r\nbytes\r\n", body)

    @patch("publish.request")
    def test_dry_run(self, request):
        jars = []
        for loader in publish.LOADERS:
            row = make_plan(loader)
            jars.append((row["profile_id"], row["metadata"], row["file"], b"jar"))
        with tempfile.TemporaryDirectory() as temp, contextlib.chdir(temp):
            publish.deliver(CONFIG, jars, ["modrinth", "curseforge"], IDS, False)
            outputs = list(Path("release-report").glob("*.json"))
            self.assertEqual(len(outputs), 2 * len(publish.LOADERS))
            for file in outputs:
                data = json.loads(file.read_bytes())
                self.assertEqual(data["sha512"], HASH)
                self.assertIn(data["file"], ["neoforge.jar", "fabric.jar", "forge.jar"])
                if file.name.startswith("curseforge"):
                    self.assertEqual(data["game_labels"], {game: IDS[game] for game in GAMES})
                    self.assertEqual(data["path"], "/api/projects/1866989/upload-file")
        request.assert_not_called()

    @patch("publish.request")
    @patch("publish.validated")
    @patch("sys.argv", ["publish.py", "publish"])
    def test_upload_requires_explicit_manual_main_dispatch(self, validated, request):
        env = dict(RELEASE_PROFILES="", DESTINATION="both", MODRINTH_RUN_ID="", REQUESTED_STATUS="listed",
                   VERSION_TYPE="release", DRY_RUN="false", GITHUB_REF="refs/heads/main",
                   GITHUB_EVENT_NAME="workflow_dispatch")
        for key, value in [("DRY_RUN", "true"), ("DRY_RUN", ""), ("GITHUB_REF", "refs/heads/other"),
                           ("GITHUB_EVENT_NAME", "push")]:
            with self.subTest(key=key, value=value), patch.dict(os.environ, {**env, key: value}):
                with self.assertRaisesRegex(ValueError, "manual dispatch on main"):
                    publish.main()
        validated.assert_not_called()
        request.assert_not_called()

    @patch("publish.request")
    @patch("publish.token", return_value="offline")
    @patch.dict(os.environ, GITHUB_STEP_SUMMARY="")
    def test_full_two_store_delivery_offline(self, token, request):
        # Include native candidates only in this mocked publishing simulation.
        groups = {k: dict(v, release=True) for k, v in publish.forge.groups().items()}
        self.enterContext(patch("publish.forge.groups", return_value=groups))
        jars = []
        labels = {"Client", "Server", *publish.LOADERS.values()}
        for pid, profile in publish.profiles(CONFIG, "").items():
            jar = f"tested bytes for {pid}".encode()
            with patch("publish.artifact", return_value=(pid + ".jar", hashlib.sha512(jar).hexdigest(), jar)):
                plan, _ = publish.plan(CONFIG, profile, Path("build"), "release", "listed")
            jars.append((pid, plan["metadata"], plan["file"], jar))
            labels.update(plan["metadata"]["game_versions"])
        ids = {label: i for i, label in enumerate(sorted(labels), 1)}
        request.side_effect = [[], *({"id": n + 1} for n in range(2 * len(jars)))]
        with tempfile.TemporaryDirectory() as temp, contextlib.chdir(temp), contextlib.redirect_stdout(io.StringIO()):
            publish.deliver(CONFIG, jars, ["modrinth", "curseforge"], ids, True)
            receipts = Path("release-report/uploaded.txt").read_text().splitlines()
        preflight, *posts = request.call_args_list
        self.assertEqual(preflight.args, ("modrinth", "/v2/project/rJCvFZKh/version"))
        self.assertEqual(len(posts), 2 * len(jars))
        self.assertEqual(len(receipts), len(posts))
        for i, (pid, _, filename, jar) in enumerate(jars):
            for j, store in enumerate(("modrinth", "curseforge")):
                post = posts[2 * i + j]
                self.assertEqual(post.args[0], store)
                self.assertIn(f'filename="{filename}"'.encode(), post.args[3])
                self.assertIn(b"\r\n" + jar + b"\r\n", post.args[3])
                self.assertIn(f"Published {store} {pid} ID {2 * i + j + 1}", receipts)

    @patch("publish.request")
    def test_prevalidate_everything(self, request):
        with tempfile.TemporaryDirectory() as temp, contextlib.chdir(temp):
            jars = [(FAB, dict(loaders=["fabric"], game_versions=["unknown"]), "x.jar", b"data")]
            with self.assertRaises(KeyError):
                publish.deliver(CONFIG, jars, ["modrinth", "curseforge"], IDS, True)
        request.assert_not_called()

    def test_changed_plan_and_missing_upload(self):
        selection = {FAB: sample("fabric"), NEO: sample("neoforge")}
        with tempfile.TemporaryDirectory() as temp, patch.object(publish, "artifact", return_value=("a.jar", HASH, b"jar")):
            root = Path(temp)
            for key, rec in selection.items():
                plan, _ = publish.plan(CONFIG, rec, root, "release", "listed")
                path = root / f"validated-{key}/modrinth/upload-plan.json"
                path.parent.mkdir(parents=True)
                path.write_text(json.dumps([plan]))
            self.assertEqual(len(publish.validated(CONFIG, selection, root, "release", "listed")), 2)
            plan["metadata"]["loaders"] = ["fabric"]
            path.write_text(json.dumps([plan]))
            with self.assertRaises(ValueError):
                publish.validated(CONFIG, selection, root, "release", "listed")
            path.unlink()
            with self.assertRaises(FileNotFoundError):
                publish.validated(CONFIG, selection, root, "release", "listed")

    @patch("publish.request")
    def test_missing_curseforge_only(self, request):
        row = make_plan("neoforge")
        listed = dict(row["metadata"], id="example", status="listed",
                      files=[dict(primary=True, filename=row["file"], hashes={"sha512": HASH})])
        jars = [(NEO, row["metadata"], row["file"], b"jar")]
        request.return_value = [listed]
        publish.check_listed(CONFIG, jars)
        request.assert_called_once_with("modrinth", "/v2/project/rJCvFZKh/version", public=True)
        listed["files"][0]["hashes"]["sha512"] = "wrong"
        with self.assertRaises(ValueError):
            publish.check_listed(CONFIG, jars)
        with tempfile.TemporaryDirectory() as temp, contextlib.chdir(temp):
            publish.deliver(CONFIG, jars, ["curseforge"], IDS, False)
            self.assertEqual([p.name for p in Path("release-report").iterdir()], [f"curseforge-{NEO}.json"])

    @patch.dict(os.environ, GITHUB_REPOSITORY="org/project")
    @patch("publish.subprocess.check_output")
    def test_recovery_provenance(self, command):
        run = dict(path=".github/workflows/modrinth-publish.yml", event="workflow_dispatch", head_branch="main",
                   head_repository={"full_name": "org/project"}, status="completed", conclusion="failure", head_sha="abc")
        jobs = dict(jobs=[dict(name=f"validate ({NEO})", conclusion="success")])
        for selected, changes, passed in [([NEO], "", True), ([NEO, FAB], "", False), ([NEO], "src/Code.java", False)]:
            command.side_effect = [json.dumps(run), changes, json.dumps(jobs)]
            if passed:
                publish.check_source("12", selected)
            else:
                with self.assertRaises(ValueError):
                    publish.check_source("12", selected)

    def test_incomplete_or_tampered_gameplay(self):
        game = GAMES[0]
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            folder = root / "smoke-logs" / NEO
            folder.mkdir(parents=True)
            pins = {game: "20.2.93"}
            row = dict(game=game, java=int(fabric(game)["java_version"]), passed=True, pin=pins[game], probe=HASH)
            for side, markers in evidence.MARKERS.items():
                raw = "\n".join(markers).encode()
                (folder / f"{game}-{side}.log").write_bytes(raw)
                row[side] = hashlib.sha512(raw).hexdigest()
            report = dict(checks=[row], profile=NEO, loader="neoforge", file="a.jar", sha512=HASH, release=True, batch=0)
            def check():
                evidence.check_logs(root, NEO, "neoforge", "a.jar", HASH, pins)
            with self.assertRaises(ValueError):
                check()
            path = folder / "report-0.json"
            path.write_text(json.dumps(report))
            check()
            for key, value in [("release", False), ("sha512", "bad"), ("checks", [])]:
                path.write_text(json.dumps(dict(report, **{key: value})))
                with self.assertRaises(ValueError):
                    check()
            path.write_text(json.dumps(report))
            (folder / f"{game}-client.log").write_text("edited")
            with self.assertRaises(ValueError):
                check()
