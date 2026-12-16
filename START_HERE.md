# START HERE — Kynorbit

## 当前仓库身份

- GitHub：<https://github.com/Vin535LFJ/Kynorbit>
- Clone URL：`https://github.com/Vin535LFJ/Kynorbit.git`
- 默认分支：`master`
- 职责：总控、规划、注册表、实验定义、质量门槛和 AI 工作规范。

本仓库已经存在，不要再创建第二个总控仓库。

## 本地与远端约定

按用户约定，本机工作副本以 GitHub 远端为准。不要反复要求用户重复执行同步检查来证明这一约定。若 Agent 实际有权访问本地仓库，则自行检查分支和工作树；若当前环境只能访问远端，必须明确以远端为验证对象，不得声称检查过用户电脑。

## 实施顺序

1. P0：仓库身份、注册表一致性、CI、基础验证（已完成）。
2. P1：在本仓库 `kynorbit-lab/` 建立完整、自包含的 Lab 项目目录；用户准备好时再自行推送为独立仓库。
3. P2：R-001 已完成数据预检、44/44 CPU sparse SfM、相机中心对齐和官方 sparse 几何评价；本机 WSL2 RTX 4060 已完成 Dense MVS、Poisson mesh 与官方 dense 几何评价（见 `04-experiments/R-001-ETH3D/LOCAL-DENSE-RESULTS.md`）。下一步仅剩用户视觉验收。
4. P3：仅依据真实实验结果决定是否建立独立 `kynorbit-recon`。

## R-001 数据许可

ETH3D delivery_area 使用 CC BY-NC-SA 4.0。本用户已确认本轮仅限非商业实验和研究。两个归档已在临时 GitHub runner 下载/预检；原始数据未提交 Git，也未保存到本机。详细实验结果见 04-experiments/R-001-ETH3D/SPARSE-BASELINE-RESULTS.md。不得默认用于商业产品。

## 状态定义

- PLANNED：已规划。
- IMPLEMENTED：有代码。
- STATIC_VERIFIED：静态检查通过。
- RUNTIME_VERIFIED：真实运行通过。
- VISUAL_VERIFIED：已检查真实渲染输出。
- ACCEPTED：达到预先定义的验收标准。

不得把代码审查、静态检查或截图冒充为几何精度或完整验收。

## R-001 最新证据

- 端到端 sparse + official evaluation：[Actions #49524130651](https://github.com/Vin535LFJ/Kynorbit/actions/runs/49524130651)。
- 44/44 images registered；15,820 sparse points；reference camera alignment mean error 3.798 mm。
- 独立 sparse F1 at 1/2/5/10/20/50 cm：0.00438 / 0.02082 / 0.10261 / 0.23405 / 0.42713 / 0.73864。
- 本机 2026-12-16 WSL2 RTX 4060 结果：`fused.ply` 919,083 点，Poisson mesh 1,650,952 顶点 / 3,242,615 三角面；官方 ETH3D dense evaluator（commit 0daa4f4）F1 at 1/2/5/10/20/50 cm：0.238976 / 0.50399 / 0.751091 / 0.847509 / 0.91564 / 0.972993。
- 证据在 `D:\KynorbitHandoff\R001\`；预览与校验材料在 `previews\` 与 `previews\verify\`。用户视觉验收尚未完成；当前不要创建 kynorbit-recon。
