# Generated Kynorbit Dashboard

> Generated from the canonical JSON registries. Do not hand-edit this file.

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
| `R-001` | ETH3D Indoor Reconstruction Baseline | `KNOWN_POSE_AND_INDEPENDENT_SFM_DENSE_EVALUATED_VISUAL_ACCEPTANCE_PENDING` | `KYN-RECON` | DS-ETH3D |
| `R-002` | VGGT-Omega Geometry Recovery | `PLANNED` | `KYN-RECON` | DS-ETH3D |
| `R-003` | 3D Gaussian Splatting / Splatfacto | `PLANNED` | `KYN-RECON` | DS-ETH3D |
| `H-001` | AIST++ Dance to Editable Motion | `PLANNED` | `KYN-MOTION` | DS-AISTPP |
| `D-001` | KITTI-360 Road Scene Reconstruction | `PLANNED` | `KYN-RECON` | DS-KITTI360 |
| `C-001` | Language-to-Procedural Environment | `PLANNED` | `KYN-FORGE` | — |
| `G-001` | Single Video / Reference Image to Editable Playable Scene | `IN_PROGRESS_M1_SCENE_PARSING_STEP2_COMPLETE_SCALE_AND_FOCAL_PENDING` | `KYN-RECON` | DS-MGTV-CAT-VIDEO |

## Datasets

| ID | Name | Download | License |
|---|---|---|---|
| `DS-ETH3D` | ETH3D Multi-View Stereo / SLAM Benchmark | `ACQUIRED_ON_EPHEMERAL_GITHUB_RUNNER_AND_ACQUIRED_LOCALLY_FOR_R001_G0` | `USER_CONFIRMED_NONCOMMERCIAL_EXPERIMENTATION` |
| `DS-AISTPP` | AIST++ Dance Database | `NOT_DOWNLOADED` | `LEGAL_REVIEW_REQUIRED` |
| `DS-KITTI360` | KITTI-360 | `NOT_DOWNLOADED` | `LEGAL_REVIEW_REQUIRED` |
| `DS-MGTV-CAT-VIDEO` | User-provided mgtv AIGC cat living-room video (gcVideo_15_3, asset 2082695772019712) | `ACQUIRED_LOCAL_AND_COMMITTED_TO_G_001_ARTIFACTS` | `RIGHTS_NOT_INDEPENDENTLY_VERIFIED` |

## Program warning

This dashboard reports registry state, not live GitHub state. Verify each actual checkout and remote before acting.
