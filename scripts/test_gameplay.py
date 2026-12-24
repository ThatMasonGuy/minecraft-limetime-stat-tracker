"""Exercise client argument inheritance without downloading or launching a game."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import gameplay


SHADOW = "-XX:StackShadowPages=32"


class ClientArguments(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.enterContext(patch.object(gameplay, "WORK", self.root))
        self.enterContext(patch.object(gameplay, "probe"))

    def metadata(self, path, **values):
        file = self.root / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(json.dumps(values))

    def command(self, game, loader=None, *, vanilla=(), neo=(), side="client"):
        self.metadata(f"vanilla/{game}/game.json", mainClass="vanilla.Main", libraries=[],
                      arguments={"jvm": vanilla}, assetIndex={"id": "assets"})
        mixin = "mixin-test.jar"
        if loader == "fabric":
            config = gameplay.fabric(game)
            self.metadata(f"fabric/{game}/client.json", loader=config["loader_version"], main="fabric.Main",
                          libs=[str(self.root / "fabric/org/example/mixin/1" / mixin)])
            api = config["fabric_api_version"]
            file = self.root / f"fabric/net/fabricmc/fabric-api/fabric-api/{api}/fabric-api-{api}.jar"
            file.parent.mkdir(parents=True, exist_ok=True)
            file.touch()
            (self.root / "mods").mkdir(exist_ok=True)
        elif loader:
            forge = loader.startswith("forge-")
            base = "forge" if forge else "installed"
            label = f"{game}-{loader}" if forge else f"neoforge-{loader}"
            self.metadata(f"{base}/{game}/versions/{label}/{label}.json", id=label, inheritsFrom=game,
                          mainClass="neo.Main", arguments={"jvm": list(neo), "game": []},
                          libraries=[{"name": "org.example:mixin:1", "downloads": {"artifact": {"path": mixin}}}])
        return gameplay.command(self.root, game, side, loader, 25565)

    def test_all_loaders_and_stock_inherit_mojang_client_stack_setting(self):
        for loader in (None, "fabric", "26.3.0.119", "forge-66.1.13"):
            with self.subTest(loader=loader):
                args = self.command("26.3", loader, vanilla=[SHADOW, "-cp", "${classpath}"])
                self.assertEqual(args.count(SHADOW), 1)
                self.assertLess(args.index(SHADOW), args.index("-cp"))
                self.assertEqual(args.count("-cp"), 1)

    def test_stack_override_is_client_only_and_manifest_driven(self):
        conditional = {"rules": [{"action": "allow", "os": {"arch": "x86"}}], "value": [SHADOW]}
        self.assertNotIn(SHADOW, self.command("26.2", vanilla=[conditional]))
        self.assertNotIn(SHADOW, self.command("26.3", vanilla=[SHADOW], side="server"))
        other = "-XX:StackShadowPages=40"
        self.assertIn(other, self.command("26.4", vanilla=[other]))

    def test_reject_malformed_stack_setting(self):
        with self.assertRaisesRegex(ValueError, "StackShadowPages"):
            self.command("26.3", vanilla=["-XX:StackShadowPages=32 -Dother=true"])

    def test_neoforge_cannot_silently_change_the_required_setting(self):
        args = self.command("26.3", "26.3.0.119", vanilla=[SHADOW], neo=[SHADOW, "-Dtest=true"])
        self.assertEqual(args.count(SHADOW), 1)
        self.assertIn("-Dtest=true", args)
        with self.assertRaisesRegex(ValueError, "StackShadowPages"):
            self.command("26.3", "26.3.0.119", vanilla=[SHADOW], neo=["-XX:StackShadowPages=8"])
