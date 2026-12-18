# Kynorbit Benchmark Suite 规划 v0.1（Proposal）

- **状态：** PROPOSAL v0.1 — 规划文档，尚未生效；已确认的稳定原则已逐项固化为 [ADR-0008](../07-decisions/ADR/ADR-0008-BENCHMARK-ETH3D-B1-SCENES-AND-MINIMAL-PACKAGE.md)、[ADR-0009](../07-decisions/ADR/ADR-0009-BENCHMARK-EVALUATION-DISCIPLINE.md)、[ADR-0010](../07-decisions/ADR/ADR-0010-RESEARCH-AND-COMMERCIAL-READY-DATA-TRACKS.md)、[ADR-0011](../07-decisions/ADR/ADR-0011-C001-PROCEDURAL-TASK-SUITE-PREREQUISITE.md)；本文件继续保留分层、指标、实施细节与执行计划，未确认细节仍属 Proposal。不升级 `REFERENCE-BASELINE-v1.2.md` 至 v1.3。
- **日期：** 2026-12-16（v0.1 初稿 2026-12-16；同日按用户复核意见修订：首批扩展场景定为 `courtyard` + `facade` + `office`，修正 `electro` 场景类别，统一规模分档，补充 dev/held-out 规划、多场景统计、F1/Accuracy/Completeness 说明、Commercial-ready 路线与 C-001 任务集版本化规格）。2026-12-17 补充：按官方数据页与 HTTP HEAD 核实首批三场景归档名称与字节数，新增最小必要数据包规划（§2.1 E）；对齐 ETH3D 官方提交政策表述；补充 C-001 前置条件交叉链接。2026-12-17 决策确认：首批场景角色、B1.1/B1.2 分阶段顺序、最小数据包适用范围、商业数据零预算、C-001 首轮 Pilot T01+T04+T05 与评估纪律正式确认并固化 ADR；新增 B1.1 执行准备清单（§6.1，尚未下载）。
- **适用：** A–E 长期能力验证、P2 及后续实验的测试数据选择、指标定义、划分与许可治理。
- **关系：** 遵守 [REFERENCE-BASELINE-v1.2.md](../00-program/REFERENCE-BASELINE-v1.2.md) 的 A–E 能力、P0–P5 阶段、G0–G6 关卡与六层架构；不修改 R-001 既有指标与实验语义，不覆盖任何已登记实验的 ACCEPTANCE。
- **相关文档：** [EXPERIMENT-REGISTRY.json](EXPERIMENT-REGISTRY.json)、[DATASET-REGISTRY.json](../05-datasets/DATASET-REGISTRY.json)、[DATASET-POLICY.md](../05-datasets/DATASET-POLICY.md)、[ACCEPTANCE-GATES.md](../06-quality/ACCEPTANCE-GATES.md)、[METRICS-CATALOG.md](../06-quality/METRICS-CATALOG.md)、[ARCHITECTURE-TECH-STACK-PROPOSAL-v0.1.md](../00-program/ARCHITECTURE-TECH-STACK-PROPOSAL-v0.1.md)。

---

## 0. 为什么需要 Benchmark Suite

R-001 用 ETH3D `delivery_area` 的 44 张照片证明了 Kynorbit 能跑通“独立 SfM → 对齐 → Dense → 官方 fused 点云评价”的传统重建闭环。但一个室内单一场景、单一采集模式、单一几何指标不能代表 A–E 的全部能力，也不足以回答“换一个场景、换一种采集方式、换一类任务是否还成立”。

本规划的目标：

1. 用**多领域、多规模、多采集模式**的数据与任务集替换“单一场景承担整个系统证明”的做法。
2. 把数据规模分成可执行的工程测试层级，让每次实验的成本和结论边界清晰。
3. 为 A–E 各自定义质量维度，避免用单一 F1、PSNR 或 SSIM 衡量全部能力。
4. 建立数据集 × 能力 × 实验的覆盖矩阵，明确下载、许可、执行与划分状态。
5. 明确划分、防泄漏、许可与报告的硬规则，防止事后调参、跨模式混分和权利风险。

本规划**只做设计**：不下载新数据集、不运行新实验、不冻结任何阈值、不改变 R-001 历史指标或实验定义。

### 0.1 设计原则

- **场景/序列是划分单位**：同一场景或同一连续视频/序列的相邻帧不得同时出现在训练与保留测试中。
- **采集模式分开计分**：ETH3D 高分辨率 DSLR、低分辨率多相机 Rig、两视图立体是不同采集模式，使用不同评价点云与不同指标组，不得混成一组分数。
- **官方 Test Set 不用于反复调参**：没有公开真值的官方测试集只做最终提交；同一方法的提交次数与配置必须记录。
- **指标与表示绑定**：官方 ETH3D evaluator 只评价指定点云表示（如 `fused.ply`），不得把点云 F1 写成 Poisson Mesh、3DGS 或视频的分数。
- **单场景全部报告，再谈汇总**：多场景结果必须报告每个场景的单场景指标；可附宏平均（Macro Average）与中位数（Median）；不得把多个场景的点云合并后计算一个统一 F1。
- **`delivery_area` 是开发基准，不是未接触的 Hold-out Test**：它已参与多轮开发与调参；新增场景须提前规划 dev 与 held-out 角色，held-out 结果只能在配置冻结后评价。
- **两条数据路线并行**：Research Benchmark（非商业研究许可数据）与 Commercial-ready Benchmark（明确商业可用数据/自采/合法委托/权利清晰的合成数据）分开治理；研究许可数据不得成为未来商业产品的不可替代依赖。
- **许可分层审核**：数据许可、代码许可、模型权重许可、第三方素材、派生资产、商业使用与再分发权利分别审核；没有完成审核的数据不得标记 `APPROVED`。
- **公开可下载 ≠ 可商用或可再分发**。
- **规模分档是内部工程分档，不是质量门槛**：任何数值阈值必须由 pilot 实测后在实验启动前冻结，不得事后降低标准。
- **先小后大**：优先 Smoke/Small，只有在 Small 上证据稳定、资源可控时才进入 Medium/Long Sequence/Large-scale。

---

## 1. 数据规模分层（工程测试层级）

分档不只看照片数量，而是综合考虑**场景数量、图像/帧数量、像素总量（分辨率 × 图像数）、采集模式、方法计算开销**；同一数据可按用途服务不同层级，但不得把不同采集模式合并成同一成绩。

| 层级 | 目的 | 典型规模（场景数 × 数据量 × 采集模式） | 候选数据/任务 | 主要验证能力 | 资源特征（规划估计） | 当前状态 |
|---|---|---|---|---|---|---|
| **Smoke** | 验证工具链、坐标/单位/许可/Manifest 契约与端到端可运行 | 单场景 4–6 张重叠图像 / 1 张参考图 / 1 个短序列片段 / 1 个程序化任务 | ETH3D `delivery_area` 4–6 图子集（复用已有 44 图数据，仅内部 smoke，不计入 R-001 正式分数）；G-001 首帧 + 背景板；C-001 单任务；R-002 4–6 图 smoke | 全能力 | 单机 CPU 或单 GPU，分钟级 | R-001 smoke 数据已在本地；其余规划中 |
| **Small** | 单场景几何/视觉基准 | **单场景、约 10–100 张图像**（如 `delivery_area` 44、`courtyard` 38、`facade` 76、`office` 26）；或单段 ≤60 s 视频（G-001 15.04 s / 361 帧）；或单个程序化任务 | ETH3D high-res DSLR 单场景（`delivery_area`、`courtyard`、`facade`、`office`）；G-001 视频；C-001 单任务 | B（主）、A、D、E | 单机 RTX 4060 8 GB，分钟至小时级（取决于分辨率/方法；如 1200 px PatchMatch 约 4 分钟、2400 px 约 11 分钟） | `delivery_area` 已执行；其余未下载/未执行 |
| **Medium** | 多场景泛化、复杂遮挡、视角覆盖 | **2–5 个场景组合**（如 `courtyard` + `facade` + `office` 三场景基准）；或 1–2 个多视角/多相机序列（如 AIST++ 9 视角序列）；或单个复杂遮挡/大场景 | ETH3D high-res 首批三场景；AIST++ 1–2 个序列；KITTI-360 单短序列片段 | B、C、D、E | 单机 GPU，小时级；磁盘 10 GB 量级 | 规划中；许可/划分/下载未完成 |
| **Long Sequence** | 时序一致性、动态对象、长程漂移与跟踪 | 连续视频/多相机序列，数百至数千帧（单一长序列仍属此层，不因场景数为 1 而降级） | G-001 全视频 361 帧（固定机位，无相机运动）；AIST++ 完整序列（7.4–48.0 s，9 视角）；KITTI-360 连续行驶短序列 | B（动态）、C、E | 单机 GPU，小时级；注意帧间漂移 | G-001 M1 进行中；其余规划中 |
| **Large-scale** | 大规模室外、多传感器、跨场景泛化与性能压力 | 全量训练场景 / 多序列 / 多传感器长距离 | ETH3D 高分辨率训练集全部 13 个场景；KITTI-360 多序列/长距离；AIST++ 多 subject 子集 | B、C、E（性能） | 多日、百 GB 级；需外部存储与批量调度（当前不建分布式调度） | 规划中；不在近期执行 |

