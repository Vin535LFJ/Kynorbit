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
3. P2：完成 R-001 ETH3D 许可确认、环境盘点和最小数据实验。
4. P3：仅依据真实实验结果决定是否建立独立 `kynorbit-recon`。

## R-001 数据许可

ETH3D `delivery_area` 使用 CC BY-NC-SA 4.0。下载和使用前必须确认符合非商业研究条件，并阅读 `04-experiments/R-001-ETH3D/DATA-ACQUISITION.md`。原始数据放在 Git 仓库外部，不得默认用于商业产品。

## 状态定义

- PLANNED：已规划。
- IMPLEMENTED：有代码。
- STATIC_VERIFIED：静态检查通过。
- RUNTIME_VERIFIED：真实运行通过。
- VISUAL_VERIFIED：已检查真实渲染输出。
- ACCEPTED：达到预先定义的验收标准。

不得把代码审查、静态检查或截图冒充为几何精度或完整验收。
