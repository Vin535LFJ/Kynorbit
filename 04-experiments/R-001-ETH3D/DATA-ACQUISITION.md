# R-001 数据获取清单 — ETH3D delivery_area

## 数据来源与范围

- 官方数据集页面：https://www.eth3d.net/datasets
- 官方格式文档：https://www.eth3d.net/documentation
- 官方许可声明：https://www.eth3d.net/
- 场景：delivery area，室内，44 张 DSLR 图像。

## 必需数据包

首轮需准备三个归档，而不是原先登记的两个：

| 文件 | 用途 | 体量 |
|---|---|---:|
| delivery_area_dslr_undistorted.7z | 预去畸变 DSLR 图像 | 官方页面约 0.5 GB |
| delivery_area_dslr_calibration_undistorted.7z | COLMAP 相机内参和图像位姿 | 官方数据表未单独标注体量；以下载 manifest 为准 |
| delivery_area_dslr_scan_eval.7z | 激光扫描评估点云 | 官方页面约 0.1 GB |

标定包的名称和解压布局参考 ETH3D 数据加载器文档；官方格式文档确认 calibration 文件为 COLMAP cameras.txt 和 images.txt。实际获取时须检查源端点可用性；不要以未经许可核验的镜像替代官方数据。

首轮不下载 clean scan、raw scan、depth、occlusion 或全数据集包。

## 许可

ETH3D 网站声明数据采用 CC BY-NC-SA 4.0。只有在明确确认用途符合非商业研究条件后才下载。保留来源与引用；不得默认将原始数据或数据衍生物用于商业产品；如用途变化，先重新核验许可。

许可文本：https://creativecommons.org/licenses/by-nc-sa/4.0/

## 下载地址

- https://www.eth3d.net/data/delivery_area_dslr_undistorted.7z
- https://www.eth3d.net/data/delivery_area_dslr_calibration_undistorted.7z
- https://www.eth3d.net/data/delivery_area_dslr_scan_eval.7z

## 获取前置条件

1. 确认用途符合 CC BY-NC-SA 4.0 的非商业条件。
2. 下载到 Git 仓库外部，例如 D:/KynorbitData/ETH3D/delivery_area。
3. 下载后记录三个文件的大小、SHA-256、日期和数据版本。
4. 使用 7-Zip 将三个归档解压到同一场景根目录。
5. 运行 kynorbit-lab/scripts/validate_r001_dataset.py。
6. 检查 44 张图像、cameras.txt、images.txt、PINHOLE 相机模型及 scan_eval PLY。

ETH3D 文档说明：undistorted images 使用 PINHOLE；原始畸变图像使用 THIN_PRISM_FISHEYE。images.txt 中存放 world-to-camera pose 和二维特征观测；points3D.txt 为图像三角化结果，不是 ground truth。scan_eval 排除了异常点以及仅由极少图像观测的点，用作几何评估点云。

## 评价计划

- 几何：重建点云/Mesh 与 scan_eval 对齐后计算 Chamfer、Precision/Recall/F-score。
- 外观：保留输入视角并选取留出视角检查新视角质量。
- 可浏览性：记录场景加载、预览 FPS、峰值内存/显存。

## 当前状态

- 图像归档：NOT_DOWNLOADED
- 标定归档：NOT_DOWNLOADED
- scan_eval 归档：NOT_DOWNLOADED
- SHA-256：PENDING
- 数据 preflight：NOT_RUN
- COLMAP：NOT_RUN
- Mesh/3DGS：NOT_RUN
- 几何/视觉验收：NOT_RUN

当前没有下载或处理数据。
