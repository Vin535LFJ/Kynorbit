# R-001 多场景统一报告（TR-005-D，B1.1 多场景验证）

- **日期**：2026-12-20
- **任务**：TR-005-D（P1-A）；汇总 TR-005-A（多相机 COLMAP 支持）、TR-005-B（office 失败诊断）、TR-005-C（courtyard 独立 SfM-Dense）
- **场景**：ETH3D `delivery_area`（44 图 / 1 相机，历史开发基准）、`office`（26 图 / 1 相机，B1.1 Dev）、`courtyard`（38 图 / 4 相机，B1.1 Dev）；`facade`（B1.2 Held-out）**未下载、未调参、未评价**（TR-006 保持 `BLOCKED`）
- **许可**：ETH3D 数据 CC BY-NC-SA 4.0，仅非商业研究（`DS-ETH3D`）；本报告不改变任何人工验收状态（`R-001-VISUAL = PARTIAL`、`R-001-MESH-GATE = PARTIAL` 保持）。

## 1. 记账纪律（先读）

1. **不混合不同场景点云**：本报告只做并列汇总，不拼接、不平均任何跨场景点云或分数。
2. **Known-Pose 与 Independent SfM 分开记账**：同一场景两条路线是不同运行、不同输入位姿，数值只引用各自运行，不互相替代；courtyard 的 Known-Pose Dense 与 Independent SfM-Dense 是两次独立运行。
3. **官方 ETH3D evaluator 只评价 `fused.ply` 点云**，不评价 Poisson Mesh；下文 Mesh 指标是独立拓扑诊断，**不是官方分数**，也不能用点云 F1 代表 Mesh 质量。
4. **固定视角预览**来自官方注册相机位姿（`images.txt` 首条位姿，COLMAP w2c 转 eye/target/up）；**新视角预览**是 AABB 稳健包围盒（1–99 百分位）派生的 overview/top/front，仅用于观察结构/遮挡，不是几何精度证据。

## 2. 统一工具链与配置

| 阶段 | 脚本 | 说明 |
|---|---|---|
| 稀疏 SfM | `kynorbit-lab/scripts/run_colmap_sparse.py` | `--camera-configuration {auto,shared,multi}`（TR-005-A）；多相机时匹配前用官方内参修补 COLMAP DB，mapper 固定内参；CPU |
| 对齐 | 同上（`model_aligner`） | 独立 SfM 相机中心对齐到官方参考相机坐标系（阈值 0.5 m） |
| 稠密 MVS + Poisson | `kynorbit-lab/scripts/run_r001_mvs.py` | 1200 px、`geom_consistency=true`、`cache_size_gb=4`；`--input-model <aligned text model>` + `--input-model-aligned-to-reference`；GPU |
| 官方评价 | 固定镜像 `kynorbit/eth3d-multiview-evaluation:r001-0daa4f4`（commit `0daa4f4`） | 只评 `fused.ply`；1/2/5/10/20/50 cm |
| 预览 + Mesh 诊断 | `kynorbit-lab/scripts/r001_scene_previews.py`（WSL `kynorbit-preview`：Open3D 0.20.0 离屏 + numpy） | 固定视角 + 新视角 PNG、`preview-meta.json`、`mesh-diagnostics.json` |
| 失败诊断 | `kynorbit-lab/scripts/diagnose_eth3d_registration.py` | CPU/stdlib，读 COLMAP DB + 日志 + 标定 |

关键文件 SHA-256：

| 文件 | SHA-256 |
|---|---|
| `artifacts/office-independent-dense-1200/evaluation-results.json` | `27e3640cdb4481d963fd06bb19539acc4f01203107816fe843e520423c8ec02f` |
| `artifacts/courtyard-independent-dense-1200/evaluation-results.json` | `d05bf776461caf03ca3f6a8979e303f28846f615e199c21acec3c65a68ef503d` |
| `artifacts/independent-dense-1200/evaluation/results.json`（delivery_area） | `6830b4e1e7cfa14cb3af309aa9d5d53cdc2bb2de702fcf74279acbe9f55eb1f8` |
| `artifacts/courtyard-dense-1200/evaluation-results.json`（Known-Pose） | `2dc3e0ba6aa04979f3a00fa34b3a0ff1e882bdf3767f69106e1852b14b606767` |
| office 独立稠密 `run_manifest.json`（Git 外） | `431ecc4c4597ff31933ae1f7c956a77d18e0316bfd182935e9d9ea830ebbe11b` |
| courtyard 独立稠密 `run_manifest.json`（Git 外） | `1115c5c8726e51fabc0204a2b004b09c4f103e1cabe1ac78290efc4fff532704` |
| office 稀疏 `colmap_manifest.json`（Git 外） | `b67e6a164c47430921c4463f67bc499d3681b0f5e1ce9d579ac7328fa4648530` |
| courtyard 稀疏 `colmap_manifest.json`（Git 外） | `3f345492a53f270b96d97205a5e005b73f58a2c303d832352aae4b78506ebb19` |

