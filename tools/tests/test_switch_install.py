"""Run with python3 -m unittest tools.tests.test_switch_install from the repo root."""

import json
import struct
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from tools.switch.check_install import PACK_TABLE, check


class InstallTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.runtime = self.root / "baseoq4"
        self.retail = self.root / "q4base"
        self.runtime.mkdir()
        self.retail.mkdir()
        self.manifest = self.runtime / "mod.json"
        template = Path(__file__).resolve().parents[2] / "content/baseoq4/mod.json.in"
        self.manifest.write_text(template.read_text(encoding="utf-8").replace(
            "@OPENQ4_VERSION_BASE@", "1.2.0"), encoding="utf-8")
        # Only the NRO header and optional version metadata are used by the checker.
        self.nro = self.root / "openQ4.nro"
        asset = bytearray(56 + 0x3070)
        asset[:4] = b"ASET"
        struct.pack_into("<QQ", asset, 0x18, 56, 0x3070)
        asset[56 + 0x3060:56 + 0x3065] = b"1.2.0"
        self.nro.write_bytes(bytes(16) + struct.pack("<4sIII", b"NRO0", 0, 32, 0) + asset)
        for pack in json.loads(PACK_TABLE.read_text(encoding="utf-8"))["packs"]:
            with ZipFile(self.runtime / pack["name"], "w") as archive:
                for name in pack.get("required_files") or ["stub"]:
                    archive.writestr(name, b"example")
        for i in range(1, 23):
            with ZipFile(self.retail / f"pak{i:03}.pk4", "w") as archive:
                archive.writestr("file", b"test content")
        self.voice = self.retail / "zpak_russian.pk4"
        with ZipFile(self.voice, "w") as archive:
            archive.writestr("sound/vo_russian/test.ogg", b"stub")

    def test_base_game_needs_no_updates_or_config(self):
        self.assertEqual(check(self.root, full=True), ([], []))

    def test_missing_manifest_with_all_packs_installed(self):
        self.manifest.unlink()
        errors, _ = check(self.root)
        self.assertEqual(len(errors), 1)
        self.assertIn("baseoq4/mod.json", errors[0])
        self.assertFalse(self.manifest.exists())

    def test_bad_manifest_or_newer_minimum_version(self):
        original = json.loads(self.manifest.read_text(encoding="utf-8"))
        for value in ("1.10.0", "@OPENQ4_VERSION_BASE@", "", None):
            data = dict(original, requiredopenQ4Version=value)
            self.manifest.write_text(json.dumps(data), encoding="utf-8")
            self.assertIn("mod.json", check(self.root)[0][0])
        self.manifest.write_text("{", encoding="utf-8")
        self.assertIn("mod.json", check(self.root)[0][0])

    def test_missing_and_misplaced_packs(self):
        (self.retail / "pak022.pk4").rename(self.runtime / "pak022.pk4")
        (self.runtime / "pak0.pk4").unlink()
        errors, _ = check(self.root)
        self.assertIn("Missing q4base/pak022.pk4", errors)
        self.assertIn("Missing baseoq4/pak0.pk4", errors)
        self.assertIn("baseoq4/pak022.pk4 belongs in q4base/", errors)

    def test_patch_alone_warns_about_missing_speech(self):
        self.voice.rename(self.retail / "zpak_russian_01.pk4")
        errors, warnings = check(self.root)
        self.assertFalse(errors)
        self.assertIn("dialogue", warnings[0])

    def test_bad_nro_and_truncated_pack(self):
        self.nro.write_bytes(b"short")
        (self.runtime / "pak1.pk4").write_bytes(b"broken")
        errors, _ = check(self.root)
        self.assertTrue(any("openQ4.nro" in error for error in errors))
        self.assertTrue(any("pak1.pk4" in error for error in errors))

    def test_full_check_reads_the_actual_contents(self):
        pack = self.retail / "pak001.pk4"
        pack.write_bytes(pack.read_bytes().replace(b"test content", b"lost content"))
        self.assertFalse(check(self.root)[0])
        self.assertIn("pak001.pk4", check(self.root, full=True)[0][0])


if __name__ == "__main__":
    unittest.main()
