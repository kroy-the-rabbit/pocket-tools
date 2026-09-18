# SPDX-License-Identifier: GPL-3.0-or-later
"""Two Game Boy slots ahead of the ticks: order, notes and the written file.
No display needed."""
from __future__ import annotations

import os
import sys
import tempfile
import unittest
import unittest.mock

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "cheatgui"))
sys.path.insert(1, os.path.join(ROOT, "cheats"))

import card                                                  # noqa: E402
import cheatfile                                             # noqa: E402
import model                                                 # noqa: E402
import prefs                                                 # noqa: E402
import writer                                                # noqa: E402

LIBRARY = b'''cheats = 5

cheat0_desc = "Infinite Health"
cheat0_code = "0140AAC6"
cheat0_enable = false

cheat1_desc = "999 Rupees"
cheat1_code = "9199ADC6+9109AEC6"
cheat1_enable = false

cheat2_desc = "Have Item Modifier (XX)"
cheat2_code = "01XXB0C6"
cheat2_enable = false

cheat3_desc = "Walk Through Walls Everywhere You Go"
cheat3_code = "01037CC6"
cheat3_enable = false

cheat4_desc = "Max Bombs"
cheat4_code = "0163ADC6"
cheat4_enable = false
'''

# an older picker's file: four cheats, one not in the library
OLD_FILE = b'''cheats = 4

cheat0_desc = "Max Bombs"
cheat0_code = "0163ADC6"
cheat0_enable = true

cheat1_desc = "Hand-written"
cheat1_code = "0105B1C6"
cheat1_enable = true

cheat2_desc = "Infinite Health"
cheat2_code = "0140AAC6"
cheat2_enable = true

cheat3_desc = "999 Rupees"
cheat3_code = "9199ADC6+9109AEC6"
cheat3_enable = true
'''


def by_desc(view, desc):
    return next(e for e in view.entries if e.desc == desc)


