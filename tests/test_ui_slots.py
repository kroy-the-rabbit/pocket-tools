# SPDX-License-Identifier: GPL-3.0-or-later
"""The two Game Boy slots through the real cheat pane. Needs a display."""
from __future__ import annotations

import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "cheatgui"), str(ROOT / "cheats")]

import tkinter as tk                                         # noqa: E402

import card                                                  # noqa: E402
import cheatlib                                              # noqa: E402
import db                                                    # noqa: E402
import model                                                 # noqa: E402
import prefs                                                 # noqa: E402
import ui                                                    # noqa: E402
from test_slots import LIBRARY, OLD_FILE                     # noqa: E402


class Event:
    x = y = 0


class SlotPane(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            cls.root = tk.Tk()
        except tk.TclError as e:
            raise unittest.SkipTest(f"no display: {e}")
        cls.root.withdraw()

    @classmethod
    def tearDownClass(cls):
        cls.root.destroy()

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        for target, attr, value in (
                (prefs, "CONFIG", str(self.folder / "prefs.json")),
                (cheatlib, "LOCAL", str(self.folder / "local")),
                (db, "db_dir", lambda: str(self.folder / "db"))):
            patcher = patch.object(target, attr, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        database = self.folder / "db" / card.SUPPORTED["gbc"]
        database.mkdir(parents=True)
        (database / "Game.cht").write_bytes(LIBRARY)
        cheatlib.refresh()
        self.addCleanup(cheatlib.refresh)
        with patch.object(ui.App, "rescan"), patch.object(ui.App, "check_db"), \
                patch.object(ui.App, "check_core"):
            self.app = ui.App(self.root)
        self.addCleanup(self.app.destroy)
        errors = patch.object(ui.messagebox, "showerror")
        self.error = errors.start()
        self.addCleanup(errors.stop)

    def settle(self):
        end = time.monotonic() + 5
        while time.monotonic() < end:
            self.root.update()
            if not self.app.worker.busy and self.app.worker.pending is None:
                return
            time.sleep(0.01)
        self.fail("cheat write did not finish")

    def open_game(self, pid="gbc"):
        game = card.Game(str(self.folder / f"Game.{pid}"), pid)
        Path(game.path).write_bytes(b"ROM")
        self.app._loaded(model.load(game), None)
        return game

    def click(self, row: int, column: str = "#0"):
        # withdrawn window: no geometry, so the lookups are patched
        with patch.object(self.app.cheats, "identify_row", return_value=str(row)), \
                patch.object(self.app.cheats, "identify_column",
                             return_value=column):
            self.app.on_click(Event())

    def slot_click(self, row: int):
        self.click(row, "#1")

    def ticks(self) -> str:
        return "".join(self.app.cheats.item(i, "text")
                       for i in self.app.cheats.get_children())

    def slots(self) -> list[str]:
        return [self.app.cheats.set(i, "slot")
                for i in self.app.cheats.get_children()]

    def test_the_slot_column_is_beside_the_ticks(self):
        game = self.open_game()
        self.assertEqual(self.app.cheats.heading("slot", "text"), "Slot")
        self.assertEqual(self.app.cheats.column("slot", "width"), 40)
        self.assertEqual(self.slots(), ["", "", "", ""])
        self.assertEqual(self.ticks(), ui.UNTICK * 4)
        self.assertIn("slot 1: empty   slot 2: empty   0 of 4 cheats on",
                      self.app.status.cget("text"))
        self.slot_click(1)                             # 999 Rupees -> slot 1
        self.slot_click(0)                             # Infinite Health -> 2
        self.click(3)                                  # Max Bombs ticked
        self.assertEqual(self.slots(), ["2", "1", "", ""])
        self.assertEqual(self.ticks(), ui.TICK * 2 + ui.UNTICK + ui.TICK)
        self.assertIn("slot 1: 999 Rupees   slot 2: Infinite Health   "
                      "1 of 4 cheats on", self.app.status.cget("text"))
        self.assertEqual(self.app.meter.label.cget("text"), "4 / 32 codes")
        self.slot_click(2)                             # both taken: slot 2
        self.assertEqual(self.slots(), ["", "1", "2", ""])
        self.assertEqual(self.ticks(), ui.UNTICK + ui.TICK * 3)
        self.app.save_btn.invoke()
        self.settle()
        text = Path(game.cht_path).read_text()
        self.assertIn('cheat0_desc = "999 Rupees"', text)
        self.assertIn('cheat1_desc = "Walk Through Walls Everywhere You Go"',
                      text)
        self.assertIn('cheat2_desc = "Max Bombs"', text)
        self.assertNotIn("cheat3_", text)
        self.error.assert_not_called()

    def test_the_move_up_is_on_screen_before_the_button(self):
        self.open_game()
        self.click(0)                                  # ticked, slots empty
        self.assertEqual(self.slots(), ["", "", "", ""])
        status = self.app.status.cget("text")
        self.assertIn("slot 1: empty   slot 2: empty   1 of 4 cheats on",
                      status)
        self.assertIn("Infinite Health (ticked) is sent as slot 1", status)
        self.assertEqual(str(self.app.status.cget("foreground")), ui.LESSER)
        self.click(0)                                  # off again
        self.assertNotIn("sent as", self.app.status.cget("text"))
        self.slot_click(0)                             # slot 1
        self.click(0)                                  # tick on a slot: off
        self.assertEqual(self.slots(), ["", "", "", ""])
        self.assertEqual(self.ticks(), ui.UNTICK * 4)

    def test_all_ticks_the_rest_and_none_clears_the_slots_too(self):
        self.open_game()
        self.slot_click(0)
        self.app.set_all(True)
        self.assertEqual(self.slots(), ["1", "", "", ""])
        self.assertEqual(self.ticks(), ui.TICK * 4)
        self.app.set_all(False)
        self.assertEqual(self.slots(), ["", "", "", ""])
        self.assertEqual(self.ticks(), ui.UNTICK * 4)

    def test_an_old_file_reads_as_two_slots_and_two_ticks(self):
        game = card.Game(str(self.folder / "Game.gbc"), "gbc")
        Path(game.path).write_bytes(b"ROM")
        Path(game.cht_path).write_bytes(OLD_FILE)
        self.app._loaded(model.load(game), None)
        self.assertEqual(self.slots(), ["2", "", "", "", "1"])
        self.assertEqual(self.ticks(), ui.TICK * 3 + ui.UNTICK + ui.TICK)
        self.assertIn("slot 1: Max Bombs   slot 2: Hand-written   "
                      "2 of 5 cheats on", self.app.status.cget("text"))

    def test_the_chooser_ticks_several_files_and_keeps_the_selection(self):
        game = self.open_game()
        other = self.folder / "db" / card.SUPPORTED["gbc"] / "Game (Game Genie).cht"
        other.write_bytes(b'cheats = 1\n\ncheat0_desc = "Bombs 99"\n'
                          b'cheat0_code = "0163ADC6"\ncheat0_enable = false\n')
        cheatlib.refresh()
        self.app._loaded(model.load(game), None)
        self.slot_click(1)                             # 999 Rupees, slot 1
        chooser = ui.Chooser(self.app, self.app.view)
        chooser.withdraw()
        self.addCleanup(lambda: chooser.winfo_exists() and chooser.destroy())
        rows = chooser.tree.get_children()
        self.assertEqual(len(rows), 2)
        self.assertEqual([chooser.tree.item(i, "text") for i in rows],
                         [ui.TICK, ui.UNTICK])
        chooser.tree.item(rows[1], text=ui.TICK)
        chooser.choose()
        self.assertEqual(len(prefs.get_sources(game.path)), 2)
        self.assertIn("Game.cht + Game (Game Genie).cht",
                      self.app.source_label.cget("text"))
        self.assertEqual(self.slots(), ["", "1", "", "", ""])
        self.click(4)                                  # Bombs 99: a twin
        self.assertEqual(self.ticks(), ui.UNTICK + ui.TICK + ui.UNTICK
                         + ui.TICK * 2)
        self.assertIn("1 of 5 cheats on", self.app.status.cget("text"))
        self.assertEqual(self.app.meter.label.cget("text"), "3 / 32 codes")

    def test_other_systems_have_no_slot_column(self):
        self.open_game()
        (self.folder / "Game.gba").write_bytes(b"ROM")
        gba = card.Game(str(self.folder / "Game.gba"), "gba")
        self.app._loaded(model.load(gba), None)
        self.assertEqual(self.app.cheats.heading("slot", "text"), "")
        self.assertEqual(self.app.cheats.column("slot", "width"), 0)


if __name__ == "__main__":
    unittest.main()
