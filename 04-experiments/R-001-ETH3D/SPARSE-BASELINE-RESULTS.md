# R-001 — CPU Sparse SfM 与官方几何评价记录

## 当前核实状态

**真实 ETH3D 数据获取与预检已通过；COLMAP 稀疏重建和官方几何评价尚无可验证的成功运行。**

- 数据获取 / 真实预检：[GitHub Actions #49511152511](https://github.com/Vin535LFJ/Kynorbit/actions/runs/49511152511)
- 数据获取证据 artifact：[r001-eth3d-acquisition-evidence](https://github.com/Vin535LFJ/Kynorbit/actions/runs/49511152511/artifacts/16864592483)
- 稀疏流水线尝试：[GitHub Actions #49515758752](https://github.com/Vin535LFJ/Kynorbit/actions/runs/49515758752)。该次运行 failure，GitHub API 返回 0 jobs、0 artifacts；没有执行 COLMAP。

## 已有真实数据证据

用户于 2026-12-15 确认本轮 ETH3D 仅用于非商业实验和研究。

| 官方归档 | 字节数 | SHA-256 |
|---|---:|---|
| `delivery_area_dslr_undistorted.7z` | 478,076,254 | `9acf5efec4b99a69b89ebb87b403259730756c1a510307c92e5f2ce2d22658f3` |
| `delivery_area_dslr_scan_eval.7z` | 122,553,428 | `8e07f7a7956a41c1ecc18ca8a61d3fff274c080050301a1b7dff12a3ca5ed5d2` |

真实 preflight 通过：44/44 张有效图像（482,635,990 bytes）；1 个 PINHOLE 相机（6208 × 4135）；44 条位姿记录、44/44 图像名匹配；scan_alignment.mlp 存在并引用 scan1.ply / scan2.ply；两个 PLY 顶点数分别为 9,312,881 与 15,585,634。

图像归档中包含 dslr_calibration_undistorted/cameras.txt、images.txt、points3D.txt，不需要第三个 calibration 归档。原始数据只在临时 GitHub runner 中使用，未提交 Git，也未传输到用户电脑。

## 当前没有的证据

COLMAP 注册图像数、阶段耗时、相机中心对齐误差、独立稀疏点云、官方 Accuracy / Completeness / F1、Dense MVS、Mesh、渲染预览和视觉验收目前全部 NOT RUN / NOT VERIFIED。

此前某草稿把标准 PR 验证运行 #49507263272 误写成 COLMAP 运行，并列出 44/44 注册及 F1 数值。该运行属于程序验证 workflow，不是 COLMAP workflow；这些数字已撤销，不可引用。

## 下一阶段

修复后的 workflow 应下载并预检两个归档、执行 CPU COLMAP feature extraction / matching / mapping、用官方相机中心对齐独立 SfM 模型，再使用固定 commit 0daa4f4de036d47d37a6ba054c51fd66642ef896 的 ETH3D evaluator。只上传日志、模型、manifest 和 SHA-256 证据，不上传原始数据。

COLMAP 文档：
- https://github.com/colmap/colmap/blob/main/doc/faq.rst
- https://github.com/colmap/colmap/blob/main/doc/cli.rst

ETH3D 官方 evaluator：
- https://github.com/ETH3D/multi-view-evaluation

## P3 决策

**暂不创建独立 kynorbit-recon 仓库。** 真实 data preflight 证明数据输入链路已建立，但没有证明重建管线产出了可用几何。至少取得真实 sparse 运行、dense MVS、官方几何比较和可视化证据后，再决定拆分。


## 2026-12-15 CPU sparse execution attempt

[GitHub Actions #49519652129](https://github.com/Vin535LFJ/Kynorbit/actions/runs/49519652129) confirms that the integrated workflow now starts correctly:

- CPU COLMAP 3.7 and 7-Zip installed successfully.
- Both official archives downloaded and extracted successfully.
- Real-data preflight passed again: 44 images, 1 PINHOLE camera, 44 pose rows and 44/44 image-name matches; both scan_eval clouds and the original MLP were found.
- Exporting the ETH3D-provided calibrated sparse model succeeded (479,849-byte PLY). This is a supplied reference model, **not** a new Kynorbit SfM result.
- Independent SfM stopped before feature extraction because a local runner-script patch had accidentally embedded literal escaped newlines, leaving `extract_help` undefined. Registered images: 0. Evaluator steps were skipped.
- Full failure evidence artifact: [r001-cpu-sparse-execution-evidence #16868193373](https://github.com/Vin535LFJ/Kynorbit/actions/runs/49519652129/artifacts/16868193373).

The script patch is being corrected and covered by a unit test. No new-SfM geometry metric or F1 value is available from this attempt.
