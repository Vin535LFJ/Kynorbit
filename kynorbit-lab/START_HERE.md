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

## R-001 数据获取

本次 ETH3D 仅限用户已确认的非商业实验用途。许可为 CC BY-NC-SA 4.0。不得将数据用于商业产品、服务或训练用途；如果用途变化，应立即重新审查许可。

~~~powershell
python scripts/download_eth3d.py --output D:\KynorbitData\ETH3D\delivery_area --accept-license
~~~

下载器将获取官方数据页列出的图像和 scan_eval 两个归档，并探测独立 calibration archive 候选地址。三类内容必须在解压后都实际存在；不能因 archive 下载命令返回成功就跳过 cameras.txt/images.txt 检查。

~~~powershell
python scripts/validate_r001_dataset.py --data-root D:\KynorbitData\ETH3D\delivery_area
~~~

若验证失败，先检查 archive layout 和 calibration 来源，不要使用未经核验的镜像替代官方数据。原始数据、缓存、COLMAP 数据库、模型和渲染输出放在 Git 工作树外部。

## 验收顺序

1. 用户机器环境盘点。
2. 归档下载与 SHA-256。
3. 解压文件结构和校验。
4. COLMAP CPU sparse baseline。
5. 有合适 GPU 时再评估 dense MVS / 3DGS。
6. scan_eval 对齐和几何指标。
7. 真正的渲染/新视角检查及人工验收。

不要把 CI 合成数据测试写成真实数据通过；不要把提供的 points3D.txt 写成 ground truth；不要把提供的相机位姿写成 Kynorbit 的重建算法结果。
