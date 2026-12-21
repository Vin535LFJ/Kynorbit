from __future__ import annotations

import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "kynorbit-lab" / "src"))

from kynorbit_lab.r003 import compute_train_scene_normalization, track_is_train_only  # noqa: E402


class R003TrainIsolationTests(unittest.TestCase):
    def test_validation_and_heldout_camera_changes_do_not_change_normalization(self) -> None:
        centers = {
            "train_a": [0.0, 0.0, 0.0],
            "train_b": [2.0, 0.0, 0.0],
            "validation": [100.0, 0.0, 0.0],
            "held_out": [1000.0, 0.0, 0.0],
        }
        center_before, radius_before = compute_train_scene_normalization(centers, ["train_a", "train_b"])

        centers["validation"] = [-1.0e6, 2.0e6, 3.0e6]
        centers["held_out"] = [1.0e9, -1.0e9, 1.0e9]
        center_after, radius_after = compute_train_scene_normalization(centers, ["train_a", "train_b"])

        self.assertEqual([1.0, 0.0, 0.0], center_before.tolist())
        self.assertEqual(center_before.tolist(), center_after.tolist())
        self.assertEqual(1.0, radius_before)
        self.assertEqual(radius_before, radius_after)

    def test_normalization_rejects_empty_or_degenerate_training_cameras(self) -> None:
        with self.assertRaisesRegex(ValueError, "must not be empty"):
            compute_train_scene_normalization({}, [])
        with self.assertRaisesRegex(ValueError, "non-zero radius"):
            compute_train_scene_normalization({"a": [1, 2, 3]}, ["a"])

    def test_sparse_point_track_must_be_nonempty_and_train_only(self) -> None:
        train_ids = {1, 2, 3}
        self.assertTrue(track_is_train_only([1, 2], train_ids))
        self.assertFalse(track_is_train_only([], train_ids))
        self.assertFalse(track_is_train_only([1, 4], train_ids))
        self.assertFalse(track_is_train_only([2, 3, 9], train_ids))


if __name__ == "__main__":
    unittest.main()
