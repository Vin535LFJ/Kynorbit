# Kynorbit Lab — Start Here

## 第一次启动
    py -3.11 -m venv .venv
    .\.venv\Scripts\Activate.ps1
    py -3.11 -m pip install --upgrade pip
    py -3.11 -m pip install -e ".[dev]"
    py -3.11 scripts/check_environment.py
    py -3.11 -m unittest discover -s tests -v

## R-001 当前真实状态
用户已确认 ETH3D delivery_area 仅用于 CC BY-NC-SA 4.0 许可范围内的非商业实验和研究。

- GitHub Actions #49511152511 已真实下载并预检两个官方归档：44 张图、PINHOLE 标定、44 条位姿、44/44 图像名匹配、两个 scan_eval PLY。
- GitHub Actions #49524130651 已完成独立 CPU COLMAP sparse SfM、参考坐标对齐和官方 ETH3D sparse evaluation。44/44 张图注册，15,820 点；对齐 mean 3.798 mm / median 3.559 mm。
- 独立 sparse F1（1 / 2 / 5 / 10 / 20 / 50 cm）：0.00438 / 0.02082 / 0.10261 / 0.23405 / 0.42713 / 0.73864。
- 完整记录见 04-experiments/R-001-ETH3D/SPARSE-BASELINE-RESULTS.md。

原始数据只在临时 GitHub runner，未进入 Git，也没有复制到用户本机。若本机尚无两个已校验归档，需要本机 AI 自行获取数据才能运行 Dense MVS。

## 获取数据（仅当本机没有已校验归档）
    py -3.11 scripts/download_eth3d.py --output D:\KynorbitData\ETH3D\archives --accept-license
两个归档解压到同一场景根目录后运行：
    py -3.11 scripts/validate_r001_dataset.py --data-root D:\KynorbitData\ETH3D\extracted\delivery_area
下载 manifest 位于 archive 目录。原始数据和实验输出必须在 Git 工作树之外。

## 下一阶段：本机 Dense MVS
1. 阅读 experiments/R-001-ETH3D/LOCAL-AI-HANDOFF.md。
2. 检测本机 GPU / 驱动 / CUDA / COLMAP / Docker / 磁盘空间。
3. 运行 PatchMatch Stereo + Stereo Fusion（8 GB VRAM 保守设置）。
4. 用固定版本 ETH3D evaluator 评价 fused PLY，输出 Accuracy / Completeness / F1。
5. 导出固定视角预览，交由用户视觉检查。

代码、静态测试、真实运行、几何评价和视觉接受必须分开记录；用户未看过预览前不得标记 VISUAL_VERIFIED / ACCEPTED。