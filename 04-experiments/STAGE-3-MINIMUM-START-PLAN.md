# Stage 3 最小启动方案与预检

- **状态：** PREFLIGHT COMPLETE，等待负责人授权执行。
- **项目与实验：** `project_id=KYN-LAB`，关联 `R-001`、`R-002`、`R-003`。
- **日期：** 2027-01-01（在 2026-12-31 预检基础上补充 VGGT-Omega 公开元数据与资源预检）。
- **机器可读证据：** [stage3-preflight.json](stage3-preflight.json)。
- **阶段状态：** Stage 3 保持 `PLANNED`。本文件只做方案与预检，没有下载模型权重、安装新环境或启动 GPU 实验。

## 1. 结论与授权边界

本轮确认 `courtyard` 可以作为 Stage 3 的最小 Dev 场景。38 张图像、4 个相机、38 个位姿和激光扫描评价数据均在 Git 外可用，44 个完整性清单文件在 2026-12-31 重新核对，结果为 0 缺失、0 哈希不匹配。

主对照保持三条路线，即 COLMAP 3.13.0、DA3-SMALL 和 VGGT 路线。VGGT 路线把 `VGGT-Omega-1B-416-Reproduction` 列为**条件式首要研究候选**，把已审阅的 VGGT-1B 保留为 fallback；两者都必须先通过目标机 1–2 帧显存 smoke。DA3-BASE 是单独命名的质量备选，不能静默替代 DA3-SMALL。VGGT-1B-Commercial 仅登记为未来商业选项，其门控许可尚未取得全文，当前状态为 `NOT_CLEARED`。

2027-01-01 已完成 `facebookresearch/vggt-omega` 的公开仓库、许可证、Hugging Face 元数据与官方资源表预检：仓库 HEAD 为 `48b23c8ce72c9a8fcf987f0d7f43d8e4870759f6`，HF revision 为 `1041e80fc0e911235d3426b0a3d9a81075111a53`，代码与权重采用 FAIR Noncommercial Research License v1，模型为 manual gate。当前**没有申请或获得 manual gate、没有下载权重、没有运行模型**；R-002 仍为 `PLANNED / NOT_RUN`。只有在负责人明确授权并取得 gate 后，416-Reproduction 才能作为首要研究 benchmark 候选；VGGT-1B 是已审阅的非商业 fallback。

`delivery_area` 是历史开发基准，R-003 的 36/4/4 视角拆分已经消费过 held-out，不得复用其 held-out 形成新结论。`office` 保留为弱注册率下的备用 Dev。`facade` 仍为未下载、未接触的最终 held-out，不参与 Stage 3 开发、调参或模型选择。

ETH3D 继续限定为 `CC BY-NC-SA 4.0` 非商业研究。原始数据、权重和运行产物留在 Git 外。任何公开再分发、商业使用或模型资产发布都需要另行审查。

## 2. 本机资源与许可预检

| 项目 | 2026-12-31 实测 |
|---|---|
| GPU | NVIDIA GeForce RTX 4060 Laptop GPU，8188 MiB |
| 可用显存 | 7956 MiB |
| 驱动与 CUDA | 驱动 617.71，CUDA Toolkit 12.6，nvcc 12.6.20 |
| D 盘空间 | 57,823,985,664 bytes，约 53.8528 GiB |
| Windows Python | 3.12，缺少 torch、torchvision、lpips、gsplat、nerfstudio、open3d |
| Windows COLMAP | 不在 PATH |
| WSL COLMAP | 3.13.0 CUDA，位于 `/home/nunaios/miniforge3/envs/colmap/bin/colmap`，不在默认登录 PATH |
| WSL `dl_gpu` | Python 3.10.19，torch 2.5.1+cu121，torchvision 0.20.1+cu121，lpips 0.1.4，gsplat 1.5.3 |
| WSL 其他依赖 | numpy 2.1.2，pillow 11.3.0，未安装 nerfstudio、open3d |

