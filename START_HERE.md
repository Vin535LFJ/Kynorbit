# START HERE — Kynorbit Program

## 本仓库是什么

这是 Kynorbit 的总控仓库，GitHub 地址为 <https://github.com/Vin535LFJ/Kynorbit>。它负责统一定义使命、技术范围、项目关系、实验计划、数据许可治理、质量门槛和 AI Agent 工作协议。它不是所有子项目的 Monorepo，也不是实际 3D 运行时。

## 已核实的远端信息

- 仓库：`Vin535LFJ/Kynorbit`
- 可见性：Public
- 默认分支：`master`
- 初始化方式：远端空仓库已由首个提交初始化；后续请克隆，不要再次 `git init` 覆盖远端历史。

## 本地获取与验证

```bash
git clone https://github.com/Vin535LFJ/Kynorbit.git
cd Kynorbit
python --version
python scripts/validate_program.py
python scripts/generate_dashboard.py
```

预期结果：验证脚本报告 `RESULT: PASS`；仪表盘显示所有专业项目与实验仍处于 PLANNED / DEFERRED 或初始化状态。

## 项目与实验启动顺序

1. 阅读 `00-program/CHARTER.md`、`00-program/SCOPE.md` 和 `01-knowledge/TECHNOLOGY-MAP.md`。
2. 查看 `03-projects/PROJECT-REGISTRY.json`，了解仓库映射。
3. 查看 `04-experiments/EXPERIMENT-REGISTRY.json`，了解首批实验。
4. 首先准备 `R-001`（ETH3D 室内重建）的最小数据子集和运行环境。
5. 在数据许可、下载体量、GPU/CPU 需求与验收标准确认后，再开始执行实验。

## 仓库拓扑

本仓库是唯一总控索引。专业项目代码和大型数据不应复制进来。计划中的专业仓库名称见 `03-projects/PROJECT-REGISTRY.json`；只有经过注册、准备和阶段门槛后才创建独立仓库。

## 状态语义

- `PLANNED`：仅表示计划中。
- `IMPLEMENTED`：已有代码，但不代表运行成功。
- `STATIC_VERIFIED`：静态检查通过。
- `RUNTIME_VERIFIED`：在记录的环境中实际运行通过。
- `VISUAL_VERIFIED`：已检查真实渲染结果。
- `ACCEPTED`：达到实验预先声明的验收标准。

## 工作规则

- 每项任务开始前，Agent 必须读取根目录 `AGENTS.md`、目标项目状态和相关 ADR。
- 远端状态不能代替用户本机工作树检查。
- 不得把计划、静态检查或合成预览伪装成运行/视觉验收。
- 不得把第三方数据、模型或纹理默认为可商用。
- 不得在证据不足时创建通用 Core 抽象。
- 不得将所有三维数据强制转换为 Mesh。