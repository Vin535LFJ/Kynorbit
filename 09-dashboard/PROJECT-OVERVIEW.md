# Generated Kynorbit Dashboard

> Generated from the canonical JSON registries and status files. Do not hand-edit this file.

## Projects

| ID | Project | Repository | Lifecycle | Role |
|---|---|---|---|---|
| `KYN-LAB` | Kynorbit Lab | `kynorbit-lab` | `ACTIVE` | 实验编排、基准数据、复现脚手架、指标和结果汇总 |
| `KYN-RECON` | Kynorbit Recon | `kynorbit-recon` | `PLANNED` | 静态实景重建：摄影测量、LiDAR、点云、Mesh、NeRF、3DGS |
| `KYN-MOTION` | Kynorbit Motion | `kynorbit-motion` | `PLANNED` | 动态人体与对象重建：姿态、Rig、动作迁移、动态场景/4D |
| `KYN-FORGE` | Kynorbit Forge | `kynorbit-forge` | `PLANNED` | AI 驱动程序化创造：几何、建筑、城市、材质、场景和交互式生成 |
| `KYN-CORE` | Kynorbit Core | `kynorbit-core` | `DEFERRED` | 验证后提取公共场景元数据、对象契约和运行时接口 |
| `KYN-STUDIO` | Kynorbit Studio | `kynorbit-studio` | `DEFERRED` | 可视化预览、编辑、结果对照、标注和验收工作台 |

## Experiments

| ID | Name | Status | Target | Datasets |
|---|---|---|---|---|
| `R-001` | ETH3D Indoor Reconstruction Baseline | `KNOWN_POSE_AND_INDEPENDENT_SFM_DENSE_EVALUATED_VISUAL_ACCEPTANCE_PARTIAL_MESH_GATE_PARTIAL_2026_12_19` | `KYN-RECON` | DS-ETH3D |
| `R-002` | VGGT-Omega Geometry Recovery | `PLANNED` | `KYN-RECON` | DS-ETH3D |
| `R-003` | 3D Gaussian Splatting / Splatfacto | `PARTIAL_CONTROLLED_BASELINE_DONE_HELD_OUT_EVALUATED_ONCE_DEV_SCENE_NOT_RUN` | `KYN-RECON` | DS-ETH3D |
| `H-001` | AIST++ Dance to Editable Motion | `PLANNED` | `KYN-MOTION` | DS-AISTPP |
| `D-001` | KITTI-360 Road Scene Reconstruction | `PLANNED` | `KYN-RECON` | DS-KITTI360 |
| `C-001` | Language-to-Procedural Environment | `PILOT_REJECTED_REWORK_REQUIRED` | `KYN-FORGE` | — |
| `G-001` | Single Video / Reference Image to Editable Playable Scene | `M4_IN_PROGRESS_M4A_RUNTIME_FIRST_INCREMENT_DELIVERED` | `KYN-RECON` | DS-MGTV-CAT-VIDEO |

## Datasets

| ID | Name | Download | License |
|---|---|---|---|
| `DS-ETH3D` | ETH3D Multi-View Stereo / SLAM Benchmark | `ACQUIRED_ON_EPHEMERAL_GITHUB_RUNNER_AND_ACQUIRED_LOCALLY_FOR_R001_G0` | `USER_CONFIRMED_NONCOMMERCIAL_EXPERIMENTATION` |
| `DS-AISTPP` | AIST++ Dance Database | `NOT_DOWNLOADED` | `LEGAL_REVIEW_REQUIRED` |
| `DS-KITTI360` | KITTI-360 | `NOT_DOWNLOADED` | `LEGAL_REVIEW_REQUIRED` |
| `DS-MGTV-CAT-VIDEO` | User-provided mgtv AIGC cat living-room video (gcVideo_15_3, asset 2082695772019712) | `ACQUIRED_LOCAL_AND_COMMITTED_TO_G_001_ARTIFACTS` | `RIGHTS_NOT_INDEPENDENTLY_VERIFIED` |