现有 `dl_gpu` 环境足以复现历史 R-003 基线，但不应直接混装 DA3/VGGT 依赖。获得授权后应创建独立 WSL 环境，并固定依赖清单、代码 commit、模型 revision、权重哈希和运行配置。

### 模型与权重预检

| 候选 | 代码版本与许可 | 权重版本、大小与许可 | 当前结论 |
|---|---|---|---|
| COLMAP 3.13.0 | `colmap/colmap` 3.13.0，New BSD，依赖单独审查 | 无模型权重 | 可复用现有 WSL 环境 |
| DA3-SMALL | `ByteDance-Seed/Depth-Anything-3` commit `3d835ec1a5802d64a8b8b15f817a1ab54809bfe4`，Apache-2.0 | HF revision `e08cab65ca0ec38e7826075418411ab90cab4da3`，`model.safetensors` 137,248,940 bytes，Apache-2.0 | 最小 DA3 主候选，尚未下载 |
| DA3-BASE | 同上，Apache-2.0 | HF revision `f4a6c9b3c95e41c82048423d3493a81ec3fa810e`，`model.safetensors` 541,518,028 bytes，Apache-2.0 | 仅作为质量备选，尚未下载 |
| VGGT-Omega-1B-416-Reproduction | `facebookresearch/vggt-omega` commit `48b23c8ce72c9a8fcf987f0d7f43d8e4870759f6`，FAIR Noncommercial Research License v1 | HF revision `1041e80fc0e911235d3426b0a3d9a81075111a53`，`vggt_omega_1b_416_reproduce.pt` 4,576,703,488 bytes，FAIR Noncommercial Research License v1，manual gate | 条件式首要研究 benchmark 候选；未申请 gate、未下载、未运行 |
| VGGT-1B | `facebookresearch/vggt` commit `a288dd0f14786c93483e45524328726ab7b1b4ce`，VGGT 自定义许可含 Acceptable Use 限制 | HF revision `860abec7937da0a4c03c41d3c269c366e82abdf9`，`model.pt` 5,026,874,952 bytes，CC-BY-NC-4.0 | 已审阅的非商业 fallback，尚未下载 |
| VGGT-1B-Commercial | 同上 | HF revision `ebb29a532abe92960eeb6903a5530f16990ef4ab`，`vggt_1B_commercial.pt` 5,026,903,832 bytes，`other / vggt-aup-license`，manual gate | 许可全文未取得，当前为 `NOT_CLEARED` |
| DA3METRIC-LARGE | 同上，Apache-2.0 | HF revision `4010e39f3634a45bc60553321fb49fb760bd594e`，`model.safetensors` 1,336,734,448 bytes，Apache-2.0 | 单目尺度探针，延后，不能替代多视图主对照 |

条件式主候选集合 DA3-SMALL、DA3-BASE 与 VGGT-Omega-1B-416-Reproduction 合计 5,255,470,456 bytes，约 4.8945 GiB；若使用 VGGT-1B fallback，则 DA3-SMALL、DA3-BASE 与 VGGT-1B 合计 5,705,641,920 bytes，约 5.3138 GiB。两套权重均不得进入 Git。DA3-LARGE 的 1.64 GB 非商业权重不进入最小范围。DA3-LARGE-1.1 的仓库许可表与 Hugging Face 元数据存在冲突，在澄清前不得使用。

精确 SHA-256、HF revision、gated 状态和排除原因见 [stage3-preflight.json](stage3-preflight.json)。

## 3. 8GB 显存预算与运行顺序

