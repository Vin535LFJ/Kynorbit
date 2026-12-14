# START HERE — Kynorbit

## 当前仓库身份

- GitHub：<https://github.com/Vin535LFJ/Kynorbit>
- Clone URL：`https://github.com/Vin535LFJ/Kynorbit.git`
- 默认分支：`master`
- 职责：总控、规划、注册表、实验定义、质量门槛和 AI 工作规范。

本仓库已经存在，不要再创建 `kynorbit-program` 作为第二个总控仓库。

## 本地同步与验证

按用户约定，GitHub 远端 `master` 是当前事实基准；本机工作副本按远端版本同步。开始新任务前仍需检查本地分支和工作树：

```bash
git fetch origin
git switch master
git pull --ff-only origin master
git status --short
git log -1 --oneline
```

```bash
python --version
python scripts/validate_program.py
python scripts/generate_dashboard.py
git diff --check
```

如仪表盘生成后有差异，检查 diff 后再提交。

## 实施顺序

1. P0：仓库身份、注册表一致性、CI、干净克隆验证。
2. P1：从 `templates/lab-repository/` 初始化独立 `kynorbit-lab`。
3. P2：在 Lab 中启动 R-001 ETH3D 最小数据实验。
4. P3：仅依据真实实验结果决定是否建立 `kynorbit-recon`。

## R-001 数据许可

ETH3D `delivery_area` 包含 44 张室内多视角图像、COLMAP 相机信息和独立激光扫描评估点云。官方数据许可为 CC BY-NC-SA 4.0，当前仅用于非商业研究验证。下载前阅读 `04-experiments/R-001-ETH3D/DATA-ACQUISITION.md` 并确认用途。

原始数据放在 Git 仓库外部，不能默认用于商业产品。

## 状态定义

- PLANNED：已规划。
- IMPLEMENTED：有代码。
- STATIC_VERIFIED：静态检查通过。
- RUNTIME_VERIFIED：真实运行通过。
- VISUAL_VERIFIED：已检查真实渲染输出。
- ACCEPTED：达到预先定义的验收标准。

不得把代码审查、静态检查或漂亮截图冒充为几何精度或完整验收。
