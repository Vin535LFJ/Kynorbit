# R-001 — ETH3D 室内重建基线

## 目标

从小规模多视角室内图像与相机信息重建可浏览的三维场景，并利用独立参考几何评价重建质量。

## 首选子集

ETH3D 官方数据集中的 `delivery_area`（具体图像/扫描包和许可在下载前核验）。不要先下载全量数据。

## 对照路线

1. 稀疏几何：相机位姿与 SfM 点云。
2. 稠密几何：MVS / 深度融合。
3. 表面路线：点云后处理、Mesh 重建和纹理。
4. 神经/基元路线：3D Gaussian Splatting（以数据格式和训练设置实际支持为准）。
5. 对照：直接点云显示。

## 必须保留

原始图像、相机标定/位姿、原始参考扫描、每条方法的输出和配置 manifest。原始数据不提交 Git。

## 当前结果

- G0 收口报告（本轮全部证据、对照、诊断与限制）：`G0-CLOSEOUT-REPORT.md`。
- 远端 CPU sparse baseline：`SPARSE-BASELINE-RESULTS.md`（COLMAP 3.7，Actions #49524130651，15,820 点）。
- 本机 Independent Sparse SfM（COLMAP 3.13.0 CPU，2026-12-16）：44/44 注册，15,773 点，对齐 mean 3.877 mm / median 3.522 mm；`artifacts/independent-sfm/`。
- 本机 Known-Pose Dense 1200 / 2400 px + 官方 dense 几何评价：`LOCAL-DENSE-RESULTS.md`、`artifacts/dense-1200/`、`artifacts/dense-2400/`、`artifacts/evaluation-1200/`、`artifacts/evaluation-2400/`。
- 本机 Independent SfM → Dense 1200 / 2400 px + 官方 dense 几何评价：`artifacts/independent-dense-1200/`、`artifacts/independent-dense-2400/`；同机位对照 `artifacts/previews-indep-1200/`、`artifacts/previews-indep-2400/`。
- 公开实验资料（原图、标定、点云、官方评价输出、预览图）：`artifacts/README.md`；>100 MB 的大文件在 GitHub Release `r001-artifacts-2026-12-16`。
- 用户视觉验收（2026-12-18 记录）：**PARTIAL** —— `R-001-VISUAL` known_pose = PARTIAL，independent_sfm = PARTIAL；`R-001-MESH-GATE` = PARTIAL（Mesh 仅展示资产带保留地接受，未定义定量门槛）。记录见 `09-dashboard/HUMAN-ACCEPTANCE.json`；不是完整 PASS。
- 多相机稀疏 SfM 输入支持（TR-005-A）：`kynorbit-lab/scripts/run_colmap_sparse.py` 新增 `--camera-configuration {auto,shared,multi}`（默认 `auto`：单相机数据集走 `shared`，多相机数据集走 `multi`）。`multi` 模式在特征提取后、匹配前用官方 `cameras.txt`/`images.txt` 修补 COLMAP `database.db` 的 `cameras` 行、`images.camera_id` 映射（以及 COLMAP 3.13 的 `rigs`/`frames`/`frame_data` 相机引用）并校验；mapper 仍固定不细化内参。真实 COLMAP 验证记录：WSL COLMAP 3.13.0 在 courtyard 8 图/4 相机子集探针上 8/8 注册且 4 个官方内参保持不变（TR-005-A）；完整 courtyard 独立运行 38/38 注册且 4 个 PINHOLE 内参逐相机与官方 `cameras.txt` 一致（TR-005-C，见下条）。courtyard 的独立 SfM 运行与结果记录仍由 TR-005-C 完成，本项不改变任何既有验收状态。
- 多相机 Independent SfM-Dense（TR-005-C，2026-12-19）：courtyard 独立 SfM 38/38 注册（4 相机逐相机内参，camera 0/1/2/3 = 1/23/2/12），24,717 稀疏点；`model_aligner` 0.5 m 首次成功（mean 4.572 mm / median 3.276 mm）；对齐模型经 1200 px Dense（geometric consistency）+ Poisson，官方 evaluator 对 `fused.ply`（695,808 点）给出 F1@1/2/5/10/20/50 cm = 0.0983424 / 0.35091 / 0.736094 / 0.844892 / 0.905189 / 0.952184。详见 `artifacts/courtyard-independent-dense-1200/README.md` 与 `evaluation-results.json`；与已知位姿 courtyard 运行分别记账、不混用，点云 F1 不适用于 Poisson Mesh；逐场景预览与统一报告见下条。

- 多场景预览、Mesh 诊断与统一报告（TR-005-D，2026-12-20）：office / courtyard 独立稠密运行新增固定官方相机视角与新视角（overview/top/front）预览（`artifacts/{office,courtyard}-independent-dense-1200/previews/`）与 Poisson Mesh 拓扑诊断（`mesh-diagnostics.json`：顶点/面/连通分量/边界边/非流形边/退化面；delivery_area 补 `artifacts/independent-dense-1200/mesh-diagnostics.json`）；三场景统一报告 `TR-005-MULTI-SCENE-REPORT.md`（Known-Pose 与 Independent 分开、不混合场景点云、官方 F1 只评点云不评 Mesh）。B1.1 多场景出口 A–D 完成，TR-005 → `DONE`；TR-006 facade held-out 仍 `BLOCKED`（facade 未下载/未调参）；不改变任何视觉验收状态。

官方 fused 点云 F1（1 / 2 / 5 / 10 / 20 / 50 cm）：

| 路线 | 1200 px | 2400 px |
|---|---|---|
| Known-Pose Dense | 0.238976 / 0.503990 / 0.751091 / 0.847509 / 0.915640 / 0.972993 | 0.459391 / 0.669326 / 0.820659 / 0.889868 / 0.936371 / 0.981741 |
| Independent SfM → Dense | 0.241815 / 0.514225 / 0.754188 / 0.850652 / 0.915823 / 0.972127 | 0.451177 / 0.669676 / 0.824972 / 0.891357 / 0.937993 / 0.982631 |

四行是四次独立运行，只能引用各自运行的数值；官方指标只评价 `fused.ply`，不评价 Poisson Mesh。Independent 1200 运行中 Runner 内嵌 `docker build` 因无法访问 Docker Hub 超时，官方评价改用同一固定镜像单独执行（详见 `G0-CLOSEOUT-REPORT.md` §6、§11）。

## 限制

图像重建结果可能存在尺度、遮挡、反光、无纹理表面与动态对象问题。漂亮的新视角不等于几何准确；几何准确也不自动等于材质/颜色准确。
