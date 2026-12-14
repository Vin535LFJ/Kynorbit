# Kynorbit Lab — Start Here

在 GitHub 创建空仓库 `kynorbit-lab` 后，将本模板目录内容复制到新仓库根目录。

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev,recon]"
python scripts/check_environment.py
```

## R-001 数据获取

1. 阅读 `experiments/R-001-ETH3D/README.md` 和许可。
2. 确认非商业研究用途。
3. 下载时必须显式传入 `--accept-license`。
4. 数据放在仓库外部。
5. 解压后记录 SHA-256，检查相机文件和评估点云。
6. 先跑 COLMAP 稀疏基线，再决定是否进行稠密重建和 3DGS。

```powershell
python scripts/download_eth3d.py --output D:\KynorbitData\ETH3D\delivery_area --accept-license
```

默认状态是 INITIALIZING。没有运行和评估证据时，不得标记为 COMPLETED 或 ACCEPTED。