## Execution progress

- Updated: `2026-12-19T11:38:07+08:00` · branch `execution/unified-kf-bm-tr-pd-v0.3` · plan `00-program/EXECUTION-PLAN-v0.3.md`
- Tasks DONE: **22/37** (59.5%)

| Phase | Name | DONE / Total | Status counts |
|---|---|---:|---|
| P0 | Baseline, branch protection and PR #14 integration | 2/2 | DONE=2 |
| P1 | Contracts, integrity pipeline, resolver and coverage | 7/7 | DONE=7 |
| P2 | Smoke and Small benchmark data packages + R-001 closure | 3/4 | DONE=3, PARTIAL=1 |
| P3 | Product vertical slice (package builder, viewer, runner, E2E) | 5/5 | DONE=5 |
| P4 | Medium dev data (office/courtyard) and held-out facade | 2/5 | BLOCKED=2, DONE=2, IN_PROGRESS=1 |
| P5 | Long sequence (G-001) and C-001 task suite | 2/4 | DONE=2, PARTIAL=2 |
| P6 | Other technical routes, large-scale and final coverage | 1/10 | BLOCKED=1, BLOCKED_LICENSE=4, DONE=1, NOT_STARTED=2, PARTIAL=2 |

## Benchmark coverage

| Tier | Dataset / Subset | Role | Status | License decision | Evidence |
|---|---|---|---|---|---|
| SMOKE | `DS-ETH3D/delivery_area-smoke-4to6` | SMOKE | `PREFLIGHTED` | ALLOWED_RESEARCH_ONLY | 05-datasets/LICENSE-GATES.json#DS-ETH3D; 05-datasets/manifests/DS-ETH3D/delivery_area-smoke-4to6.manifest.json; 05-datasets/reports/DS-ETH3D/delivery_area-smoke-4to6.integrity.json |
| SMALL | `DS-ETH3D/delivery_area` | HISTORICAL_DEV_BASELINE | `EVALUATED` | ALLOWED_RESEARCH_ONLY | 05-datasets/LICENSE-GATES.json#DS-ETH3D; 05-datasets/manifests/DS-ETH3D/delivery_area.manifest.json; 05-datasets/reports/DS-ETH3D/delivery_area.integrity.json; 04-experiments/EXPERIMENT-REGISTRY.json#R-001; 04-experiments/EXPERIMENT-REGISTRY.json#R-003 |
| MEDIUM | `DS-ETH3D/office` | DEV | `EVALUATED` | ALLOWED_RESEARCH_ONLY | 05-datasets/LICENSE-GATES.json#DS-ETH3D; 05-datasets/manifests/DS-ETH3D/office.manifest.json; 05-datasets/reports/DS-ETH3D/office.integrity.json; 04-experiments/EXPERIMENT-REGISTRY.json#R-001; 04-experiments/EXPERIMENT-REGISTRY.json#R-003 |
| MEDIUM | `DS-ETH3D/courtyard` | DEV | `EVALUATED` | ALLOWED_RESEARCH_ONLY | 05-datasets/LICENSE-GATES.json#DS-ETH3D; 05-datasets/manifests/DS-ETH3D/courtyard.manifest.json; 05-datasets/reports/DS-ETH3D/courtyard.integrity.json; 04-experiments/EXPERIMENT-REGISTRY.json#R-001; 04-experiments/EXPERIMENT-REGISTRY.json#R-003 |
| MEDIUM | `DS-ETH3D/facade` | HELD_OUT | `SOURCE_LINKED` | ALLOWED_RESEARCH_ONLY | 05-datasets/LICENSE-GATES.json#DS-ETH3D; 05-datasets/manifests/DS-ETH3D/facade.manifest.json |
| LONG_SEQUENCE | `DS-MGTV-CAT-VIDEO/G-001-361-frames` | LONG_SEQUENCE | `BLOCKED_LICENSE` | BLOCKED_LICENSE_FOR_BENCHMARK | 05-datasets/LICENSE-GATES.json#DS-MGTV-CAT-VIDEO |
| LARGE_SCALE | `DS-ETH3D/delivery_area` | LARGE_SCALE | `EVALUATED` | ALLOWED_RESEARCH_ONLY | 05-datasets/LICENSE-GATES.json#DS-ETH3D; 05-datasets/manifests/DS-ETH3D/delivery_area.manifest.json; 05-datasets/reports/DS-ETH3D/delivery_area.integrity.json; 04-experiments/EXPERIMENT-REGISTRY.json#R-001; 04-experiments/EXPERIMENT-REGISTRY.json#R-003 |