## 3. 逐场景记录

### 3.1 delivery_area（44 图 / 1 相机）

| 路线 | 注册图像 | 稀疏点 | fused.ply | F1@5cm | 证据 |
|---|---|---:|---:|---:|---|
| Known-Pose Dense 1200 | 官方位姿 44/44 | — | 919,083 点 / 24,815,475 B | **0.751091** | `artifacts/evaluation-1200/`、`artifacts/dense-1200/` |
| Known-Pose Dense 2400 | 官方位姿 44/44 | — | 见 `artifacts/dense-2400/` | **0.820659** | `artifacts/evaluation-2400/` |
| Independent SfM → Dense 1200 | **44/44**（CPU SfM，对齐 mean 3.877 mm / median 3.522 mm） | 15,773 | 930,779 点 / 25,131,267 B | **0.754188** | `artifacts/independent-dense-1200/`、`artifacts/independent-sfm/` |
| Independent SfM → Dense 2400 | 同上 | 15,773 | 见 `artifacts/independent-dense-2400/` | **0.824972** | `artifacts/independent-dense-2400/` |

- 官方 Acc / Comp / F1（Independent 1200，1/2/5/10/20/50 cm）：0.652592 / 0.859665 / 0.956274 / 0.977358 / 0.984372 / 0.989313；0.148403 / 0.366824 / 0.622613 / 0.753029 / 0.856200 / …；0.241815 / 0.514225 / 0.754188 / 0.850652 / 0.915823 / 0.972127。Known-Pose 1200/2400 与 Independent 2400 全表见各自 `evaluation/results.json`。
- 资源（Known-Pose 1200）：undistorter 25.771 s、patch_match 248.714 s、fusion 19.079 s、Poisson 54.069 s；峰值显存 535 MiB。Independent 1200：25.335 / 245.762 / 19.097 / 57.959 s；峰值显存 511 MiB。
- Mesh 诊断（Independent 1200 `meshed-poisson.ply`）：1,695,077 顶点 / 3,330,103 面，52 连通分量，边界边 59,945，非流形边 0，退化面 133，非水密（见 `artifacts/independent-dense-1200/mesh-diagnostics.json`）。
- 预览：`artifacts/previews-indep-1200/`（Independent 1200，含同机位对照）、`artifacts/previews-indep-2400/`、`artifacts/previews-1200/`、`artifacts/previews-2400/`（Known-Pose）。
- 已知限制：Independent 1200 Runner 内嵌 `docker build` 因 Docker Hub 不可达失败，官方评价用同一固定镜像单独执行（`artifacts/independent-dense-1200/README.md`）；`fused.ply` 含离群点，早期自动取景主体偏小。

### 3.2 office（26 图 / 1 相机）

| 路线 | 注册图像 | 稀疏点 | fused.ply | F1@5cm | 证据 |
|---|---|---:|---:|---:|---|
| Independent SfM → Dense 1200 | **19/26**（第二模型 7 图；对齐 0.5 m 成功） | — | 99,062 点 / 2,674,907 B | **0.292** | `artifacts/office-independent-dense-1200/` |

