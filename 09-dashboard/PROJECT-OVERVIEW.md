# Generated Kynorbit Portal Index

> Generated from canonical project/experiment/dataset/acceptance registries and curated explanations. Do not hand-edit.

## Project portfolio

| ID | Project | Lifecycle | Repository | Role |
|---|---|---|---|---|
| KYN-PROGRAM | Kynorbit Program | ACTIVE | 总控仓库 | 总控计划与唯一项目索引 |
| KYN-LAB | Kynorbit Lab | ACTIVE | monorepo 目录 | 实验编排、基准数据、复现脚手架、指标和结果汇总 |
| KYN-RECON | Kynorbit Recon | PLANNED | 尚未建立独立仓库 | 静态实景重建：摄影测量、LiDAR、点云、Mesh、NeRF、3DGS |
| KYN-MOTION | Kynorbit Motion | PLANNED | 尚未建立独立仓库 | 动态人体与对象重建：姿态、Rig、动作迁移、动态场景/4D |
| KYN-FORGE | Kynorbit Forge | PLANNED | 尚未建立独立仓库 | AI 驱动程序化创造：几何、建筑、城市、材质、场景和交互式生成 |
| KYN-CORE | Kynorbit Core | DEFERRED | 尚未建立独立仓库 | 验证后提取公共场景元数据、对象契约和运行时接口 |
| KYN-STUDIO | Kynorbit Studio | DEFERRED | 尚未建立独立仓库 | 可视化预览、编辑、结果对照、标注和验收工作台 |

## Experiments

| ID | Name | Lifecycle | Display status | Target project | Datasets |
|---|---|---|---|---|---|
| R-001 | ETH3D Indoor Reconstruction Baseline | UNKNOWN | PARTIAL | KYN-RECON | DS-ETH3D |
| R-002 | VGGT-Omega Geometry Recovery | PLANNED | PLANNED | KYN-RECON | DS-ETH3D |
| R-003 | 3D Gaussian Splatting / Splatfacto | PLANNED | BASELINE_ONLY | KYN-RECON | DS-ETH3D |
| H-001 | AIST++ Dance to Editable Motion | UNKNOWN | BLOCKED_LICENSE | KYN-MOTION | DS-AISTPP |
| D-001 | KITTI-360 Road Scene Reconstruction | UNKNOWN | BLOCKED_LICENSE | KYN-RECON | DS-KITTI360 |
| C-001 | Language-to-Procedural Environment | UNKNOWN | REJECTED | KYN-FORGE | — |
| G-001 | Single Video / Reference Image to Editable Playable Scene | IN_PROGRESS | IN_PROGRESS | KYN-RECON | DS-MGTV-CAT-VIDEO |

## Stage status

| Stage | Status | Goal |
|---|---|---|
| Stage 0 | DONE | 把场景运行所需的核心数据契约生产化。 |
| Stage 1 | DONE | 选定真实首场景，定义可验证的用户任务、输入、许可、接口和验收。 |
| Stage 2 | IN_PROGRESS | 把 Runtime Scene 接入真实 Scene Package 和 Viewer，完成一个可浏览、可追溯、可审查的真实场景闭环。 |
| Stage 3 | PLANNED | 在统一协议下选择适合 Kynorbit 的长期重建能力组合。 |
| Stage 4 | PLANNED | 把真实用例证明稳定的能力逐步扩展为平台功能。 |

## Current delivery

- Stage 2 Gate: NOT_PASSED
- Stage 2 tasks:

  - VS2-01 — DONE — Runtime Scene Document builder
  - VS2-02 — DONE — Viewer Runtime Scene adapter
  - VS2-03 — DONE — 在真实 delivery_area package 上生成 Runtime Scene 并执行浏览器 E2E
  - VS2-04 — WAITING_USER — 真实场景人工视觉审查
  - VS2-05 — DEFERRED — 原始 Poisson PLY Mesh 原生渲染
  - VS2-06 — DEFERRED — 语义对象选择/编辑/保存

## Data rights

- R-001 uses DS-ETH3D: license CC BY-NC-SA 4.0, rights USER_CONFIRMED_NONCOMMERCIAL_EXPERIMENTATION, acquisition ACQUIRED_ON_EPHEMERAL_GITHUB_RUNNER_AND_ACQUIRED_LOCALLY_FOR_R001_G0.
- R-002 uses DS-ETH3D: license CC BY-NC-SA 4.0, rights USER_CONFIRMED_NONCOMMERCIAL_EXPERIMENTATION, acquisition ACQUIRED_ON_EPHEMERAL_GITHUB_RUNNER_AND_ACQUIRED_LOCALLY_FOR_R001_G0.
- R-003 uses DS-ETH3D: license CC BY-NC-SA 4.0, rights USER_CONFIRMED_NONCOMMERCIAL_EXPERIMENTATION, acquisition ACQUIRED_ON_EPHEMERAL_GITHUB_RUNNER_AND_ACQUIRED_LOCALLY_FOR_R001_G0.
- H-001 uses DS-AISTPP: license 未记录, rights LEGAL_REVIEW_REQUIRED, acquisition NOT_DOWNLOADED.
- D-001 uses DS-KITTI360: license 未记录, rights LEGAL_REVIEW_REQUIRED, acquisition NOT_DOWNLOADED.
- G-001 uses DS-MGTV-CAT-VIDEO: license 未记录, rights RIGHTS_NOT_INDEPENDENTLY_VERIFIED, acquisition ACQUIRED_LOCAL_AND_COMMITTED_TO_G_001_ARTIFACTS.

## Generation policy

- Portal explanations: docs/data/portal-content.json.
- Dynamic status/identity/rights: canonical registries and project status files.
- No runtime GitHub API calls are made by the website.
