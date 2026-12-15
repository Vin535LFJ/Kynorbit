# Kynorbit Lab

实验编排、数据基准、可复现执行与结果评估工作区。

本目录是完整、自包含的 Lab 项目目录，暂存在总控仓库中；不是独立 GitHub 仓库，用户准备好时自行拆出并推送。

## 职责
- 管理实验定义、数据版本、SHA-256 与许可证。
- 提供环境盘点、数据获取、数据预检和可复现执行脚本。
- 分别记录运行结果、几何精度、视觉质量、性能和失败原因。
- 原始数据、缓存、数据库、模型、重建输出和 Docker 镜像必须在 Git 工作树之外。

## R-001 当前状态
- 用户已确认本轮 ETH3D 只用于非商业实验和研究，许可为 CC BY-NC-SA 4.0。
- [Actions #49511152511](https://github.com/Vin535LFJ/Kynorbit/actions/runs/49511152511) 已在临时 runner 上完成两个官方归档下载、解压和真实数据预检。
- [Actions #49524130651](https://github.com/Vin535LFJ/Kynorbit/actions/runs/49524130651) 已完成独立 CPU COLMAP sparse SfM、参考坐标对齐和官方 ETH3D sparse 几何评价：44/44 images，15,820 sparse points，alignment mean 3.798 mm / median 3.559 mm。
- 独立模型 F1（1 / 2 / 5 / 10 / 20 / 50 cm）：0.00438 / 0.02082 / 0.10261 / 0.23405 / 0.42713 / 0.73864。该结果是 sparse baseline，不是 dense surface acceptance。
- 原始数据未提交 Git，也未保留到用户电脑。
- Dense MVS、dense 几何评价和人工视觉验收尚未完成。
- 本机执行请使用 LOCAL-AI-HANDOFF.md。

## 快速开始
    py -3.11 -m venv .venv
    .\.venv\Scripts\Activate.ps1
    py -3.11 -m pip install --upgrade pip
    py -3.11 -m unittest discover -s tests -v
    py -3.11 scripts/check_environment.py