- 官方 Acc / Comp / F1（1/2/5/10/20/50 cm）：Acc 0.789 / 0.878 / 0.958 / 0.981 / 0.985 / 0.989；Comp 0.069 / 0.109 / 0.172 / 0.236 / 0.311 / 0.420；F1 **0.126 / 0.194 / 0.292 / 0.380 / 0.473 / 0.589**。
- 资源：undistorter 12.611 s、patch_match 138.918 s、fusion 6.640 s、Poisson 12.201 s，总墙钟 173.37 s（RTX 4060 Laptop 8 GB）。
- Mesh 诊断（`meshed-poisson.ply`）：162,291 顶点 / 306,013 面，22 连通分量，边界边 18,525，非流形边 0，退化面 27，最大分量面积占比 0.463，非水密（见 `mesh-diagnostics.json`）。
- 预览：`artifacts/office-independent-dense-1200/previews/`（固定视角 `DSC_0255.JPG` 位姿的 `fixed_view_fused.png` / `fixed_view_mesh.png`；新视角 `novel_view_overview_fused.png` / `novel_view_overview_mesh.png` / `novel_view_top_fused.png` / `novel_view_front_fused.png`；元数据 `preview-meta.json`）。
- **失败原因**（详见 `OFFICE-FAILURE-DIAGNOSIS.md` 与 `artifacts/office-independent-dense-1200/diagnosis-evidence.json`）：19 图模型排除 `DSC_0228` 与 `DSC_0236–0241`；`DSC_0236–0241` 自成 7 图模型（+桥接图 `DSC_0230`），内部 15/15 验证对、2739 inliers，但与 19 图集合仅 11 对、268 inliers，且 13/15 内部对为 `PLANAR_OR_PANORAMIC` 退化配置；特征数不是瓶颈（未注册簇 1153–2672 特征）。诊断阶段未调参。
- 已知限制：仅 19/26 注册，不能当作高质量 office 基准；视觉验收 PENDING。

### 3.3 courtyard（38 图 / 4 相机）

| 路线 | 注册图像 | 稀疏点 | fused.ply | F1@5cm | 证据 |
|---|---|---:|---:|---:|---|
| **Independent SfM（多相机）→ Dense 1200** | **38/38**（相机 0/1/2/3 = 1/23/2/12；对齐 0.5 m 首次成功，mean 4.572 mm / median 3.276 mm） | 24,717 | 695,808 点 / 18,787,050 B | **0.736094** | `artifacts/courtyard-independent-dense-1200/` |
| Known-Pose Dense 1200（**分开记账**） | 官方位姿 38/38（4 相机） | — | 见 `evaluation-results.json` | 0.736454 | `artifacts/courtyard-dense-1200/` |

- 官方 Acc / Comp / F1（Independent 1200，1/2/5/10/20/50 cm）：Acc 0.608 / 0.809 / 0.946 / 0.985 / 0.993 / 0.996；Comp 0.053 / 0.224 / 0.602 / 0.740 / 0.831 / 0.912；F1 **0.098 / 0.351 / 0.736 / 0.845 / 0.905 / 0.952**。
- 资源：稀疏（CPU）299.7 s（extract 129.4 / match 102.7 / mapper 62.4），峰值 RSS 约 2.41 GiB；稠密 300.2 s（undistorter 23.673 / patch_match 203.699 / fusion 17.156 / Poisson 50.769），峰值 VRAM 未采样（`null`，GPU 运行前后空闲且无 OOM，Poisson 日志峰值 RAM 4,549 MB）。
- Mesh 诊断（`meshed-poisson.ply`）：1,362,955 顶点 / 2,671,391 面，62 连通分量，边界边 54,553，非流形边 0，退化面 159，最大分量面积占比 0.965，非水密（见 `mesh-diagnostics.json`）。
- 预览：`artifacts/courtyard-independent-dense-1200/previews/`（固定视角 `DSC_0323.JPG` 位姿；overview/top/front 新视角；fused + mesh；`preview-meta.json`）。
- 已知限制：点云 F1 与 Known-Pose 接近不代表路线相同；视觉验收 PENDING；峰值 VRAM 未采样。

## 4. 跨场景汇总（仅并列，不混合点云）

| 场景 | 相机数 | Independent 注册率 | Independent 稀疏点 | fused 点数 | Independent F1@5cm | Mesh 面数 | 连通分量 / 边界边 | 主要失败/限制 |
|---|---:|---|---:|---:|---:|---:|---|---|
| delivery_area | 1 | 44/44 | 15,773 | 930,779（1200 px） | 0.754188 | 3,330,103 | 52 / 59,945 | 离群点；Runner 内嵌 docker build 网络失败（评价已单独补跑） |
| office | 1 | 19/26 | — | 99,062 | 0.292 | 306,013 | 22 / 18,525 | 7 图簇匹配弱 + 平面退化，`DSC_0228` 未注册 |
| courtyard | 4 | 38/38 | 24,717 | 695,808 | 0.736094 | 2,671,391 | 62 / 54,553 | 峰值 VRAM 未采样；多相机内参已逐相机固定 |

## 5. 预览索引