外部公开数字只能作为风险参考。VGGT 论文在 H100 与 FlashAttention v3 上报告，1 帧峰值 1.88 GB、8 帧 3.23 GB、10 帧 3.63 GB、20 帧 5.58 GB、50 帧 11.41 GB。VGGT-Omega 官方 README 在单张 A100、624×416 输入下报告：1 帧 6.02 GB、10 帧 6.67 GB、25 帧 7.80 GB、50 帧 9.66 GB、100 帧 13.37 GB。RTX 4060 Laptop 的实际峰值必须实测，不能直接套用 H100/A100 数据，也不能把 6.02 GB 解释为目标机 8GB 已通过。

DA3 论文的最大图像数是在 80GB A100 上测得。DA3-Streaming 官方表的最低报告值是 504×154、chunk 30 时 11.5 GB，因此不能作为 8GB 回退方案。

最小协议先把单次运行的工作上限设为 6656 MiB，为驱动和系统留出约 1532 MiB。一次只运行一个重型 GPU 任务。VGGT-Omega 与 VGGT-1B 都先执行目标机 1–2 帧 smoke，记录权重加载、单次前向的峰值 allocated/reserved VRAM、墙钟与 OOM 行为；只有 1–2 帧实测值低于上限，才继续冻结的 6 帧窗口。任何一帧超过上限都立即停止该路线，不进入评价。

DA3 与 VGGT 的正式 6 帧窗口使用完全相同的图像顺序，窗口为 6 帧、步长 3 帧，最后追加末尾 6 帧以覆盖全部 38 张图像；VGGT 的 1–2 帧 smoke 只用于资源门禁，不替代完整评价。DA3 主运行固定 `first` 参考视图策略，VGGT-Omega 与 VGGT-1B 使用首帧作为参考帧。窗口和顺序在运行前写入 manifest，不得按结果重排。

## 4. 统一比较协议

### 4.1 路线定义

COLMAP 使用现有独立 SfM 与 1200 px geometric-consistency Dense 结果作为经典基线。已有 `courtyard` 结果继续保留为历史证据，不能覆盖。

DA3 使用 DA3-SMALL 做纯图像多视图深度与相机推断。DA3-BASE 只有在 DA3-SMALL 实测完成且质量不足时，作为单独 run 启动。

VGGT 路线优先评估 `VGGT-Omega-1B-416-Reproduction` 做纯图像相机与深度/点图推断；仅在 manual gate 未获批准、许可范围不满足、或目标机 1–2 帧 smoke 失败时回退到已审阅的 VGGT-1B。8GB 约束下先通过 1–2 帧 smoke，再采用冻结的 6 帧窗口和相机图 Sim(3) 拼接。

COLMAP 为全场景优化，DA3/VGGT 主对照为窗口化推断。报告必须保留这一可比性限制，不能把窗口化神经路线与全场景 COLMAP 的运行时间或全局一致性直接等同。

### 4.2 相机、坐标与尺度

相机坐标统一记录为右手系 OpenCV 约定，即 x 向右、y 向下、z 向前，外参记录 world-to-camera。COLMAP 和 VGGT-1B 的固定源码已明确该约定。VGGT-Omega 公开 README 说明以首张输入图为参考并输出相机/深度；其固定源码与目标机 smoke 必须再次确认外参方向、手性和 up axis。DA3 源码明确输出 4×4 world-to-camera，但本次读取的实现没有对所有轴方向给出完整规范，因此必须先用已知合成相机或 ETH3D 小窗口做坐标探针。

神经模型的世界系和 up axis 不作默认假设。原始输出保持原坐标系。评价前只使用图像匹配相机，对模型相机到 ETH3D 官方 courtyard 相机坐标系估计一个稳健 Sim(3)。对齐只使用相机元数据，不使用激光扫描几何拟合尺度。

窗口化输出通过相邻窗口共享相机累计 Sim(3)。每个窗口保存变换、内点、拒绝帧、相机中心残差和旋转残差。禁止未变换点云直接拼接。

