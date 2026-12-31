"""Run with python3 -m unittest tools.tests.test_switch_russian from the repo root."""

import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from tools.switch.prepare_russian import convert


# Header stub only. These tests use no game content or recorded audio.
HEADER = b"OggS\x00\x02" + bytes(20) + b"\x01\x1e\x01vorbis" + bytes(23)
VOICE = "sound/vo_english/test.ogg"
STRING = '{\n"#str_123" "Проверка"\n}'


class RussianPackTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.text = root / "text.pk4"
        self.voices = root / "voices.pk4"
        self.output = root / "zpak_russian.pk4"
        self.tables()
        self.audio({VOICE: HEADER})

    def tables(self, text=STRING, encoding="cp1251"):
        with ZipFile(self.text, "w") as archive:
            for kind in ("code", "guis", "maps", "lips"):
                archive.writestr(f"strings/english_{kind}.lang", text.encode(encoding))

    def audio(self, clips):
        with ZipFile(self.voices, "w") as archive:
            for name, data in clips.items():
                archive.writestr(name, data)

    def test_tables_voices_and_reproducibility(self):
        results = []
        for encoding in ("cp1251", "utf-8", "utf-8-sig"):
            self.tables(encoding=encoding)
            self.audio({VOICE.upper(): HEADER, "sound/other.ogg": b"ignored"})
            self.assertEqual(convert(self.text, self.voices, self.output), 1)
            with ZipFile(self.output) as pack:
                self.assertEqual(len(pack.namelist()), 4)
                self.assertEqual(pack.read("sound/vo_russian/test.ogg"), HEADER)
                for kind in ("code", "guis", "maps"):
                    self.assertEqual(pack.read(f"strings/russian_{kind}.lang"), STRING.encode())
            results.append(self.output.read_bytes())
            self.output.unlink()
        self.assertEqual(len(set(results)), 1)

    def test_never_replace_existing_files(self):
        self.output.write_bytes(b"keep")
        for path in (self.text, self.voices, self.output):
            original = path.read_bytes()
            with self.assertRaises(FileExistsError):
                convert(self.text, self.voices, path)
            self.assertEqual(path.read_bytes(), original)

    def test_wrong_text_or_duplicate_table(self):
        self.tables('"#str_123" "English"')
        with self.assertRaisesRegex(ValueError, "Russian"):
            convert(self.text, self.voices, self.output)
        self.tables()
        with ZipFile(self.text, "a") as text:
            text.writestr("STRINGS/ENGLISH_CODE.LANG", STRING.encode())
        with self.assertRaisesRegex(ValueError, "exactly one"):
            convert(self.text, self.voices, self.output)
        self.assertFalse(self.output.exists())

    def test_bad_voice_input_leaves_no_partial_pack(self):
        for clips in ({}, {VOICE: b"OggS"}, {VOICE: HEADER, VOICE.upper(): HEADER},
                      {"sound/vo_english/../other.ogg": HEADER},
                      {VOICE: HEADER, "sound/vo_english/zzz.ogg": b"bad"}):
            with self.subTest(paths=list(clips)):
                self.audio(clips)
                with self.assertRaises(ValueError):
                    convert(self.text, self.voices, self.output)
                self.assertFalse(self.output.exists())


if __name__ == "__main__":
    unittest.main()
