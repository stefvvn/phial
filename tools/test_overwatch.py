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
        self.assertEqual(
            list(ow.events(samples)), [(0, "match_end"), (0, "victory"), (1, "play")]
        )

    def test_rounds_and_intermission(self):
        match = ow.Match()
        cues = [
            "selection",
            "preparation",
            "round_start",
            None,
            "round_start",
            "round_end",
            None,
            "selection",
            "preparation",
            "round_start",
            "round_end",
            "victory",
            "play",
        ]
        marks = [mark for cue in cues for _ in range(4) for mark in match.advance(cue)]
        self.assertEqual(
            marks,
            [
                "match_start",
                "preparation",
                "round_start",
                "round_end",
                "preparation",
                "round_start",
                "round_end",
                "match_end",
                "victory",
                "play",
            ],
        )

    def test_scoreboard_or_one_false_frame_cannot_end_round(self):
        match = ow.Match()
        for cue in ["selection", None, "round_start", "round_start"]:
            match.advance(cue)
        for cue in [
            "round_end",
            None,
            None,
            "victory",
            None,
            "preparation",
            "preparation",
        ]:
            self.assertFalse(match.advance(cue))
        self.assertEqual(match.phase, "active")
        match.advance("victory")
        self.assertEqual(
            match.advance("victory"), ["round_end", "match_end", "victory"]
        )

    def test_english_hud_and_defeat_after_round_complete(self):
        selection = scene()
        selection[170:217, 30:95] = [0, 140, 220]
        selection[175:187, 45:195] = 255
        selection[640:677, 575:705] = [0, 120, 235]

        def strip(words, timer=True):
            frame = scene()
            for x, width in words:
                frame[29:37, x : x + width] = 255
            if timer:
                frame[28:39, 690:710] = [0, 150, 220]
            return frame

        prepare = strip([(567, 42), (613, 13), (630, 38)])
        attack = strip([(564, 38), (606, 53), (663, 7)])
        payload = strip([(562, 38), (603, 17), (625, 47)])
        complete = strip([(593, 38), (635, 51)], False)
        loss = scene()
        loss[310:405, 490:790:2] = [50, 30, 230]
        samples = [selection, prepare, attack, loss, payload, complete, loss]
        detected = list(ow.events(frame for frame in samples for _ in range(2)))
        self.assertEqual(
            detected,
            [
                (0, "match_start"),
                (0.5, "preparation"),
                (1, "round_start"),
                (2.5, "round_end"),
                (3, "match_end"),
                (3, "defeat"),
            ],
        )

    def test_no_invented_end_on_truncated_recording(self):
        match = ow.Match()
        self.assertFalse(match.advance("preparation"))
        self.assertEqual(match.advance("preparation"), ["match_start", "preparation"])
        self.assertFalse(match.advance("round_start"))
        self.assertEqual(match.advance("round_start"), ["round_start"])
        for _ in range(60):
            self.assertFalse(match.advance(None))
        self.assertEqual(match.phase, "active")

    def test_one_label_cannot_cover_two_marks(self):
        marks = [(1, "kill"), (1.25, "kill")]
        labels = [(1.5, "kill"), (1.5, "death")]
        self.assertEqual(ow.compare(marks, labels), ([labels[1]], [marks[1]]))


if __name__ == "__main__":
    unittest.main()