COLMAP 独立 SfM 的尺度初始任意。VGGT-1B 使用首相机参考系的规范化尺度；VGGT-Omega 在固定源码和 smoke 证明前按非米制相对/规范尺度处理。DA3-SMALL 与 DA3-BASE 为相对几何。只有明确记录尺度来源和对齐变换后，才可以使用米制单位。不得用真值拟合尺度后宣称模型原生尺度为米制。

### 4.3 指标分离

点云几何统一使用固定 ETH3D evaluator commit `0daa4f4de036d47d37a6ba054c51fd66642ef896`，报告 Accuracy、Completeness 与 F1 在 1、2、5、10、20、50 cm 的完整结果。该指标只属于被评价点云。

相机几何报告注册图像数、相机中心误差、光轴旋转误差、Sim(3) 尺度与残差。窗口化路线额外报告窗口漂移和失败窗口。

R-003 的 Gaussian 图像质量使用冻结 Dev evaluation-only 视角的 PSNR、SSIM、LPIPS，并在匹配分辨率与色彩处理后保存并排预览。人工视觉意见单独记录。

Gaussian 质量与 Viewer 性能报告 Gaussian 数量、densification 与 pruning 事件、资产大小、训练耗时、峰值 VRAM/RAM、加载时间与固定分辨率 FPS。

点云 F1 与 Gaussian 图像指标都不能写成 Mesh 质量指标。若后续生成 Poisson Mesh，只能另报拓扑、连通性与视觉证据。

## 5. R-003 新 Dev run 与 densification/pruning 方案

### 5.1 新拆分与防泄漏

以 `courtyard` 的现有 38 图 Dev 拆分作为父集合，创建新的 30 train、4 validation、4 evaluation-only Dev 拆分。按官方 `camera_id` 分层，仅有一张图的 camera 0 和仅有两张图的 camera 2 保留在 train，其余 8 张从 camera 1 与 camera 3 中按预先公开的确定性规则选择。首次训练前冻结准确文件名、逐图哈希、规则和 content SHA-256。

初始化优先使用只由 train 图像构建的 COLMAP sparse model。若复用官方全图模型，Runner 必须证明每个进入高斯的点，其完整 track 只包含 train 图像，并记录过滤数量与来源。

validation 只用于 checkpoint 选择。evaluation-only Dev 视角在配置与 checkpoint 冻结后只评一次。该集合属于 Dev，不能宣称为最终 held-out 场景。历史 `delivery_area` held-out 与未下载的 `facade` 都不进入本方案。

### 5.2 实现前置门槛

现有 `kynorbit-lab/scripts/run_r003_3dgs.py` 只训练固定高斯数量，没有 densification 或 pruning。当前状态不满足新 Dev run 的执行条件。负责人批准后，先实现自适应 clone/split、低不透明度剪枝、opacity reset、Gaussian 数量上限、峰值显存检查与事件日志，并补充 CPU 单元测试和 Manifest 测试。

### 5.3 预登记的 pilot 配置

以下配置是待实现并冻结的候选，当前没有执行。

| 配置 | 值 |
|---|---|
| 分辨率 | 最大宽度 800 px |
| 迭代 | 8000 |
| seed | 0 |
| 初始尺度系数 | 0.25 |
| 球谐 | 0 |
| 损失 | L1 + 0.2 × (1 − SSIM) |
| validation 周期 | 每 500 步 |
| densification | 500 至 6000 步，每 200 步 |
| 梯度阈值 | 0.0002 |
| 剪枝阈值 | opacity < 0.005 |
| opacity reset | 3000、6000 步 |
| Gaussian 上限 | 200,000 |
| checkpoint | validation PSNR 最佳 |

同一拆分、分辨率、迭代数和 seed 下运行两个独立臂。`R003-COURTYARD-FIXED` 保持固定高斯数量。`R003-COURTYARD-DENSIFY` 只增加 densification、pruning 与 opacity reset。两个 run 都必须在 evaluation-only 视角查看前冻结配置与 checkpoint。

