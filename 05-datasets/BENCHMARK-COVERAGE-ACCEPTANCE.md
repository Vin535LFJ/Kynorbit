# Benchmark Coverage 五档验收报告（自动生成）

- **生成器：** `scripts/generate_benchmark_acceptance_report.py`（请勿手工编辑）
- **来源：** Benchmark Coverage、subset manifest、Dataset/Experiment Registry、License Gates、G-001 测试集、C-001 任务集、执行进度与人工验收状态
- **完整档位：** SMOKE, SMALL
- **未完成档位：** MEDIUM, LONG_SEQUENCE, LARGE_SCALE

## 五档总览

| 档位 | 说明 | 状态 | 数据/任务包 | 已下载 | 完整/预检 | 代码可加载 | 真实运行 | 用户验收 |
|---|---|---|---|---|---|---|---|---|
| SMOKE | 冒烟：最小可加载数据包与离线 Fixtures | `COMPLETE` | PREFLIGHTED | 是 | 是 | 是 | Smoke 加载链路已验证；无基准质量运行 | 不适用（仅加载链路） |
| SMALL | 小规模：ETH3D delivery_area 44 图历史 Dev Baseline | `COMPLETE` | EVALUATED | 是 | 是 | 是 | R-001 Known-Pose/Independent Dense 已运行 | 点云 PARTIAL / Mesh PARTIAL |
| MEDIUM | 中规模：office + courtyard Dev / facade held-out | `INCOMPLETE` | EVALUATED, SOURCE_LINKED | 是 | 是 | 是 | office (independent SfM-Dense) + courtyard (known-pose dense) 1200px 已运行并官方评价；facade held-out 未下载 | PENDING（office/courtyard 视觉验收未给） |
| LONG_SEQUENCE | 长序列：G-001 361 帧 / AIST++ / KITTI-360 | `INCOMPLETE` | BLOCKED_LICENSE | 否 | 否 | 否 | G-001 M1 已运行；M2-M5 未运行；AIST++/KITTI-360 未运行 | G-001 M1 收口确认 ACCEPTED（最终视觉验收 PENDING）；C-001 pilot REJECTED |
| LARGE_SCALE | 大规模：ETH3D 多场景扩展 / AIST++ / KITTI-360 扩展 | `INCOMPLETE` | EVALUATED | 否 | 否 | 否 | 未运行 | — |

## 分档明细

### SMOKE — 冒烟：最小可加载数据包与离线 Fixtures

- **状态：** `COMPLETE`

#### DS-ETH3D / delivery_area-smoke-4to6

- **角色：** SMOKE
- **覆盖率状态：** `PREFLIGHTED`
- **许可决定：** ALLOWED_RESEARCH_ONLY
- **数据位置（逻辑）：** `{"managed_relative_path": "datasets/DS-ETH3D/delivery_area-smoke", "extracted_directory": "extracted/delivery_area-smoke", "legacy_root_relative_path": null, "legacy_extracted_directory": null, "note": "Resolved through KYNORBIT_DATA_ROOT / configured data roots; no machine absolute paths are stored in manifests."}`
- **获取方式：** `{"official_dataset_url": "https://www.eth3d.net/datasets", "archives": [], "derived_from_subset": "delivery_area"}`
- **已下载：** 是 · **完整/预检：** 是 · **split 冻结：** 是 · **代码可加载：** 是
- **指标：** schema_and_hash_checks_passed, mesh_load_checks_passed
- **证据：** 05-datasets/LICENSE-GATES.json#DS-ETH3D; 05-datasets/manifests/DS-ETH3D/delivery_area-smoke-4to6.manifest.json; 05-datasets/reports/DS-ETH3D/delivery_area-smoke-4to6.integrity.json
- **说明：** derived subset preflighted; parent experiment results do not transfer

