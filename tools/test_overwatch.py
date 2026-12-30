"""Synthetic checks for the offline HUD experiment."""

import unittest

import numpy as np
import overwatch as ow


def scene(*lines):
    frame = np.full((720, 1280, 3), 80, np.uint8)
    for x, y in lines:
        icon = ow.SKULL[:, :, None].astype(float) / 255
        frame[y - 9 : y + 10, x - 9 : x + 10] = icon * 255 + (1 - icon) * [65, 15, 165]
    return frame


class OverwatchTests(unittest.TestCase):
    def test_confirm_and_follow_stacked_lines(self):
        single = scene((600, 516))
        double = scene((600, 546), (600, 568))
        samples = [single, single, double, double, scene(), double, single]
        self.assertEqual(list(ow.events(samples)), [(0, "kill"), (0.5, "kill")])

    def test_ignore_flash_long_object_notice_and_kill_cam(self):
        single = scene((600, 516))
        tree = scene((545, 568))
        cam = single.copy()
        cam[685:] = 12
        self.assertEqual(list(ow.events([single, tree, tree, cam, cam])), [])

    def test_credit_after_death_requires_recent_death_and_hud(self):
        spectator = scene((600, 516))
        spectator[29:50, 28:280] = [20, 120, 225]
        self.assertFalse(ow.notices(spectator, recently_dead=True))
        spectator[596:609, 146:159] = 240
        self.assertFalse(ow.notices(spectator))
        self.assertEqual(ow.notices(spectator, recently_dead=True), [("kill", 160)])
        spectator[685:] = 12
        self.assertFalse(ow.notices(spectator, recently_dead=True))

    def test_death(self):
        frame = scene()
        frame[507:526, 521:540] = ow.WARNING[:, :, None]
        self.assertEqual(list(ow.events([frame, frame, frame])), [(0, "death")])

    def test_victory_ends_scoring_but_keeps_replay(self):
        win = scene()
        win[310:405, 470:810:2] = [30, 210, 250]
        play = scene()
        play[:15] = 0
        play[16:41, 28:198] = 255
        play[16:41, 202:270] = [0, 130, 240]
        kill = scene((600, 516))
        samples = [win, win, kill, kill, play, play, kill, kill]
        self.assertEqual(list(ow.events(samples)), [(0, "victory"), (1, "play")])

    def test_one_label_cannot_cover_two_marks(self):
        marks = [(1, "kill"), (1.25, "kill")]
        labels = [(1.5, "kill"), (1.5, "death")]
        self.assertEqual(ow.compare(marks, labels), ([labels[1]], [marks[1]]))


if __name__ == "__main__":
    unittest.main()
