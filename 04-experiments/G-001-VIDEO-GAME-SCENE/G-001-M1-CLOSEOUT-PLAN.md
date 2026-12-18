# G-001 M1 收口计划（M1 Closeout Plan）

- **日期：** 2026-12-17（2026-12-18 更新：用户确认 5 项，M1 Exit Criteria 全部满足）
- **实验：** G-001（单视频/参考图 → 可编辑可玩场景）
- **任务：** TR-007（G-001 M1 收口与 M2–M5）
- **当前状态：** **M1 COMPLETE（2026-12-18）**；**M2 COMPLETE（2026-12-18，DEC-018：M2-A 以静态背景阈值 + 视觉检查验收，full_frame PSNR 判定移至 M3；M2-B 已交付且纹理审计 10/10 精确）**；**M3 IN_PROGRESS**（M3-A 已交付，dynamic_subject 阈值已冻结 per DEC-019；M3-B 首增量已交付；**M4 IN_PROGRESS**：M4-A 代码原生运行时首增量已交付，2D canvas compositor；M4 后续/M5 未开始）；Render Fidelity Test Set 已冻结（BM-005）
- **人工确认：** `09-dashboard/HUMAN-ACCEPTANCE.json#G-001-RUBRIC` = **ACCEPTED**（2026-12-18，5 项全部确认）；最终 M5 视觉验收仍为 PENDING

> 本文件记录 M1 收口证据与规则；M1 已于 2026-12-18 收口；M2 已开始（M2-A 静态背景层已评价、M2-B 静态分件对象 manifest 已交付，见 README），M3–M5 尚未开始，不得声称已完成动态主体、运行时或验收。

## 1. M1 已完成与未完成

| 项 | 状态 | 证据 |
|---|---|---|
| 背景板配准、房间语义分割、30 帧猫/人手掩码、相机地平线/消失点/滚转证据、深度不确定性代理、30 帧静态背景时序一致性 | 完成（step 2） | [m1_scene_parsing.json](artifacts/m1/m1_scene_parsing.json)、[masks/](artifacts/m1/masks/) |
| Render Fidelity Test Set 冻结（361 帧枚举、30 个 2fps 采样帧、遮罩哈希、pilot 阈值） | 完成（BM-005） | [RENDER-FIDELITY-TESTSET.json](RENDER-FIDELITY-TESTSET.json)、[testset_pilot.json](artifacts/m1/testset_pilot.json) |
| 相机焦距 | **未标定**；已记录 M2 规划假设 `ESTIMATED/ASSUMED`（FOV_x = 55°，候选范围 35°–75°，不确定度 ±20°；见 §2.1） | [planes_and_focal.json](artifacts/m1/planes_and_focal.json)、[camera_estimate_v2.json](artifacts/m1/camera/camera_estimate_v2.json)、[focal_coupling.json](artifacts/m1/camera/focal_coupling.json)、[RENDER-FIDELITY-TESTSET.json](RENDER-FIDELITY-TESTSET.json) `planning_focal_assumption` |
| 场景绝对尺度 | **无锚点**（接受 Arbitrary Scene Units） | [RENDER-FIDELITY-TESTSET.json](RENDER-FIDELITY-TESTSET.json) `absolute_scale` |
| 多帧深度融合 | **未实施**（逐帧深度尺度漂移约 33%，对齐前禁止直接融合） | [m1_scene_parsing.json](artifacts/m1/m1_scene_parsing.json) 时序一致性项 |
| 掩码质量 | f_021 已改进（v8）；f_020 无候选通过（excluded）；f_026 仍受限 | [masks_v8/](artifacts/m1/masks_v8/)、[lying_cat_low_contrast.json](artifacts/m1/masks_v8/lying_cat_low_contrast.json) |
| LPIPS 评估 | 已运行（2026-12-17，lpips 0.1.4 + torchvision 0.20.1，AlexNet，WSL GPU）：full 0.1429 / static 0.0834 / dynamic 0.4331；阈值 full ≤ 0.143、static ≤ 0.073，dynamic 待定 | [testset_pilot.json](artifacts/m1/testset_pilot.json)、[RENDER-FIDELITY-TESTSET.json](RENDER-FIDELITY-TESTSET.json) |

## 2. 相机 FOV / 焦距候选与证据

**结论：焦距 `NOT_DETERMINED`，只能作为 `ESTIMATED/ASSUMED` 的规划假设，不能称为相机标定。**