- **补充证据：** `{"offline_synthetic_fixture": "viewer/fixtures/synthetic-package (PLY point cloud + GLB mesh; no network required)", "real_smoke_subset": "DS-ETH3D/delivery_area-smoke-4to6 (5 images, frozen split, preflight passed)", "metrics_note": "schema/hash checks and viewer mesh-load checks only; not benchmark-quality evaluation"}`

### SMALL — 小规模：ETH3D delivery_area 44 图历史 Dev Baseline

- **状态：** `COMPLETE`

#### DS-ETH3D / delivery_area

- **角色：** HISTORICAL_DEV_BASELINE
- **覆盖率状态：** `EVALUATED`
- **许可决定：** ALLOWED_RESEARCH_ONLY
- **数据位置（逻辑）：** `{"managed_relative_path": "datasets/DS-ETH3D/archive-pair-acquired-2026-12-16", "extracted_directory": "extracted/delivery_area", "legacy_root_relative_path": "ETH3D", "legacy_extracted_directory": "extracted/delivery_area", "note": "Resolved through KYNORBIT_DATA_ROOT / configured data roots; no machine absolute paths are stored in manifests."}`
- **获取方式：** `{"official_dataset_url": "https://www.eth3d.net/datasets", "archives": [{"file": "delivery_area_dslr_undistorted.7z", "url": "https://www.eth3d.net/data/delivery_area_dslr_undistorted.7z", "bytes": 478076254, "sha256": "9acf5efec4b99a69b89ebb87b403259730756c1a510307c92e5f2ce2d22658f3", "checksum_source": "LOCAL_HASH_PINNED"}, {"file": "delivery_area_dslr_scan_eval.7z", "url": "https://www.eth3d.net/data/delivery_area_dslr_scan_eval.7z", "bytes": 122553428, "sha256": "8e07f7a7956a41c1ecc18ca8a61d3fff274c080050301a1b7dff12a3ca5ed5d2", "checksum_source": "LOCAL_HASH_PINNED"}], "derived_from_subset": null}`
- **已下载：** 是 · **完整/预检：** 是 · **split 冻结：** 是 · **代码可加载：** 是
- **指标：** accuracy, completeness, f1, boundary_edge_ratio, connected_components
- **证据：** 05-datasets/LICENSE-GATES.json#DS-ETH3D; 05-datasets/manifests/DS-ETH3D/delivery_area.manifest.json; 05-datasets/reports/DS-ETH3D/delivery_area.integrity.json; 04-experiments/EXPERIMENT-REGISTRY.json#R-001; 04-experiments/EXPERIMENT-REGISTRY.json#R-003
- **说明：** experiment evaluated on this dataset

- **补充证据：** `{"frozen_dev_split": "05-datasets/splits/eth3d-delivery-area-dev-v1.json (44 images, dev-only)", "experiments_with_real_runs": [{"experiment_id": "R-001", "status": "KNOWN_POSE_AND_INDEPENDENT_SFM_DENSE_EVALUATED_VISUAL_ACCEPTANCE_PARTIAL_MESH_GATE_PARTIAL_2026_12_19"}, {"experiment_id": "R-003", "status": "PARTIAL_CONTROLLED_BASELINE_DONE_HELD_OUT_EVALUATED_ONCE_DEV_SCENE_NOT_RUN"}], "human_acceptance": "PARTIAL", "mesh_gate": "PARTIAL"}`

### MEDIUM — 中规模：office + courtyard Dev / facade held-out

- **状态：** `INCOMPLETE`

#### DS-ETH3D / office

