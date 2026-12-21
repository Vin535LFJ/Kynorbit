"""Leakage-safe geometry helpers for the R-003 split protocol.

This module uses only the Python standard library so its guards run in minimal CI.
"""
from __future__ import annotations

import math
from collections.abc import Mapping, Sequence


def compute_train_scene_normalization(
    camera_centers: Mapping[str, Sequence[float]],
    train_names: Sequence[str],
) -> tuple[tuple[float, float, float], float]:
    """Compute scene normalization from training cameras only.

    Validation and held-out cameras are transformed with the returned parameters,
    but must never contribute to their estimation.
    """
    if not train_names:
        raise ValueError("train_names must not be empty")
    missing = [name for name in train_names if name not in camera_centers]
    if missing:
        raise KeyError(f"missing training camera centers: {missing[:5]}")

    centers = [tuple(float(value) for value in camera_centers[name]) for name in train_names]
    if any(len(center) != 3 or not all(math.isfinite(value) for value in center) for center in centers):
        raise ValueError("training camera centers must be finite 3D vectors")

    center = tuple(sum(row[axis] for row in centers) / len(centers) for axis in range(3))
    radius = max(math.dist(row, center) for row in centers)
    if not math.isfinite(radius) or radius <= 1.0e-15:
        raise ValueError("training camera centers must span a non-zero radius")
    return center, radius


def track_is_train_only(track_image_ids: Sequence[int], train_image_ids: set[int]) -> bool:
    """Return true only when a sparse point has a non-empty, train-only track."""
    return bool(track_image_ids) and set(track_image_ids).issubset(train_image_ids)