现有证据与冲突：

| 估计器 | 输入/假设 | 结果 | 问题 |
|---|---|---|---|
| 消失点/正交估计 `camera_estimate_v2` | 主点=图像中心、方形像素、零倾斜；地毯左右边平行且垂直于竖直边、柜/沙发/篮竖直边平行重力 | `estimate`: f_analysis 326.6 px（native 653.1 px）→ FOV_x ≈ 128.9°，pitch ≈ 52.1° | 与先验候选范围（35°–75°）严重冲突；假设 rug 边缘垂直于竖直边可能不成立 |
| 深度平面扫描 `planes_and_focal` | 预测深度（归一化逆深度，无米制尺度），地板/墙平面在给定 f 下的正交性 | 扫描从 f_analysis=500 px（FOV ≈ 107.6°）起步，floor–wall 夹角 12.4° 且随 f 单调下降，最优解落在扫描边界 | 深度估计无标定尺度，无法给出可靠唯一 f |
| 焦距–pitch 耦合 `focal_coupling` | 地板消失点与地平线行耦合 `tan(pitch) = (cy − y_h)/f`；地毯宽长比先验 | 候选表 FOV_x 35°–75°（f_native 4331 → 1780 px；pitch 10.98° → 25.27°；rug 宽/长 0.605 → 1.355） | 仅提供候选范围，无唯一最优；rug 宽长比先验未经验证 |

固定测试集当前记录：`source_camera_assumption = FIXED_CAMERA_ASSUMED_NOT_CALIBRATED`；`focal_length = NOT_DETERMINED`；候选水平 FOV 范围 35°–75°；主点假设图像中心 (640, 360)；roll ≈ 0.12°；yaw 可忽略（地板消失点 x 接近主点列）。

**M1 收口采用的规则（用户已于 2026-12-18 确认，见验收包 §4.4）：**

1. M2 规划用焦距只允许在 **build / development 帧**上选定，标注 `ESTIMATED/ASSUMED`，并附带候选范围（FOV_x 35°–75°）与不确定度说明；
2. 不得在 held-out 帧上反复拟合或调参；held-out 仅在配置冻结后评一次；
3. 若后续能获得可信的相机/镜头元数据或标定物，再升级为标定焦距并记录新证据，不追溯修改已冻结的测试集划分。

### 2.1 M2 规划焦距假设（2026-12-18 记录，ESTIMATED / ASSUMED，非标定）

- **状态：** `ESTIMATED_ASSUMED_NOT_CALIBRATED`；写入 `RENDER-FIDELITY-TESTSET.json` 的 `camera_and_color_pipeline.planning_focal_assumption`（仅新增协议元数据，帧划分 / 遮罩 / 阈值不变）。
- **取值：** FOV_x = **55°**（候选范围 35°–75° 的中点，不确定度 ±20°）；对应 f ≈ **1229 px @ 1280×720 视频**（f_analysis 1312.03 px @1366×768，f_native 2623.12 px @2731×1536 背景板）；俯仰约 **17.76°**（候选范围 10.98°–25.28°）；主点 (640, 360)、roll ≈ 0.12°、yaw 可忽略。
- **依据：** 背景板几何先验候选表（地平线耦合 `f·tan(pitch)=420.28 px @1366` + 地毯宽长比先验；55° 时地毯近/远宽长比 0.968，最接近 1.0）。**未使用任何 held-out 帧**；不是相机标定。
- **纪律：** M2 只允许在 build/dev 帧上验证或调整该假设并重新记录不确定度；配置冻结后 held-out 只评一次；任何文档不得把该值写成标定结果。

## 3. 场景尺度锚点

- 现状：`absolute_scale.status = NOT_AVAILABLE_ARBITRARY_SCENE_UNITS_ACCEPTED_CURRENT_LIMITATION`；`anchor_source = null`。
- 用户已接受的限制：使用 Arbitrary Scene Units，**不作米制几何精度声明**；所有 M1/M2 指标在任意单位下定义，渲染保真度指标（PSNR/SSIM）与尺度无关。
- 收口规则：M1/M2 文档与 Manifest 必须显式写 `unit = arbitrary`；若未来找到可追溯的真实尺寸锚点（已知尺寸物体、官方规格等），必须单独登记证据与不确定度后再引入米制声明，不得用估计值冒充。

