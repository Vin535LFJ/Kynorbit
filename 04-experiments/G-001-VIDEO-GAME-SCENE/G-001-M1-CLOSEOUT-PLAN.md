# G-001 M1 收口计划（M1 Closeout Plan）

- **日期：** 2026-12-17
- **实验：** G-001（单视频/参考图 → 可编辑可玩场景）
- **任务：** TR-007（G-001 M1 收口与 M2–M5）
- **当前状态：** M1 **IN_PROGRESS**（未收口）；M2–M5 **未开始**；Render Fidelity Test Set 已冻结（BM-005）
- **人工确认：** [HUMAN-ACCEPTANCE-PACKET.md](../../HUMAN-ACCEPTANCE-PACKET.md) §4（`G-001-RUBRIC`，WAITING_USER）

> 本文件是 M1 收口的计划与证据索引，不代表 M1 已完成。M1 收口前不得声称进入完整 M2–M5 实施阶段。

## 1. M1 已完成与未完成

| 项 | 状态 | 证据 |
|---|---|---|
| 背景板配准、房间语义分割、30 帧猫/人手掩码、相机地平线/消失点/滚转证据、深度不确定性代理、30 帧静态背景时序一致性 | 完成（step 2） | [m1_scene_parsing.json](artifacts/m1/m1_scene_parsing.json)、[masks/](artifacts/m1/masks/) |
| Render Fidelity Test Set 冻结（361 帧枚举、30 个 2fps 采样帧、遮罩哈希、pilot 阈值） | 完成（BM-005） | [RENDER-FIDELITY-TESTSET.json](RENDER-FIDELITY-TESTSET.json)、[testset_pilot.json](artifacts/m1/testset_pilot.json) |
| 相机焦距 | **未确定**（仅候选范围，非标定） | [planes_and_focal.json](artifacts/m1/planes_and_focal.json)、[camera_estimate_v2.json](artifacts/m1/camera/camera_estimate_v2.json)、[focal_coupling.json](artifacts/m1/camera/focal_coupling.json) |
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

**M1 收口采用的规则（待用户确认，见验收包 §4.4）：**

1. M2 规划用焦距只允许在 **build / development 帧**上选定，标注 `ESTIMATED/ASSUMED`，并附带候选范围（FOV_x 35°–75°）与不确定度说明；
2. 不得在 held-out 帧上反复拟合或调参；held-out 仅在配置冻结后评一次；
3. 若后续能获得可信的相机/镜头元数据或标定物，再升级为标定焦距并记录新证据，不追溯修改已冻结的测试集划分。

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

M1 可以标记完成（进入 M2 准备）的最低条件：

1. [ ] 用户确认测试集划分、guard band 与冻结阈值（`G-001-RUBRIC`）；
2. [ ] 在 build/dev 帧上记录 M2 规划焦距假设（`ESTIMATED/ASSUMED` + 候选范围 + 不确定度），写入测试集/协议文档；
3. [ ] 文档显式记录 Arbitrary Scene Units 限制（`unit = arbitrary`，无米制声明）；
4. [ ] 记录 f_020 excluded、f_026 mask-limited、f_021 v8 的状态与处理规则；
5. [ ] 固定相机/色彩/渲染/评价协议（§5）并经用户确认；
6. [x] LPIPS 工具已安装并运行（2026-12-17：lpips 0.1.4 + torchvision 0.20.1，full/static 阈值已冻结；dynamic 阈值仍待 M2/M3 动态基线）。

以上完成前，G-001 保持 **M1 IN_PROGRESS**。

## 7. M2–M5 分步计划（M1 收口后才启动）

| 阶段 | 内容 | 出口条件（草案） |
|---|---|---|
| **M2 静态场景** | 基于 build 帧构建静态房间场景（背景板/几何/材质/相机），在 dev 帧上校准规划焦距假设 | 冻结配置后 held-out 一次评价；full/static PSNR/SSIM 达冻结阈值；视觉检查通过 |
| **M3 动态主体** | 加入猫与手/人的动态主体表示与驱动（与静态背景分离） | dynamic_subject 指标与遮罩质量单独报告；视觉与可编辑性验收 |
| **M4 可编辑运行时** | 场景/主体可编辑、可交互运行时（引擎/导出格式按 ADR-0007） | 编辑操作可复现；重载一致；运行时性能记录 |
| **M5 视觉一致性验收** | 源视角渲染保真、动态主体、运行时与可玩性分开验收 | 用户给出最终 PASS/PARTIAL/FAIL；不以自动指标代替用户验收 |

**纪律：** 每个阶段先冻结配置再评 held-out；GPU 作业串行；不因新术语重写架构；AIST++ / KITTI-360 / G-001 内容权利保持独立许可审查状态（`G-001-CONTENT-RIGHTS` 仍 BLOCKED_LICENSE）。

## 8. 下一步

1. 用户完成 [HUMAN-ACCEPTANCE-PACKET.md](../../HUMAN-ACCEPTANCE-PACKET.md) §4 的确认；
2. 在 build/dev 帧上做一次规划焦距假设的记录（只产出一个 `ESTIMATED/ASSUMED` 值 + 不确定度，不触碰 held-out）；
3. 更新 `RENDER-FIDELITY-TESTSET.json` 的协议备注（如有变化需记录修订）；
4. M1 收口后再开启 M2 静态场景任务。
