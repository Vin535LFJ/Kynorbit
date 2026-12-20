# G-001 验收标准

## 0. 验收原则

G-001 必须同时满足：
1. 源参考视角/时间点的渲染外观与源视频/参考图高度一致。
2. 主要场景对象是真正可独立编辑的资产，而不是把整张图片伪装成 3D。
3. 场景可由代码加载、可运行、可漫游和可交互。
4. 动态主体的外观、身份和关键动作时间与源视频保持一致。
5. 对未知几何、推测和生成补全明确标注。

**源视角渲染一致性是硬门槛。** 不能用文件导出成功、脚本运行成功、单一图像指标或“看起来像 3D”替代。

## 1. 数据与许可

- [x] 用户授权视频和两张参考图公开上传到本仓库供 G-001 实验/专家讨论（2026-12-16）。
- [ ] 独立核验上游平台条款、源资产权利链、超出本仓库专家讨论范围的再分发权和商业使用权；上传授权不等于内容许可证。
- [x] 视频元数据、时长、帧率、编码和 SHA-256 已登记。
- [x] 抽帧与联系表已生成。
- [x] 背景板 bg_2k.png 与猫三视图 cat_2_2k.png 已登记和记录 SHA-256。
- [x] 模型 Depth Anything V2 Small 代码/权重来源和 Apache-2.0 许可记录在 M1 Manifest。
- [ ] 后续分割、图生 3D、纹理或动画模型的代码/权重/数据/输出许可逐项记录。（M1 第二步使用的 SegFormer-B4 ADE20K 与 SAM ViT-Base 已在 `artifacts/m1/m1_scene_parsing.json` 记录仓库、快照与模型卡许可；SegFormer 模型卡许可标注为 other，尚未独立核验；图生 3D、纹理与动画模型尚未使用。）

## 2. M1 场景解析、相机和尺度

- [x] 首轮 Depth Anything V2 Small 相对深度探针运行完成，输出和观察记录在 artifacts/m1/。
- [ ] 完成静态背景、动态猫和人手的分割/跟踪。（PARTIAL：2026-12-16 已对 30 张抽帧全部产出猫与人手/前臂掩码，27 帧的"变化区域未归属比例"≤7%；`f_020`/`f_021`/`f_026`（猫侧躺在地毯上、与地毯对比度低）为 32–35%，掩码不完整，属已知限制。掩码见 `artifacts/m1/masks/`，叠加预览见 `artifacts/m1/previews/`。）
- [ ] 完成墙、地板、踢脚线、地毯、家具等平面/实例解析。（PARTIAL：背景板语义分割已得到地毯 46.3%、墙 21.7%、地板 18.3%、抽屉柜 4.9%、沙发 2.9% 及针织毯/盆栽/篮筐/抱枕等类别；踢脚线未单独解析；三维平面拟合因单目深度仿射歧义不可靠，仅完成视差空间平面性检验。）
- [ ] 记录固定机位假设、FOV/内参来源、主点、图像裁切和相机坐标。（PARTIAL：固定机位、裁切关系、主点假设、横滚≈0.12°、偏航可忽略、地面消失点与地平线行均已记录；**焦距未标定**，f 与俯仰角仅通过地平线行耦合，候选表见 `artifacts/m1/camera/focal_coupling.json`；2026-12-18 已记录 M2 规划假设 `ESTIMATED/ASSUMED`：FOV_x 55°（候选 35°–75°，±20°），f≈1229 px @1280×720，俯仰≈17.76°，见 `RENDER-FIDELITY-TESTSET.json` `planning_focal_assumption`。）
- [ ] 建立至少一个可追溯的绝对尺度锚点，并记录尺寸来源、确认人和不确定性；若无法建立，则采用 arbitrary scene units 并禁止米制精度声明。（当前无可追溯锚点；`artifacts/m1/m1_scene_parsing.json` 已记录 `metric_scale.status = NOT_AVAILABLE`，在取得锚点前必须使用 arbitrary scene units。）
- [x] 记录每项估计的来源、不确定性、人工假设和推断/生成补全标签。（见 `artifacts/m1/m1_scene_parsing.json` 的 method / assumptions / limitations / not_done 字段；本轮未使用任何生成式补全。）
- [x] 明确 Depth Anything V2 当前输出不含校准逐像素置信度；如使用多尺度/翻转/模型间分歧，只能称为不确定性代理并记录计算方法。（已计算翻转 + 多尺度推理分歧 proxy：平均为参考视差范围的 0.85%，p95 为 2.6%，标记为 `UNCERTAINTY_PROXY_NOT_CALIBRATED_CONFIDENCE`。）
- [x] 以干净背景板为静态背景参考，分离猫/人手；对视频帧间静态背景深度做时序一致性检查。（背景板与帧的单应接近单位阵；静态区域深度经 scale+shift 对齐后残差约为范围的 1%；掩码完整性限制见上。）
- [x] 不直接融合各帧独立预测的相对深度；先进行静态背景对齐和尺度/漂移检查。（实测逐帧深度尺度在 30.1–39.9 之间漂移，约 33%，因此未对齐融合被证据禁止。）

