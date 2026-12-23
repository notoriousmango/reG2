#!/usr/bin/env python3
"""Check Korean game text, UI coverage and Hangul bitmaps without requiring a GTA2 install."""
from pathlib import Path
import re
import unittest

from ui_translations import OUT, conversions, port_keys, read_keyed

TRANSLATIONS = Path(OUT)
CONTROLS = re.compile(r"[\u2153\u2160-\u217f]")
SYLLABLE_SIZE = 22


class KoreanTests(unittest.TestCase):
    def catalog(self, name):
        path = TRANSLATIONS / name
        texts = read_keyed(path)
        keys = re.findall(r"^\[([a-zA-Z0-9_-]{1,7})\]$", path.read_text(encoding="utf-8"), re.M)
        self.assertEqual(list(texts), keys, "Duplicate or malformed key")
        for key, text in texts.items():
            with self.subTest(key=key):
                self.assertTrue(text.strip())
                self.assertRegex(CONTROLS.sub("", text), r"^[ -~가-힣]+$")
        return texts

    def test_game(self):
        # Use a complete sibling translation as the key and formatting reference.
        reference = read_keyed(TRANSLATIONS / "nl.txt")
        game = self.catalog("ko.txt")
        self.assertEqual(set(game), set(reference) - {"credits"})
        for key, text in game.items():
            with self.subTest(key=key):
                source = reference[key]
                self.assertEqual(CONTROLS.findall(text), CONTROLS.findall(source))
                self.assertEqual(text.count("#"), source.count("#"))
                self.assertEqual(conversions(text), conversions(source))

    def test_menu(self):
        ui = self.catalog("ko_ui.txt")
        for key, english in port_keys().items():
            with self.subTest(key=key):
                self.assertIn(key, ui)
                self.assertEqual(conversions(ui[key]), conversions(english))

    def test_font(self):
        data = (TRANSLATIONS.parent / "glyphs" / "ko.bin").read_bytes()
        self.assertEqual(len(data), (0xD7A4 - 0xAC00) * SYLLABLE_SIZE)
        for offset in range(0, len(data), SYLLABLE_SIZE):
            glyph = data[offset:offset + SYLLABLE_SIZE]
            self.assertTrue(any(glyph), f"Empty syllable U+{0xAC00 + offset // SYLLABLE_SIZE:04X}")
            self.assertFalse(any(byte & 0x1F for byte in glyph[1::2]), "Ink outside 11 columns")


if __name__ == "__main__":
    unittest.main()
