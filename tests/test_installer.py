"""Integrasjonstester for Tinykin-pakken, kun med syntetiske spillmapper."""
from pathlib import Path
import json
import shutil
import sys
import tempfile
import unittest

PROJECT = Path(__file__).resolve().parents[1]
SHARED = PROJECT / "installer/shared"
if not SHARED.is_dir():
    SHARED = PROJECT.parent / "spill-pa-norsk-installer"
BUNDLE = PROJECT / "installer" / "bundle"
sys.path.insert(0, str(SHARED))

import core


@unittest.skipUnless((BUNDLE / "game.json").is_file(), "Tinykin-pakken er ikke bygd ennå")
class TinykinInstallerTests(unittest.TestCase):
    def setUp(self):
        # All writes, including corrupt test payloads, stay outside the actual bundle.
        self.tmp = tempfile.TemporaryDirectory(prefix="tinykin-installer-")
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.bundle = self.root / "bundle"
        self.bundle.mkdir()
        shutil.copy2(BUNDLE / "game.json", self.bundle / "game.json")
        catalog = json.loads((self.bundle / "game.json").read_text(encoding="utf-8"))
        self.assertEqual(catalog["id"], "tinykin")
        self.assertNotIn("variants", catalog, "Oppdater testene dersom Tinykin får flere utgaver")
        # The shipped payload is read-only. A local copy permits corruption tests.
        payload_dir = catalog.get("payload_dir", "payload")
        shutil.copytree(BUNDLE / payload_dir, self.bundle / payload_dir)
        self.game = self.root / "synthetic-game"
        self.game.mkdir()
        (self.game / catalog["executable"]).write_bytes(b"synthetic executable")
        # Substitute synthetic checksums. No original game assets are needed.
        for name in catalog["game_checks"]:
            path = self.game / name
            path.parent.mkdir(parents=True, exist_ok=True)
            content = ("synthetic:" + name).encode()
            path.write_bytes(content)
            catalog["game_checks"][name] = core.digest(content)
        (self.bundle / "game.json").write_text(json.dumps(catalog), encoding="utf-8")
        self.engine = core.Installer(self.bundle, running=lambda _: False)
        self.catalog = catalog

    def snapshot(self):
        return {str(p.relative_to(self.game)): p.read_bytes()
                for p in self.game.rglob("*") if p.is_file()}

    def test_install_reinstall_uninstall_preserves_unrelated_files(self):
        other = self.game / "BepInEx/plugins/OtherMod/example.txt"
        other.parent.mkdir(parents=True)
        other.write_bytes(b"other mod")
        save = self.game / "saves/slot1.dat"
        save.parent.mkdir()
        save.write_bytes(b"save")
        before = self.snapshot()
        self.engine.install(self.game)
        owned = [n for n, meta in self.catalog["files"].items() if meta["kind"] == "translation"]
        self.assertTrue(owned)
        for name, meta in self.catalog["files"].items():
            self.assertEqual(core.digest((self.game / name).read_bytes()), meta["sha256"])
        receipt = self.game / self.engine.state_name
        self.assertEqual(set(json.loads(receipt.read_text())["owned"]), set(owned))
        installed = self.snapshot()
        self.engine.install(self.game)
        self.assertEqual(installed, self.snapshot())
        self.engine.uninstall(self.game)
        for name in owned:
            self.assertFalse((self.game / name).exists())
        self.assertFalse(receipt.exists())
        for name, content in before.items():
            self.assertEqual((self.game / name).read_bytes(), content)
        for name, meta in self.catalog["files"].items():
            if meta["kind"] == "loader":
                self.assertEqual(core.digest((self.game / name).read_bytes()), meta["sha256"])

    def test_wrong_game_checksum_refused_without_changes(self):
        name = next(iter(self.catalog["game_checks"]))
        (self.game / name).write_bytes(b"wrong build")
        before = self.snapshot()
        with self.assertRaisesRegex(core.InstallError, "stemmer ikke"):
            self.engine.install(self.game)
        self.assertEqual(before, self.snapshot())

    def test_corrupt_payload_refused_without_changes(self):
        name = next(n for n, meta in self.catalog["files"].items() if meta["kind"] == "translation")
        payload_dir = self.catalog.get("payload_dir", "payload")
        (self.bundle / payload_dir / name).write_bytes(b"corrupt")
        before = self.snapshot()
        with self.assertRaisesRegex(core.InstallError, "skadet"):
            self.engine.install(self.game)
        self.assertEqual(before, self.snapshot())

    def test_edited_translation_preserved(self):
        self.engine.install(self.game)
        name = next(n for n, meta in self.catalog["files"].items() if meta["kind"] == "translation")
        (self.game / name).write_bytes(b"user edit")
        before = self.snapshot()
        for action in (self.engine.install, self.engine.uninstall):
            with self.subTest(action=action.__name__):
                with self.assertRaises(core.InstallError):
                    action(self.game)
                self.assertEqual(before, self.snapshot())


if __name__ == "__main__":
    unittest.main()