## 3. M2/M3 场景和动态对象

**M2-A 进展（2026-12-18）：** 静态背景层（仅由 11 个 build 帧构造的规范静态纹理 + 最近单应相机对齐，image-based / view-dependent）已按冻结协议评价：dev 8 帧 6/6 阈值通过；held-out 8 帧单次评价（已消耗）静态背景 3/3 通过（PSNR 31.194 dB / SSIM 0.9689 / LPIPS 0.0555），full_frame SSIM 0.9384、LPIPS 0.1143 通过，full_frame PSNR 22.963 dB 低于 23 dB 阈值 0.037 dB（因不含猫/手动态主体与阴影）。M2-A 记录为 PARTIAL。**验收处置（2026-12-18，DEC-018 RESOLVED）**：用户采纳建议——M2-A 以静态背景阈值（dev 3/3、held-out 单次评价 static 3/3）+ 视觉检查验收（`HUMAN-ACCEPTANCE.json#G-001-M2A-GATE` = ACCEPTED）；full_frame PSNR 阈值移到 M3（加入动态主体与阴影后）判定；held-out 已消耗、阈值不变、不重评。

**M2-B 进展（2026-12-18）：** 静态分件对象 manifest（`artifacts/m2/objects/scene_static.json`，配置 `g001-m2b-objects-proxy-v1`）已交付：10 个独立对象（`wall_back`、`baseboard`、`floor_wood`、`rug`、`cabinet_wood`、`plant_basket`、`plant_foliage`、`sofa`、`cushion`、`blanket_knit`），对象掩码 1280×720 全覆盖（0 未归属像素）；每个对象有独立 `object_id`、`transform`、代理几何（plane_quad/box/cylinder）、view-dependent 纹理材质（仅 build 帧规范纹理）和 provenance（未观测部位标记 inferred）。合成 10 个对象纹理与 M2-A 规范纹理逐像素一致，dev 8 帧冻结协议复评与 M2-A dev 完全一致（max delta 0.0）；held-out 未重评。M2-B 为单视角 + 规划相机（ESTIMATED/ASSUMED，非标定）的代理几何，不是度量 3D 扫描；`plant_foliage`/`blanket_knit` 为 alpha 抠图 billboard 代理。以下动态对象与 M3–M5 条目均未完成，M2 仍 IN_PROGRESS。