| 场景 | 固定视角（官方相机位姿） | 新视角 | 元数据 |
|---|---|---|---|
| delivery_area | 既有 `artifacts/previews-indep-1200/` 同机位对照图（与输入照片/真值同机位三栏）；本轮未另行渲染官方相机位姿的 Open3D 固定视角 | `artifacts/previews-1200/`、`previews-2400/`、`previews-indep-1200/`、`previews-indep-2400/`（perspective_overview/top/front/left/right/detail） | `previews-1200/fused_preview_meta.json` 等 |
| office | `artifacts/office-independent-dense-1200/previews/fixed_view_fused.png`、`fixed_view_mesh.png` | `novel_view_overview_fused.png`、`novel_view_overview_mesh.png`、`novel_view_top_fused.png`、`novel_view_front_fused.png` | `previews/preview-meta.json` |
| courtyard | `artifacts/courtyard-independent-dense-1200/previews/fixed_view_fused.png`、`fixed_view_mesh.png` | 同上 4 张新视角 | `previews/preview-meta.json` |

预览均由真实 `fused.ply` / `meshed-poisson.ply` 渲染（Open3D 0.20.0 离屏，Vulkan llvmpipe 软件渲染），输入 SHA-256、视角参数、工具版本与调用参数写入各 `preview-meta.json`；office/courtyard 的 `mesh-diagnostics.json` 同样记录 `invocation`（argv/exit_code）与工具提交 `c8cc480`（新增预览脚本的提交）。

## 6. B1.1 多场景验证出口清单

- [x] 统一工具链（同一 `run_colmap_sparse.py` + `run_r001_mvs.py` + 官方 evaluator）完成三场景各自实验（office/courtyard 1200 px；delivery_area 1200/2400 px 历史基准）。
- [x] 每场景独立评价：官方 Accuracy/Completeness/F1 分别记录，Known-Pose 与 Independent 不混写，不混合场景点云。
- [x] 失败原因：office 有量化诊断（`OFFICE-FAILURE-DIAGNOSIS.md`）；delivery_area/courtyard 限制已记录。
- [x] 预览：office/courtyard 有固定官方相机视角 + 新视角预览；delivery_area 沿用既有 `previews-*` 新视角与同机位对照图（未另行渲染官方相机位姿的固定视角）。
- [x] Mesh 拓扑诊断：三场景 `mesh-diagnostics.json` 均记录顶点/面/连通分量/边界边/非流形边/退化面；官方 F1 不套用于 Mesh。
- [ ] TR-005-E / TR-006：配置冻结与 `facade` held-out 最终验证 —— **未做**（facade 未下载、未调参；仍 `BLOCKED`，待用户决定/下载后按冻结配置只评一次）。

## 7. 复现命令（要点）

```bash
# 多相机独立稀疏（courtyard；WSL，CPU）
python kynorbit-lab/scripts/run_colmap_sparse.py \
  --data-root /mnt/d/KynorbitData/ETH3D/extracted/courtyard \
  --output /mnt/d/KynorbitRuns/BM003/courtyard-independent-sfm \
  --colmap /home/nunaios/miniforge3/envs/colmap/bin/colmap
# 独立稠密 + 官方评价（输入为对齐后的独立稀疏模型）
python kynorbit-lab/scripts/run_r001_mvs.py \
  --data-root /mnt/d/KynorbitData/ETH3D/extracted/courtyard \
  --output-root /mnt/d/KynorbitRuns/BM003/courtyard-independent-dense-1200 \
  --download-manifest /mnt/d/KynorbitRuns/BM003/courtyard-download-manifest.json \
  --colmap-exe /home/nunaios/miniforge3/envs/colmap/bin/colmap \
  --gpu-index 0 --max-image-size 1200 --cache-size-gb 4 --geom-consistency \
  --input-model <aligned_model text dir> --input-model-aligned-to-reference \
  --run-poisson-mesher
# 预览 + Mesh 诊断（WSL kynorbit-preview 环境）
~/miniforge3/envs/kynorbit-preview/bin/python kynorbit-lab/scripts/r001_scene_previews.py \
  --run-dir <run dir> --dataset-root /mnt/d/KynorbitData/ETH3D/extracted/<scene> \
  --out-dir 04-experiments/R-001-ETH3D/artifacts/<scene>-independent-dense-1200/previews \
  --diagnostics-out 04-experiments/R-001-ETH3D/artifacts/<scene>-independent-dense-1200/mesh-diagnostics.json
```

实际执行的完整命令、退出码、日志与输出哈希见各场景 `evaluation-results.json` / `run_manifest.json` / `colmap_manifest.json`；office 诊断见 `OFFICE-FAILURE-DIAGNOSIS.md`。