- **角色：** DEV
- **覆盖率状态：** `EVALUATED`
- **许可决定：** ALLOWED_RESEARCH_ONLY
- **数据位置（逻辑）：** `{"managed_relative_path": "datasets/DS-ETH3D/official-archive-metadata-snapshot-2026-12-17", "extracted_directory": "extracted/office", "legacy_root_relative_path": "ETH3D", "legacy_extracted_directory": "extracted/office", "note": "Resolved through KYNORBIT_DATA_ROOT / configured data roots; no machine absolute paths are stored in manifests."}`
- **获取方式：** `{"official_dataset_url": "https://www.eth3d.net/datasets", "archives": [{"file": "office_dslr_undistorted.7z", "url": "https://www.eth3d.net/data/office_dslr_undistorted.7z", "bytes": 288765137, "sha256": "316c0c10c79cc173e4b5c26102fed3caedbde7e1865fd896ae15423f0f8cf04c", "checksum_source": "LOCAL_HASH_PINNED_FIRST_ACQUISITION"}, {"file": "office_dslr_scan_eval.7z", "url": "https://www.eth3d.net/data/office_dslr_scan_eval.7z", "bytes": 153021449, "sha256": "25ff6d0f2d421896e8391ad0484ad918a1fab597c6dc37c85cfaa6675c5ece88", "checksum_source": "LOCAL_HASH_PINNED_FIRST_ACQUISITION"}], "derived_from_subset": null}`
- **已下载：** 是 · **完整/预检：** 是 · **split 冻结：** 是 · **代码可加载：** 是
- **指标：** accuracy, completeness, f1, boundary_edge_ratio
- **证据：** 05-datasets/LICENSE-GATES.json#DS-ETH3D; 05-datasets/manifests/DS-ETH3D/office.manifest.json; 05-datasets/reports/DS-ETH3D/office.integrity.json; 04-experiments/EXPERIMENT-REGISTRY.json#R-001; 04-experiments/EXPERIMENT-REGISTRY.json#R-003
- **说明：** experiment evaluated on this dataset

#### DS-ETH3D / courtyard

- **角色：** DEV
- **覆盖率状态：** `EVALUATED`
- **许可决定：** ALLOWED_RESEARCH_ONLY
- **数据位置（逻辑）：** `{"managed_relative_path": "datasets/DS-ETH3D/official-archive-metadata-snapshot-2026-12-17", "extracted_directory": "extracted/courtyard", "legacy_root_relative_path": "ETH3D", "legacy_extracted_directory": "extracted/courtyard", "note": "Resolved through KYNORBIT_DATA_ROOT / configured data roots; no machine absolute paths are stored in manifests."}`
- **获取方式：** `{"official_dataset_url": "https://www.eth3d.net/datasets", "archives": [{"file": "courtyard_dslr_undistorted.7z", "url": "https://www.eth3d.net/data/courtyard_dslr_undistorted.7z", "bytes": 500990569, "sha256": "9dc3126363bc89b229e2b564c7725f1b858a52b46a5452ccfb9e9eb8e72ba26d", "checksum_source": "LOCAL_HASH_PINNED_FIRST_ACQUISITION"}, {"file": "courtyard_dslr_scan_eval.7z", "url": "https://www.eth3d.net/data/courtyard_dslr_scan_eval.7z", "bytes": 182151847, "sha256": "d1d335d6c0710e2a2ee8e3d1268d03cf6feb625cbff25c568a1eb90e90637ca7", "checksum_source": "LOCAL_HASH_PINNED_FIRST_ACQUISITION"}], "derived_from_subset": null}`
- **已下载：** 是 · **完整/预检：** 是 · **split 冻结：** 是 · **代码可加载：** 是
- **指标：** accuracy, completeness, f1, boundary_edge_ratio
- **证据：** 05-datasets/LICENSE-GATES.json#DS-ETH3D; 05-datasets/manifests/DS-ETH3D/courtyard.manifest.json; 05-datasets/reports/DS-ETH3D/courtyard.integrity.json; 04-experiments/EXPERIMENT-REGISTRY.json#R-001; 04-experiments/EXPERIMENT-REGISTRY.json#R-003
- **说明：** experiment evaluated on this dataset

#### DS-ETH3D / facade

