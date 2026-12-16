# R-001 渲染校验说明（输入素材 / 点云来源 / 如何对照）

本目录只服务于「用户视觉校验」：判断预览图渲染得对不对、坐标系有没有对齐。不是官方几何评价。

## 1. 输入素材是什么（ETH3D `delivery_area`，CC BY-NC-SA 4.0，仅限非商业研究）

原始数据根目录（WSL）：`/mnt/d/KynorbitData/ETH3D/extracted/delivery_area`（Windows：`D:\KynorbitData\ETH3D\extracted\delivery_area`）

| 内容 | 路径 | 数量 / 规格 |
|---|---|---|
| 输入照片 | `images/dslr_images_undistorted/DSC_0675.JPG … DSC_0718.JPG` | 44 张，6208×4135，官方已去畸变 |
| 相机标定 | `dslr_calibration_undistorted/cameras.txt`、`images.txt`、`points3D.txt` | 1 个 PINHOLE 相机，44 条位姿（ETH3D 官方提供） |
| 参考真值点云 | `dslr_scan_eval/scan1.ply`、`scan2.ply` | 激光扫描：9,312,881 + 15,585,634 = 24,898,515 点，仅 XYZ、无颜色 |
| 真值对齐 | `dslr_scan_eval/scan_alignment.mlp` | scan1 平移 (0.283, -0.0145, -3.2256)；scan2 旋转+平移 |

场景是室内装卸区（delivery area）：卷帘门、黄黑警示条纹柱、绿色料箱、木箱托盘、白色小货车、蓝白标牌、货架、长走廊和水泥地面。

## 2. 预览图渲染的是什么点云

- **fused.ply**（`D:\KynorbitRuns\R001\dense-mvs-wsl\R-001_20261216T033635Z\workspace\dense\fused.ply`）
  - 来源：本机 WSL COLMAP 3.13.0（CUDA，RTX 4060 Laptop 8GB）PatchMatch Stereo（`geom_consistency=true`, `max_image_size=1200`）+ Stereo Fusion，由上面 44 张照片 + 官方位姿重建。
  - 919,083 个带颜色点，24.8 MB；坐标在 ETH3D 相机/重建坐标系（单位米）。
  - 含离群点：AABB 约 X[-55.8, 17.4] Y[-10.9, 38.0] Z[-8.0, 1.4]，明显大于真实场景，所以 `previews/fused_*.png` 自动拟合相机时主体显得偏小。
- **meshed-poisson.ply**：同一 `fused.ply` 经 COLMAP Poisson mesher 生成；1,650,952 顶点 / 3,242,615 三角面，73.5 MB，AABB 约 X[-18.4, 15.2] Y[-8.7, 20.9] Z[-5.2, -0.19]。
- 预览 PNG 由 Open3D 0.20.0 离屏渲染（`scripts/render_previews.py`，1600×1000，6 个固定视角，相机参数在各 `*_preview_meta.json`）。`fused_*.png` 是点云（defaultUnlit 着色点），`mesh_*.png` 是带光照的网格。

## 3. 本目录的对照文件

| 文件 | 用途 |
|---|---|
| `source_contact_sheet.jpg` | 44 张输入照片缩略图总览（带文件名） |
| `source_sample_DSC_0675.jpg` / `_0697` / `_0718` | 3 张代表性原图（1600px 宽） |
| `gt_perspective_overview.png` / `gt_top.png` | 官方激光真值 `scan1+scan2` 按 `scan_alignment.mlp` 变换后、0.02 m 体素下采样（2,727,074 点）在同机位渲染（深灰点） |
| `fused_samecam_*.png` | `fused.ply` 用与 mesh 预览完全相同的相机重渲 |
| `compare_perspective_overview.jpg` / `compare_top.jpg` | 三栏并排：真值激光扫描 ｜ fused.ply ｜ Poisson mesh，同机位同尺度 |

## 4. 怎么判断渲染对不对

1. 先看 `source_contact_sheet.jpg` 认识场景（卷帘门、黄黑柱、绿色料箱、木箱、白车、标牌、走廊）。
2. 看 `compare_perspective_overview.jpg` / `compare_top.jpg`：三栏的轮廓、主要结构位置和比例应大体重合；真值覆盖更完整（包含重建没拍到的区域），重建只有照片拍到的部分且边缘有孔洞/漂浮点，这是预期现象。
3. 看 `previews/mesh_*.png`：颜色来自照片，物体颜色/位置应与原图一致（黄黑条纹、绿色料箱、蓝白标牌）。
4. 注意：真值点云无颜色，渲染为统一深灰；真值点云分辨率 0.02 m 体素，细节少于原始 2490 万点。
5. 需要其他角度或细节可改 `--views` / 相机重跑 `scripts/render_gt_compare.py`（每次只跑一个视角，Open3D 同进程多次离屏渲染会崩溃）。
