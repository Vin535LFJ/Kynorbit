"""TR-007 / G-001 M2-B tests: static per-object scene manifest, provenance and dev evaluation evidence.

Pure stdlib checks over the committed artifacts (no numpy / cv2 / torch needed in CI).
"""
from __future__ import annotations

import json
import math
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
OBJECTS_DIR = PROJECT_ROOT / "04-experiments" / "G-001-VIDEO-GAME-SCENE" / "artifacts" / "m2" / "objects"
SCENE_PATH = OBJECTS_DIR / "scene_static.json"
SUMMARY_PATH = OBJECTS_DIR / "m2b_scene_summary.json"
DEV_PATH = OBJECTS_DIR / "m2b_dev_results.json"

EXPECTED_OBJECTS = [
    "wall_back",
    "baseboard",
    "floor_wood",
    "rug",
    "cabinet_wood",
    "plant_basket",
    "plant_foliage",
    "sofa",
    "cushion",
    "blanket_knit",
]


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


class StaticObjectManifestTests(unittest.TestCase):
    def setUp(self) -> None:
        self.scene = load_json(SCENE_PATH)

    def test_manifest_declares_arbitrary_units_and_planning_camera(self) -> None:
        scene = self.scene
        self.assertEqual("g001_m2b_static_scene_manifest", scene["kind"])
        self.assertEqual("arbitrary_scene_units", scene["units"]["scale"])
        self.assertEqual(1.0, scene["units"]["camera_height_units"])
        camera = scene["camera"]
        self.assertEqual("ESTIMATED_ASSUMED_NOT_CALIBRATED", camera["status"])
        self.assertEqual(55.0, camera["fov_x_deg"])
        self.assertEqual([35, 75], camera["fov_x_candidate_range_deg"])
        self.assertAlmostEqual(1229.4, camera["f_px_1280x720"], places=2)
        self.assertEqual([640.0, 360.0], camera["principal_point_px"])
        self.assertAlmostEqual(17.76, camera["pitch_down_deg"], places=2)

    def test_all_expected_objects_present_with_ids_transforms_geometry_material_provenance(self) -> None:
        objects = self.scene["objects"]
        self.assertEqual(EXPECTED_OBJECTS, [obj["object_id"] for obj in objects])
        self.assertEqual(list(range(1, len(EXPECTED_OBJECTS) + 1)), [obj["index"] for obj in objects])
        for obj in objects:
            oid = obj["object_id"]
            transform = obj["transform"]
            self.assertEqual(3, len(transform["position"]), oid)
            self.assertEqual([0.0, 0.0, 0.0], transform["rotation_euler_deg"], oid)
            self.assertEqual([1.0, 1.0, 1.0], transform["scale"], oid)
            geometry = obj["geometry"]
            self.assertIn(geometry["type"], {"plane_quad", "box", "cylinder"}, oid)
            vertices = geometry["vertices"]
            self.assertGreaterEqual(len(vertices), 4, oid)
            for vertex in vertices:
                self.assertEqual(3, len(vertex), oid)
                self.assertTrue(all(math.isfinite(c) for c in vertex), oid)
            for face in geometry["faces"]:
                self.assertGreaterEqual(len(face), 3, oid)
                self.assertTrue(all(0 <= idx < len(vertices) for idx in face), oid)
            material = obj["material"]
            self.assertEqual("view_dependent_texture_from_build_frames", material["type"], oid)
            texture_path = OBJECTS_DIR / material["texture_uri"]
            self.assertTrue(texture_path.is_file(), f"{oid} texture missing: {texture_path}")
            self.assertGreater(texture_path.stat().st_size, 0, oid)
            self.assertEqual(3, len(material["median_rgb"]), oid)
            provenance = obj["provenance"]
            self.assertGreater(provenance["mask_pixels"], 0, oid)
            self.assertEqual("inferred", provenance["unobserved_marking"], oid)
            self.assertGreater(len(provenance["unobserved_parts"]), 0, oid)
            self.assertIn("not_metric", provenance["geometry_status"], oid)

    def test_world_bbox_matches_transform_plus_local_vertices(self) -> None:
        for obj in self.scene["objects"]:
            position = obj["transform"]["position"]
            local_min = obj["geometry"]["bbox_local_min"]
            local_max = obj["geometry"]["bbox_local_max"]
            for axis in range(3):
                self.assertAlmostEqual(obj["world_bbox_min"][axis], position[axis] + local_min[axis], places=4, msg=obj["object_id"])
                self.assertAlmostEqual(obj["world_bbox_max"][axis], position[axis] + local_max[axis], places=4, msg=obj["object_id"])
                self.assertAlmostEqual(
                    obj["dimensions_units"][axis],
                    obj["world_bbox_max"][axis] - obj["world_bbox_min"][axis],
                    places=3,
                    msg=obj["object_id"],
                )

    def test_structural_planes_sit_on_floor_and_wall_planes(self) -> None:
        by_id = {obj["object_id"]: obj for obj in self.scene["objects"]}
        wall_z = self.scene["derived_constants"]["wall_distance_units"]
        floor = by_id["floor_wood"]
        self.assertAlmostEqual(0.0, floor["world_bbox_min"][1], places=6)
        self.assertAlmostEqual(0.0, floor["world_bbox_max"][1], places=6)
        wall = by_id["wall_back"]
        self.assertAlmostEqual(wall_z, wall["world_bbox_min"][2], places=6)
        self.assertAlmostEqual(wall_z, wall["world_bbox_max"][2], places=6)
        self.assertAlmostEqual(0.0, wall["world_bbox_min"][1], places=6)
        rug = by_id["rug"]
        self.assertGreaterEqual(rug["world_bbox_min"][1], 0.0)
        self.assertLessEqual(rug["world_bbox_max"][1], 0.02)
        self.assertLess(rug["world_bbox_max"][2], wall_z)
        baseboard = by_id["baseboard"]
        self.assertAlmostEqual(0.0, baseboard["world_bbox_min"][1], places=6)
        self.assertLessEqual(baseboard["world_bbox_max"][1], 0.25)

    def test_all_pixels_assigned_and_mask_pixels_sum_to_frame(self) -> None:
        coverage = self.scene["coverage"]
        self.assertTrue(coverage["all_pixels_assigned"])
        self.assertEqual(0, coverage["pixels_unassigned"])
        self.assertEqual(1280 * 720, coverage["pixels_assigned_to_objects"])
        self.assertEqual(1280 * 720, sum(obj["provenance"]["mask_pixels"] for obj in self.scene["objects"]))
        for name in ("object_id_map.png", "canonical_class_map.png", "object_id_map_palette.json"):
            self.assertTrue((OBJECTS_DIR / name).is_file(), name)
        palette = load_json(OBJECTS_DIR / "object_id_map_palette.json")
        self.assertEqual("background", palette["0"])
        self.assertEqual(EXPECTED_OBJECTS, [palette[str(i)] for i in range(1, len(EXPECTED_OBJECTS) + 1)])

    def test_limitations_and_not_done_are_explicit(self) -> None:
        text = " ".join(self.scene["limitations"]).lower()
        self.assertIn("arbitrary scene units", text)
        self.assertIn("view-dependent", text)
        self.assertIn("inferred", text)
        joined = " ".join(self.scene["not_done"]).lower()
        self.assertIn("m3", joined)
        self.assertIn("m4", joined)


class StaticObjectDevEvaluationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.dev = load_json(DEV_PATH)
        self.summary = load_json(SUMMARY_PATH)

    def test_layered_object_render_is_lossless_and_matches_m2a_dev(self) -> None:
        config = self.dev["config"]
        self.assertTrue(config["lossless_decomposition"])
        self.assertEqual(0.0, config["max_abs_diff_composite_vs_canonical"])
        self.assertFalse(config["uses_dev_or_held_out_pixels_for_construction"])
        regression = self.dev["m2a_dev_regression"]
        self.assertTrue(regression["compared"])
        self.assertEqual(0.0, regression["max_abs_delta_vs_m2a_dev"])
        self.assertTrue(regression["identical_to_m2a_dev_within_1e-9"])

    def test_dev_split_scored_and_held_out_not_re_evaluated(self) -> None:
        self.assertEqual("development_frames", self.dev["split"])
        self.assertEqual(8, self.dev["summary"]["frames"])
        self.assertEqual(8, len(self.dev["per_frame"]))
        self.assertTrue(self.dev["all_thresholds_passed"])
        self.assertIn("NOT evaluated", self.dev["held_out"])
        self.assertIn("NOT evaluated", self.summary["held_out"])

    def test_summary_matches_scene_and_dev_files(self) -> None:
        scene = load_json(SCENE_PATH)
        self.assertEqual("g001-m2b-objects-proxy-v1", self.summary["config_id"])
        self.assertEqual(len(scene["objects"]), len(self.summary["objects"]))
        self.assertEqual([obj["object_id"] for obj in scene["objects"]], [obj["object_id"] for obj in self.summary["objects"]])
        self.assertTrue(self.summary["dev_evaluation"]["lossless_decomposition"])
        self.assertEqual(scene["coverage"]["all_pixels_assigned"], self.summary["coverage"]["all_pixels_assigned"])


if __name__ == "__main__":
    unittest.main()