- **角色：** HELD_OUT
- **覆盖率状态：** `SOURCE_LINKED`
- **许可决定：** ALLOWED_RESEARCH_ONLY
- **数据位置（逻辑）：** `{"managed_relative_path": "datasets/DS-ETH3D/official-archive-metadata-snapshot-2026-12-17", "extracted_directory": "extracted/facade", "legacy_root_relative_path": "ETH3D", "legacy_extracted_directory": "extracted/facade", "note": "Resolved through KYNORBIT_DATA_ROOT / configured data roots; no machine absolute paths are stored in manifests."}`
- **获取方式：** `{"official_dataset_url": "https://www.eth3d.net/datasets", "archives": [{"file": "facade_dslr_undistorted.7z", "url": "https://www.eth3d.net/data/facade_dslr_undistorted.7z", "bytes": 1252088400, "sha256": null, "checksum_source": "PENDING_FIRST_ACQUISITION"}, {"file": "facade_dslr_scan_eval.7z", "url": "https://www.eth3d.net/data/facade_dslr_scan_eval.7z", "bytes": 176517224, "sha256": null, "checksum_source": "PENDING_FIRST_ACQUISITION"}], "derived_from_subset": null}`
- **已下载：** 否 · **完整/预检：** 否 · **split 冻结：** 否 · **代码可加载：** 否
- **指标：** accuracy, completeness, f1, boundary_edge_ratio
- **证据：** 05-datasets/LICENSE-GATES.json#DS-ETH3D; 05-datasets/manifests/DS-ETH3D/facade.manifest.json
- **说明：** official URL and expected bytes checked; not acquired

- **补充证据：** `{"dev_scenes": ["office (26 images)", "courtyard (38 images)"], "dev_scene_runs": [{"scene": "office", "route": "independent SfM-Dense 1200px", "registered_images": 19, "f1_at_5cm": 0.292, "evidence": "04-experiments/R-001-ETH3D/artifacts/office-independent-dense-1200/evaluation-results.json"}, {"scene": "courtyard", "route": "known-pose dense 1200px (4-camera calibration; multi-camera independent SfM pending)", "images": 38, "f1_at_5cm": 0.736, "evidence": "04-experiments/R-001-ETH3D/artifacts/courtyard-dense-1200/evaluation-results.json"}], "held_out_scene": "facade (76 images) — must not be downloaded or tuned before config/split/evaluator freeze", "acquisition_task_status": "DONE", "held_out_task_status": "BLOCKED"}`

### LONG_SEQUENCE — 长序列：G-001 361 帧 / AIST++ / KITTI-360

- **状态：** `INCOMPLETE`

#### DS-MGTV-CAT-VIDEO / G-001-361-frames

- **角色：** LONG_SEQUENCE
- **覆盖率状态：** `BLOCKED_LICENSE`
- **许可决定：** BLOCKED_LICENSE_FOR_BENCHMARK
- **数据位置（逻辑）：** `{"note": "no subset manifest (task package or planned dataset)"}`
- **获取方式：** `{"note": "no manifest"}`
- **已下载：** 否 · **完整/预检：** 否 · **split 冻结：** 否 · **代码可加载：** 否
- **指标：** source_view_psnr, temporal_consistency_drift
- **证据：** 05-datasets/LICENSE-GATES.json#DS-MGTV-CAT-VIDEO
- **说明：** Upstream content rights are not independently verified; upload permission is not a content license.

