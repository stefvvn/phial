"""Tests of `tools/overwatch.py` with pictures drawn from nothing. Needs numpy and opencv-python-headless, not ffmpeg."""

import unittest

import numpy as np

import overwatch as o

RED, PURPLE, TEAL, PAPER = (60, 40, 200), (200, 60, 150), (210, 215, 120), (225, 228, 230)


def blank():
    ys, xs = np.mgrid[0:130, 0:400]
    grey = (90 + (xs * 7 + ys * 13) % 23 + xs // 16).astype(np.uint8)
    return np.dstack([grey, grey, grey + 9])


def notice(crop, kind, x, y, pill, ink, words, name):
    """A notice: its sign, then words, each with where it begins and ends, as thin letters that differ with `name`."""
    pill = np.array(pill, float)
    crop[y - 2 : y + 22, x - 5 : 405 - x] = pill
    share = o.SIGNS[kind][..., None] / 255
    crop[y : y + 21, x : x + 21] = pill * share if kind == "death" else pill * (1 - share) + ink * share
    for first, last in words:
        for i in range(last - first + 1):
            stroke = (i // 2 + 3) * (i // 2 + 3 + name) * (name + 5)
            if stroke % 11 < 8 or i < 2 or first + i == last:
                crop[y + 5 : y + 9 + stroke % 7, first + i] = ink


def kill(crop, y, name, number=True):
    words = [(177, 220), (232, 245)] if number else [(187, 235)]
    notice(crop, "kill", 150 if number else 160, y, RED, 245, words, name)
    return crop


def death():
    crop = blank()
    notice(crop, "death", 80, 24, PAPER, 40, [(107, 130), (135, 160), (165, 250), (255, 315)], 3)
    return crop


def result(word, size=0.98, off=0):
    ys, xs = np.mgrid[0:50, 0:120]
    out = (40 + (xs * 5 + ys * 11) % 60).astype(np.uint8)
    drawn = o.drawn(word, size)
    h, w = drawn.shape
    left = (120 - w) // 2 + off
    out[12 : 12 + h, left : left + w] = np.maximum(out[12 : 12 + h, left : left + w], drawn)
    return out


NO_WORD = np.full((50, 120), 70, np.uint8)


class Notices(unittest.TestCase):
    def setUp(self):
        self.eyes = o.Eyes()

    def show(self, crop, times, word=NO_WORD, watching=False):
        return [e for _ in range(times) for e in self.eyes.look(crop, word, watching)]

    def test_counts_once_in_every_colour(self):
        for pill, ink in (RED, 245), (PURPLE, 245), (TEAL, 40):
            self.eyes = o.Eyes()
            crop = blank()
            notice(crop, "kill", 150, 24, pill, ink, [(177, 220), (232, 245)], 1)
            self.assertEqual(self.show(blank(), 8) + self.show(crop, 12), [(1.0, "kill")])

    def test_two_pictures_are_not_enough(self):
        self.assertEqual(self.show(kill(blank(), 24, 1), 2) + self.show(blank(), 8), [])

    def test_a_second_pushes_the_first_down(self):
        self.assertEqual(self.show(kill(blank(), 24, 1), 3), [(0.0, "kill")])
        both = kill(kill(blank(), 24, 4), 48, 1)
        self.assertEqual(self.show(both, 4), [(3 / o.FPS, "kill")])
        self.assertEqual(self.show(blank(), 2) + self.show(both, 4), [])

    def test_what_stays_where_it_is_counts_once(self):
        self.assertEqual(len(self.show(kill(blank(), 24, 1), 3)), 1)
        self.assertEqual(self.show(kill(blank(), 24, 4), 4), [])
        self.assertEqual(len(self.show(blank(), 16) + self.show(kill(blank(), 24, 1), 4)), 1)

    def test_words_behind_which_it_is_darker_are_the_same(self):
        words = np.array([7, 7, 4, 2, 0, 0, 7, 6, 2, 0, 1, 6, 1, 0, 3, 7])
        self.assertGreater(o.same(words, np.maximum(words - 2, 0)), 0.9)
        self.assertLess(o.same(words, words[::-1]), 0.6)

    def test_kinds(self):
        crop = blank()
        notice(crop, "assist", 130, 24, RED, 245, [(157, 205), (211, 265)], 3)
        self.assertEqual(self.show(crop, 3), [(0.0, "assist")])
        self.assertEqual(self.show(death(), 3), [(3 / o.FPS, "death")])
        mech = blank()
        notice(mech, "kill", 100, 24, RED, 245, [(127, 180), (186, 270), (282, 295)], 2)
        self.assertEqual(self.show(mech, 6), [])

    def test_what_others_did(self):
        self.assertEqual(self.show(kill(blank(), 24, 1), 6, watching=True), [])
        bare = kill(blank(), 24, 2, number=False)
        self.assertEqual(len(self.show(bare, 6)), 1)
        self.assertEqual(len(self.show(death(), 16) + self.show(blank(), 16)), 1)
        self.assertEqual(self.show(bare, 6), [])
        self.show(blank(), 120)
        # Once one had the share of the damage, those without are never theirs.
        self.assertEqual(len(self.show(kill(blank(), 24, 1), 6)), 1)
        self.assertEqual(self.show(blank(), 16) + self.show(bare, 6), [])

    def test_the_play_of_the_game(self):
        self.assertEqual(self.show(blank(), 4, result("VICTORY!")), [(0.0, "victory")])
        self.assertEqual(self.show(kill(blank(), 24, 1), 6), [])

    def test_kill_cam(self):
        above, below = np.full((5, 940, 3), 20, np.uint8), np.full((5, 1200, 3), 20, np.uint8)
        self.assertTrue(o.barred(above, below))
        below[:, 900:, 1] = 90
        self.assertFalse(o.barred(above, below))


class Results(unittest.TestCase):
    def test_words(self):
        for word, kind in ("VICTORY!", "victory"), ("DEFEAT!", "defeat"):
            self.assertEqual(o.said(result(word, 0.96, 4))[0], kind)
            self.assertGreater(o.said(result(word, 1.03, 4))[1], o.SAID)
        for word in "FIRE!", "TIED", "ROVER", "DIRECTOR":
            self.assertLess(o.said(result(word))[1], o.SAID)


class Labels(unittest.TestCase):
    def test_each_label_is_matched_once(self):
        missed, extra = o.compare([(1, "kill"), (1.2, "kill"), (9, "death")], [(1.1, "kill"), (5, "kill")])
        self.assertEqual((missed, extra), ([(5, "kill")], [(1.2, "kill"), (9, "death")]))


if __name__ == "__main__":
    unittest.main()
