# R-001 数据获取清单 — ETH3D delivery_area

## 许可确认

用户已于 2026-12-15 明确确认：本轮仅用于非商业实验，不用于商业研究/产品。ETH3D 数据官方采用 CC BY-NC-SA 4.0。若用途改变，必须先重新审查许可，不得将本次同意扩展为商业授权。

## 官方数据源与必需归档

官方数据页：https://www.eth3d.net/datasets  
官方格式文档：https://www.eth3d.net/documentation  
许可：https://creativecommons.org/licenses/by-nc-sa/4.0/

官方页面列出的 delivery_area 高分辨率多视角训练数据为：

| 文件 | 用途 | 官方页面体量 |
|---|---|---:|
| delivery_area_dslr_undistorted.7z | 44 张预去畸变图像 | 约 0.5 GB |
| delivery_area_dslr_scan_eval.7z | 独立扫描评估点云 | 约 0.1 GB |

官方文档规定图像标定是 COLMAP 格式：cameras.txt、images.txt；undistorted 图像使用 PINHOLE，相比原始畸变图像的 THIN_PRISM_FISHEYE 模型。points3D.txt 如存在，是图像三角化结果，不是 ground truth。scan_eval 是几何评价点云。

## Calibration 归档处理

ETH3D 官方数据页的可见表格未单独列出 delivery_area 的 calibration 文件链接。第三方 PoMVG DatasetLoader 文档记录了单独的 dslr_calibration_undistorted archive；NVIDIA 的 ETH3D 预处理脚本使用全量 multi_view_training_dslr_undistorted.7z 来获取图像与标定。两类资料说明标定目录可能来自单独归档，也可能从合并训练归档取得，但不能仅凭推断作结论。

本项目采取以下获取策略：
1. 下载官方页面列出的两个最小单场景归档。
2. 探测候选官方域名 calibration archive URL；若可用则下载并记录 SHA-256。
3. 解压后必须检查 dslr_calibration_undistorted/cameras.txt 与 images.txt。
4. 如果标定仍缺失，停止 preflight；再研究官方的 multi_view_training_dslr_undistorted.7z 全量归档是否为更小数据包的可靠替代方案。
5. 不使用未经许可核验的 Hugging Face/GitHub 镜像，不把第三方镜像标记为官方来源。

## 下载命令

~~~powershell
python kynorbit-lab/scripts/download_eth3d.py --output D:\KynorbitData\ETH3D\delivery_area --accept-license
~~~

## 获取后检查

将所有下载归档解压到同一场景目录；不要将数据写入 Git。运行：

~~~powershell
python kynorbit-lab/scripts/validate_r001_dataset.py --data-root D:\KynorbitData\ETH3D\delivery_area
~~~

只有报告状态为 PREFLIGHT_PASS_NOT_RECONSTRUCTED，才允许运行 COLMAP。

## 状态

用户许可确认：CONFIRMED_NONCOMMERCIAL_EXPERIMENTATION  
数据归档：NOT_DOWNLOADED（等待本次 GitHub Actions acquisition job）  
校验：NOT_RUN_ON_REAL_DATA  
COLMAP：NOT_RUN  
几何/视觉验收：NOT_RUN
