# Kynorbit Lab

- Project ID: `KYN-LAB`
- Planned standalone repository: `kynorbit-lab`
- Current location: [`kynorbit-lab/`](../kynorbit-lab/)
- Lifecycle: `ACTIVE`（完整项目目录已在总控仓库建立；独立远端尚未创建）
- Role: 实验与基准工作区

## 职责

负责实验注册、数据版本与许可清单、环境复现、基准脚本、结果报告和失败分析。原始数据、模型权重和大型缓存必须放在仓库外部。

## 当前状态

Lab 已作为完整、自包含目录放入 `Vin535LFJ/Kynorbit`。该目录包含 `README.md`、`START_HERE.md`、`AGENTS.md`、项目状态、Python 项目配置、环境盘点脚本、R-001 配置和数据下载器。用户计划在准备好时自行创建独立 GitHub 仓库并推送目录内容；在此之前不得虚构独立仓库 URL 或 Commit。

## 当前实验

`R-001` 使用 ETH3D `delivery_area` 建立室内多视角重建基线（CC BY-NC-SA 4.0，仅非商业研究）；Known-Pose Dense、Independent SfM→Dense（1200/2400px）与官方 fused 点云评价已完成，2026-12-18 用户视觉验收记录为 PARTIAL（点云 PARTIAL、Mesh 门槛 PARTIAL）。`G-001` 单视频/参考图到可编辑可玩场景 **M1 COMPLETE、M2 READY**（2026-12-18 用户确认 5 项收口条件；规划焦距 FOV_x 55° ESTIMATED/ASSUMED，非标定；无绝对尺度锚点，接受 Arbitrary Scene Units；M2–M5 未开始）。`R-003` 为 PARTIAL（delivery_area 受控基线完成、许可审计 ALLOWED_RESEARCH_ONLY）；`C-001` pilot 视觉 rubric 2026-12-18 记录 REJECTED（editability=0、reproducibility=1 低于门槛，需返工重评），正式实验未开始；`R-002`、`H-001`、`D-001` 为 PLANNED。ADR-0012 于 2026-12-18 ACCEPTED。实验与数据状态以注册表、Run Manifest 和状态 JSON 为准。

## 交付要求

每个版本应提供代码 Commit、环境锁定、运行命令、输入/输出 manifest、验证记录、已知限制和下一阶段建议。静态检查、真实运行、几何精度、视觉质量和性能必须分别记录。
