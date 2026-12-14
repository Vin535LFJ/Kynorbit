# START HERE — Kynorbit Program

## 本仓库是什么

这是 Kynorbit 的总控仓库，GitHub 地址为 <https://github.com/Vin535LFJ/Kynorbit>。它负责统一定义使命、技术范围、项目关系、实验计划、数据许可治理、质量门槛和 AI Agent 工作协议。它不是所有子项目的 Monorepo，也不是实际 3D 运行时。

## 已核实的远端信息

- 仓库：`Vin535LFJ/Kynorbit`
- 可见性：Public
- 默认分支：`master`
- 当前远端状态：部分初始化；最新核验提交见 README 和项目状态文件。

## 重要：完整初始化尚未完成

当前 `master` 已包含项目章程、路线、知识地图、架构、部分项目注册信息和 Agent 规则，但并非完整的 65 文件初始化包。`scripts/`、完整实验说明、数据集注册、质量门槛、ADR、运营文档、仪表盘、Schema、模板和 CI 工作流尚未全部上传。因此，现在不要把总控仓库标记为初始化验收通过，也不要运行尚不存在的校验脚本。

## 初始化完成后的本地获取与验证

```bash
git clone https://github.com/Vin535LFJ/Kynorbit.git
cd Kynorbit
python --version
python scripts/validate_program.py
python scripts/generate_dashboard.py
```

以上命令仅在 `scripts/` 目录和完整依赖文件上传后适用。

## 项目与实验启动顺序

1. 阅读 `00-program/CHARTER.md`、`00-program/SCOPE.md` 和 `01-knowledge/TECHNOLOGY-MAP.md`。
2. 查看 `03-projects/PROJECT-REGISTRY.json`，了解仓库映射。
3. 查看 `04-experiments/EXPERIMENT-REGISTRY.json`，了解首批实验。
4. 首先准备 `R-001`（ETH3D 室内重建）的最小数据子集和运行环境。
5. 在数据许可、下载体量、GPU/CPU 需求与验收标准确认后，再开始执行实验。

## 工作规则

- 每项任务开始前，Agent 必须读取根目录 `AGENTS.md`、目标项目状态和相关 ADR。
- 远端状态不能代替用户本机工作树检查。
- 不得把计划、静态检查或合成预览伪装成运行/视觉验收。
- 不得把第三方数据、模型或纹理默认为可商用。
- 不得在证据不足时创建通用 Core 抽象。
- 不得将所有三维数据强制转换为 Mesh。