说明：

- 上述规模为**内部工程分档**，用于安排实验顺序与资源预算，不是对外宣称的质量等级，也不构成任何阈值。
- **示例**：`facade` 76 张仍属 Small（单场景 ≤100 张）；`courtyard` + `facade` + `office` 三场景组合属 Medium；`delivery_area` 的 4–6 图子集只作 Smoke，不改变 R-001 的 44 图历史结果。
- 任何层级进入执行前，必须在对应实验 README/ACCEPTANCE 中记录实际使用的场景/序列、图像数、分辨率、像素总量、视角覆盖、传感器、真值类型、划分文件与哈希。

---

## 2. 第一批候选数据评估

> 以下事实来自 2026-12-16 对官方页面的核查（ETH3D、KITTI-360、AIST++）、2026-12-17 对 ETH3D 官方数据列表与首批三场景归档 HTTP HEAD 的复核、仓库现有登记（DS-ETH3D、DS-MGTV-CAT-VIDEO）以及用户对 ETH3D 官方数据列表的复核。逐场景图像数与归档大小以官方数据列表为准；本文件列出的归档字节数为 2026-12-17 HTTP HEAD 返回值（未下载归档）；下载前仍需核实精确文件内容，下载后必须计算并记录 SHA-256。

### 2.1 ETH3D（`DS-ETH3D`，已登记）

- 官方页面：<https://www.eth3d.net/datasets>；文档：<https://www.eth3d.net/documentation>。
- 许可：官网声明数据采用 **CC BY-NC-SA 4.0**（非商业、署名、相同方式共享）。用户已于 2026-12-15 确认 `DS-ETH3D` 仅用于非商业实验与研究；商业使用未授权。
- 当前已获取/已执行：`delivery_area` 的 44 张 DSLR 去畸变图像（6208×4135）、官方标定/位姿、`scan1.ply`/`scan2.ply` 与 `scan_alignment.mlp`；R-001 已完成 Known-Pose Dense 与 Independent SfM-Dense（1200/2400 px）及官方 fused 点云评价，用户视觉验收 2026-12-18 记录为 PARTIAL（点云 PARTIAL、Mesh 门槛 PARTIAL）。office/courtyard Dev 已于 2026-12-17 完成 1200 px 运行与官方评价（见执行追踪）；facade held-out 未下载。**delivery_area 历史结果与语义不变。**
- Ground Truth 类型（官方文档）：Faro Focus X 330 激光扫描点云（`raw` / `clean` / `eval` 三版本，评价使用 `eval`）、`scan_alignment.mlp` 多扫描对齐、遮挡掩码与渲染深度图（训练集）、COLMAP 格式相机标定与位姿；`points3D.txt` 与关键点观测由 COLMAP 计算，**不是真值**。

#### A. High-res multi-view stereo（高分辨率 DSLR，单反多视角）

| 项目 | 内容 |
|---|---|
| 训练场景数 | **13 个**：`courtyard`、`delivery_area`、`electro`、`facade`、`kicker`、`meadow`、`office`、`pipes`、`playground`、`relief`、`relief_2`、`terrace`、`terrains` |
| 首批场景明细（用户复核官方数据列表；2026-12-17 复核官方页面与归档大小） | `courtyard`：38 张，**户外**；`courtyard_dslr_undistorted.7z` 0.5 GB（500,990,569 bytes）+ `courtyard_dslr_scan_eval.7z` 0.2 GB（182,151,847 bytes）。`facade`：76 张，**户外**；`facade_dslr_undistorted.7z` 1.2 GB（1,252,088,400 bytes）+ `facade_dslr_scan_eval.7z` 0.2 GB（176,517,224 bytes）。`office`：26 张，**室内**；`office_dslr_undistorted.7z` 0.3 GB（288,765,137 bytes）+ `office_dslr_scan_eval.7z` 0.1 GB（153,021,449 bytes）。`delivery_area`：44 张，室内（已有，开发基准）。`electro`：45 张，**户外**（不是室内机电），暂列第二批候选。其余场景的类别/图像数待逐场景核验 |
| 测试集 | 官方提供测试图像归档（undistorted JPG 4.5 GB）；测试真值不公开，经官方提交服务器评分；不得用于反复调参 |
| 训练归档（官网标注约值） | undistorted JPG 5.5 GB；distorted JPG 4.7 GB；raw 12.1 GB；GT `scan_eval` 1.8 GB；occlusion 1.2 GB |
| 采集特点 | 24 MP 级 DSLR 图像；单场景约 26–76 张（官方数据列表列出的首批场景范围，尚未下载实测）；室内外混合，含纹理丰富与弱纹理区域 |
| 真值 | 激光扫描 `eval` 点云 + `scan_alignment.mlp`；相机标定/位姿；训练集遮挡掩码与渲染深度图 |
| 许可 | CC BY-NC-SA 4.0（已确认非商业研究范围）；商业使用未授权 |
| 下载状态 | 除 `delivery_area` 外 **NOT_DOWNLOADED**；首批三场景归档名称与字节数已按官方页面与 HTTP HEAD 核对（2026-12-17），尚未下载归档内容 |
| **已确定首批扩展场景** | **`courtyard`（38 张，户外）+ `facade`（76 张，户外）+ `office`（26 张，室内）**，共 140 张；加原有 `delivery_area` 44 张，形成 **4 个场景、184 张照片**的 high-res DSLR 基准组合。三场景最小必要数据包规划见 §2.1 E；`electro`（45 张，户外）放第二批候选或作为工业/复杂结构专项场景 |
| 首批角色规划（提案） | `delivery_area` = 历史开发基准（已调参，**不是**未接触的 Hold-out Test）；`courtyard` + `office` = dev/开发场景（允许调参、跨场景对照）；`facade` = held-out 最终验证场景（不参与调参，配置冻结后只评一次）。各场景内部用于 R-003 的新视角 held-out 需另行冻结视角列表 |
| 备注 | 四个场景仍属**同一种 high-res DSLR 采集模式**，不能据此宣称已覆盖多相机 Rig、视频或动态场景；后续 Rig 数据须单独建立基准与成绩记录。每个场景独立 manifest 与结果，另可附 Macro Average 与 Median，不合并点云计算统一 F1 |

#### B. Low-res many-view / multi-camera rig（多相机 Rig）

| 项目 | 内容 |
|---|---|
| 训练场景数 | **5 个**：`delivery area`、`electro`、`forest`、`playground`、`terrains` |
| 测试场景数 | **5 个**：`lakeside`、`sand box`、`storage room`、`storage room 2`、`tunnel` |
| 训练归档（官网标注约值） | undistorted images 1.4 GB；GT `scan_eval` 0.3 GB；occlusion 0.4 GB；另有畸变图像 1.7 GB |
| 测试归档 | undistorted images 1.9 GB（畸变 2.1 GB） |
| 采集特点 | 多相机 Rig 视频式采集（PNG），分辨率低于 DSLR；含每相机 IMU rosbag（官方说明“对 benchmark 评测任务无用”，可忽略） |
| 真值 | 激光扫描 `eval` 点云 + 对齐；标定/位姿；训练集另有 rectified stereo pairs 的 GT 视差（`[dataset]_rig_stereo_pairs_gt.7z`，质量略低） |
| 许可 | CC BY-NC-SA 4.0 |
| 下载状态 | **NOT_DOWNLOADED** |
| 建议用途 | 作为“多相机视频式采集/时序”对照；与 high-res DSLR **分开计分**。官方文档明确：同一场景若同时存在于 high-res 与 low-res many-view，两者使用不同评价点云 |
| 备注 | 与 `delivery_area` 同名场景但属不同采集模式；不得把其指标与 DSLR 版 `delivery_area` 混写 |

#### C. Low-res two-view（两视图立体）

- 训练/测试图像归档很小（约 13.6 MB / 11.8 MB），训练 GT 14.2 MB（`disp0GT.pfm` 视差 + 掩码），图像为已校正立体像对，标定格式为 Middlebury v3。
- 建议用途：Adapter/坐标/单位/视差读取的**低成本 smoke 与单元测试**，不作为 A–E 主基准。
- 状态：NOT_DOWNLOADED；许可同 CC BY-NC-SA 4.0。

#### D. ETH3D 使用规则

- 三种采集模式（high-res multi-view、low-res many-view、low-res two-view）各自独立指标与报告，不混合平均。
- 官方提交政策：训练数据（含公开真值）可用于开发/调参；官方 Test 数据不公开真值，仅通过官方提交服务器按官方 Result submission 格式提交最终结果（须按官方要求提供每个数据集的运行时间等元数据）。记录提交次数、提交配置、日期与运行时间；不得用 Test 集反馈反复迭代调参。
- 训练集用于开发/调参时必须与保留测试隔离：对 R-001 后续扩展，保留测试使用训练集内的留出场景（如 `facade`）或留出视角，并在运行前冻结。
- 本轮不下载任何新 ETH3D 场景；首批三场景的最小必要数据包规划、官方归档名称/字节数与下载前核验规则见 §2.1 E。

