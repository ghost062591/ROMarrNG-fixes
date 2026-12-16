import tempfile
import unittest
from pathlib import Path

from romarr.playset import challenge, document, parse_dat, retain, trial, verify


class Playset(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.game = self.root / "old.gba"
        self.game.write_bytes(b"old")

    def test_trial(self):
        patch = self.root / "fix.ips"
        patch.write_bytes(b"PATCH\0\0\0\0\3newEOF")
        save = self.root / "old.sav"
        save.write_bytes(b"valuable")

        def build(name, recipe=None):
            return trial(
                self.game, [patch], ["v1"], self.root / name, "core-v1", save, recipe
            )

        build("trial")
        recipe = document(self.root / "trial/recipe.json")
        build("second", recipe)
        self.assertEqual((self.root / "second/trial.gba").read_bytes(), b"new")
        (self.root / "second/saves/trial.sav").write_bytes(b"changed")
        self.assertEqual(save.read_bytes(), b"valuable")
        self.assertEqual(self.game.read_bytes(), b"old")
        with self.assertRaises(FileExistsError):
            build("trial")
        patch.write_bytes(b"other")
        with self.assertRaisesRegex(ValueError, "Step 1"):
            build("third", recipe)
        self.assertFalse((self.root / "third").exists())

    def test_device(self):
        (self.root / "game.m3u").write_text("Disc 2.cue\n")
        (self.root / "Disc 2.cue").write_text('FILE "OLD.gba" BINARY')
        report = verify(self.root, Path("game.m3u"), [Path("bios")], Path("old.gba"))
        self.assertEqual(len(report["problems"]), 3)

    def test_reject_links(self):
        link = self.root / "link.gba"
        try:
            link.symlink_to(self.game)
        except OSError:
            self.skipTest("symlinks unavailable")
        with self.assertRaises(ValueError):
            trial(link, [], [], self.root / "trial", "core")
        self.assertTrue(
            verify(self.root, Path(link.name), [], self.game.relative_to(self.root))[
                "problems"
            ]
        )

    def test_playlist_limits(self):
        playlist = self.root / "list.m3u"
        playlist.write_text("../other.bin\nC:\\other.bin\nlist.m3u\n")
        self.assertEqual(
            len(
                verify(self.root, Path(playlist.name), [], Path("old.gba"))["problems"]
            ),
            3,
        )
        playlist.write_text("old.gba\n" * 4097)
        with self.assertRaisesRegex(ValueError, "Too many"):
            verify(self.root, Path(playlist.name), [], Path("old.gba"))

    def test_invalid_document(self):
        self.game.write_text("null")
        with self.assertRaises(ValueError):
            document(self.game)

    def test_game(self):
        def pick(core, share=None):
            return challenge(
                self.game,
                core,
                "Demo",
                "new game",
                "default",
                "best time",
                30,
                2,
                share,
            )

        invitation = pick("v1")
        self.assertEqual(pick("v2", invitation["invite"])["mismatch"], ["core"])
        self.assertEqual(
            pick("v1", dict(invitation["invite"], seats=2.0))["mismatch"], ["seats"]
        )
        self.assertEqual(invitation["evening"]["kind"], "retro")

    def test_exceptions(self):
        dat = parse_dat(
            '<datafile><game name="Game (USA)"><rom name="a" size="1" crc="12345678"/></game><game name="Game (Japan)"><rom name="b" size="2" crc="87654321"/></game></datafile>'
        )
        report = retain(dat, {"Game (Japan)": ["save"]}, ["usa"], [])
        self.assertEqual(report["wouldBreak"], {"Game (Japan)": ["save"]})


if __name__ == "__main__":
    unittest.main()
