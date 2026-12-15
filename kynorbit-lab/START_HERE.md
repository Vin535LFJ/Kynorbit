# Kynorbit Lab — Start Here

## 第一次启动

在本目录下执行：

~~~powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python scripts/check_environment.py
python -m unittest discover -s tests -v
~~~

进入真实重建阶段后，再安装可选重建依赖：

~~~powershell
python -m pip install -e ".[recon]"
~~~

## R-001 数据获取门槛

ETH3D delivery_area 使用 CC BY-NC-SA 4.0。只有在明确确认本次用途符合非商业研究条件后，才可执行下载命令。下载器要求显式传入 --accept-license，并拒绝把数据写入 Git 工作树。

~~~powershell
python scripts/download_eth3d.py --output D:\KynorbitData\ETH3D\delivery_area --accept-license
~~~

首轮必须具备三个归档：undistorted images、undistorted calibration 和 scan_eval。下载器会保存 SHA-256 sidecar 并生成 download_manifest.json。标定目录结构参考链接见 experiments/R-001-ETH3D/README.md；若官方源端点不可用，不要拿未经许可核验的镜像替代。

将三个归档解压到同一个 delivery_area 目录。随后运行数据完整性检查：

~~~powershell
python scripts/validate_r001_dataset.py --data-root D:\KynorbitData\ETH3D\delivery_area
~~~

要求检查通过后才进入 COLMAP。不要将归档、扫描、图像、模型权重或渲染输出提交 Git。

## 实验验收

1. 记录归档 SHA-256、数据版本和运行环境。
2. 检查 44 张图像、44 条 COLMAP 图像位姿、PINHOLE 相机内参和 scan_eval PLY。
3. 保留原始 calibration；区分 provided model 初始化与 independent SfM 结果。
4. 先运行 COLMAP sparse baseline。
5. 将重建结果与独立扫描参考数据对齐并计算几何指标。
6. 只有稀疏基线稳定后才考虑 dense reconstruction 或 3DGS。
7. 真实渲染截图、几何指标、性能结果和失败日志分别存档。

没有真实运行和对应证据时，不得标记为 RUNTIME_VERIFIED、VISUAL_VERIFIED 或 ACCEPTED。
