# R-001 数据获取清单 — ETH3D delivery_area

## 来源与许可

- 官方数据集页：https://www.eth3d.net/datasets
- 官方格式文档：https://www.eth3d.net/documentation
- 许可：CC BY-NC-SA 4.0：https://creativecommons.org/licenses/by-nc-sa/4.0/
- 场景：delivery_area，44 张预去畸变 DSLR 图像。
- 本轮用途：用户已明确确认仅用于非商业实验研究。

## 两个已实际探测并下载检查的官方归档

| 文件 | 归档内容 | 官方页面体量 |
|---|---|---:|
| delivery_area_dslr_undistorted.7z | 44 张图像 + COLMAP calibration (cameras.txt, images.txt, points3D.txt) | 约 0.5 GB |
| delivery_area_dslr_scan_eval.7z | scan_alignment.mlp + scan1.ply + scan2.ply | 约 0.1 GB |

这两个官方 URL 在 GitHub 托管 Runner 上返回 HTTP 200，已成功下载并经 7z l 核实内部目录。曾猜测的独立文件 delivery_area_dslr_calibration_undistorted.7z 返回 HTTP 404，不得使用或记录为必需包。

实际归档 SHA-256（2026-12-15，GitHub 临时 Runner 下载）：

- 图像 + 标定包：9acf5efec4b99a69b89ebb87b403259730756c1a510307c92e5f2ce2d22658f3
- scan_eval 包：8e07f7a7956a41c1ecc18ca8a61d3fff274c080050301a1b7dff12a3ca5ed5d2

注意：上述 Runner 临时下载已用于核实归档结构，Runner 磁盘不会自动同步到用户本机；用户本机或后续持久化实验 Runner 需重新下载，下载器会重新记录 SHA-256。

## 许可条件

ETH3D 数据为 CC BY-NC-SA 4.0。用户已确认本轮仅非商业实验研究。不得默认用于商业产品或商业训练用途；若未来用途改变，应重新核验许可与数据衍生物限制。

## 归档解压结构

~~~text
delivery_area/
├── images/dslr_images_undistorted/              # 44 JPG
├── dslr_calibration_undistorted/
│   ├── cameras.txt
│   ├── images.txt
│   └── points3D.txt
└── dslr_scan_eval/
    ├── scan_alignment.mlp
    ├── scan1.ply
    └── scan2.ply
~~~

## 获取命令

~~~powershell
python kynorbit-lab/scripts/download_eth3d.py --output D:\KynorbitData\ETH3D\archives --accept-license
7z x D:\KynorbitData\ETH3D\archives\delivery_area_dslr_undistorted.7z -oD:\KynorbitData\ETH3D\extracted -y
7z x D:\KynorbitData\ETH3D\archives\delivery_area_dslr_scan_eval.7z -oD:\KynorbitData\ETH3D\extracted -y
python kynorbit-lab/scripts/validate_r001_dataset.py --data-root D:\KynorbitData\ETH3D\extracted\delivery_area
~~~

## 数据验收

- 44 张图像且文件签名有效。
- cameras.txt 中为 PINHOLE，参数数和焦距合法。
- images.txt 含 44 个唯一 image ID 和 44 个唯一文件名；相机引用合法。
- 每条标定图像引用都匹配图像包中的实际图像。
- scan_alignment.mlp XML 可解析。
- MLP 引用的 scan1 / scan2 PLY 均存在，并有 16 个有限矩阵元素。
- PLY 有效且顶点数据非空。

## 几何评估

必须应用 scan_alignment.mlp 矩阵。首选 ETH3D 官方 multi-view-evaluation，其 accuracy / completeness / F-score 会处理可见性与遮挡；Chamfer 作为补充而非唯一验收指标。

## 当前状态

- 用户许可确认：CONFIRMED_NONCOMMERCIAL_RESEARCH
- 临时 Runner HTTP 探测：PASS（两个必需归档 HTTP 200）
- 临时 Runner 下载 + SHA-256 + 归档目录检查：PASS
- 持久化数据预检：等待本次 CI 的真实数据 step
- COLMAP：NOT_RUN
- 官方几何评估：NOT_RUN
- 视觉验收：NOT_RUN