class Slotted(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.lib = os.path.join(self.tmp.name, "Zelda (USA).cht")
        with open(self.lib, "wb") as f:
            f.write(LIBRARY)
        self.game = card.Game(
            os.path.join(self.tmp.name, "Assets", "gbc", "common",
                         "Zelda (USA).gbc"), "gbc")
        os.makedirs(os.path.dirname(self.game.path))

    def tearDown(self):
        self.tmp.cleanup()

    def load(self):
        with unittest.mock.patch("model.match.rank", return_value=[]):
            return model.load(self.game, self.lib)

    def test_the_slots_are_two_and_the_limits_are_the_cores(self):
        self.assertEqual(cheatfile.slots("gb"), 2)
        self.assertEqual(cheatfile.slots("gbc"), 2)
        self.assertEqual(cheatfile.slots("gba"), 0)
        self.assertEqual(cheatfile.limits("gbc"), (32, 32))

    def test_a_slot_click_fills_the_first_free_slot_then_takes_slot_2(self):
        v = self.load()
        self.assertEqual(v.slots, 2)
        self.assertEqual(v.enabled, [])
        self.assertIsNone(v.step(by_desc(v, "Infinite Health")))
        self.assertIsNone(v.step(by_desc(v, "999 Rupees")))
        self.assertEqual(by_desc(v, "Infinite Health").slot, 1)
        self.assertEqual(by_desc(v, "999 Rupees").slot, 2)
        # a third takes slot 2; the holder goes off, not ticked
        self.assertIsNone(v.step(by_desc(v, "Max Bombs")))
        self.assertEqual(by_desc(v, "Max Bombs").slot, 2)
        self.assertEqual(by_desc(v, "999 Rupees").slot, 0)
        self.assertFalse(by_desc(v, "999 Rupees").enabled)
        self.assertEqual([e.desc for e in v.enabled],
                         ["Infinite Health", "Max Bombs"])

    def test_a_slot_click_on_a_numbered_row_swaps_then_clears(self):
        v = self.load()
        v.step(by_desc(v, "Infinite Health"))
        v.step(by_desc(v, "999 Rupees"))
        v.step(by_desc(v, "Infinite Health"))      # 1 -> 2, swapping
        self.assertEqual(by_desc(v, "Infinite Health").slot, 2)
        self.assertEqual(by_desc(v, "999 Rupees").slot, 1)
        self.assertEqual([e.desc for e in v.enabled],
                         ["999 Rupees", "Infinite Health"])
        v.step(by_desc(v, "Infinite Health"))      # 2 -> out
        self.assertEqual(by_desc(v, "Infinite Health").slot, 0)
        self.assertFalse(by_desc(v, "Infinite Health").enabled)
        self.assertEqual([e.desc for e in v.enabled], ["999 Rupees"])

    def test_ticks_are_written_after_the_slots(self):
        v = self.load()
        v.toggle(by_desc(v, "Infinite Health"))     # ticked first
        v.toggle(by_desc(v, "Max Bombs"))
        v.step(by_desc(v, "999 Rupees"))            # slot 1, after the ticks
        self.assertEqual([e.desc for e in v.ticked],
                         ["Infinite Health", "Max Bombs"])
        self.assertEqual([e.desc for e in v.enabled],
                         ["999 Rupees", "Infinite Health", "Max Bombs"])
        # ticking a slotted row takes it off entirely
        v.toggle(by_desc(v, "999 Rupees"))
        self.assertEqual(by_desc(v, "999 Rupees").slot, 0)
        self.assertFalse(by_desc(v, "999 Rupees").enabled)
        # and a slot click on a ticked row moves it into the slot
        v.step(by_desc(v, "Max Bombs"))
        self.assertEqual(by_desc(v, "Max Bombs").slot, 1)
        self.assertEqual([e.desc for e in v.enabled],
                         ["Max Bombs", "Infinite Health"])

    def test_a_placeholder_never_takes_a_slot(self):
        v = self.load()
        self.assertNotIn("Have Item Modifier (XX)", [e.desc for e in v.entries])
        self.assertEqual(len(v.entries), 4)

    def test_slots_then_ticks_are_written_in_that_order(self):
        v = self.load()
        v.toggle(by_desc(v, "Max Bombs"))
        v.step(by_desc(v, "999 Rupees"))            # slot 1
        v.step(by_desc(v, "Infinite Health"))       # slot 2
        cheats, codes, removed = v.save()
        self.assertEqual((cheats, codes, removed), (3, 4, False))
        text = open(self.game.cht_path).read()
        self.assertIn('cheat0_desc = "999 Rupees"', text)
        self.assertIn('cheat0_code = "9199ADC6+9109AEC6"', text)
        self.assertIn('cheat1_desc = "Infinite Health"', text)
        self.assertIn('cheat2_desc = "Max Bombs"', text)
        self.assertIn("cheat2_enable = true", text)
        # and reading it back puts them where they were
        back = self.load()
        self.assertEqual(by_desc(back, "999 Rupees").slot, 1)
        self.assertEqual(by_desc(back, "Infinite Health").slot, 2)
        self.assertEqual([e.desc for e in back.ticked], ["Max Bombs"])
        self.assertEqual(back.notes, [])

    def test_slot_2_alone_moves_up_and_the_view_says_so(self):
        v = self.load()
        v.step(by_desc(v, "Infinite Health"))
        v.step(by_desc(v, "Infinite Health"))       # 1 -> 2, nothing to swap
        self.assertIsNone(v.in_slot(1))
        self.assertEqual(v.in_slot(2).desc, "Infinite Health")
        self.assertEqual(v.notes, ["slot 1 is empty: Infinite Health (slot 2) "
                                   "is sent as slot 1"])
        v.save()
        text = open(self.game.cht_path).read()
        self.assertIn("cheats = 1", text)
        self.assertIn('cheat0_desc = "Infinite Health"', text)
        self.assertNotIn("cheat1_", text)
        self.assertEqual(self.load().in_slot(1).desc, "Infinite Health")

    def test_ticks_with_empty_slots_move_up_and_the_view_says_so(self):
        v = self.load()
        v.toggle(by_desc(v, "Infinite Health"))
        v.toggle(by_desc(v, "Max Bombs"))
        v.toggle(by_desc(v, "999 Rupees"))
        self.assertEqual(v.notes, [
            "slot 1 is empty: Infinite Health (ticked) is sent as slot 1",
            "slot 2 is empty: 999 Rupees (ticked) is sent as slot 2"])
        v.step(by_desc(v, "Max Bombs"))             # slot 1
        self.assertEqual(v.notes, [
            "slot 2 is empty: Infinite Health (ticked) is sent as slot 2"])

    def test_an_old_four_cheat_file_reads_as_two_slots_and_two_ticks(self):
        os.makedirs(os.path.dirname(self.game.cht_path), exist_ok=True)
        with open(self.game.cht_path, "wb") as f:
            f.write(OLD_FILE)
        v = self.load()
        self.assertEqual(v.in_slot(1).desc, "Max Bombs")
        self.assertEqual(v.in_slot(2).desc, "Hand-written")
        self.assertFalse(v.in_slot(2).in_library)
        self.assertEqual([e.desc for e in v.ticked],
                         ["Infinite Health", "999 Rupees"])
        self.assertEqual(v.notes, [])
        self.assertEqual(v.problems, [])
        self.assertEqual(v.save(), (4, 5, False))
        self.assertEqual([e.desc for e in self.load().enabled],
                         ["Max Bombs", "Hand-written", "Infinite Health",
                          "999 Rupees"])

    def test_a_long_name_is_noted_at_the_overlay_width(self):
        v = self.load()
        v.step(by_desc(v, "Walk Through Walls Everywhere You Go"))
        self.assertEqual(cheatfile.SLOT_NAME_CHARS, 20)
        self.assertEqual(v.notes, ['slot 1 overlay name: "Walk Through Walls E"'
                                   ' (20 characters)'])
        # a ticked cheat past the slots is not on the overlay by slot
        v.toggle(by_desc(v, "Infinite Health"))
        v.step(by_desc(v, "Infinite Health"))
        v.toggle(by_desc(v, "Walk Through Walls Everywhere You Go"))
        v.toggle(by_desc(v, "Walk Through Walls Everywhere You Go"))
        v.step(by_desc(v, "Max Bombs"))
        self.assertEqual(v.notes, [])

    def test_the_writer_still_checks_the_cores_limits(self):
        groups = cheatfile.parse(LIBRARY, "gbc")
        self.assertEqual(writer.check(groups, "gbc"), [])
        self.assertTrue(writer.check(groups * 9, "gbc"))
        text = writer.render(groups[:2])
        self.assertIn('cheat0_desc = "Infinite Health"', text)
        self.assertIn('cheat1_desc = "999 Rupees"', text)

    def test_changing_source_keeps_the_selection_and_adds_the_new_file(self):
        v = self.load()
        v.step(by_desc(v, "999 Rupees"))
        v.toggle(by_desc(v, "Max Bombs"))
        other = os.path.join(self.tmp.name, "Zelda (USA) (Game Genie).cht")
        with open(other, "wb") as f:
            f.write(b'cheats = 2\n\ncheat0_desc = "Max Bombs"\n'
                    b'cheat0_code = "0163ADC6"\ncheat0_enable = false\n\n'
                    b'cheat1_desc = "Genie Only"\ncheat1_code = "00A-17B-C49"\n'
                    b'cheat1_enable = false\n')
        with unittest.mock.patch("model.match.rank", return_value=[]):
            v = model.carry(v, model.load(self.game, other))
        self.assertEqual([e.desc for e in v.entries],
                         ["999 Rupees", "Max Bombs", "Genie Only"])
        self.assertEqual(by_desc(v, "999 Rupees").slot, 1)
        self.assertEqual(by_desc(v, "999 Rupees").origin, "Zelda (USA).cht")
        self.assertTrue(by_desc(v, "Max Bombs").enabled)
        self.assertEqual(by_desc(v, "Max Bombs").origin, "")
        self.assertFalse(by_desc(v, "Genie Only").enabled)
        v.toggle(by_desc(v, "Genie Only"))
        self.assertEqual([e.desc for e in v.enabled],
                         ["999 Rupees", "Max Bombs", "Genie Only"])

    def test_two_sources_list_together_and_twins_select_as_one(self):
        other = os.path.join(self.tmp.name, "Zelda (USA) (Game Genie).cht")
        with open(other, "wb") as f:
            f.write(b'cheats = 2\n\ncheat0_desc = "Bombs 99"\n'
                    b'cheat0_code = "0163ADC6"\ncheat0_enable = false\n\n'
                    b'cheat1_desc = "Genie Only"\ncheat1_code = "00A-17B-C49"\n'
                    b'cheat1_enable = false\n')
        with unittest.mock.patch("model.match.rank", return_value=[]):
            v = model.load(self.game, [self.lib, other])
        self.assertEqual(v.sources, [self.lib, other])
        self.assertEqual(v.source, self.lib)
        self.assertEqual([e.desc for e in v.entries],
                         ["Infinite Health", "999 Rupees",
                          "Walk Through Walls Everywhere You Go", "Max Bombs",
                          "Bombs 99", "Genie Only"])
        # the same code under two names is one cheat
        v.toggle(by_desc(v, "Bombs 99"))
        self.assertTrue(by_desc(v, "Max Bombs").enabled)
        self.assertEqual([e.desc for e in v.enabled], ["Max Bombs"])
        v.step(by_desc(v, "Max Bombs"))
        self.assertEqual(by_desc(v, "Bombs 99").slot, 1)
        v.toggle(by_desc(v, "Bombs 99"))
        self.assertFalse(by_desc(v, "Max Bombs").enabled)
        self.assertEqual(by_desc(v, "Max Bombs").slot, 0)
        # and a pinned pair comes back as a pair
        with unittest.mock.patch("prefs.CONFIG",
                                 os.path.join(self.tmp.name, "prefs.json")), \
                unittest.mock.patch("library.path", return_value=None):
            model.pin(self.game, [self.lib, other])
            self.assertEqual(prefs.get_sources(self.game.path),
                             [self.lib, other])
            self.assertEqual(prefs.get_source(self.game.path), self.lib)
            with unittest.mock.patch("model.match.rank", return_value=[]):
                back = model.load(self.game)
            self.assertTrue(back.pinned)
            self.assertEqual(back.sources, [self.lib, other])
            model.pin(self.game, [other])
            self.assertEqual(prefs.get_sources(self.game.path), [other])
            model.pin(self.game, [])
            self.assertEqual(prefs.get_sources(self.game.path), [])

    def test_other_systems_still_tick(self):
        game = card.Game(os.path.join(self.tmp.name, "Assets", "gba", "common",
                                      "x.gba"), "gba")
        with unittest.mock.patch("model.match.rank", return_value=[]):
            v = model.load(game, None)
        self.assertEqual(v.slots, 0)
        self.assertEqual(v.notes, [])


if __name__ == "__main__":
    unittest.main()
