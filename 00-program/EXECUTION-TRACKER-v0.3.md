# Kynorbit 执行进度看板 v0.3

- **自动生成文件**：由 `scripts/update_progress.py` 根据 `09-dashboard/EXECUTION-PROGRESS.json` 生成，请勿手工改写状态。
- **更新时间**：2026-12-17T14:53:33+08:00
- **执行分支**：`execution/unified-kf-bm-tr-pd-v0.3`（基线 master `6b77bb8`）
- **计划文件**：[EXECUTION-PLAN-v0.3.md](EXECUTION-PLAN-v0.3.md)；任务基线：[IMPLEMENTATION-BACKLOG-v0.2.md](IMPLEMENTATION-BACKLOG-v0.2.md)

## 总体进度

- 任务总数：**37**
- 已完成 DONE：**18**（48.6%）
- 进行中/部分完成：**2**
- 就绪待执行 READY：**6**
- 阻塞/等待用户/延后：**9**
- 状态分布：`{'BLOCKED': 3, 'BLOCKED_LICENSE': 4, 'DONE': 18, 'IN_PROGRESS': 1, 'NOT_STARTED': 2, 'PARTIAL': 1, 'READY': 6, 'WAITING_USER': 2}`

## 分阶段进度

| 阶段 | 名称 | 完成/总数 | 进度 | 状态分布 |
|---|---|---:|---:|---|
| P0 | Baseline, branch protection and PR #14 integration | 2/2 | 100% | `{'DONE': 2}` |
| P1 | Contracts, integrity pipeline, resolver and coverage | 6/7 | 86% | `{'DONE': 6, 'PARTIAL': 1}` |
| P2 | Smoke and Small benchmark data packages + R-001 closure | 3/4 | 75% | `{'DONE': 3, 'WAITING_USER': 1}` |
| P3 | Product vertical slice (package builder, viewer, runner, E2E) | 5/5 | 100% | `{'DONE': 5}` |
| P4 | Medium dev data (office/courtyard) and held-out facade | 0/5 | 0% | `{'BLOCKED': 2, 'IN_PROGRESS': 1, 'READY': 2}` |
| P5 | Long sequence (G-001) and C-001 task suite | 2/4 | 50% | `{'DONE': 2, 'READY': 1, 'WAITING_USER': 1}` |
| P6 | Other technical routes, large-scale and final coverage | 0/10 | 0% | `{'BLOCKED': 1, 'BLOCKED_LICENSE': 4, 'NOT_STARTED': 2, 'READY': 3}` |

## 任务明细