#### E. 首批三场景最小必要数据包规划（已确认，未下载，2026-12-17）

原则：只规划评估必需的最小归档，不下载 raw / distorted / jpg / scan_raw / occlusion / depth；若后续实验明确需要遮挡掩码或渲染深度图，再单独作为附加包登记与核验。

**用户 2026-12-17 确认（ADR-0008）：** 初期仅获取 `*_dslr_undistorted.7z` 与 `*_dslr_scan_eval.7z`；适用范围为 COLMAP SfM / MVS、fused 点云几何评价及当前基础对照。该范围**不是所有未来算法的通用最小数据包**；未来如需遮挡感知评价、深度监督或其他任务，再单独获取对应资料并登记。

| 场景 | 角色（提案） | 图像数 | 最小必要归档（官方数据页） | 官方页面约值 | 2026-12-17 HTTP HEAD 字节数 |
|---|---|---:|---|---:|---:|
| `courtyard` | dev | 38（户外） | `courtyard_dslr_undistorted.7z` + `courtyard_dslr_scan_eval.7z` | 0.5 GB + 0.2 GB | 500,990,569 + 182,151,847 = 683,142,416 |
| `facade` | held-out 最终验证 | 76（户外） | `facade_dslr_undistorted.7z` + `facade_dslr_scan_eval.7z` | 1.2 GB + 0.2 GB | 1,252,088,400 + 176,517,224 = 1,428,605,624 |
| `office` | dev | 26（室内） | `office_dslr_undistorted.7z` + `office_dslr_scan_eval.7z` | 0.3 GB + 0.1 GB | 288,765,137 + 153,021,449 = 441,786,586 |
| **合计** | — | **140** | **6 个归档** | 约 2.5 GB | **2,553,534,626 bytes（约 2.55 GB / 2.38 GiB）** |