评价顺序固定为拆分与代码冻结、train/validation 训练与 checkpoint 冻结、资源与 Gaussian 统计、evaluation-only 单次评价、并排视觉材料、人工评审。查看 evaluation-only 结果后不得回调配置再宣称独立评价。

## 6. ADOPT、DEFER、REJECT 决策门槛

`ADOPT` 要求权利与预期用途相容，运行可复现，Manifest 与哈希完整，8GB 资源预算有实测依据，并至少有一条路线在预先登记的目标指标上优于或明确补足 COLMAP 基线。R-003 还需要证明 densification/pruning 在 Dev 上带来可复验的质量收益且没有泄漏。

`DEFER` 用于路线有前景，但权利、显存、质量、复现或证据仍不完整的情况。未实测的显存假设与未审查 checkpoint 都不能支撑 ADOPT。

`REJECT` 用于权利阻断目标用途、经过记录的回退仍无法在硬件上运行、结果劣于平凡基线或经典基线、或者无法排除数据泄漏的情况。

本预检不会改变 Stage 3 Gate。只有负责人授权后的真实运行、可复现对照和独立决定，才可能更新阶段状态。

## 7. 需要负责人决定的事项

1. 授权 Stage 3 执行，并批准在 Git 外独立 WSL 环境准备条件式主候选权重集合（约 4.8945 GiB）；若改用 VGGT-1B fallback，再批准约 5.3138 GiB 的 fallback 集合。
2. 批准向 `facebook/VGGT-Omega` 提交 manual gate 申请。本计划采纳的建议是：以 `VGGT-Omega-1B-416-Reproduction` 作为条件式首要研究候选，以 VGGT-1B 作为 fallback；未获 gate 或未通过目标机 1–2 帧 smoke 时不得运行 Omega。
3. 批准新的 courtyard 30/4/4 R-003 拆分。
4. 批准实现 R-003 densification/pruning Runner 与测试。
5. 明确是否要求现在评估商业路线。若要求商业使用，必须更换 ETH3D 数据，并另行完成 VGGT-1B-Commercial 或 Apache 许可模型的审查；VGGT-Omega 当前非商业许可不能用于商业路线。

## 8. 本轮明确未执行

- 未启动任何 Stage 3 GPU 实验。
- 未申请或获得 VGGT-Omega manual gate，未下载任何模型权重。
- 未运行 VGGT-Omega 或 VGGT-1B 的目标机 1–2 帧 smoke。
- 未安装 DA3、VGGT 或新的 WSL 环境。
- 未下载、查看或评价 `facade`。
- 未修改 R-001、R-002、R-003 历史指标与人工验收。
- 未修改 `HUMAN-ACCEPTANCE.json`、Stage 2 Gate、Issue #27 或 Issue #4。
- 未启动 VS2-05、RT-005 编辑器或通用 Studio。

## 9. 依据与相关文档

- [START_HERE.md](../START_HERE.md)
- [活动 Backlog](../00-program/ACTIVE-BACKLOG.md)
- [交付路线图](../00-program/DELIVERY-ROADMAP-v1.0.md)
- [ADR-0008](../07-decisions/ADR/ADR-0008-BENCHMARK-ETH3D-B1-SCENES-AND-MINIMAL-PACKAGE.md)
- [R-001 README](R-001-ETH3D/README.md)
- [R-002 README](R-002-VGGT-OMEGA/README.md)
- [R-003 README](R-003-3DGS/README.md)
- [R-003 LICENSE AUDIT](R-003-3DGS/LICENSE-AUDIT.md)
- [courtyard manifest](../05-datasets/manifests/DS-ETH3D/courtyard.manifest.json)
- [courtyard integrity](../05-datasets/reports/DS-ETH3D/courtyard.integrity.json)
- [ETH3D dataset registry](../05-datasets/DATASET-REGISTRY.json)
- [stage3-preflight.json](stage3-preflight.json)