| 阶段 | Task ID | 任务 | 状态 | 证据 | 备注 |
|---|---|---|---|---|---|
| P0 | KF-001 | Repository, environment and data-root snapshot | `DONE` | 09-dashboard/ENVIRONMENT-SNAPSHOT-2026-12-17.json | 2026-12-17 实查: Python 3.13.14, Node v22.23.4, npm 10.9.9, 7-Zip 24.09, RTX 4060 Laptop 8188MiB driver 617.71, D: 77G / E: 141G free, Chrome present, delivery_area 44 images + 2 archives present. |
| P0 | INT-001 | Integrate PR #14 (backlog, manifests, resolver) into integration branch | `DONE` | commit 82da55e | Merged pr14-review into execution/unified-kf-bm-tr-pd-v0.3; only .gitignore conflicted and both sections kept. |
| P1 | KF-002 | Dataset/Subset/Split/Benchmark/Integrity v1 contracts + fixtures | `DONE` | schemas/{dataset,dataset-subset,split,benchmark-definition,dataset-integrity}.schema.json; 5 valid + 9 invalid fixtures; ADR-0012 addendum; test_dataset_contracts.py | v1 contracts on the same DP0 validator; repo ETH3D manifests migrated to v1. |
| P1 | KF-003 | Integrity pipeline: archive test, safe extract, tree manifest, preflight | `DONE` | kynorbit-lab/src/kynorbit_lab/datasets.py pipeline; 05-datasets/reports/DS-ETH3D/delivery_area.integrity.json | 7z t + member inventory, safe extraction (temp dir, symlink/traversal rejection, atomic rename), per-file SHA-256 tree manifest, semantic preflight, Integrity Manifest; real delivery_area RESOLVABLE. |
| P1 | KF-004 | Unified Dataset Resolver/Manager CLI (list/fetch/verify/extract/preflight/resolve/status) | `DONE` | kynorbit-lab/scripts/dataset_manager.py list/fetch/verify/test/extract/preflight/resolve/status | Multi-root (KYNORBIT_DATA_ROOT / KYNORBIT_DATA_ROOTS / --extra-root), legacy D:/KynorbitData reuse, explicit fetch only, resumable .partial downloads, license gates. |
| P1 | KF-005 | Project-local data layout and gitignore rules | `DONE` | data/README.md; .gitignore /data/datasets/ /data/cache/ /data/runs/ /data/models/ /data/tmp/ | Project-local data layout documented and ignored; legacy D:/KynorbitData reused via KYNORBIT_DATA_ROOT. |
| P1 | KF-006 | License gates per data/model/code/annotation asset | `DONE` | 05-datasets/LICENSE-GATES.json; resolver.check_license() | Per-asset gates for data/code/weights/annotations/derivatives/redistribution/commercial; AIST++, KITTI-360, R-002 weights and G-001 video stay blocked with reasons. |
| P1 | KF-007 | Machine-generated Benchmark Coverage matrix | `DONE` | scripts/generate_benchmark_coverage.py; 05-datasets/BENCHMARK-COVERAGE.{json,md} | Matrix derived from manifests, integrity reports, license gates, dataset and experiment registries; 7 entries, no hand-written status. Smoke tier now PREFLIGHTED (derived subsets do not inherit parent experiment status). |
| P1 | PD-001 | Complete DP0 contracts and review ADR-0012 | `PARTIAL` | ADR-0012 review addendum (PROPOSED) | DP0 four schemas + five new v1 contracts, fixtures and tests complete; ADR-0012 stays PROPOSED pending user acceptance. |
| P2 | BM-001 | Smoke: fixed 4-6 image delivery_area subset + synthetic PLY/GLB package | `DONE` | kynorbit-lab/scripts/build_smoke_subset.py; 05-datasets/splits/eth3d-delivery-area-smoke-v1.json; 05-datasets/reports/DS-ETH3D/delivery_area-smoke-4to6.{integrity,preflight}.json | Fixed 5-image subset (DSC_0676/0677/0707/0708/0709) selected by deterministic camera-centre cluster; hardlinked images + filtered images.txt + cameras.txt; frozen split with content hash; preflight RESOLVABLE; synthetic PLY/GLB offline package already committed under viewer/fixtures. |
| P2 | BM-002 | Small: full delivery_area 44-image dataset package and preflight | `DONE` | 05-datasets/reports/DS-ETH3D/delivery_area.{integrity,preflight}.json; 05-datasets/manifests/DS-ETH3D/dataset.manifest.json; 05-datasets/splits/eth3d-delivery-area-dev-v1.json (frozen, 44 images, content_sha256 c6879d36); commit 660c721 | Frozen 44-image dev split with per-image SHA-256; top-level DS-ETH3D dataset manifest referencing 5 subset manifests; list_subsets/coverage skip non-subset manifests; dataset_manager list/resolve verified (RESOLVED D:/KynorbitData/ETH3D/extracted/delivery_area). |
| P2 | TR-001 | R-001 final closure and reproducible report | `WAITING_USER` | 04-experiments/R-001-ETH3D/TR-001-FINAL-CLOSURE.md; artifacts/evaluation-{1200,2400}/results.json; artifacts/independent-dense-{1200,2400}/evaluation/results.json; D:/KynorbitScenes/r001-delivery-area-independent-2400-v2 (validated, separate pointcloud/mesh quality reports) | Technical closure complete: official fused point-cloud eval (4 runs), separate point-cloud/mesh reports, previews, resource report, Scene Package and reproducible commands. User visual acceptance and Mesh quality gate remain WAITING_USER. |
| P2 | TR-002 | R-001 delivery_area resolved through Dataset Resolver (reuse existing data) | `DONE` | resolve -> D:/KynorbitData/ETH3D/extracted/delivery_area | No re-download; archives verified by pinned SHA-256, tree verified against Integrity Manifest. |
| P3 | PD-002 | Reusable Scene Package Builder (generalize build_r001_readiness_package.py) | `DONE` | schemas/scene-package-spec.schema.json; kynorbit-lab/src/kynorbit_lab/scene_package.py; kynorbit-lab/scripts/build_scene_package.py; 04-experiments/R-001-ETH3D/scene-packages/independent-2400.spec.json; 04-experiments/R-001-ETH3D/scene-packages/independent-2400.build-evidence.json | 通用 Scene Package Builder 完成: scene_package_spec v1 契约 + 语义校验 + 3 个指标适配器(eth3d_fused_point_cloud/mesh_diagnostics/explicit) + build_scene_package.py CLI(命名 source root, 拒绝绝对路径)。真实构建 D:/KynorbitScenes/r001-delivery-area-independent-2400-v2 通过 validate_scene_package; 3 个资产 SHA-256 与手工包完全一致, 点云 18 项指标一致, 网格 17 项指标数值一致(仅 2 个来源点云诊断指标改名)。15 个新测试全通过。 |
| P3 | PD-003 | Resolver integration into runner/builder/viewer | `DONE` | commit 362986b; kynorbit-lab/src/kynorbit_lab/scene_package.py resolve_dataset_root; build_scene_package.py --data-root/--extra-root; 3 DatasetRoot tests | Reserved DATASET source root resolves via Dataset Resolver (load_subset + check_license + resolve); runner passes --data-root/--extra-root to builder; viewer keeps relative URIs only. Real delivery_area resolves to D:/KynorbitData/ETH3D/extracted/delivery_area. |
| P3 | PD-004 | Browser Viewer v0.1 productization | `DONE` | viewer/src/main.ts progress + manifest version; viewer/evidence/{synthetic-viewer,r001-2400-viewer}-state.json; npm test 8 passed; npm run test:server 4 passed; npm run build PASS; browser-check synthetic + real v2 PASS | Viewer v0.1: PLY point cloud + GLB mesh, orbit/zoom/pan, fit/reset, per-layer visibility, asset load progress (loaded/total/percent), manifest version + provenance/hash/coords/rights, separate point-cloud/mesh quality reports, error states (missing/hash/schema), performance stats (cold load, FPS, frame time). Real v2 package: 3,368,012-point PLY + 79,999-tri GLB loaded, cold load 2140 ms, 16.6 FPS, 0 console errors; user visual acceptance still PENDING. |
| P3 | PD-005 | Runner v0 with allowlisted r001.scene-package workflow | `DONE` | commit 488c43b; kynorbit-lab/scripts/kynorbit_runner.py; kynorbit-lab/tests/test_kynorbit_runner.py; schemas/run-spec.schema.json | Runner v0: Run Spec schema+semantics validation, workflow allowlist (r001.scene-package only), argv array without shell, refuses reused run dir, runs root must be outside Git, writes Run Manifest + logs + SUCCESS/PARTIAL/FAILED/BLOCKED; 10 new tests. |
| P3 | PD-006 | G3 end-to-end acceptance: Resolver -> RunSpec -> Runner -> Package -> Viewer -> Quality | `DONE` | 04-experiments/R-001-ETH3D/artifacts/g3-e2e/{README.md,run-report.json,e2e-evidence.json}; viewer/evidence/g3-e2e-viewer{,-reopen}-state.json; run D:/KynorbitRuns/G3/r001.scene-package/g3-r001-independent-2400-v1; package D:/KynorbitScenes/g3-r001-independent-2400 | New Run via Runner v0 (SUCCESS, 0 manifest errors) resolved DATASET root via Resolver, built new package (3 assets hash-verified, 2 separate quality reports), validated ok, loaded in viewer twice (ready, 0 errors, 3,368,012-pt PLY + 79,999-tri GLB, 2 reports, cold load ~2.1s); reopen state identical (hashes/scene/reports). User visual acceptance pending. |
| P4 | PD-007 | Multi-scene reuse across delivery_area/office/courtyard | `READY` | - | - |
| P4 | TR-005 | B1.1 multi-scene traditional reconstruction tooling + office/courtyard 1200px | `IN_PROGRESS` | kynorbit-lab/scripts/{download_eth3d,validate_r001_dataset,run_r001_mvs}.py scene parameterization; tests: 7 new multi-scene tests (office 26 / courtyard 38); full suite 114 OK (1 skipped) | Tooling parameterized: downloader --scene, validator scene-aware expected image count from tracked manifest, MVS runner scene-aware archive manifest and preflight. Next: office/courtyard downloads, preflight, split freeze and 1200 px runs. |
| P4 | TR-006 | B1.2 facade held-out final validation after config freeze | `BLOCKED` | - | - |
| P4 | BM-003 | Medium: download, verify, preflight office + courtyard and run 1200px | `READY` | - | - |
| P4 | BM-004 | Medium held-out: facade after freeze | `BLOCKED` | - | - |
| P5 | TR-007 | G-001 M1 closeout, render test set freeze and M2-M5 | `READY` | - | - |
| P5 | TR-008 | C-001 task suite and T01/T04/T05 pilot | `WAITING_USER` | TASK-SUITE/pilot-runs/C001-T0{1,4,5}/run_report.json | Task suite + automated pilot (create T01 -> edit T04 -> combine/deliver T05) complete; visual rubric review and C-001 formal experiment remain WAITING_USER. |
| P5 | BM-005 | Long sequence: G-001 frozen 361-frame render-fidelity test set | `DONE` | 04-experiments/G-001-VIDEO-GAME-SCENE/RENDER-FIDELITY-TESTSET.json (FROZEN, 361 frames enumerated); artifacts/m1/testset_pilot.json; artifacts/m1/masks_v8/; kynorbit-lab/scripts/g001_testset_pilot.py | Frozen 361-frame test set: 30 masked 2fps samples split 11 build / 8 dev / 8 held-out / 3 excluded mask-limited (f_020/21/26); frame IDs frame_001..frame_361, timestamps, mask SHA-256, camera NOT_DETERMINED (FOV 35-75 candidate), no crop 1280x720, bt709 decode/sRGB, arbitrary units. Pilot on 8 dev frames with background-only baseline: full PSNR 23.23/SSIM 0.895, static 29.05/0.922, dynamic 11.05/0.409; frozen thresholds PSNR>=23 full / >=30 static, SSIM>=0.895 full / >=0.932 static; dynamic and LPIPS pending (tool not installed). f_021 improved mask v8 integrated. |
| P5 | BM-010 | C-001 procedural task dataset T01-T05 (pilot T01/T04/T05) | `DONE` | 04-experiments/C-001-PROCEDURAL-ENVIRONMENT/TASK-SUITE/TASK-SUITE-MANIFEST.json; TASK-SUITE/tasks/C001-T0{1..5}.task.json; visual-rubric.json; pilot-runs/C001-T0{1,4,5}; kynorbit-lab/scripts/c001_task_suite.py; tests/test_c001_task_suite.py (5 tests) | Frozen C-001 task suite v0.1 with 5 deterministic tasks (T01 room, T02 street block, T03 terrain, T04 prop edit, T05 combined+camera). Pure-stdlib generator produces schema-valid Scene/Asset/Quality manifests + GLB + assertions + run reports. Pilot T01/T04/T05 SUCCESS (9/9, 14/14, 13/13); T02/T03 verified 8/8, 7/7 in temp. No external assets. Human visual rubric PENDING. |
| P6 | PD-008 | Dashboard and status sync including skipped GPU jobs | `READY` | - | - |
| P6 | TR-003 | R-003 3DGS license gate, split freeze and controlled run | `READY` | - | - |
| P6 | TR-004 | R-002 VGGT-Omega license/hardware gate and smoke | `BLOCKED` | - | - |
| P6 | TR-009 | H-001 AIST++ minimal dynamic human experiment | `BLOCKED_LICENSE` | - | - |
| P6 | TR-010 | D-001 KITTI-360 minimal multi-sensor experiment | `BLOCKED_LICENSE` | - | - |
| P6 | BM-006 | Long sequence: AIST++ minimal synchronized 9-view sequence | `BLOCKED_LICENSE` | - | - |
| P6 | BM-007 | Long sequence: KITTI-360 minimal multi-sensor sequence | `BLOCKED_LICENSE` | - | - |
| P6 | BM-008 | Large-scale: more ETH3D high-res training scenes | `NOT_STARTED` | - | - |
| P6 | BM-009 | Large-scale: AIST++/KITTI-360 expansion | `NOT_STARTED` | - | - |
| P6 | BM-011 | Five-tier benchmark coverage acceptance report | `READY` | - | - |