- **补充证据：** `{"g001_test_set": {"status": "FROZEN", "frames": 361, "masked_samples": 30, "splits": {"build_reference_frames": 11, "development_frames": 8, "held_out_validation_frames": 8, "known_mask_limitation_frames": 3}, "frozen": true}, "c001_task_suite": {"suite_version": "v0.1", "frozen": true, "tasks": ["C001-T01", "C001-T02", "C001-T03", "C001-T04", "C001-T05"], "pilot_round_1": ["C001-T01", "C001-T04", "C001-T05"]}, "license_blocked": [{"asset_id": "DS-MGTV-CAT-VIDEO", "decision": "BLOCKED_LICENSE_FOR_BENCHMARK", "blocker": "Upstream content rights are not independently verified; upload permission is not a content license."}, {"asset_id": "DS-AISTPP", "decision": "BLOCKED_LICENSE", "blocker": "Video access requires an AIST application and the SMPL body model has an independent license; neither has been completed."}, {"asset_id": "DS-KITTI360", "decision": "BLOCKED_LICENSE", "blocker": "Registration, purpose declaration and privacy review have not been completed by the user."}], "blocked_tasks": {"BM-006": "BLOCKED_LICENSE", "BM-007": "BLOCKED_LICENSE", "TR-009": "BLOCKED_LICENSE", "TR-010": "BLOCKED_LICENSE"}}`

### LARGE_SCALE — 大规模：ETH3D 多场景扩展 / AIST++ / KITTI-360 扩展

- **状态：** `INCOMPLETE`

#### DS-ETH3D / delivery_area

- **角色：** LARGE_SCALE
- **覆盖率状态：** `EVALUATED`
- **许可决定：** ALLOWED_RESEARCH_ONLY
- **数据位置（逻辑）：** `{"managed_relative_path": "datasets/DS-ETH3D/archive-pair-acquired-2026-12-16", "extracted_directory": "extracted/delivery_area", "legacy_root_relative_path": "ETH3D", "legacy_extracted_directory": "extracted/delivery_area", "note": "Resolved through KYNORBIT_DATA_ROOT / configured data roots; no machine absolute paths are stored in manifests."}`
- **获取方式：** `{"official_dataset_url": "https://www.eth3d.net/datasets", "archives": [{"file": "delivery_area_dslr_undistorted.7z", "url": "https://www.eth3d.net/data/delivery_area_dslr_undistorted.7z", "bytes": 478076254, "sha256": "9acf5efec4b99a69b89ebb87b403259730756c1a510307c92e5f2ce2d22658f3", "checksum_source": "LOCAL_HASH_PINNED"}, {"file": "delivery_area_dslr_scan_eval.7z", "url": "https://www.eth3d.net/data/delivery_area_dslr_scan_eval.7z", "bytes": 122553428, "sha256": "8e07f7a7956a41c1ecc18ca8a61d3fff274c080050301a1b7dff12a3ca5ed5d2", "checksum_source": "LOCAL_HASH_PINNED"}], "derived_from_subset": null}`
- **已下载：** 否 · **完整/预检：** 否 · **split 冻结：** 否 · **代码可加载：** 否
- **指标：** f1, run_resource_hours
- **证据：** 05-datasets/LICENSE-GATES.json#DS-ETH3D; 05-datasets/manifests/DS-ETH3D/delivery_area.manifest.json; 05-datasets/reports/DS-ETH3D/delivery_area.integrity.json; 04-experiments/EXPERIMENT-REGISTRY.json#R-001; 04-experiments/EXPERIMENT-REGISTRY.json#R-003
- **说明：** experiment evaluated on this dataset [reuses delivery_area SMALL evidence; not a standalone large-scale package]

- **补充证据：** `{"large_scale_tasks": {"BM-008": "NOT_STARTED", "BM-009": "NOT_STARTED"}, "note": "No large-scale multi-scene or multi-subject package has been acquired; the LARGE_SCALE row reuses delivery_area evaluation evidence and must not be read as a completed large-scale tier."}`

## 结论

- 只有具备真实数据/任务包、完整性预检通过且可被代码解析的档位才可能标记为 COMPLETE；预检通过不等于质量或人工验收通过。
- 未获取数据或仅登记官方链接的档位保持 INCOMPLETE；许可未确认的档位保持 BLOCKED_LICENSE，不绕过授权。
- 人工视觉验收与权利决定不由 AI 自动 PASS，见 `09-dashboard/HUMAN-ACCEPTANCE.json`。
