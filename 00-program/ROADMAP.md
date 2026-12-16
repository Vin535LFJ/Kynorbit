# 路线图

| 阶段 | 状态 | 目标 | 出口条件 | 当前证据 |
|---|---|---|---|---|
| P0 总控初始化 | DONE | 本仓库初始化并校验 | 仓库结构、注册表、Agent 规范可用 | `PACKAGE-MANIFEST.json` `p0_validation: PASS`，合并 commit `7911b1c`，CI run 49282406956 |
| P1 实验基础设施 | DONE | 建立实验脚手架和环境记录 | 一个实验可被完整复现 | `kynorbit-lab/ACCEPTANCE.md` `P1_DIRECTORY_ACCEPTED`，CI run 49483027867 / 49484872709 |
| P2 能力验证 | IN_PROGRESS | 完成 R/H/D/C 四个最小实验 | 有量化结果和路线决策 | R-001 技术链路已完成（sparse + dense + 官方几何评价），待用户视觉验收；新增 G-001 单视频到可编辑可玩场景（数据已获取、方案已定义，待参考图后运行）；H-001 / D-001 / C-001 仍为 PLANNED |
| P3 专业仓库 | DEFERRED | 分拆重建/动态/创造项目 | 各自有明确边界和验证结果 | 未启动；需 R-001 视觉验收通过且结果可复现后再评估 `kynorbit-recon` |
| P4 公共底座 | DEFERRED | 提取稳定共享接口 | 至少两个项目真实复用 | 未启动 |
| P5 Studio | DEFERRED | 构建统一预览与编辑工作台 | 表示和编辑契约稳定 | 未启动 |

状态更新于 2026-12-16。状态以仓库与实验记录为准：项目状态见 `03-projects/PROJECT-STATUS.json`，实验见 `04-experiments/EXPERIMENT-REGISTRY.json`，R-001 结果见 `04-experiments/R-001-ETH3D/`。
