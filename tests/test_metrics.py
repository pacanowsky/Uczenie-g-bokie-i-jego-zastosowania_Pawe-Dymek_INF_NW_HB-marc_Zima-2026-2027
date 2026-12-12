import unittest

import numpy as np
from metrics import average_precision, corners, iou, nms, scores


class DetectionTests(unittest.TestCase):
    def setUp(self):
        self.target = np.array([[0.25, 0.25, 0.75, 0.75]])
        self.hits = np.array(
            [[0.25, 0.25, 0.75, 0.75, 0.9], [0.25, 0.25, 0.75, 0.75, 0.6]]
        )

    def test_geometry(self):
        np.testing.assert_allclose(corners(np.full((1, 4), 0.5)), self.target)
        self.assertAlmostEqual(iou(np.array([0, 0, 1, 1]), self.target)[0], 0.25)

    def test_duplicate(self):
        frames = [("a", self.hits, self.target)]
        result = scores(frames, 0.6)
        self.assertEqual((result["tp"], result["fp"], result["fn"]), (1, 1, 0))
        np.testing.assert_allclose(nms(self.hits[::-1]), self.hits[:1])
        self.assertEqual(scores(frames, 0.7)["f1"], 1)
        self.assertEqual(average_precision(frames, 0.95), 1)

    def test_missing(self):
        frames = [("a", np.empty((0, 5)), self.target)]
        self.assertEqual(scores(frames, 0.5)["fn"], 1)
        self.assertEqual(average_precision(frames, 0.5), 0)

    def test_false_alarm_first(self):
        frames = [
            ("a", self.hits[:1], np.empty((0, 4))),
            ("b", self.hits[1:], self.target),
        ]
        self.assertAlmostEqual(average_precision(frames, 0.5), 0.5)