**M3-A 进展（2026-12-18）：** 动态主体 2D 抠图资产、启发式状态轨与 dev 动态基线已交付（`artifacts/m3/m3a_scene_summary.json`，配置 `g001-m3a-dynamic-subject-v1`）：三视图猫角色抠图（SAM ViT-Base，`front_sitting`/`side_left_standing`/`back_standing`）、11 个 build 帧猫抠图 + 6 个手/前臂抠图（仅 build 帧像素）、30 采样帧启发式状态轨（idle 9 / walk 4 / pet 14 / roll 3）。dev 动态基线（8 帧，冻结协议；held-out 未重评）：主变体 silhouette-clipped dynamic_subject PSNR 13.499 / SSIM 0.4000 / LPIPS 0.3042（较背景板基线 PSNR +2.47 dB、LPIPS −0.107、SSIM −0.013）。**DEC-019 RESOLVED（2026-12-18）**：用户采纳提案，dynamic_subject 阈值冻结为 PSNR ≥13.0 / SSIM ≥0.399 / LPIPS ≤0.305（`HUMAN-ACCEPTANCE.json#G-001-DYNAMIC-THRESHOLDS` = ACCEPTED），M3-A dev 基线三项均通过。**纹理保真审计（ADR-0014）**：17/17 抠图逐像素精确；猫三视图设定图 vs 视频真猫平均色差 ΔE76 15.76 / 7.19 / 7.26（front/side/back），观测视角猫纹路以 build 帧真实视频像素为准。**M3-B 首增量（2026-12-18）：** 2D 骨架 cut-out 绑定（`artifacts/m3b/rig/character_rig.json`：front_sitting=f_001、side_standing=f_016，真实 build 帧像素纹理，11/13 关节、240/480 三角形、LBS top-2 权重；设定图仅作未见视角 fallback 标 reference_sheet_derived）+ 可触发状态机（`animation_clips.json` / `animation_state_machine.json`：idle 1.5 s、walk 0.5 s、pet 1.2 s、roll 1.0 s 一次性 roll-to-crouch clip（80°→10° + root_scale 1.0→1.32/0.82），与 M3-A 状态轨 6 个区间对齐；roll 姿态为推断）+ 11 个 build 帧观测阴影 sprite（`rig/shadow/`）。dev 绑定渲染（8 dev 帧，冻结协议，held-out 未重评）：full 25.321/0.9348/0.1021（3/3 过）、static 29.491/0.9648/0.0629（PSNR 未过）、dynamic 14.184/0.3930/0.2906（SSIM 未过）→ **7/9 阈值通过、2 项未过**。像素级状态检测/定位、3D rig、手绑定、3D 阴影（M3-B 后续）与 M4–M5 未开始。

**M3-T0 审计进展（2026-12-20）：** 361 帧使用审计与独立划分分析已完成，见 `G-001-M3-T0-SPLIT-AUDIT.md` 与 `artifacts/m3t0/frame_usage_audit.json`（脚本 `kynorbit-lab/scripts/g001_m3_t0_split_audit.py`，测试 `kynorbit-lab/tests/test_g001_m3_t0_audit.py`）。30 个采样帧全部已被使用（331 帧从未使用）；±6/±12/±24 帧保护带候选帧 1/0/0，无法形成 ≥8 帧 / ≥3 s 的独立 held-out 集；仅 30 个采样帧有掩码（新帧需 SAM/GPU，未运行）。DEC-023 推荐 Option B（新视频/独立序列 + 权利审查）；**M3-C/M3-D 在 DEC-023 决定并冻结新独立验证划分前只能报告 Dev 结果；TR-007 保持 `PARTIAL`；阈值/验收状态未改；`RENDER-FIDELITY-TESTSET.json` 未编辑、未冻结新划分。** 以下 M3 检查项状态不变。