## Data integrity and preflight

| Dataset / Subset | Version | Integrity | Preflight | Split frozen | Integrity report |
|---|---|---|---|---|---|
| `DS-ETH3D/courtyard` | official-archive-metadata-snapshot-2026-12-17 | `PREFLIGHT_PASSED` | `PREFLIGHT_PASSED` | True | 05-datasets/reports/DS-ETH3D/courtyard.integrity.json |
| `DS-ETH3D/delivery_area-smoke-4to6` | derived-from-delivery-area-44-images-2026-12-17 | `PREFLIGHT_PASSED` | `PREFLIGHT_PASSED` | True | 05-datasets/reports/DS-ETH3D/delivery_area-smoke-4to6.integrity.json |
| `DS-ETH3D/delivery_area` | archive-pair-acquired-2026-12-16 | `PREFLIGHT_PASSED` | `PREFLIGHT_PASSED` | True | 05-datasets/reports/DS-ETH3D/delivery_area.integrity.json |
| `DS-ETH3D/facade` | official-archive-metadata-snapshot-2026-12-17 | `SOURCE_METADATA_CHECKED` | `NOT_RUN` | False | — |
| `DS-ETH3D/office` | official-archive-metadata-snapshot-2026-12-17 | `PREFLIGHT_PASSED` | `PREFLIGHT_PASSED` | True | 05-datasets/reports/DS-ETH3D/office.integrity.json |

## Human acceptance and rights decisions

| Item | Scope | Status | Evidence |
|---|---|---|---|
| `R-001-VISUAL` | R-001 Known-Pose / Independent previews | `PARTIAL` | 04-experiments/R-001-ETH3D/TR-001-FINAL-CLOSURE.md |
| `R-001-MESH-GATE` | R-001 Poisson Mesh quality threshold | `PARTIAL` | 04-experiments/R-001-ETH3D/TR-001-FINAL-CLOSURE.md |
| `ADR-0012` | ADR-0012 manifest contract review | `ACCEPTED` | 07-decisions/ADR/ADR-0012-MINIMAL-MANIFEST-SCHEMA-CONTRACT.md |
| `G-001-RUBRIC` | G-001 frozen test set visual rubric review | `ACCEPTED` | 04-experiments/G-001-VIDEO-GAME-SCENE/RENDER-FIDELITY-TESTSET.json |
| `C-001-PILOT-RUBRIC` | C-001 pilot T01/T04/T05 visual rubric | `REJECTED` | 04-experiments/C-001-PROCEDURAL-ENVIRONMENT/TASK-SUITE/visual-rubric.json |
| `G-001-M2A-GATE` | G-001 M2-A static background layer gate (DEC-018) | `ACCEPTED` | 04-experiments/G-001-VIDEO-GAME-SCENE/artifacts/m2/m2a_scene_summary.json; RENDER-FIDELITY-TESTSET.json#m2_evaluations.m2a_static_background_layer.gate_decision |
| `G-001-DYNAMIC-THRESHOLDS` | G-001 dynamic_subject thresholds freeze (DEC-019) | `ACCEPTED` | 04-experiments/G-001-VIDEO-GAME-SCENE/RENDER-FIDELITY-TESTSET.json#metrics.thresholds; artifacts/m3/dynamic_baseline/m3a_dev_results.json |
| `G-001-TEXTURE-REALISM` | G-001 texture / pattern fidelity to the real reference (ADR-0014) | `HARD_REQUIREMENT` | 07-decisions/ADR/ADR-0014-TEXTURE-FIDELITY-TO-REAL-REFERENCE.md; artifacts/m2/objects/texture_fidelity_audit.json; artifacts/m3/texture_fidelity_audit.json |
| `AISTPP-RIGHTS` | AIST++ data/annotation/SMPL rights | `BLOCKED_LICENSE` | 05-datasets/LICENSE-GATES.json |
| `KITTI360-RIGHTS` | KITTI-360 registration/privacy/redistribution terms | `BLOCKED_LICENSE` | 05-datasets/LICENSE-GATES.json |
| `G-001-CONTENT-RIGHTS` | G-001 video upstream content license | `BLOCKED_LICENSE` | 05-datasets/LICENSE-GATES.json |

