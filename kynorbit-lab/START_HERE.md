# Kynorbit Lab — Start Here

## 第一次启动
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
py -3.11 -m pip install --upgrade pip
py -3.11 -m pip install -e ".[dev]"
py -3.11 scripts/check_environment.py
py -3.11 -m unittest discover -s tests -v
```

## R-001 当前真实状态
用户已确认 ETH3D `delivery_area` 仅用于 CC BY-NC-SA 4.0 许可范围内的非商业实验和研究。

GitHub Actions [#49511152511](https://github.com/Vin535LFJ/Kynorbit/actions/runs/49511152511) 已真实下载并预检两个官方归档。44 张图、PINHOLE 标定、44 条位姿、44/44 图像名匹配和两个 scan_eval PLY 均通过。图像包内包含 `dslr_calibration_undistorted/cameras.txt`、`images.txt`，不需要第三个 calibration 归档。

原始数据仅在临时 GitHub runner，未进入 Git，也没有复制到用户本机。

## 获取数据（仅当本机没有已校验归档）
```powershell
py -3.11 scripts/download_eth3d.py --output D:\KynorbitData\ETH3D\archives --accept-license
```
两个归档解压到同一场景根目录后运行：
```powershell
py -3.11 scripts/validate_r001_dataset.py --data-root D:\KynorbitData\ETH3D\extracted\delivery_area
```
下载 manifest 位于 archive 目录。原始数据和实验输出必须在 Git 工作树之外。

## 重建顺序
1. `scripts/run_colmap_sparse.py`：独立 CPU sparse SfM。
2. `scripts/run_r001_mvs.py`：有 CUDA GPU 时运行 PatchMatch Stereo + Stereo Fusion。
3. 固定版本 ETH3D evaluator + 原始 `scan_alignment.mlp`。
4. 生成点云/Mesh 固定视角 PNG，交由用户视觉检查。
5. 真实输出与日志、run manifest、配置、SHA-256 一起归档。

本机执行提示词：[LOCAL-AI-HANDOFF.md](experiments/R-001-ETH3D/LOCAL-AI-HANDOFF.md)。代码、静态测试和真实运行必须分开记录；用户未看过预览前不得标记 VISUAL_VERIFIED。