- [x] 主要静态对象可分别识别并重建：地板、墙、地毯、木柜、绿植、沙发、抱枕、针织毯（2026-12-18 M2-B：10 个对象分件，含踢脚线；几何为规划相机 + 单应掩码的代理几何，非度量 3D 重建，未观测部位标记 inferred）。
- [x] 主要对象有独立 object_id、Transform、geometry、material 和 provenance（2026-12-18 M2-B：`scene_static.json` 10 个对象；`kynorbit-lab/tests/test_g001_m2_objects.py` 9 项测试通过）。
- [x] 橘白猫作为独立资产；人手从静态背景分离或作为独立动态对象（2026-12-18 M3-A：三视图猫角色 2D 抠图资产 `artifacts/m3/cat_character/`，11 个 build 帧猫抠图 + 6 个手/前臂抠图 `artifacts/m3/dynamic/build_sprites/`；均为 view-dependent 2D cut-out，rigged 3D 角色与动画未构建）。
- [x] 猫具备可触发动作状态（idle / walk / pet / roll）并与参考视频关键时间点对齐。（2026-12-18 M3-B：可触发状态机 + 关键帧 clip（idle 1.5 s / walk 0.5 s / pet 1.2 s / roll 1.0 s 一次性 roll-to-crouch），与 M3-A 启发式状态轨 6 个区间逐采样帧对齐；2D cut-out 绑定（非 3D rig）；roll 姿态为推断；状态由调用方触发、无像素级状态检测；dev 绑定渲染 7/9 阈值通过）
- [x] 未观测的背面和遮挡区域明确标记为 inferred / generated，不得伪装成实测几何。（M2-B 静态对象 `unobserved_parts` 标 inferred；M3-A `cat_character.json` 未见视角列为未观测；M3-B `character_rig.json` 标出未见视角 reference_sheet_derived 与 roll 推断姿态；阴影为 build 帧观测 alpha；M4 运行时资产须保持此标记）

## 4. 可编辑与可玩 Runtime

- [x] 输出 Scene Manifest / scene.json、Runtime 和资产（2026-12-18 M4-A：`runtime/scene.json` 含 10 静态对象 + 4 状态 flipbook + 相机预设 + provenance；`runtime/` 零构建 HTML/JS/CSS + 36 张真实像素资产）。
- [x] 浏览器可直接运行；不依赖 Unity / Unreal / Godot（2026-12-18：本机 Chrome headless `runtime/check.mjs` 18/18 PASS、0 错误；证据 `runtime/evidence/`）。
- [ ] 支持场景漫游和相机预设。（M4-A 进展：源视角/总览 2D 预设 + 滚轮缩放/空格平移；**真 3D 自由视角漫游未实现**，2D canvas compositor 非 Three.js/WebGL2）
- [x] 支持主要对象独立选择、移动、旋转、缩放和材质/颜色替换（2026-12-18 M4-A：10 静态对象 + cat 均可编辑；颜色覆盖按 ADR-0014 显式标 NON_REAL、原始真实纹理保留并可一键恢复；浏览器断言含只改选中对象与身份保持）。
- [ ] 支持猫行为触发、隐藏/替换和基本空间交互。（M4-A：idle/walk/pet/roll 触发 + 播放/暂停 + 隐藏已实现；**猫资产替换未实现**，仅为 2D flipbook 层级）
- [x] 编辑结果可保存、重新加载且对象身份不丢失（2026-12-18 M4-A：导出/导入编辑状态 JSON 含 `object_ids` 身份校验，localStorage 保存/读取；浏览器断言 reload identity OK、11 个可选对象 id 匹配）。
- [ ] 记录运行帧率、加载时间、内存/显存、分辨率和硬件。（M4-A：运行时 HUD 显示 FPS/帧时，画布 1280×720，浏览器证据截图含帧时；**加载时间、内存/显存与硬件信息尚未系统记录**）

## 5. M5 源视角渲染一致性（硬验收）

