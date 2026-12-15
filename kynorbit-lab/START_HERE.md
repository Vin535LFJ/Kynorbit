# Kynorbit Lab — Start Here

## 第一次启动

~~~powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python scripts/check_environment.py
python -m unittest discover -s tests -v
~~~

真实重建可选依赖：

~~~powershell
python -m pip install -e ".[recon]"
~~~

## R-001 数据下载

ETH3D delivery_area 使用 CC BY-NC-SA 4.0。本轮用户确认只用于非商业研究。下载器仍要求显式 --accept-license 并拒绝将数据写入 Git 工作树。

~~~powershell
python scripts/download_eth3d.py --output D:\KynorbitData\ETH3D\archives --accept-license
7z x D:\KynorbitData\ETH3D\archives\delivery_area_dslr_undistorted.7z -oD:\KynorbitData\ETH3D\extracted -y
7z x D:\KynorbitData\ETH3D\archives\delivery_area_dslr_scan_eval.7z -oD:\KynorbitData\ETH3D\extracted -y
python scripts/validate_r001_dataset.py --data-root D:\KynorbitData\ETH3D\extracted\delivery_area
~~~

只下载两个官方归档。标定文件随图像归档提供；扫描归档包含 scan_alignment.mlp、scan1.ply、scan2.ply。下载器会记录 SHA-256 sidecar 和 download_manifest.json。原始数据、扫描和生成结果必须放在仓库之外。

## 实验门槛

1. 检查 44 张图像、44 条 COLMAP 位姿和 PINHOLE 相机。
2. 检查 scan_alignment.mlp 中每个 scan 的矩阵和对应 PLY 文件。
3. 保存原始标定，不要覆盖。
4. 跑 COLMAP sparse，记录真实输出与命令。
5. 若可用，继续 dense MVS。
6. 使用 ETH3D 官方 multi-view-evaluation + scan_alignment.mlp 做 accuracy / completeness / F-score。
7. 实际检查渲染或点云预览，并记录性能。
8. 只有相应证据齐备时才更新 DATA_PREFLIGHT_VERIFIED、RUNTIME_VERIFIED、GEOMETRY_VERIFIED、VISUAL_VERIFIED 或 ACCEPTED。

CI 模拟数据测试不是实际实验结果；Runner Linux 结果也不能代替用户本机的 GPU 环境盘点。
