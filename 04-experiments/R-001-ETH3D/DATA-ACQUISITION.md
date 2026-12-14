# R-001 数据获取清单 — ETH3D delivery_area

## 数据来源与范围

- 官方数据集页面：<https://www.eth3d.net/datasets>
- 官方格式文档：<https://www.eth3d.net/documentation>
- 官方许可声明：<https://www.eth3d.net/>
- 场景：delivery area，室内，44 张 DSLR 图像。

首轮只下载两个包：

| 文件 | 用途 | 官方页面标注体量 |
|---|---|---:|
| `delivery_area_dslr_undistorted.7z` | 预去畸变 JPEG 和配套 COLMAP 相机数据 | 约 0.5 GB |
| `delivery_area_dslr_scan_eval.7z` | 激光扫描评估点云 | 约 0.1 GB |

首轮不下载 clean scan、raw scan、depth 或全数据集包。

## 许可

ETH3D 网站声明数据采用 **CC BY-NC-SA 4.0**。本实验限定为非商业研究/教学验证，保留来源与引用。不得默认将原始数据或数据衍生物用于商业产品；如用途变化，先重新核验许可。

许可文本：<https://creativecommons.org/licenses/by-nc-sa/4.0/>

## 下载地址

- <https://www.eth3d.net/data/delivery_area_dslr_undistorted.7z>
- <https://www.eth3d.net/data/delivery_area_dslr_scan_eval.7z>

## 获取前置条件

1. 确认用途符合 CC BY-NC-SA 4.0 的非商业条件。
2. 用官方页面确认下载链接有效。
3. 下载到 Git 仓库外部，例如 `D:/KynorbitData/ETH3D/delivery_area`。
4. 下载后记录文件大小、SHA-256、日期和数据版本。
5. 解压后检查图像、`cameras.txt`、`images.txt` 和评估 PLY。

ETH3D 文档说明：多视角相机内参和图像外参采用 COLMAP 文本格式；预去畸变图像使用 PINHOLE 模型。激光扫描由 Faro Focus X 330 获取；评估版本排除了异常点和仅被极少图像观测的点。

## 评价计划

- 几何：重建点云/Mesh 与 scan_eval 对齐后计算 Chamfer、Precision/Recall/F-score。
- 外观：保留输入视角并选取留出视角检查新视角质量。
- 可浏览性：记录场景加载、预览 FPS、峰值内存/显存。

## 当前状态

- 数据：NOT_DOWNLOADED
- SHA-256：PENDING
- COLMAP：NOT_RUN
- Mesh/3DGS：NOT_RUN
- 几何/视觉验收：NOT_RUN

当前执行环境无法解析 ETH3D 主机，本次没有下载或处理数据。
