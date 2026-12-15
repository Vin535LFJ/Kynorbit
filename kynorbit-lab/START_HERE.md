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

ETH3D `delivery_area` 使用 CC BY-NC-SA 4.0。只有在明确确认本次用途符合非商业研究条件后，才可执行下载命令。下载器还要求显式传入 `--accept-license`，并拒绝把数据写入 Git 工作树。

~~~powershell
python scripts/download_eth3d.py --output D:\KynorbitData\ETH3D\delivery_area --accept-license
~~~

首轮只允许获取以下两个归档：

- `delivery_area_dslr_undistorted.7z`
- `delivery_area_dslr_scan_eval.7z`

数据必须放在仓库外部。下载器会校验 SHA-256 并生成 `download_manifest.json`。不要将归档、扫描、图像、模型权重或渲染输出提交 Git。

## 实验验收

1. 检查归档完整性、44 张图像、COLMAP 相机文件和 scan_eval PLY。
2. 记录 Python、COLMAP、7-Zip、GPU 驱动与显存环境。
3. 先运行 COLMAP sparse baseline。
4. 将重建结果与独立扫描参考数据对齐并计算几何指标。
5. 只有稀疏基线稳定后才考虑 dense reconstruction 或 3DGS。
6. 真实渲染截图、几何指标、性能结果和失败日志分别存档。

没有真实运行和对应证据时，不得标记为 RUNTIME_VERIFIED、VISUAL_VERIFIED 或 ACCEPTED。