## GPU / heavy jobs

| Job | Kind | CI status | Local status | Evidence |
|---|---|---|---|---|
| `ci-r001-heavy` | CPU_HEAVY | SKIPPED_ON_EXECUTION_BRANCH (only runs on fix/r001-sparse-workflow-and-evidence with workflow_dispatch or [run-r001]) | RUN (2026-12-16 local WSL/GPU evidence) | 04-experiments/R-001-ETH3D/G0-CLOSEOUT-REPORT.md |
| `ci-r001-acquisition` | CPU_HEAVY | SKIPPED_ON_EXECUTION_BRANCH (only runs on p2/r001-real-acquisition) | RUN (2026-12-16 local acquisition + preflight) | 04-experiments/R-001-ETH3D/DATA-ACQUISITION.md |
| `local-r001-sparse-dense` | GPU_HEAVY | NOT_APPLICABLE | RUN | 04-experiments/R-001-ETH3D/TR-001-FINAL-CLOSURE.md |
| `local-office-courtyard-1200` | GPU_HEAVY | NOT_APPLICABLE | RUN (2026-12-17 office independent SfM-Dense 1200 + courtyard known-pose Dense 1200; 2026-12-19 courtyard independent multi-camera SfM-Dense 1200) | 04-experiments/R-001-ETH3D/artifacts/office-independent-dense-1200/evaluation-results.json; 04-experiments/R-001-ETH3D/artifacts/courtyard-dense-1200/evaluation-results.json; 04-experiments/R-001-ETH3D/artifacts/courtyard-independent-dense-1200/evaluation-results.json |
| `local-facade-heldout` | GPU_HEAVY | NOT_APPLICABLE | NOT_RUN (BLOCKED: held-out config not frozen) | 00-program/EXECUTION-PROGRESS.json#TR-006 |
| `local-r003-3dgs` | GPU_HEAVY | NOT_APPLICABLE | NOT_RUN | 04-experiments/R-003-3DGS/README.md |
| `local-r002-vggt` | GPU_HEAVY | NOT_APPLICABLE | NOT_RUN (BLOCKED: license/hardware gate) | 00-program/EXECUTION-PROGRESS.json#TR-004 |
| `local-aistpp-kitti360` | GPU_HEAVY | NOT_APPLICABLE | NOT_RUN (BLOCKED_LICENSE) | 00-program/EXECUTION-PROGRESS.json#TR-009; #TR-010 |
| `local-g001-m2plus` | GPU_HEAVY | NOT_APPLICABLE | NOT_RUN | 04-experiments/G-001-VIDEO-GAME-SCENE/RENDER-FIDELITY-TESTSET.json |

## Program warning

This dashboard reports registry and tracked status state, not live GitHub state. Verify each actual checkout and remote before acting. A skipped CI job counts as NOT RUN.