- [ ] 源视频固定相机的 FOV、姿态、画幅、裁切和输出分辨率已复现或经过用户确认。
- [ ] 对照渲染使用与源视频一致的宽高比和色彩处理；视频时间点必须对齐。
- [ ] 选定的测试帧覆盖静态背景、猫走动、被抚摸、翻身等关键状态。
- [ ] 对静态背景和动态主体分别比较；保存并排图、叠加图和差异图。
- [x] 按建模参考帧、开发调试帧、保留验证帧和动态关键帧冻结测试集；帧 ID / 时间戳和 SHA-256 记录在 RENDER-FIDELITY-TESTSET.json（2026-12-17，BM-005）。
- [x] 在 M2 正式建模前完成 test split 冻结；开发/调试帧不得混入 held-out 验证集（11 build / 8 dev / 8 held-out / 3 已知 mask 限制，±6 帧保护带校验 0 违规）。
- [x] PSNR / SSIM / LPIPS 阈值先通过 pilot 测试确定，再冻结；不能事后挑帧或降低。（2026-12-17 完成：PSNR/SSIM 阈值由纯背景板 pilot 在 8 个 dev 帧上冻结；LPIPS 0.1.4 + torchvision 0.20.1（AlexNet）已在 WSL GPU 上运行并冻结 full ≤ 0.143、static ≤ 0.073；dynamic 阈值待 M2/M3 动态基线。2026-12-18 用户确认测试集划分与阈值。）
- [ ] 主要构图、透视、对象轮廓、位置、比例、颜色、纹理、光照和动态主体形态无明显不一致。
- [ ] 模型纹路与真实参考一致（**ADR-0014 硬性要求**，2026-12-18 用户指示）：观测表面使用真实参考像素（木纹、地毯绒面、针织纹路、猫毛花纹、家具表面细节），禁止程序化/风格化/生成式替换；未观测区域只能标 inferred；纹理保真审计通过；M5 人工检查包含纹路一致性项。（进展：M2-B 10/10 对象、M3-A 17/17 抠图逐像素精确；猫设定图 vs 视频真猫 ΔE76 15.76/7.19/7.26，观测视角以视频像素为准；M3-B/M4 最终模型纹理未构建）
- [ ] 用户人工视觉验收 PASS；未 PASS 不得标记 ACCEPTED。

## 6. 新视角与真实性边界

- [ ] 侧视/移动相机时，主要对象仍具有合理三维形状和空间关系。
- [ ] 明确记录新视角质量与源视角一致性是不同验收维度。
- [ ] 视角相关贴图、投影纹理或背景板必须标注为 view-dependent / image-based layer。
- [ ] 若只有 2.5D 表示，明确标记为降级，不得宣称完整 3D。

- [x] 用户确认 M1 收口 5 项（2026-12-18，`09-dashboard/HUMAN-ACCEPTANCE.json#G-001-RUBRIC` = ACCEPTED）：① 冻结测试集划分 11 build / 8 dev / 8 held-out / 3 excluded 与 ±6 帧 guard band；② M2 规划焦距只在 build/dev 帧拟合、标 `ESTIMATED/ASSUMED` 并带候选范围与不确定度；③ 继续 Arbitrary Scene Units（不作米制声明）；④ f_020 保持 excluded、f_026 列为已知受限帧；⑤ M1 收口后按 静态场景 → 动态主体 → 可编辑运行时 → 视觉一致性 进入 M2–M5。**M1 COMPLETE（2026-12-18），M2–M5 未开始；最终 M5 视觉验收仍 PENDING。**

## 7. 结论

状态分别记录 Lifecycle、Runtime、Quality、Performance、Reproducibility、Automated Visual Review、Human Acceptance 和 Technical Decision。

最终由用户视觉验收给出 PASS / PARTIAL / FAIL；AI 不得自行为 Human Acceptance 写入 ACCEPTED。

**当前记录（2026-12-18）：** Lifecycle = IN_PROGRESS（M1 COMPLETE，M2 READY，M2–M5 未开始）；Runtime / Performance = NOT_RUN；Quality / Reproducibility = PARTIAL（M1 证据）；Automated Visual Review = PARTIAL；M1 收口确认 = ACCEPTED（5 项）；最终视觉验收 = PENDING。