## 4. 遮罩质量问题与修复计划

| 帧 | 问题 | 现状 | 处理 |
|---|---|---|---|
| f_021 | 躺卧猫低对比度，v6 掩码严重欠分割 | 已用 v8 改进（`masks_v8/f_021_cat.png` / `f_021_hand.png`） | 保留 v8，测试集遮罩哈希已更新 |
| f_020 | 严格变化区域 121k px，候选（points_only / points_and_box）均未通过覆盖率门槛 | 无候选通过 | **保持 excluded**；不进入 build/dev/held-out |
| f_026 | 同类低对比度问题，仍受限 | 掩码仍不完整 | 列为已知受限帧；在 M2 前不再强求全修；若参与评价，必须单独报告为 mask-limited，不混入主要指标 |

**M1 收口对遮罩的规则：**

1. 评价统一按三个区域分别报告：`full_frame`、`static_background`（猫∪手掩码补集）、`dynamic_subject`（猫∪手掩码）；
2. mask-limited 帧（f_020 excluded、f_026 受限）不得用于动态主体的正式阈值判定，除非用户明确接受；
3. 任何掩码变更必须递增版本（当前 `masks_v8`）、更新哈希并记录在测试集 Manifest 中，不得静默替换。

## 5. 固定相机、色彩、渲染与评价协议

- **帧与分辨率：** 361 帧枚举；采样 30 帧（2 fps）；评价分辨率 1280×720，不裁剪。
- **相机：** 固定相机假设（未标定）；规划焦距仅在 build/dev 帧选定并标注 `ESTIMATED/ASSUMED`；主点 (640, 360)；roll 0.12°。
- **色彩管线：** bt709 解码 / sRGB；不额外调色。
- **划分与泄漏：** 11 build / 8 dev / 8 held-out / 3 excluded；held-out 前后 ±6 帧 guard band 内无 build/dev 帧；held-out 只评一次（配置冻结后）。
- **指标：** PSNR、SSIM、LPIPS（full / static / dynamic 三区域分别报告）。LPIPS 使用 `lpips 0.1.4`（AlexNet 骨干）+ `torchvision 0.20.1`，输入 RGB [-1,1]；三区域协议：`full_frame` = 整帧 1280×720；`static_background` = 动态像素（猫∪手）在两张图中涂黑后整帧计算；`dynamic_subject` = 猫∪手掩码包围盒裁剪（pad 8 px）。越低越好，不得用 PSNR/SSIM 替代 LPIPS 结论。
- **已冻结的 pilot 阈值（背景板 only 基线，8 dev 帧）：**

| 指标 | Pilot 均值 | 冻结阈值 |
|---|---:|---:|
| full_frame PSNR | 23.23 dB | ≥ 23 dB |
| static_background PSNR | 29.05 dB | ≥ 30 dB |
| full_frame SSIM | 0.895 | ≥ 0.895 |
| static_background SSIM | 0.922 | ≥ 0.932 |
| full_frame LPIPS（越低越好） | 0.1429 | ≤ 0.143 |
| static_background LPIPS（越低越好） | 0.0834 | ≤ 0.073 |
| dynamic_subject | PSNR 11.05 / SSIM 0.409 / LPIPS 0.4331 | 阈值待定（需要 M2/M3 真实动态基线） |

- **基线说明：** pilot 基线是“干净背景板 + 最近帧单应变换”的静态背景渲染，不含猫/手，不是 M2 渲染结果，也不是验收结果。

## 6. M1 收口清单（Exit Criteria）

M1 可以标记完成（进入 M2 准备）的最低条件（**2026-12-18 全部满足，M1 COMPLETE**）：

1. [x] 用户确认测试集划分、guard band 与冻结阈值（`G-001-RUBRIC`，2026-12-18 全部 5 项确认）；
2. [x] 在 build/dev 帧上记录 M2 规划焦距假设（`ESTIMATED/ASSUMED` + 候选范围 + 不确定度），写入测试集/协议文档（§2.1；`RENDER-FIDELITY-TESTSET.json` `planning_focal_assumption`，2026-12-18）；
3. [x] 文档显式记录 Arbitrary Scene Units 限制（`unit = arbitrary`，无米制声明）；
4. [x] 记录 f_020 excluded、f_026 mask-limited、f_021 v8 的状态与处理规则；
5. [x] 固定相机/色彩/渲染/评价协议（§5）并经用户确认；
6. [x] LPIPS 工具已安装并运行（2026-12-17：lpips 0.1.4 + torchvision 0.20.1，full/static 阈值已冻结；dynamic 阈值仍待 M2/M3 动态基线）。