- 官方数据页 URL 前缀：`https://www.eth3d.net/data/`；归档文件名按官方数据列表（2026-12-17 复核）。
- 预期内容（按 `delivery_area` 已获取归档的实测结构）：`*_dslr_undistorted.7z` 含去畸变 DSLR 图像与 `dslr_calibration_undistorted/cameras.txt`、`images.txt`（另含 `points3D.txt`，不是真值）；`*_dslr_scan_eval.7z` 含 `scan1.ply`、`scan2.ply`、`scan_alignment.mlp`。**新场景归档的实际文件清单尚未核验**，下载后、解压前必须用 `7z l` 列出并核对。
- 官方数据页**未提供** SHA-256 或归档内文件清单（2026-12-17 核查）。下载前核对官方页面/HTTP HEAD 的 URL、Content-Length 与 Last-Modified；下载完成后、解压前必须计算每个归档的 SHA-256 与字节数，记录到 preflight / download manifest 并与本表核对；任何不一致立即停止，不进入预检或实验。
- 存储位置沿用 Git 工作树之外的本机数据根目录（如 `D:\KynorbitData\ETH3D\archives\` 与 `extracted\<scene>\`）；下载前复查磁盘空间。
- 本轮仅执行 HTTP HEAD 大小核对与文档规划，**未下载任何归档**。

### 2.2 KITTI-360（`DS-KITTI360`，已登记，`LEGAL_REVIEW_REQUIRED`）

| 项目 | 内容 |
|---|---|
| 官方页面 | <https://www.cvlibs.net/datasets/kitti-360/> |
| 规模（官网） | 超过 **320k 图像**、**100k 激光扫描**，行驶距离 **73.7 km**，4×83,000 帧；19 个语义类别（与 Cityscapes 一致）；2D/3D 语义与实例标注，实例 ID 跨帧一致；全部帧带 OpenStreetMap 地理定位 |
| 传感器（官网） | 4 个 180° 鱼眼相机（车身四周）+ 前方 90° 透视双目（基线 60 cm）+ Velodyne HDL-64E + SICK LMS 200 推扫式激光 + IMU/GPS |
| 真值/标注 | LiDAR 点云、相机/传感器标定、位姿（OXTS 可转 6D 位姿）、2D/3D 语义与实例标注、train/val split；不是每帧都有稠密表面真值 |
| 许可（官网） | **CC BY-NC-SA 3.0**（注意是 3.0，不是 4.0）；非商业；要求署名、相同方式共享；**根据 GDPR 要求，下载前需注册并说明使用目的** |
| 当前状态 | `NOT_DOWNLOADED`；`license_status = LEGAL_REVIEW_REQUIRED`（尚未完成条款审核与注册） |
| 关联实验 | D-001（KITTI-360 道路与鱼眼场景重建） |
| 建议用途 | 仅选取**一个短序列和最小数据包**（指定相机 + LiDAR + 位姿/标定）；验证鱼眼标定、LiDAR-相机融合、静态环境与动态交通参与者分离；属于 Long Sequence / Large-scale 层级 |
| 风险与限制 | 含城市街景与潜在个人数据（车牌/人脸等），不得重新分发原始数据；不得把多传感器融合结果宣传为“仅凭单段鱼眼视频即可精确重建”；与 ETH3D 的静态点云 F1 不可直接比较 |

### 2.3 AIST++（`DS-AISTPP`，已登记，`LEGAL_REVIEW_REQUIRED`）

| 项目 | 内容 |
|---|---|
| 官方页面 | <https://google.github.io/aistplusplus_dataset/>；API：<https://github.com/google/aistplusplus_api> |
| 规模（官网） | **1,408** 个人体舞蹈动作序列、**30** 位受试者、**9** 个视角、**10** 种舞蹈类型；**10,108,015** 帧 3D 关键点标注；动作时长 **7.4–48.0 s** |
| 标注内容 | COCO 格式 2D/3D 关键点（3D 为 17 关节）、SMPL 格式动作（`smpl_poses` (N,24,3)、`smpl_scaling`、`smpl_trans`）、每个环境 9 个相机的内参与外参、音乐；提供 `ignore_list.txt` 建议排除低质量重建序列 |
| 官方划分（官网） | 表 1（按受试者，用于姿态估计/动作预测）：train 6,420,059 帧 / 868 序列 / 20 受试者；val 508,234 帧 / 70 序列 / 20 受试者；test 3,179,722 帧 / 470 序列 / 10 受试者。表 2（按音乐-编舞，用于音乐驱动动作生成）：train 980 序列 / 420 编舞 / 50 音乐；val 20 / 20 / 10；test 20 / 20 / 10 |
| 下载体积（官网） | 标注完整包约 2.3 GB（motions 306 MB、2D keypoints 1.2 GB、3D keypoints 834 MB、cameras 19 KB）；视频需按 AIST Dance DB 脚本下载（体积更大） |
| 许可（分别审核） | **标注**：Google LLC 以 **CC BY 4.0** 授权。**视频/音乐**：来自 AIST Dance Video Database，学术研究免费；如被纳入产品/服务或商业使用，须联系 AIST 并签署商业许可；**禁止未经授权再分发**；使用前需填写申请表并引用文献。**SMPL 模型**：独立许可/注册，不可随数据集再分发 |
| 当前状态 | `NOT_DOWNLOADED`；`license_status = LEGAL_REVIEW_REQUIRED`（视频条款、SMPL 条款与用户使用范围尚未完成审核与登记） |
| 关联实验 | H-001（AIST++ 动作恢复与 Rig Retargeting，含 H-001A/B/C/D 子实验） |
| 建议用途 | 取 **1–2 个 9 视角序列**（覆盖不同舞蹈类型/受试者）做 Medium；H-001A 先验证官方 3D 关键点/SMPL 坐标、关节定义与时间对齐；按官方**受试者划分**取测试序列并排除 `ignore_list.txt`，防止同一受试者跨划分泄漏 |
| 风险与限制 | 标注与视频许可不同；SMPL 不可再分发；动作可编辑不等于人物外观重建；不得把公开视频样本默认纳入商业发布 |

### 2.4 G-001 资产（`DS-MGTV-CAT-VIDEO`，已获取并入库，`RIGHTS_NOT_INDEPENDENTLY_VERIFIED`）

| 项目 | 内容 |
|---|---|
| 内容 | mgtv AIGC 固定机位室内客厅视频：15.04 s、1280×720、24 fps、361 帧；橘猫 + 伸入的人手；木地板、地毯、墙、木柜/绿植、沙发/抱枕等 |
| 参考图 | `bg_2k.png`（2731×1536，干净背景板，无猫无人手）；`cat_2_2k.png`（2944×1472，橘猫三视图） |
| 已入库派生资料 | 30 张 2 fps 抽帧、联系表、`video_metadata.json`、两张参考图、M1 深度探针结果、M1 第二步场景解析证据（配准/语义分割/30 帧实例掩码/相机证据/不确定性代理/时序一致性） |
| 许可/权利 | 用户于 2026-12-16 授权将视频与参考图公开上传到本仓库用于 G-001 实验与专家讨论；这是**上传许可**，不是上游平台许可、版权链或商业许可；`RIGHTS_NOT_INDEPENDENTLY_VERIFIED`；不得商业使用或扩大再分发 |
| 真值类型 | 无 3D 几何真值；有源视频帧/参考图作为源视角视觉对照；固定机位无视差，不能当多视角观测 |
| 当前状态 | G-001 M1 保持 **IN_PROGRESS**：第二步已完成配准、房间语义分割、30 帧猫/人手掩码、相机地平线/消失点/滚转证据、深度不确定性代理（非 calibrated confidence）、30 帧静态背景时序一致性；**焦距未确定（仅候选范围）、无绝对尺度锚点（接受 Arbitrary Scene Units）、未做多帧深度融合、M2 未开始**；`RENDER-FIDELITY-TESTSET.json` 未冻结 |
| 基准用途 | G-001 的 Small/Medium/Long Sequence（单场景 361 帧时序 + 源视角渲染一致性硬门槛 + 可编辑/可玩验收）；作为 A/B/D/E 跨领域基准，不替代 R-001 |
| 下一步 | 记录 Arbitrary Scene Units 限制；焦距规划假设仅在开发帧拟合并标 ESTIMATED/ASSUMED；改进三帧侧躺猫掩码；冻结帧 split 与 pilot 阈值后再进入 M2；后续如需多场景 G-001 基准，再征集 2–3 段不同场景/机位的用户授权短视频（本轮不下载） |

### 2.5 C-001 程序化场景任务集（提案，内部任务集，未创建）

- 现状：`C-001` 为 PLANNED，`dataset_ids` 为空；没有外部数据集。
- **前置要求（用户已确认）：** `C-001 Procedural Task Suite` 必须在 C-001 正式实验启动之前建立（任务规格、自动检查、视觉 rubric、任务版本与哈希齐备），避免 C-001 变成“AI 随便生成一个场景再凭感觉判断”的实验。同步前置条件见 [C-001 README](C-001-PROCEDURAL-ENVIRONMENT/README.md) 与 [C-001 ACCEPTANCE](C-001-PROCEDURAL-ENVIRONMENT/ACCEPTANCE.md)。
- 本轮仍不创建 `DS-C001-PROCEDURAL-TASKS` 的 Dataset Registry 条目；等任务集规格确定并进入正式实验准备阶段再登记。
- 建议任务构成（5 个，覆盖不同约束类型）：

| 任务 ID | 任务类型 | 约束示例 | 期望产物 | 自动检查 | 人工评审 |
|---|---|---|---|---|---|
| C001-T01 | 单房间室内场景 | 房间尺寸、门窗数量与位置、家具类别/数量、材质约束、相机预设 | 程序化场景源码/配置 + 场景 Manifest + 固定视角截图 | Schema 校验、对象计数、包围盒/关系约束、重跑一致性（同 seed 哈希一致） | 视觉合理性、可编辑性 |
| C001-T02 | 小型街区块 | 道路宽度/走向、3–5 栋建筑高度与退线、立面窗格、路灯与材质变化参数 | 同上 + 可调参数接口 | 尺寸/数量/拓扑检查、参数变更后仍合法 | 结构可读性、风格一致性 |
| C001-T03 | 地形与自然要素 | 高度场范围、水体/植被分布规则、种子、视角 | 同上 | 地形合法性、分布规则检查、确定性 | 自然度、视觉质量 |
| C001-T04 | 参数化道具编辑 | 修改既有任务产物的一个参数（尺寸/颜色/构件数量）并保持约束 | 修改前后产物 + 变更说明 | 差异范围检查、约束不回归 | 编辑是否符合指令 |
| C001-T05 | 组合场景与相机交付 | 多对象放置、碰撞/间距约束、光源、相机与导出 | 场景 + GLB/GLTF 或原生表示 + 截图 | 碰撞/间距检查、导出可加载、Manifest 完整 | 整体质量、可复现 |

- **版本化任务规格（必需字段）：** 任务集版本号（如 `v0.1`）+ 任务集文件哈希；每项任务至少包含：`task_id`、`version`、输入 brief、明确约束（可判定）、随机种子、输出格式、自动检查项与通过条件、视觉验收 rubric、允许使用的外部资产（默认无）、超时/资源预算。只有规格与哈希冻结后，不同 AI / 不同 Commit 的结果才可比较。
- **首轮 Pilot（已确认，2026-12-17）：** 首轮选择 **`T01 室内房间` + `T04 参数化道具编辑` + `T05 组合场景与相机交付`**（ADR-0011），形成"创建 → 编辑 → 组合与交付"的完整工作链；`T02 小型街区`、`T03 地形与自然` 留到后续扩展。
- **验收双轨：** 自动检查（对象数量、尺寸、位置约束、拓扑、随机种子、可复现性、导出结果）+ 人工检查（构图、视觉质量、材质、光照、整体观感、可编辑性）。
- 许可：任务规格与程序化产物归项目所有；若使用任何外部模型/贴图/HDRI/字体/音效或 AI 3D 生成模型，必须单独登记来源与许可，且不得用于“无外部场景资产”验收变体。
- 状态：**PROPOSAL，任务集未创建，未运行；`DS-C001-PROCEDURAL-TASKS` 未登记**。

---

## 3. A–E 质量维度

### 3.0 指标说明：Accuracy、Completeness、F1 与容差

- **Accuracy（准确度，近似 Precision）：** 重建出来的点中，有多少距离真实表面足够近（在容差内）。
- **Completeness（完整度，近似 Recall）：** 真实表面有多少被重建点覆盖（在容差内）。
- **F1：** Accuracy 与 Completeness 的调和平均数：

  `F1 = 2 × Accuracy × Completeness / (Accuracy + Completeness)`

- **为什么用调和平均：** 既要求准确又要求完整。只重建一个小区域但很准（如 Accuracy 98%、Completeness 30%，示意值 → F1 约 45.2%），或覆盖很大范围但漂浮点/错误表面很多，都不应得高分。
- **容差（Tolerance）：** 1 cm 表示要求重建点与真实表面距离在 1 cm 以内；5 cm 即 5 cm 以内。ETH3D 官方给出 1 / 2 / 5 / 10 / 20 / 50 cm 多容差结果，F1@1cm 与 F1@5cm 不同并不矛盾。
- **R-001 真实示例（Independent SfM-Dense 2400 px，评价对象为 `fused.ply`）：** 1 cm：Accuracy 73.75%、Completeness 32.50%、F1 45.12%；5 cm：Accuracy 97.49%、Completeness 71.50%、F1 82.50%；50 cm：F1 98.26%。
- **记录规则：**
  1. Kynorbit 不得只展示一个 F1 分数；必须同时记录 Accuracy、Completeness、F1 与全部容差。
  2. 必须说明被评价的是哪一种资产：R-001 的官方 F1 评价对象是 `fused.ply` 点云；**不能说 Poisson Mesh 的 F1 是 0.825**。
  3. F1 不能衡量材质是否真实、网格是否好看、纹理是否清晰，也不能代表 Kynorbit 整体质量。
  4. 点云官方指标与 Mesh 独立质量评价分开记录（Mesh 使用拓扑/流形性/连通性/孔洞/表面积及有稠密真值时的表面误差等）。

### 3.1 A–E 质量维度表

原则：每个实验在启动前从下表中选定**主指标（primary）**与**辅助指标（auxiliary）**，说明适用范围、真值来源与阈值；不得用一个 F1、PSNR 或 SSIM 覆盖所有能力。

| 能力 | 质量维度 | 指标/检查（按适用性选取） | 真值/对照来源 | 说明与边界 |
|---|---|---|---|---|
| **B · Reconstruct** | 几何准确度 | **Accuracy**（重建点到真值距离 ≤ 容差的比例，ETH3D 容差 1/2/5/10/20/50 cm） | 独立激光扫描 `eval` 点云 | 仅对指定表示（如 `fused.ply`）计算；不得跨表示引用 |
| | 几何完整度与综合 | **Completeness**、**F1**（Accuracy 与 Completeness 的调和平均） | 同上 | 必须同时报告 Accuracy、Completeness、F1 与全部容差；完整度受拍摄覆盖限制；须附覆盖统计（如真值点可见相机数、GSD） |
| | 相机恢复 | 注册图像数/总数、相机中心误差（mean/median/max，mm）、旋转误差（°）、对齐方式（Known-Pose / Independent SfM / 估计位姿） | 官方位姿仅作参考相机中心对齐 | 对齐误差不是表面几何误差；自定义模型评分必须显式声明对齐 |
| | 尺度 | 米制尺度误差或尺度因子、是否使用任意场景单位 | 可追溯的真实尺寸锚点或官方标定坐标系 | 无锚点时必须标注 arbitrary units，不得宣称米制精度 |
| | 点云质量 | 点数、密度/覆盖、离群比例（SOR 等仅作诊断）、连通簇、AABB 异常、噪声 | 自身输出与真值分布 | 诊断指标不替代官方指标 |
| | 网格质量（独立评价） | 水密/流形性、连通分量、边界环/孔洞、表面积、零面积面；有稠密真值时另算表面误差 | 网格拓扑分析；表面误差需稠密真值 | **官方 fused F1 不适用于 Mesh**；Mesh 质量单独报告 |
| | 新视角/渲染 | held-out 视角 PSNR/SSIM/LPIPS（辅助）+ 并排人工评审；时间一致性 | 留出视角图像 | 必须在冻结划分上报告；画质不等于几何精度 |
| | 性能/资源 | 运行时间、峰值显存/内存、模型或资产大小、加载时间 | 实测日志 | 记录硬件与配置 |
| **A · Create** | 指令约束遵循 | 约束满足率（数量、尺寸、位置关系、风格/材质、相机/光照要求） | 任务规格（C-001 Task Spec） | 自动检查 + 人工复核；约束必须可判定 |
| | 几何正确性 | 合法拓扑/流形、无意外自相交、单位与尺度正确、对象间无非法穿插 | 任务规格与几何检查 | 允许风格化，不强制写实 |
| | 可编辑性 | 对象可选中/移动/旋转/缩放/替换材质/删除；保存并重载后状态一致 | 编辑操作测试脚本 | 需记录编辑前后差异与重载一致性 |
| | 可复现性 | 同 Commit/配置/种子重跑产物哈希或结构一致；参数变更影响可解释 | 重跑对照 | 随机种子必须记录；非确定性需标注 |
| | 视觉质量 | 人工 rubric（结构合理性、材质/光照、完成度）+ 固定视角截图 | 人工评审 | 自动截图不替代人工验收 |
| **C · Dynamic Human** | 姿态精度 | MPJPE / PA-MPJPE（mm，按关节/序列报告）、2D/3D 关键点误差 | AIST++ 官方 3D 关键点/动作标注 | 需明确坐标对齐、关节定义（17 关节/SMPL 24 关节）与是否用真值相机 |
| | 动作时序 | 帧对齐误差、时长一致性、速度/加速度平滑度、抖动、时间戳/帧率（60 fps） | 官方标注与时间戳 | 多视角需先验证时间同步 |
| | 骨架结构 | 骨长一致性、关节角度范围、左右对称/异常翻转 | 人体先验与标注 | 报告失败序列 |
| | Retargeting | 关节映射误差、脚滑/接触稳定性、穿地/自穿插、角色比例变化后的合理性 | 目标角色 Rig 与地面接触检查 | 动作可编辑 ≠ 外观重建 |
| | 身份/外观一致性 | 跟踪 ID 连续性、遮挡恢复、外观漂移 | 视频人工复核 | 单视角遮挡侧不可宣称真实恢复 |
| **D · AI Visual Generation** | 输入条件遵循 | 提示词/参考图/布局/相机/风格约束满足度 | 生成任务规格与输入条件 | 需任务级 rubric 与可复现 seed |
| | 时空一致性 | 帧间闪烁、身份/结构漂移、几何/透视连续性 | 序列人工评审 + 可选光流/特征一致性辅助 | 视频生成需单独时序检查 |
| | 生成质量 | 人工偏好/rubric（清晰度、构图、材质、伪影）+ 适用时的 FID/CLIP 类辅助指标 | 人工评审；辅助指标需固定模型版本 | 辅助指标不等于可用性 |
| | 几何可恢复性 | 生成图像/视频经下游重建或深度/多视角一致性检查后能否得到一致几何；可恢复比例与误差 | 下游重建/多视角一致性测试 | 生成像素不自动等于可编辑三维资产 |
| | 合规与安全 | 输入/输出权利、隐私、水印/标识、模型服务条款 | 许可与条款台账 | 记录服务、模型版本、日期与输出使用条款 |
| **E · Experience** | 加载与资源 | 首次加载时间、资产大小、内存/显存占用、流式/LOD 行为 | 实测（固定硬件与浏览器） | 记录设备、浏览器、分辨率 |
| | 性能 | FPS/帧时间（720p/1080p；目标 1080p ≥30 FPS 需注明设备与设置）、交互延迟 | 实测 | 与场景复杂度/表示绑定 |
| | 交互正确性 | 相机漫游、对象选择、变换/材质替换、撤销/重做、碰撞/空间约束、状态同步 | 交互测试用例 | 需自动化 + 人工 |
| | 保存与重载 | 场景/编辑结果保存后重新加载一致性（对象、变换、材质、相机预设） | 保存/重载差异检查 | G-001 M4 明确要求 |
| | 表示渲染正确性 | Mesh/Point Cloud/Gaussian/NeRF/Rig 各自 Renderer 输出与参考一致；表示切换无错位 | 同机位渲染对照 | 不同表示不强制统一为 Mesh |

跨维度通用要求：每个实验报告必须分别给出 Commit、环境、数据/模型版本与哈希、配置哈希、种子、运行时间、峰值显存/内存、失败案例与限制；自动视觉检查不能替代人工验收。

---

## 4. 数据矩阵

### 4.1 数据集 × 能力 × 实验覆盖矩阵

| 数据集 / 候选 | 能力 | 关联实验 | 下载状态 | 许可状态 | 执行状态 | 划分用途（现状/规划） | Ground Truth 类型 | 下一步 |
|---|---|---|---|---|---|---|---|---|
| `DS-ETH3D` / `delivery_area`（high-res DSLR，44 图） | B（+E 预览） | R-001（已执行）；R-002、R-003（PLANNED） | 已下载并预检（本机 + Actions） | CC BY-NC-SA 4.0；用户确认非商业研究（2026-12-15） | R-001：Known-Pose/Independent Dense 1200/2400 + 官方评价完成，视觉验收 2026-12-18 记录 PARTIAL（点云 PARTIAL、Mesh 门槛 PARTIAL）；R-002/R-003：NOT_RUN | **开发基准**（已参与多轮开发与调参，不是未接触的 Hold-out Test）；R-001 历史结果不改；R-002/R-003 启动前须另行冻结 held-out 视角 | 激光扫描 `eval` 点云（scan1+scan2）、`scan_alignment.mlp`、标定/位姿、遮挡掩码、渲染深度图 | R-002 先核验 VGGT-Omega 权重许可并做 4–6 图 smoke；R-003 冻结视角划分（delivery_area 已冻结 36/4/4 并完成受控基线）；B1.2 facade 冻结后只评一次 |
| `DS-ETH3D` / high-res 训练场景（13 个）；**首批扩展：`office`（26，室内，Dev）、`courtyard`（38，户外，Dev）、`facade`（76，户外，Held-out final validation）**；`electro`（45，户外）第二批 | B | R-001 扩展、R-002、R-003 | **NOT_DOWNLOADED** | CC BY-NC-SA 4.0（同 DS-ETH3D；逐场景归档与哈希待下载后记录） | NOT_RUN | **已确认（2026-12-17）**：`office` + `courtyard` = dev（B1.1 先行）；`facade` = held-out 最终验证（B1.2，配置冻结后只评一次）；三场景组合为 Medium；与 `delivery_area` 合计 4 场景 184 张 | 激光扫描 `eval` 点云 + 标定/位姿 + 遮挡掩码/深度图（初期最小包只取 undistorted + scan_eval） | B1.1 准备：复查磁盘、参数化下载/预检/Runner、冻结 split 与配置后下载 office+courtyard 最小归档并预检；先 1200 px 分场景运行，2400 px 视资源与结果决定；B1.2 等流程冻结后再获取 `facade` |
| `DS-ETH3D` / low-res many-view（multi-camera rig）：训练 5（delivery area、electro、forest、playground、terrains）/ 测试 5（lakeside、sand box、storage room、storage room 2、tunnel） | B（多相机视频式/时序） | R-001 扩展/未来视频重建对照 | **NOT_DOWNLOADED** | CC BY-NC-SA 4.0 | NOT_RUN | 规划：独立类别，不与 DSLR 混分；训练场景可做留出场景/视角划分 | 激光扫描 `eval` 点云 + 标定/位姿；训练集 rectified stereo GT 视差 | 在 high-res 多场景之后评估；确认单场景/子集归档体积 |
| `DS-ETH3D` / low-res two-view | B（Adapter smoke） | R-001 smoke/Adapter 单元测试 | **NOT_DOWNLOADED** | CC BY-NC-SA 4.0 | NOT_RUN | 规划：仅 smoke/单元测试，不计入主基准 | GT 视差 `disp0GT.pfm` + 遮挡掩码 | 可选：随 Adapter 开发做小体积验证 |
| `DS-KITTI360` | B（动态道路/多传感器）+ 未来 C/E 场景 | D-001（PLANNED） | **NOT_DOWNLOADED** | CC BY-NC-SA 3.0；需注册并说明用途（GDPR）；`LEGAL_REVIEW_REQUIRED` | NOT_RUN | 规划：单短序列 + 最小传感器包；Long Sequence/Large-scale | LiDAR 点云、标定、位姿（OXTS→6D）、2D/3D 语义/实例标注；非每帧稠密表面 | 完成条款审核与注册；确定短序列与下载包；先做标定/LiDAR-相机投影检查 |
| `DS-AISTPP` | C（动态人体） | H-001（PLANNED，含 H-001A/B/C/D） | **NOT_DOWNLOADED** | 标注 CC BY 4.0；视频 AIST Dance DB 学术研究免费、商业需协议、禁止未授权再分发；SMPL 独立许可；`LEGAL_REVIEW_REQUIRED` | NOT_RUN | 规划：按官方受试者划分取 1–2 个 9 视角序列；排除 `ignore_list.txt`；测试受试者不参与调参 | 3D 关键点（17 关节）、SMPL 动作参数、2D 关键点（9 视角）、9 相机内外参、音乐 | 完成视频/SMPL 条款审核与 AIST 申请表；下载标注包（约 2.3 GB）与所选序列视频；H-001A 先做标注一致性检查 |
| `DS-MGTV-CAT-VIDEO` | A、B、D、E | G-001（IN_PROGRESS，M1） | 已获取并入库（视频 + 参考图 + 抽帧 + M1 证据） | 用户授权公开上传供专家讨论；`RIGHTS_NOT_INDEPENDENTLY_VERIFIED`；非商业、不得扩大再分发 | M1 第二步完成（背景板配准、语义分割、30 帧猫/人手掩码、相机地平线/消失点/滚转、不确定性代理、30 帧静态背景时序一致性）；焦距未确定、无绝对尺度锚点、未做多帧深度融合；M2 未开始 | 规划：固定机位单视频 361 帧；M2 前冻结 `RENDER-FIDELITY-TESTSET.json` 帧 split、mask、pilot 阈值 | 无 3D 真值；源视频/参考图作源视角对照；相对深度探针仅参考 | 继续 M1：确认/记录任意场景单位限制、焦距规划假设（开发帧拟合须标 ESTIMATED/ASSUMED）、改进三帧侧躺猫掩码；冻结测试集后再进入 M2 |
| `DS-C001-PROCEDURAL-TASKS`（提案，未登记） | A、E（+D 可选） | C-001（PLANNED） | **未创建** | 项目自有任务规格与程序化产物；外部模型/资产单独登记 | NOT_RUN | 规划：5 个任务（T01–T05）；**首轮 Pilot 已确认 T01/T04/T05** | 任务规格 + 确定性自动检查 + 人工 rubric；无外部数据真值 | C-001 启动前完成任务规格、自动检查、rubric 与版本/哈希；规格确定并进入正式实验准备阶段后再登记 Registry 条目 |

### 4.2 A–E 能力覆盖矩阵（能力 × 数据集 × 实验）

| 能力 | 主基准数据集（现有/候选） | 关联实验 | 当前覆盖状态 | 主要缺口 |
|---|---|---|---|---|
| **A · Create** | `DS-C001-PROCEDURAL-TASKS`（提案，未创建） | C-001（PLANNED） | 无数据、无运行、无指标实现 | 版本化程序化任务集、约束自动检查、可编辑性/重放一致性 rubric |
| **B · Reconstruct** | `DS-ETH3D` / `delivery_area`（已有）；ETH3D high-res 首批 `courtyard`/`facade`/`office`（候选）；ETH3D low-res many-view 5+5（候选）；`DS-KITTI360`（候选）；`DS-MGTV-CAT-VIDEO`（G-001 子集） | R-001（已执行）、R-002（PLANNED）、R-003（PLANNED）、D-001（PLANNED）、G-001（M1） | R-001 单场景 1200/2400 px + Independent SfM-Dense 官方 fused 评价完成；其余未运行 | 多场景泛化、多采集模式对照、长序列/动态、Mesh 独立质量门槛、尺度真值、3DGS/VGGT 基线 |
| **C · Dynamic Human** | `DS-AISTPP`（候选） | H-001（PLANNED，H-001A/B/C/D） | 无数据、无运行 | 许可审核（视频/SMPL）、序列选取与官方划分登记、姿态/动作/接触指标实现 |
| **D · AI Visual Generation** | 无专用数据集；G-001 的 AIGC 视频作为输入资产（`DS-MGTV-CAT-VIDEO`） | 无独立 D 实验；G-001 涉及 D 输入与生成补全 | 无专用基准与质量流程 | 生成任务规格、输入条件遵循与时空一致性指标、几何可恢复性测试、模型/服务条款台账 |
| **E · Experience** | R-001 产物（Viewer 验收）；`DS-MGTV-CAT-VIDEO`（可玩场景）；C-001 场景 | G3 最小 Vertical Slice、G-001 M4/M5、C-001 | 仅 handoff 单文件复核原型（`review-interactive.html`）；无产品 Viewer | 加载时间/FPS/内存基准、交互正确性用例、保存/重载一致性、各表示 Renderer 回归 |

### 4.3 状态与许可口径

- **下载状态**：`ACQUIRED` / `NOT_DOWNLOADED` / `PARTIAL`；本地路径与 SHA-256 记录在 `DATASET-REGISTRY.json` 或实验 manifest，不把原始数据提交 Git。
- **许可状态**（沿用 `DATASET-POLICY.md`）：`LEGAL_REVIEW_REQUIRED` / `RESEARCH_ONLY` / `VERIFIED_RESEARCH` / `VERIFIED_COMMERCIAL` / `RESTRICTED` / `PROHIBITED`；只有完成条款审核并记录用途后才能标记 `VERIFIED_RESEARCH` 或 `VERIFIED_COMMERCIAL`，未审核一律不得写 `APPROVED`。
- **执行状态**：`NOT_RUN` / `RUNNING` / `DONE`；与“数据已下载”“许可已确认”分开记录。
- **划分状态**：明确每个数据集用于 train / dev(validation) / held-out test 的场景、序列、受试者或视角列表，并记录 split 文件哈希；未冻结前不得开始训练或调参。
- **本轮注册表处理**：不新增任何数据集条目，不把任何候选数据标记为 `VERIFIED` 或 `APPROVED`；但按 G0 收口报告修正现有 `DS-ETH3D` 的本地获取状态与证据（保留原 GitHub Actions 临时 Runner 历史记录）。新场景正式下载、预检、许可确认后，再登记实际归档与 SHA-256。

### 4.4 双数据路线：Research Benchmark 与 Commercial-ready Benchmark

| 路线 | 主要用途 | 数据来源示例 | 权利边界 |
|---|---|---|---|
| **Research Benchmark** | 算法研究、能力对比、论文/实验基线 | ETH3D、KITTI-360、AIST++ 等研究许可数据 | 仅限已确认的非商业研究范围；遵守署名/相同方式共享/注册/不再分发等条款；**不得成为商业产品的不可替代依赖** |
| **Commercial-ready Benchmark** | 未来商业产品验收、可商用资产与流程验证 | 明确允许商业使用的数据、自采数据、合法委托采集数据、权利清晰的程序化/合成场景（如 C-001 任务集） | 每项数据/资产具备可追溯的商业使用与再分发权利记录 |

两条路线分别审核以下权利，不得合并为单一“license”字段：**数据本身许可、模型/代码许可证、模型权重许可证、第三方材质/贴图/模型、派生资产、再分发权利、商业产品中的实际使用权限**。

**已确认（2026-12-17，ADR-0010）：** 正式采用双轨制。第一阶段商业数据探索预算为 **0 美元**；优先顺序为：① 自采且权利清晰的数据；② 自己编写的程序化场景；③ 明确允许商业使用的合成或公开数据。需要购买数据、素材或服务时，必须先提交价格、授权范围、再分发/派生限制与替代方案，未经用户批准不得采购。自采数据同样需要处理拍摄场地、人物肖像、隐私与委托采集权利。本轮只做规划：不下载、不采购、不注册任何新数据。

---

## 5. 划分、防泄漏与评测规则

### 5.1 划分单位

| 数据类型 | 划分单位 | 规则 |
|---|---|---|
| 静态多视角场景（ETH3D DSLR/rig） | 场景或视角 | 跨场景泛化：整场景留出（如首批 `facade`）；单场景新视角：整视角留出（训练视角与 held-out 视角不重叠），held-out 图像不得参与训练、checkpoint 选择或调参 |
| 视频/多相机序列（G-001、AIST++、KITTI-360） | 序列/受试者/时间段 | 整序列或整受试者留出；同一序列内如必须切分，按连续时间块并留出隔离间隙；相邻帧不得跨划分 |
| 程序化任务（C-001） | 任务或参数变体 | 任务级留出；同一任务的不同参数变体可作开发调试，但最终测试使用未参与调试的任务/参数组合 |
| 动态人体（AIST++） | 受试者（官方表 1） | 测试受试者不参与训练/调参；使用官方 split 文件并记录；排除 `ignore_list.txt` 序列 |

**ETH3D 首批场景角色（已确认，2026-12-17，ADR-0008；B1 启动前冻结为 split 文件）：**

| 场景 | 角色 | 说明 |
|---|---|---|
| `delivery_area`（44 张，室内） | 历史开发基准 | 已参与多轮开发与调参；保留 R-001 历史结果；不是未接触的 Hold-out Test |
| `office`（26 张，室内） | Dev | 补充室内场景，允许用于开发与调参（B1.1 先行） |
| `courtyard`（38 张，户外） | Dev | 允许用于开发、调参与跨场景对照（B1.1 先行） |
| `facade`（76 张，户外） | Held-out final validation | 不参与任何调参或模型选择；配置冻结后只评一次并报告全部结果（含失败案例）（B1.2） |

任何 held-out 结果只能在配置冻结后评价。**一旦 `facade` 的 held-out 结果被查看并用于调参，它就不再是未接触的 Hold-out，必须重新选择新的独立验证场景。** 若需调整 held-out 角色，必须在首次使用前以新版本规划文件记录。

### 5.2 防泄漏与评测纪律（已确认，2026-12-17，ADR-0009）

以下规则已由用户确认并固化为 ADR-0009；所有后续基准实验报告必须遵守。

1. 实验启动前冻结 split 文件（场景/序列/视角/受试者列表 + 哈希）与配置；启动后不得更改划分。
2. 调参只在 dev/validation 上进行；held-out test 只在配置冻结后评估一次并报告全部结果（包括失败案例）。
3. 官方 ETH3D 测试集无公开真值，只用于最终系统提交；参数调整只能使用训练数据；按官方 Result submission 格式与要求提交（含每个数据集的运行时间等元数据）；记录提交次数、提交配置、日期与运行时间，不得用测试集反馈反复迭代。
4. 不同采集模式（DSLR high-res / rig low-res many-view / two-view）分开计分与报告；同一场景的两种模式不得混用评价点云。
5. **多场景统计：** 每个场景必须单独报告全部指标（Accuracy、Completeness、F1 及各容差）；可附 **Macro Average**（各场景等权平均）与 **Median**（场景中位数）；**不得把多个场景的点云合并后计算一个统一 F1**（避免图像/点云更多的场景主导成绩）；不得只报平均分掩盖失败场景；不同采集模式不得跨模式聚合。
6. 任何对齐/尺度拟合必须单独报告：不得用真值拟合尺度后再宣称“原生米制尺度”；不得把未对齐模型直接与真值比较。
7. 指标必须与表示绑定：sparse 点云、fused 点云、Poisson Mesh、3DGS、视频/图像各自使用对应指标；点云 F1 不得写成 Mesh 或 3DGS 的质量分数；只报单一 F1 不合规（须同时给出 Accuracy、Completeness、F1 与全部容差）。
8. 所有实验报告必须包含：数据版本/哈希、场景/序列列表、split 哈希、图像数/分辨率/视角覆盖、传感器、真值类型、代码 Commit、工具/模型版本与哈希、配置哈希、种子、硬件、耗时、峰值显存/内存、失败与限制。

---

## 6. 分阶段落地路线（B1 已确认分阶段；本轮仅准备，未下载）

| 阶段 | 触发条件 | 内容 | 出口证据 |
|---|---|---|---|
| **B0 · 规划**（已完成，2026-12-17 决策固化） | 用户复核确认 | 本文件 + 架构提案 + ADR-0008/0009/0010/0011；首批场景/角色、最小数据包、B1 分阶段与评估纪律确定；不下载、不运行 | 文档评审通过（已完成）；ADR 已固化；B1.1 准备清单见 §6.1 |
| **B1 · ETH3D 多场景扩展** | 用户确认分阶段启动（B1 数据准备可与 R-001 人工视觉验收并行） | 在 `office`、`courtyard`、`facade` 上复用/适配 R-001 Runner/evaluator：先 4–6 图 Smoke 验证输入与坐标，再 1200 px（2400 px 仅在 1200 px 结果与资源检查通过后决定）；每场景独立 manifest/报告 + Macro Average/Median | 冻结 split、每场景官方 fused 点云指标（Accuracy/Completeness/F1 全容差）、运行 manifest、同机位预览、单场景对比报告 |
| **B1.1 · dev 场景**（先行） | 完成 §6.1 准备清单与 split/配置冻结 | 检查当前磁盘 → 下载 `office` + `courtyard` 最小归档 → SHA-256/字节数/`7z` 清单/数据预检 → 分别 1200 px 运行并独立记录；不获取 `facade` | 两个 dev 场景的预检 manifest、1200 px manifest/指标/预览；资源记录 |
| **B1.2 · held-out 场景** | Runner、配置、指标与评价流程冻结 | 再获取 `facade` 最小归档并预检；只作最终 held-out 验证，配置冻结后评一次并报告全部结果（含失败案例），不用于反复调参 | 冻结配置哈希、`facade` 官方 fused 指标、失败与限制报告 |
| **B2 · 新方法对照** | R-003 / R-002 许可与环境检查通过 | R-003 在 `delivery_area`（及 1 个 dev 扩展场景）冻结 held-out 视角后训练与评测；R-002 先 4–6 图 smoke，再序列测试；与 R-001 基线分开报告 | 冻结 split、held-out 指标、视觉评审、资源记录、ADOPT/DEFER/REJECT |
| **B3 · 动态与长序列** | H-001 / D-001 / G-001 许可与数据预检通过 | AIST++ 1–2 个序列（H-001A 先行）；KITTI-360 单短序列（D-001）；G-001 全视频 M1–M2（冻结测试集后） | 各实验 ACCEPTANCE 对应证据；时序/动作/接触指标与人工评审 |
| **B4 · Large-scale 与程序化任务集** | B1–B3 稳定且有资源预算 | ETH3D 全部 13 训练场景批量；KITTI-360 更长序列；AIST++ 多 subject 子集；C-001 任务集（首轮 Pilot T01+T04+T05 先行） | 批量基准报告、性能/资源曲线、C-001 任务验收记录 |

资源纪律：本机为 RTX 4060 Laptop 8 GB + 单机 CPU，同一时间只让一个高负载 GPU 实验运行；新数据下载前先确认磁盘空间与归档体积（**2026-12-17 实测：D: 约 77 GB 可用、E: 约 141 GB 可用**；不得把旧记录当作当前容量，下载前必须复查）；大型数据只放 Git 外。

### 6.1 B1.1 执行准备清单（2026-12-17，尚未下载）

- **磁盘（2026-12-17 实测）**：D: 77 GB 可用，E: 141 GB 可用；下载前再次复查。
- **最小归档（官方页面与 HTTP HEAD 已核对，未下载）**：
  - `office`：`office_dslr_undistorted.7z` 288,765,137 bytes + `office_dslr_scan_eval.7z` 153,021,449 bytes = 441,786,586 bytes。
  - `courtyard`：`courtyard_dslr_undistorted.7z` 500,990,569 bytes + `courtyard_dslr_scan_eval.7z` 182,151,847 bytes = 683,142,416 bytes。
  - 两场景合计 **1,124,928,002 bytes（约 1.12 GB / 1.05 GiB）**；`facade`（1,428,605,624 bytes）留到 B1.2，不提前下载。
- **许可与用途**：`DS-ETH3D` 为 CC BY-NC-SA 4.0，用户已确认非商业研究；下载前在 `DATASET-REGISTRY.json` 与预检 manifest 中记录 B1 室内外 dev 场景用途；不标记 `VERIFIED`/`APPROVED`。
- **下载与预检保护**：存储位置必须在 Git 工作树之外（沿用 `D:\KynorbitData\ETH3D\`）；下载前核对官方 URL/Content-Length；下载后、解压前计算 SHA-256 与字节数，并用 `7z l` 列出精确文件清单，写入 preflight/download manifest；不一致立即停止。
- **工具准备（当前缺口）**：`download_eth3d.py`、`validate_r001_dataset.py`、`run_colmap_sparse.py`、`run_r001_mvs.py` 仍按 `delivery_area` 单场景、44 张图、固定两归档硬编码；执行 B1.1 前需参数化场景名/期望图像数/归档清单/输出目录，并补充单元测试与真实预检，不得直接复用旧脚本盲跑新场景。
- **split 与配置**：B1.1 执行前冻结场景 split 文件（`office`+`courtyard` dev、`facade` held-out，记录哈希）与 1200 px 配置；`office`、`courtyard` 分别运行、分别保存 manifest/指标/预览；2400 px 仅在 1200 px 结果与资源检查通过后决定。
- **本轮未做**：未下载 `office`/`courtyard`/`facade` 归档，未运行新实验，未创建 B1 实验目录或注册表条目。

---

## 7. 决策状态与尚待确认事项

### 7.1 用户已确认（2026-12-16 复核，2026-12-17 决策固化）

1. 长期技术方向：C++20 原生三维计算核心 + Python AI/CV/模型推理/Agent/工作流 + TypeScript Web UI/Three.js/Viewer/交互体验；Rust/Go 保持开放、当前不引入（[ADR-0005](../07-decisions/ADR/ADR-0005-LANGUAGE-DIVISION-AND-NATIVE-CORE-GATE.md)）。
2. C++ 核心当前不创建；首个模块 `kynorbit-core` 三条启动条件见架构提案 §9.2（至少两个独立真实管线需要同一套能力；数据类型/API/坐标契约稳定并有 golden tests；至少一项可证明收益：性能/内存瓶颈、原生库集成或避免高成本复制、跨管线坐标/相机/变换语义统一）；满足后只建最小 `kynorbit-core`，不提前建 geometry/io/adapters/runtime；当前继续 Python/NumPy/Open3D（[ADR-0005](../07-decisions/ADR/ADR-0005-LANGUAGE-DIVISION-AND-NATIVE-CORE-GATE.md)）。
3. 第一阶段运行形态：Modular Monolith + 独立计算进程 + 文件/JSON Manifest；暂不引入数据库、消息队列、gRPC、微服务、分布式调度（[ADR-0006](../07-decisions/ADR/ADR-0006-RUNTIME-FORM-AND-INTERFACE-BOUNDARY.md)）。
4. 资产策略：Manifest JSON+Schema；Mesh glTF/GLB（保留必要源资产）；Point Cloud PLY（必要时 LAS/LAZ）；Gaussian/NeRF/COLMAP/Rig-Motion 保留原生表示与必要元数据；OpenUSD 未来候选、不设为强制依赖（[ADR-0007](../07-decisions/ADR/ADR-0007-ASSET-AND-REPRESENTATION-FORMATS.md)）。
5. Benchmark Suite v0.1 作为统一基准测试体系设计基础；评估纪律（采集模式分开计分、官方 Test 不调参、静态场景/视角与视频序列/受试者/连续时间块划分、逐场景报告 Accuracy/Completeness/F1、可附 Macro Average/Median、禁止 pooled F1、Mesh/Point Cloud/Gaussian/视频分别用匹配评价方法）作为默认规则（[ADR-0009](../07-decisions/ADR/ADR-0009-BENCHMARK-EVALUATION-DISCIPLINE.md)）。
6. ETH3D 首批扩展场景与角色正式确认：`office`（26，室内）= Dev、`courtyard`（38，户外）= Dev、`facade`（76，户外）= Held-out final validation；`delivery_area`（44，室内）为历史开发基准、不是 Hold-out；`electro`（45，户外）放第二批。B1 分阶段：B1.1 先 `office`+`courtyard`（1200 px 先行），B1.2 流程冻结后再 `facade` held-out（[ADR-0008](../07-decisions/ADR/ADR-0008-BENCHMARK-ETH3D-B1-SCENES-AND-MINIMAL-PACKAGE.md)）。
7. 最小数据包正式认可：初期仅 `*_dslr_undistorted.7z` + `*_dslr_scan_eval.7z`，适用 COLMAP SfM/MVS、fused 点云几何评价及当前基础对照；不是所有未来算法通用最小包，未来需遮挡/深度等再单独获取登记（[ADR-0008](../07-decisions/ADR/ADR-0008-BENCHMARK-ETH3D-B1-SCENES-AND-MINIMAL-PACKAGE.md)）。
8. C-001 Procedural Task Suite 必须在 C-001 正式实验前建立（5 个任务）；首轮 Pilot 确认为 `T01 + T04 + T05`（创建→编辑→组合与交付），`T02`/`T03` 后续扩展；本轮不创建 `DS-C001-PROCEDURAL-TASKS` 条目（[ADR-0011](../07-decisions/ADR/ADR-0011-C001-PROCEDURAL-TASK-SUITE-PREREQUISITE.md)）。
9. 商业可用数据双轨制正式采用：Research Benchmark 与 Commercial-ready Benchmark 并行；第一阶段商业数据探索预算 0 美元，优先自采权利清晰数据、自己编写的程序化场景、明确允许商业使用的合成或公开数据；付费采购需先提交价格/授权范围/再分发与派生限制/替代方案并经用户批准；自采数据同样处理场地、肖像、隐私与委托权利（[ADR-0010](../07-decisions/ADR/ADR-0010-RESEARCH-AND-COMMERCIAL-READY-DATA-TRACKS.md)）。
10. 基线治理：本轮不升级 `REFERENCE-BASELINE-v1.2.md` 至 v1.3；已确认稳定原则逐项固化为 ADR；两份 v0.1 Proposal 保留细节和实施计划，未确认细节仍属 Proposal；不把“方向已认可”写成“代码已实现”。
11. 本轮不新增数据集条目、不将候选标为 VERIFIED/APPROVED；仅核实/更新现有 `DS-ETH3D` 记录与证据。

### 7.2 尚待确认 / 后续执行事项

1. **R-001 人工视觉验收**：等待用户本人查看 Known-Pose / Independent 同机位对照、点云与 Poisson Mesh 后给出 PASS / PARTIAL / FAIL；AI 不得自动改为 PASS。重点关注漂浮碎片、网格孔洞/非水密边界、Poisson 2400 px 边界外扩/鼓包，且 fused 点云 F1 不代表 Mesh 质量。
2. **B1.1 执行**：先完成 §6.1 工具参数化与测试、冻结 split 与 1200 px 配置、复查磁盘，再下载 `office`+`courtyard` 最小归档并预检；本轮未下载。
3. **后续架构细节（建议 ADR-0012+）**：Manifest/JSON Schema 治理、浏览器渲染与 WebGPU 采用标准、原生运行时后端、OpenUSD 采用条件、资产存储与内容寻址、仓库拆分与原生模块归属；以及 `kynorbit-core` 启动触发证据的认定。
4. **Commercial-ready 首批候选来源**（在 0 预算内优先自采/程序化）；如出现付费采购需求，单独提交审批。
5. **G-001 M1 剩余项**：焦距规划假设（开发帧拟合须标 ESTIMATED/ASSUMED 并报告候选范围与不确定性，不得用最终 held-out 测试帧反复拟合）、三帧侧躺猫掩码改进、冻结 `RENDER-FIDELITY-TESTSET.json` 后才可进入 M2；当前接受 Arbitrary Scene Units 作为明确限制，不作米制几何精度声明。

---

## 8. 本轮明确未做

- 未下载任何新数据集（ETH3D `courtyard`/`facade`/`office` 等、KITTI-360、AIST++ 均未下载、未采购、未注册）。2026-12-17 仅对首批三场景官方归档执行 HTTP HEAD 大小核对并记录当前磁盘空间，未下载归档内容；SHA-256 与精确文件内容待下载后核验。
- 未运行任何新实验，未修改 R-001 历史指标、数据语义或 ACCEPTANCE；用户视觉验收保持 PENDING。
- 未冻结任何测试集帧编号、mask、划分文件或阈值（首批场景角色已确认，但 split 文件尚未冻结；G-001 `RENDER-FIDELITY-TESTSET.json` 仍未冻结）。
- 未新增 `DATASET-REGISTRY.json` 数据集条目，未把任何候选数据标记为 `VERIFIED_*` 或 `APPROVED`；仅核实/更新现有 `DS-ETH3D` 的本地获取与用途记录。
- 未启动 R-002、R-003、H-001、D-001、C-001 或 G-001 M2；未创建 C++/TypeScript 代码或模块；未采购任何商业数据。

---

## 9. 修订记录

| 版本 | 日期 | 变更 | 依据 |
|---|---|---|---|
| v0.1 初稿 | 2026-12-16 | 首次提出规模分层、候选数据评估、A–E 质量维度、数据矩阵、划分/许可规则与 B0–B4 路线 | 用户「Benchmark Suite 与 Architecture / Tech Stack 设计任务」 |
| v0.1 修订 | 2026-12-16 | 首批扩展场景固定为 `courtyard` + `facade` + `office`；`electro` 更正为户外并移至第二批；Small 统一为单场景约 10–100 张（`facade` 76 张仍属 Small）；`delivery_area` 明确为已调参开发基准而非未接触 Hold-out；增加 dev/held-out 角色规划、多场景统计（逐场景全部指标 + Macro Average/Median，禁止合并点云计算统一 F1）、Accuracy/Completeness/F1 与 Mesh 独立评价说明、Research vs Commercial-ready 双路线、C-001 任务规格版本化 | 用户 v0.1 Proposal Review（2026-12-16） |
| v0.1 修订（补充） | 2026-12-17 | 按官方数据页与 HTTP HEAD 核实首批三场景归档名称与精确字节数，新增 §2.1 E 最小必要数据包规划；对齐官方 Result submission 政策表述（移除未经核实的“限制同一方法反复提交”表述）；更新待确认事项；补充 C-001 前置条件交叉链接 | 官方 ETH3D 数据页/文档复核（2026-12-17）与用户复核意见 |
| v0.1 决策确认 | 2026-12-17 | 固化 ADR-0008/0009/0010/0011：首批场景角色（office+courtyard Dev、facade held-out）、B1.1/B1.2 分阶段、最小数据包适用范围、双轨制与 0 美元预算、C-001 Pilot T01+T04+T05、评估纪律；新增 §6.1 B1.1 准备清单与当前磁盘实测；更新待确认事项与未做说明 | 用户 2026-12-17 决策确认与下一步执行指令 |
