"""Leakage-safe geometry helpers for the R-003 split protocol.

These helpers deliberately depend only on NumPy and are covered by CPU unit tests.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence

import numpy as np


def compute_train_scene_normalization(
    camera_centers: Mapping[str, Sequence[float] | np.ndarray],
    train_names: Sequence[str],
) -> tuple[np.ndarray, float]:
    """Compute the scene normalization from training cameras only.

    Validation and held-out cameras must be transformed with the returned
    parameters, but must never contribute to their estimation.
    """
    if not train_names:
        raise ValueError("train_names must not be empty")
    missing = [name for name in train_names if name not in camera_centers]
    if missing:
        raise KeyError(f"missing training camera centers: {missing[:5]}")

    centers = np.stack([np.asarray(camera_centers[name], dtype=np.float64) for name in train_names])
    if centers.ndim != 2 or centers.shape[1] != 3 or not np.isfinite(centers).all():
        raise ValueError("training camera centers must be finite 3D vectors")

    center = centers.mean(axis=0)
    radius = float(np.linalg.norm(centers - center, axis=1).max())
    if not np.isfinite(radius) or radius <= np.finfo(np.float64).eps:
        raise ValueError("training camera centers must span a non-zero radius")
    return center, radius


def track_is_train_only(track_image_ids: Sequence[int], train_image_ids: set[int]) -> bool:
    """Return true only when a sparse point has a non-empty, train-only track."""
    return bool(track_image_ids) and set(track_image_ids).issubset(train_image_ids)