以上全部满足 → G-001 **M1 COMPLETE（2026-12-18）**，M2 READY；M2–M5 尚未开始。

## 7. M2–M5 分步计划（M1 收口后才启动）

| 阶段 | 内容 | 出口条件（草案） |
|---|---|---|
| **M2 静态场景** | 基于 build 帧构建静态房间场景（背景板/几何/材质/相机），在 dev 帧上校准规划焦距假设 | 冻结配置后 held-out 一次评价；full/static PSNR/SSIM 达冻结阈值；视觉检查通过 |
| **M3 动态主体** | 加入猫与手/人的动态主体表示与驱动（与静态背景分离） | dynamic_subject 指标与遮罩质量单独报告；视觉与可编辑性验收 |
| **M4 可编辑运行时** | 场景/主体可编辑、可交互运行时（引擎/导出格式按 ADR-0007） | 编辑操作可复现；重载一致；运行时性能记录 |
| **M5 视觉一致性验收** | 源视角渲染保真、动态主体、运行时与可玩性分开验收 | 用户给出最终 PASS/PARTIAL/FAIL；不以自动指标代替用户验收 |

**纪律：** 每个阶段先冻结配置再评 held-out；GPU 作业串行；不因新术语重写架构；AIST++ / KITTI-360 / G-001 内容权利保持独立许可审查状态（`G-001-CONTENT-RIGHTS` 仍 BLOCKED_LICENSE）。

## 8. 下一步

1. [x] 用户完成 [HUMAN-ACCEPTANCE-PACKET.md](../../HUMAN-ACCEPTANCE-PACKET.md) §4 的确认（2026-12-18：5 项全部同意，`G-001-RUBRIC` = ACCEPTED）；
2. [x] 在 build/dev 帧上做一次规划焦距假设的记录（§2.1：FOV_x 55° 中点，`ESTIMATED/ASSUMED` + ±20° 不确定度，未触碰 held-out）；
3. [x] 更新 `RENDER-FIDELITY-TESTSET.json` 的协议备注（新增 `planning_focal_assumption` 与 `m1_closeout_confirmations`，记录修订说明；帧/遮罩/阈值未变）；
4. [x] **M2 静态场景（COMPLETE 2026-12-18）**：**M2-A 静态背景层**已完成并评价（2026-12-18：仅 build 帧构造规范静态纹理 + 最近单应；dev 6/6 阈值通过；held-out 单次评价静态 3/3 通过、full_frame PSNR 22.963 dB < 23 dB 差 0.037 dB；held-out 已消耗；记录见 `README.md` M2-A 与 `artifacts/m2/m2a_scene_summary.json`）；**M2-B 静态分件对象 manifest 已交付**（2026-12-18：10 个独立对象 + 代理几何/材质/provenance，`artifacts/m2/objects/scene_static.json`；dev 无损复现 M2-A，held-out 未重评）；
5. [~] **M3 动态主体（IN_PROGRESS）**：**M3-A** 三视图猫角色 2D 抠图 + 17 个 build 帧猫/手抠图 + 启发式状态轨 + dev 动态基线已交付（2026-12-18，`artifacts/m3/m3a_scene_summary.json`）；**DEC-019 RESOLVED**：dynamic_subject 阈值冻结为 PSNR ≥13.0 / SSIM ≥0.399 / LPIPS ≤0.305；**ADR-0014** 纹路真实性要求生效（审计：M2-B 10/10、M3-A 17/17 抠图精确；猫设定图 vs 视频真猫 ΔE76 15.76/7.19/7.26）；**M3-B 首增量已交付**（2026-12-18：2D 骨架 LBS 绑定 + 可触发 idle/walk/pet/roll 状态机 + 11 个 build 帧观测阴影 sprite，`artifacts/m3b/m3b_scene_summary.json`；dev 绑定渲染 7/9 阈值通过、2 项未过：static PSNR 27.78<30、dynamic LPIPS 0.349>0.305；held-out 未重评）；像素级状态检测/定位、3D rig、手绑定、3D 阴影与 **M4–M5 未开始**。
