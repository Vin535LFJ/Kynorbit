# G-001 — 单视频/参考图到可编辑可玩场景

- **状态：** M3_IN_PROGRESS（M4-A 运行时首增量已交付；M1/M2 COMPLETE；**M3-A** 动态主体 2D 抠图资产、启发式状态轨与 dev 动态基线已交付，dynamic_subject 阈值已冻结（PSNR ≥13.0 / SSIM ≥0.399 / LPIPS ≤0.305，DEC-019）；**M3-B 首增量已交付**：2D 骨架 LBS 绑定（真实 build 帧纹理）+ 可触发 idle/walk/pet/roll 状态机 + 观测阴影层；dev 绑定渲染 7/9 阈值通过、2 项未过（static PSNR 29.49<30、dynamic SSIM 0.393<0.399），held-out 未重评；**M4 IN_PROGRESS**：M4-A 代码原生运行时首增量已交付（`runtime/scene.json` + 零构建浏览器运行时 + 18/18 浏览器断言；2D canvas compositor，非 Three.js/WebGL2 3D runtime）；M4 后续/M5 未开始）
- **能力映射：** A Create / B Reconstruct / D AI Visual Generation / E Experience
- **协调项目：** KYN-LAB
- **目标项目（暂定）：** KYN-RECON；当前协调项目 KYN-LAB；最终项目归属在 P3 根据职责边界和复用情况决定
- **数据集 ID：** DS-MGTV-CAT-VIDEO
- **创建日期：** 2026-12-16

## 1. 研究问题

给定一段由生成模型产出的单目视频、单张参考图片或视频加匹配参考图片，能否得到一个可由代码直接加载、具有可编辑对象、可以运行和游玩的三维场景，并且在源参考视角/时间点渲染时与源视频/参考图保持高度一致？

本实验是 A、B、D、E 的跨领域验证，不替代原有 R-001、H-001、D-001、C-001。

## 2. 输入与已有证据

### 视频
- 路径：artifacts/raw/scene_2082695772019712.mp4
- 1280×720，24 fps，15.041667 s，361 frames，H.264 + AAC。
- SHA-256：9ffd46af0beea11005f58da35b521ad15f50d93856ff2758f431e06ba1a01d03。
- 内容：固定机位客厅，木地板、白色地毯、米色墙和踢脚线、左侧木柜/绿植、右侧沙发/抱枕/针织毯、橘白小猫及伸入画面的人手；猫有走动、被抚摸和翻身动作。
- 视频是 AIGC 内容。固定机位且没有相机视差；视频帧不应被当作真实多视角观测。

### 参考图
- artifacts/raw/reference/bg_2k.png：2731×1536，干净客厅背景板；SHA-256 daf83a35db032fc0adbbe3bb099dd20a87441d23cce6fa70663c995878be0f06。
- artifacts/raw/reference/cat_2_2k.png：2944×1472，橘白小猫三视图；SHA-256 5597db360b4d8c70ce46fab586efd34da8c30bac666fa4dcbbd4fb2893b6031a。
- 两张参考图的角色及用途见 artifacts/raw/reference/reference_images.json。

### 上传授权与权利状态
- 用户在 2026-12-16 授权将所提供视频和参考图公开上传到本仓库，用于 G-001 实验和专家讨论。
- 这项授权只记录上传/讨论权限，不等于上游平台许可、作者权利链、广泛再分发权或商业使用许可。
- 数据集登记中的权利核验状态为 RIGHTS_NOT_INDEPENDENTLY_VERIFIED；在取得独立权利依据前，不得商业使用或扩大再分发范围。

### 抽帧与 M1
- 视频 2 fps 抽帧 30 张，联系表为 artifacts/previews/contact_sheet.jpg。
- Depth Anything V2 Small（Transformers 版）快照 5426e4f0f36572d16453bbda7a8389317b1bef99，Apache-2.0，约 94.6 MB。
- M1 已对背景板和视频首帧运行首轮单目深度探针；结果见 artifacts/m1/。
- 输出是相对逆深度，不是米制深度；墙/地面总体布局合理，但地毯与地板深度相近，需要分割/颜色/纹理线索区分。
- 当前探针没有经过校准的逐像素置信度输出；M1 第二步已计算"翻转 + 多尺度推理分歧"不确定性代理（scale+shift 对齐后，均值 0.85%、p95 2.6% 占参考视差范围），标记为 **proxy，不是 calibrated confidence**，不能从伪彩深度图推断校准置信度。
- 单目相对深度不能直接转换为准确三维坐标；当前尚无已确认的绝对尺度锚点。若后续没有可追溯的真实尺寸来源，场景必须使用 arbitrary scene units，不得宣称米制精度。
- 原始深度 NPY 位于本机 handoff，不在 Git 中；Git 内保存可查看的对照预览和 JSON 记录。

## 3. 输入模式

同一实验内区分，不立即增加新实验 ID：
- V：Video-only，评估只用视频的能力。
- I：Reference-image-only，评估单张参考图的场景构建能力；未观测面只能推测。
- VR：Video + matched reference images，当前优先路线。

当前只推进 VR，因为已有视频、干净背景板和猫三视图。V-only 与 I-only 保留为后续对照子实验，不是当前交付的阻塞条件。

## 4. 关键技术判断

- 固定机位、单目、无相机运动意味着视频没有视差。R-001 的 SfM/MVS 路线不能直接对这段视频恢复可靠几何。
- AIGC 视频的帧间毛发、织物和手部细节可能存在生成漂移；不能把视频帧当作严格多视角照片。
- 采用混合路线：单目深度先验 + 分割/场景解析 + 相机/FOV/尺度锚点 + 程序化/资产化对象重建 + 可选生成式补全。
- 对原始视角追求高保真；对未观测背面和自由视角必须标注推测/补全，不声称恢复了未知真实几何。

## 5. 交付目标

代码原生、无需 Unity / Unreal / Godot 依赖的可运行场景：
- scene.json / Scene Manifest：对象树、对象 ID、变换、尺寸、材质、碰撞体、交互参数、相机预设、来源标签。
- runtime/：轻量 WebGL / JavaScript Runtime；浏览器直接运行。
- assets/：独立 Mesh/贴图/角色等资产，优先 GLB/glTF，并保留必要原生文件。
- 支持场景漫游、相机预设、对象选择和基本碰撞/空间约束。
- 支持主要对象独立移动、旋转、缩放、材质/颜色替换。
- 猫具备 idle / walk / 被抚摸 / 翻身等基本状态，可触发、可隐藏或替换。
- 编辑后可保存并重新加载。

## 6. 分阶段路线

### M1 — 场景解析与相机/尺度
视频抽帧 → 单目深度 → 实例分割 → 平面检测/拟合 → 相机 FOV/内参假设 → 尺度锚点。
记录观测、模型预测、推断、人工假设和生成补全的来源。

- 以干净背景板作为静态背景的首要参考；先解析墙/地面/家具等静态部分，再把猫和人手作为独立动态对象分割与跟踪。
- Depth Anything V2 Small 当前只提供相对深度。本轮不确定性尚未评估；后续可通过多尺度/翻转重复推理或模型间分歧构造不确定性代理，但必须标记为 proxy，不得称为校准置信度。
- 对视频帧逐帧推理的相对深度，不能未经背景配准、尺度处理和时序检查就融合成一个统一 3D 世界。先使用静态背景区域检查帧间深度排序/尺度漂移，再单独处理动态主体。
- 相机 FOV、焦距、主点、裁切和姿态目前均是待估计项，不是已知标定。绝对尺度必须来自用户确认的可追溯尺寸；若无可信锚点，明确使用 arbitrary units。

当前首轮深度探针完成；**M1 场景解析第二步已完成**（2026-12-16，本机 WSL2/GPU 运行），结果与限制记录在 `artifacts/m1/m1_scene_parsing.json`：

- **背景板配准**：干净背景板与视频帧的 SIFT+RANSAC 单应接近单位阵（6 帧内点率 0.91–0.94，静态区域残差约 1–2 灰度级），可作为静态背景参考。
- **静态语义分割**（SegFormer-B4 ADE20K）：地毯 46.3%、墙 21.7%、地板 18.3%、抽屉柜 4.9%、沙发 2.9%，另有针织毯、盆栽、篮筐、抱枕等；预览见 `artifacts/m1/segmentation/plate_semantic_preview.jpg`。
- **实例掩码**（SAM ViT-Base 自动掩码 + 点提示 + SegFormer person 邻接恢复）：30 张抽帧全部产出猫与人手/前臂掩码；27 帧的"变化区域未归属比例"≤7%，`f_020`/`f_021`/`f_026`（猫侧躺在地毯上、与地毯对比度低）为 32–35%，属已知限制。掩码在 `artifacts/m1/masks/`，叠加预览在 `artifacts/m1/previews/`。
- **相机**：地面消失点与地平线行已约束，横滚实测 0.12°（踢脚线即墙/地板掩码边界拟合，435 列，残差 RMS 0.9 px）、偏航可忽略；**焦距未确定**——后墙近似正对相机，墙方向的消失点在无穷远，竖直消失点不可用（仅 26 条较短的近竖直线段），因此 f 与俯仰角只通过地平线行耦合，记录为候选表（`artifacts/m1/camera/focal_coupling.json`）；基于深度的"地面-墙正交求 f"因单目深度的仿射歧义不稳定，不采用。
- **深度不确定性代理**（翻转 + 多尺度推理分歧，scale+shift 对齐后）：平均为参考视差范围的 0.85%，p95 为 2.6%；**这是 proxy，不是校准置信度**。
- **静态背景时序一致性**：逐帧深度尺度在 30.1–39.9 之间漂移（约 33%），因此**不得直接融合各帧相对深度**；对齐后静态区域残差约为范围的 1%。静态区域外观残差在猫/人手占画面较大时从约 3.4 升到 7.2（LAB L），符合软阴影与 AIGC 外观漂移，而不是相机运动。
- **平面分析**：在视差空间做仿射拟合检验平面性（地板/地毯残差约为范围的 1.2%，墙约 4.2%）；三维平面拟合不可靠，未采用。
- **尺度**：仍无可追溯的绝对尺度锚点，当前接受 **Arbitrary Scene Units** 作为实验明确限制，不得宣称米制精度。
- **M1 状态（2026-12-18 更新）**：**M1 COMPLETE，M2 READY**（M2–M5 尚未开始）。用户已确认 5 项收口条件（测试集划分/guard band/阈值、焦距规划规则、Arbitrary Scene Units、f_020 excluded / f_026 mask-limited、M2–M5 顺序）；M2 规划焦距假设已记录为 `ESTIMATED/ASSUMED`（FOV_x = 55°，候选范围 35°–75°，不确定度 ±20°；f ≈ 1229 px @1280×720；俯仰 ≈ 17.76°；非标定，未用 held-out 帧），写入 `RENDER-FIDELITY-TESTSET.json` 的 `planning_focal_assumption` 与 `G-001-M1-CLOSEOUT-PLAN.md` §2.1。原始逐帧深度约 33% 尺度漂移，未对齐前仍禁止直接融合。

下一步：**M3 动态主体**（M3-A 2D 抠图资产/状态轨/dev 基线已交付；M3-B 2D 骨架 LBS 绑定 + 可触发 idle/walk/pet/roll 状态机 + 观测阴影已交付，dev 7/9 阈值通过、2 项未过；剩余：像素级状态检测/定位、3D rig、手绑定、3D 阴影；M4–M5 未开始）。

**BM-005 测试集冻结（2026-12-17）**：`RENDER-FIDELITY-TESTSET.json` 已冻结（`status = FROZEN`）：
- 361 帧视频全部枚举为 `frame_001`–`frame_361`（`frame_index0 = NNN-1`，`timestamp_s = index0/24`）；现有 30 张 2fps 抽帧 `f_k` 对应 0-based 帧号 `5 + 12*(k-1)`（经 PSNR 峰值匹配验证）。
- 30 个带 mask 的采样帧划分：11 build / 8 development / 8 held-out / 3 已知 mask 限制帧（`f_020`/`f_021`/`f_026`，不参与评分）；held-out 帧 ±6 帧保护带内无 build/dev 帧（程序校验 0 违规）。
- 相机：固定机位假设；焦距 **NOT_CALIBRATED**（2026-12-18 记录 M2 规划假设 `ESTIMATED/ASSUMED`：FOV_x 55°，候选范围 35°–75°，±20°）；主点假定图像中心；无裁切，1280×720；尺度为 **Arbitrary Scene Units**。
- 色彩：源 yuv420p / bt709 / iec61966-2-1，ffmpeg 逐帧解码为 rgb24 PNG，无 tone mapping；比较空间 8-bit sRGB。
- Pilot（`artifacts/m1/testset_pilot.json`，8 个 development 帧，纯背景板基线）：全帧 PSNR 23.23 dB / SSIM 0.895 / LPIPS 0.1429；静态背景 29.05 dB / 0.922 / LPIPS 0.0834；动态主体 11.05 dB / 0.409 / LPIPS 0.4331。冻结阈值：全帧 PSNR ≥ 23 dB、SSIM ≥ 0.895、LPIPS ≤ 0.143；静态背景 PSNR ≥ 30 dB、SSIM ≥ 0.932、LPIPS ≤ 0.073；动态主体暂无阈值（待 M2/M3 动态基线 pilot；2026-12-18 M3-A 已在 dev 帧给出动态基线并提出 PSNR ≥13.0 / SSIM ≥0.399 / LPIPS ≤0.305 的提案，状态 PROPOSED 未冻结，见 DEC-019）。LPIPS 于 2026-12-17 安装 `lpips 0.1.4` + `torchvision 0.20.1`（AlexNet）后运行并冻结阈值（full=整帧；static=动态像素涂黑后整帧；dynamic=猫/手掩码包围盒裁剪）。
- 掩码：f_021 采用改进版 `artifacts/m1/masks_v8/`（仍未归属 25.9%，继续排除出评分）；f_020/f_026 的改进候选被拒，保持已知限制。

### M2-A 静态背景层（2026-12-18，已评价；gate ACCEPTED per DEC-018）

脚本 `kynorbit-lab/scripts/g001_m2_static_scene.py`（WSL `dl_gpu`，NumPy/Pillow/OpenCV/torch/lpips），配置 `g001-m2a-static-bg-mean-nearest-v1`：

- **构造（仅 build 帧，11 帧）**：每帧用最近已配准单应逆变换到 1280×720 规范空间，按 `cat|hand` 掩码排除动态像素后取逐像素均值，得到规范静态背景纹理；在全部 build 帧都处于动态的 13,372 px（1.45%）回退到干净背景板 `bg_2k.png`。**未使用任何 dev/held-out 像素**；配置在 held-out 评价前冻结（纹理 uint8 RGB SHA-256 `d0b8e79e…`）。
- **渲染规则**：规范纹理按最近已配准单应变换到目标帧；无模糊、无颜色变换、无逐帧拟合。相机沿用 M1 规划假设（FOV_x 55°，f≈1229 px，主点 (640,360)）；图层性质为 **image-based / view-dependent background layer**，不是度量 3D Mesh。
- **结果（冻结协议，PSNR / SSIM / LPIPS）**：

| 划分 | 区域 | PSNR (dB) | SSIM | LPIPS | 冻结阈值 | 判定 |
|---|---|---:|---:|---:|---|---|
| dev（8 帧，可调参） | full_frame | 23.568 | 0.9409 | 0.1127 | ≥23 / ≥0.895 / ≤0.143 | 3/3 通过 |
| dev | static_background | 31.774 | 0.9701 | 0.0561 | ≥30 / ≥0.932 / ≤0.073 | 3/3 通过 |
| dev | dynamic_subject | 11.031 | 0.4129 | 0.4115 | 无阈值 | — |
| **held-out（8 帧，单次评价，已消耗）** | full_frame | **22.963** | 0.9384 | 0.1143 | ≥23 / ≥0.895 / ≤0.143 | **PSNR 未过（差 0.037 dB）**，SSIM/LPIPS 过 |
| **held-out** | static_background | 31.194 | 0.9689 | 0.0555 | ≥30 / ≥0.932 / ≤0.073 | **3/3 通过** |
| **held-out** | dynamic_subject | 10.520 | 0.3971 | 0.4335 | 无阈值 | — |

- **结论与限制**：静态背景三项阈值在 dev 与 held-out 均通过（相对背景板基线 static PSNR 29.05 → 31.19，LPIPS 0.0834 → 0.0555）；full_frame PSNR 差 0.037 dB 的原因是 M2-A **不含动态主体（猫/手）及其投影阴影**（动态区 PSNR 10.52 dB，误差热图集中在猫/手与软阴影上）。**held-out 单次评价已消耗**：按纪律不降低阈值、不用调参后的配置重评 held-out；需要协议决定 full_frame PSNR 阈值是否应在 M3（加入动态主体后）判定。M2-B 分件对象（地板/墙/地毯/柜/绿植/沙发/抱枕/针织毯的独立 `object_id`、几何、材质、provenance）尚未开始，故 **M2 仍为 IN_PROGRESS**，M2-A 记录为 PARTIAL。
- 证据：`artifacts/m2/m2a_scene_summary.json`、`m2a_dev_results.json`、`m2a_heldout_results.json`、`static_background_canonical.png`、`previews/`（source | render | overlay | error 热图）；`RENDER-FIDELITY-TESTSET.json` 的 `m2_evaluations.m2a_static_background_layer`。AI 侧目视：静态墙/地板/地毯/家具对齐且颜色一致，误差集中在猫/手与阴影；不替代用户视觉验收。
- **验收处置（2026-12-18，DEC-018 RESOLVED）**：用户采纳建议——M2-A 以静态背景阈值（dev 3/3、held-out 单次评价 static 3/3）+ 视觉检查验收（`HUMAN-ACCEPTANCE.json#G-001-M2A-GATE` = ACCEPTED）；full_frame PSNR 阈值不在纯静态层判定，移到 M3（加入猫/手动态主体与阴影后）；held-out 已消耗、阈值不变、不重评。

### M2-B 静态分件对象场景（2026-12-18，manifest 已交付；纹理审计 10/10 精确）

脚本 `kynorbit-lab/scripts/g001_m2_objects.py`（WSL `dl_gpu`，NumPy/Pillow/OpenCV/SegFormer-B4/torch/lpips），配置 `g001-m2b-objects-proxy-v1`，输出 `artifacts/m2/objects/`：

- **对象分解（10 个独立对象，`object_id_map.png` 1280×720 全覆盖，0 未归属像素）**：`wall_back`（17.92%）、`baseboard`（3.74%）、`floor_wood`（18.34%）、`rug`（46.23%）、`cabinet_wood`（4.93%）、`plant_basket`（1.70%）、`plant_foliage`（0.89%）、`sofa`（4.02%）、`cushion`（0.83%）、`blanket_knit`（1.41%）。掩码来源：SegFormer-B4 ADE20K 对 M2-A 规范静态纹理（仅 build 帧）分割（class map 缓存为 `canonical_class_map.png`）；踢脚线由 wall 类内亮度阶跃规则切出（上/下边界鲁棒拟合，808 列，RMS 0.63 / 0.52 px）。
- **3D 代理几何（Arbitrary Scene Units：相机高度 = 1.0；非标定、非度量）**：相机沿用规划假设（FOV_x 55°、f=1229.4 px、主点 (640,360)、俯仰 17.76°、滚转 0.12° 未应用）。墙 Z=4.74（由踢脚线下边界的地面交点求得），墙高 0–2.0（1.0 以上为推断），X 半宽 2.4675；地板 Y=0；地毯薄板 X[-1.154,1.207] Z[1.628,4.098]、厚 0.012（推断）；踢脚线高 0.1627；柜子盒 X[-2.30,-1.62] Y[0,1.05] Z[3.59,4.74]（左侧/顶部被画幅裁切，推断延伸）；花篮圆柱中心 (-1.53,4.37) 半径 0.19 高 0.50；绿植为 Z=4.30 的 alpha 抠图 billboard（X[-1.65,-1.09] Y[0.48,1.05]）；沙发盒 X[1.10,2.15] Y[0,1.05] Z[3.00,3.80]（右侧/顶部被裁切，推断延伸）；抱枕盒 X[1.45,1.85] Y[0.64,1.02] Z[3.20,3.55]；针织毯为 Z=2.98 的 alpha 抠图 billboard（X[1.30,1.61] Y[0.14,0.68]）。每个对象含独立 `object_id`、`transform`（position/rotation/scale，局部原点在 pivot）、`geometry`（plane_quad/box/cylinder 顶点+面）、`material`（view-dependent 纹理裁切 `objects/<id>_texture.png`、crop bbox、alpha 规则、median/mean RGB）、`provenance`（掩码来源、像素数、geometry_source、`geometry_status = proxy_from_planning_camera_model_not_metric_3d_scan`、`unobserved_parts` 列表、`unobserved_marking = inferred`）。manifest 见 `scene_static.json`。
- **观测 vs 推断**：观测 = 规范视角掩码 + view-dependent 纹理；推断 = 每个对象 `unobserved_parts` 列出的面/部位（被画幅裁切的顶/侧、背面、被遮挡区域、厚度等）。`plant_foliage`、`blanket_knit` 明确为 alpha 抠图 billboard 代理，不冒充真实 3D 枝叶/布料几何；柜子/沙发/抱枕/花篮/地毯为盒/圆柱代理，不是扫描几何。
- **无损性 + dev 复现校验**：按 `object_id_map` 合成 10 个对象纹理与 M2-A 规范纹理**逐像素一致**（max abs diff = 0）；分层对象渲染在 8 个 dev 帧上按冻结协议复评，结果与 M2-A dev **完全一致**（full 23.568 / 0.9409 / 0.1127；static 31.774 / 0.9701 / 0.0561；dynamic 11.031 / 0.4129 / 0.4115；max delta 0.0）。**held-out 未重评**（M2-A 单次评价已消耗，DEC-018 仍 OPEN）。
- **预览**：`artifacts/m2/objects/previews/m2b_source_view_proxy_overlay.jpg`（规范视角 + 代理几何线框 + 对象标签）、`m2b_novel_view_proxy.jpg`（移动相机平涂代理几何，仅 3D 布局 sanity check，不是保真度或验收结果）。
- **纹理保真审计（ADR-0014，2026-12-18 用户硬性要求）**：10/10 个静态对象的观测纹理与 build 帧规范静态纹理逐像素精确相等（max abs diff = 0、PSNR = ∞）；未观测面使用 inferred 中位色填充、不计入真实纹路；审计 `artifacts/m2/objects/texture_fidelity_audit.json`。
- **结论与限制**：M2-B 交付的是可编辑的静态分件场景 manifest 与代理几何/材质/来源，不是度量 3D 重建；M2 于 2026-12-18 COMPLETE（DEC-018 处置：静态背景阈值 + 视觉检查验收，full_frame PSNR 判定移至 M3）；M3 IN_PROGRESS（M3-B 首增量已交付；M4-A 运行时首增量已交付；M4 后续/M5 未开始，最终视觉验收 PENDING）。测试：`kynorbit-lab/tests/test_g001_m2_objects.py`（9 项）。

### M2 — 静态房间分件重建
墙、地板、踢脚线、地毯等结构面；柜子、绿植、沙发、抱枕和针织毯等独立对象。
可使用程序化几何、AI 3D 生成和 Blender 自动处理。每个对象有独立 ID、变换、材质和来源。

### M3-A 动态主体资产与动态基线（2026-12-18；M3 仍 IN_PROGRESS）

脚本 `kynorbit-lab/scripts/g001_m3_dynamic_subject.py`（WSL `dl_gpu`：NumPy/Pillow/OpenCV/torch/transformers/lpips），配置 `g001-m3a-dynamic-subject-v1`，输出 `artifacts/m3/`：

- **猫角色资产（`cat_character/`）**：对用户提供的三视图参考 `cat_2_2k.png`（2944×1472）用 SAM ViT-Base（`facebook/sam-vit-base`，Apache-2.0，snapshot `70c1a07f…`）逐视角 box+point 提示分割 → 3 个 RGBA 视角抠图 `front_sitting.png`（530×1029，SAM IoU 1.009）、`side_left_standing.png`（1063×1027，0.991）、`back_standing.png`（500×1021，0.993），记录 bbox、地面线 y、prompt 与 IoU。表示形式明确为 **三视图 2D cut-out（view-dependent billboards），不是 3D rigged mesh**；视角标签为推断；未见视角（3/4 视角、右侧等）列为未观测；无度量尺寸。预览 `cat_character/preview_cat_character_views.jpg`。
- **build 帧动态抠图（`dynamic/build_sprites/`，仅 11 个 build 帧）**：猫 11 个、手/前臂 6 个（f_007 / f_009 / f_011 / f_012 / f_015 / f_016）RGBA 抠图，使用冻结 M1 实例掩码（剔除 < max(200 px, 最大连通域 0.5%) 的碎块，保留真实分离部位如 f_011 的 5,058 px、f_014 的 12,137 px）；逐条记录 crop bbox、清理前后像素、质心、时间戳、provenance（`dynamic/dynamic_manifest.json`）。不含 dev/held-out 像素；不含投影阴影；硬 alpha。
- **启发式状态轨（`dynamic/state_track.json`，30 个采样帧）**：仅由掩码特征（手-猫 bbox 间距 ≤40 px → `pet`；宽矮轮廓 aspect ≥1.45 且 (高 ≤320 px 或面积 ≥36000 px) → `roll`；紧凑直立 aspect ≤0.78 且面积 ≤30000 px → `idle`；质心位移 ≥12 px → `walk`）得到，状态计数 idle 9 / walk 4 / pet 14 / roll 3；区间：idle 0.21–1.71 s → walk 2.21–3.21 s → pet 3.71–10.21 s → roll 10.71–11.71 s → walk 12.21 s → idle 12.71–14.71 s。**标签是启发式、非人工真值**（f_004 手入画但掩码为空 → 落为 idle；f_020/f_021/f_026 mask-limited 低置信）。核对图 `previews/m3a_state_track_sheet.jpg`。
- **dev 动态基线（`dynamic_baseline/m3a_dev_results.json`，冻结协议，8 个 dev 帧；held-out 未重评）**：M2-A 静态渲染 + 最近 build 帧猫/手抠图按 dev 掩码 bbox 粘贴。两个变体：
  - 主变体 `silhouette_clipped_paste`（供体 RGB 重采样到 dev bbox，alpha = dev 冻结掩码轮廓；oracle 轮廓/位置，仅 build 帧外观）：full **25.352 / 0.9408 / 0.0986**（较 M2-A dev +1.78 dB / −0.0001 / −0.0141）；static **31.774 / 0.9700 / 0.0561**（PSNR 不变）；dynamic **13.499 / 0.4000 / 0.3042**（PSNR **+2.47 dB**、LPIPS **−0.107**；SSIM −0.013，因姿态不匹配略低于背景板基线）。
  - 保守变体 `bbox_paste`（供体自身轮廓 alpha，无轮廓 oracle）：full 22.835 / 0.9198 / 0.1268；static 25.046 / 0.9477 / 0.0850（供体轮廓溢出 dev 动态区导致静态区被覆盖）；dynamic 13.386 / 0.3964 / 0.4160。
  - **阈值已冻结（2026-12-18，DEC-019 RESOLVED）**：用户采纳提案——dynamic_subject 阈值冻结为 PSNR ≥ 13.0 dB、SSIM ≥ 0.399、LPIPS ≤ 0.305（写入 `RENDER-FIDELITY-TESTSET.json#metrics.thresholds.dynamic_subject`，`HUMAN-ACCEPTANCE.json#G-001-DYNAMIC-THRESHOLDS` = ACCEPTED）；M3-A dev 基线三项均通过（13.499 ≥ 13.0、0.4000 ≥ 0.399、0.3042 ≤ 0.305）。SSIM 阈值略低于背景板基线 0.4129，但组合阈值仍要求同时超过背景板基线的 PSNR 与 LPIPS。
- **纹理保真审计（ADR-0014）**：17/17 个 build 帧抠图与源帧逐像素精确；猫三视图设定图 vs 视频真猫（build 帧猫像素池）平均色差 ΔE76 = front_sitting 15.76 / side_left_standing 7.19 / back_standing 7.26，RGB 直方图交集 0.514 / 0.700 / 0.646（仅颜色级审计，不是纹路级）；按 ADR-0014，**观测视角的猫纹路必须以 build 帧真实视频像素为准**，设定图仅用于未见视角/形状参考并标 `reference_sheet_derived`；审计 `artifacts/m3/texture_fidelity_audit.json`，对比图 `artifacts/m3/cat_character/preview_sheet_vs_video_cat.jpg`。
- **预览**：`dynamic_baseline/previews/dev_f_006|f_014|f_024_source_composite_diff.jpg`（source | composite | diff 热图）。
- **结论与限制**：M3-A 交付动态主体的 2D 抠图资产、启发式状态轨与 dev 动态基线；**尚未交付** rigged / articulated 猫角色与可触发 idle / walk / pet / roll 动画状态（M3-B）、动态投影阴影层（M3-B）、M4 运行时、M5 验收。测试：`kynorbit-lab/tests/test_g001_m3_dynamic_subject.py`（11 项）。

### M3-B 2D 骨架抠图绑定与可触发动画（2026-12-18；M3 仍 IN_PROGRESS）

脚本 `kynorbit-lab/scripts/g001_m3b_rig_animation.py`（WSL `dl_gpu`），配置 `g001-m3b-rig-animation-v1`，输出 `artifacts/m3b/`：

- **角色绑定（`rig/character_rig.json`）**：2D 骨架 cut-out 绑定（网格 + 关节 + 线性混合蒙皮 LBS），**不是 3D rigged mesh**。基础视角纹理全部为真实 build 帧视频像素（ADR-0014）：`front_sitting` = f_001 抠图（112×209，11 关节，240 三角形）、`side_standing` = f_016 抠图（281×267，13 关节，480 三角形）；每顶点最多 2 骨权重、归一化。三视图设定图 `side_left_standing_sheet` / `back_standing_sheet` 仅列为未见视角 fallback（`reference_sheet_derived`），不被任何 clip 使用。预览 `rig/previews/m3b_rig_skeleton_overlay.jpg`。
- **动画 clip + 状态机（`rig/animation_clips.json`、`rig/animation_state_machine.json`）**：4 个可触发状态（`set_state:idle|walk|pet|roll`），关键帧=关节角度 + 根偏移 + 根缩放（roll 用），线性插值；idle/walk/pet 循环、roll 一次性 roll-to-crouch：
  - idle（front_sitting，1.5 s）：呼吸起伏 + 尾巴摆动；walk（side_standing，0.5 s）：前后腿交替 ±16°/±14° + 身体起伏；pet（side_standing，1.2 s）：抬头/顶手 + 尾巴上翘；roll（side_standing 旋转 78–84° + 卷腿卷尾，1.0 s）——**roll 姿态为推断**（build 帧没有躺倒/翻滚画面，躺倒帧属于 dev/held-out，不用于构造），标 `inferred_pose_no_build_frame_shows_lying_or_rolling_cat`。
  - 与 M3-A 状态轨区间对齐（6 个区间，逐采样帧列出 clip 本地时间）：idle 0.21–1.71 s → walk 2.21–3.21 s → pet 3.71–10.21 s → roll 10.71–11.71 s → walk 12.21 s → idle 12.71–14.71 s。姿态预览 `rig/previews/m3b_rig_poses.jpg`。
- **投影阴影层（`rig/shadow/`）**：从 11 个 build 帧提取观测软阴影 alpha（相对 M2-A 静态渲染的亮度下降 4.5–75 灰阶，剔除清理后的猫/手掩码 + 9 px 毛边光晕，猫中心以下 25 px 邻域），暗暖色 (52,42,36)、alpha ≤0.5，带相对猫 bbox 的锚点（`shadow_manifest.json`，11 个 sprite）。不含 dev/held-out 像素。
- **dev 绑定渲染评测（`dynamic_render/m3b_dev_results.json`，8 个 dev 帧，冻结协议；held-out 未重评）**：M2-A 静态渲染 + 观测阴影 + LBS 变形猫（状态与 clip 本地时间取自 M3-A 启发式状态轨，按 dev 清理后猫掩码 bbox 以 contain 模式底边居中放置，尺度=min(tw/lw, th/lh)）+ 最近 build 帧手抠图（按 dev 手 bbox 放置）。
  - full_frame **25.321 / 0.9348 / 0.1021**（3/3 阈值通过）；static_background **29.491 / 0.9648 / 0.0629**（SSIM、LPIPS 通过，**PSNR 29.49 < 30 未过**——绑定轮廓外溢 + 阴影落在静态区）；dynamic_subject **14.184 / 0.3930 / 0.2906**（PSNR、LPIPS 通过，**SSIM 0.393 < 0.399 未过**——姿态/视角不匹配，f_024 蹲卧姿态与推断 roll 差异最大 LPIPS 0.617）。
  - **阈值检查 7/9 通过、2 项未过**（`static_background.psnr_db`、`dynamic_subject.ssim`）；如实记录，不调阈值；M3-B 仍未完成，M3 仍 IN_PROGRESS。
  - 预览：`dynamic_render/previews/dev_f_006|f_014|f_024_source_rig_composite_diff.jpg`。
- **限制与未完成**：2D cut-out 绑定非 3D rig；状态与位置来自 M3-A 启发式状态轨与 dev 掩码 bbox（oracle placement），尚无像素级状态检测/定位；手为抠图无绑定；阴影为视角相关 alpha 非 3D；roll 姿态为推断；M4 运行时、M5 验收未开始。测试：`kynorbit-lab/tests/test_g001_m3b_rig.py`（11 项）。

### M3-T0 361 帧使用审计与独立划分分析（2026-12-20）

审计与报告见 [G-001-M3-T0-SPLIT-AUDIT.md](G-001-M3-T0-SPLIT-AUDIT.md)、`artifacts/m3t0/frame_usage_audit.json`（脚本 `kynorbit-lab/scripts/g001_m3_t0_split_audit.py`，测试 `kynorbit-lab/tests/test_g001_m3_t0_audit.py`）。结论：361 帧中 30 个采样帧全部已被 M1/M2/M3/M4 使用（含状态轨、dev 评估与已消耗的 8 帧 held-out），331 帧从未使用；±6/±12/±24 帧保护带下候选帧为 **1/0/0**（最长连续区间 1 帧 / 0.0417 s），**无法形成 ≥8 帧 / ≥3 s 的独立 held-out 集**；仅 30 个采样帧有 M1 掩码，候选 `frame_361` 无掩码，新掩码需 SAM/SegFormer GPU 流水线（本任务未运行）。推荐 DEC-023 **Option B**（新视频/独立序列 + 权利审查）；**M3-C/M3-D 在 DEC-023 决定并冻结新独立验证划分前只能报告 Dev 结果；TR-007 保持 `PARTIAL`；阈值/验收状态未改；`RENDER-FIDELITY-TESTSET.json` 未编辑、未冻结新划分。**

### M3 — 动态主体
分割猫和人手；利用猫三视图建立角色资产；按视频抽取关键姿态和时间，创建可控动画状态。
必须检查角色外观、体型、动作时间和参考帧的一致性。

### M4-A 代码原生可编辑可玩运行时（2026-12-18；2D compositor 首增量）

`kynorbit-lab/scripts/g001_m4_runtime_assets.py` 从 M2-B/M3-B 产物生成 `runtime/`（2.6 MB、36 张 PNG）：

- **`runtime/scene.json` Scene Manifest**：10 个静态对象（object_id / transform / geometry_ref / material / provenance，默认纹理均为 build 帧真实像素）+ 4 个动态状态 flipbook（idle / walk / pet / roll 各 6 帧，源自 M3-B 的 LBS 关键帧）+ 手/阴影 sprite + 相机预设（source_camera 1280×720、FOV_x 55° `ESTIMATED/ASSUMED`；overview 2D 布局）+ ADR-0014 规则 + 权利状态 + 质量引用。
- **浏览器运行时**（`runtime/index.html` + `app.js` + `style.css`，零构建）：对象列表（10 静态 + cat）、点选/拖拽/键盘变换（位置/旋转/缩放）、颜色覆盖并**显式标记 NON_REAL + 一键恢复真实纹理**、编辑状态 JSON 导出/导入（object_id 身份校验）、localStorage 保存/读取、猫状态触发（4 状态 flipbook + 播放/暂停/隐藏）、阴影开关、源视角/总览预设、滚轮缩放与空格平移、FPS/帧时显示。
- **浏览器证据**（`runtime/check.mjs` + `runtime/evidence/`）：本机 Chrome headless 断言 **18/18 PASS、0 console/page/request 错误**；8 张截图（加载、编辑 + ADR 覆盖、恢复真实纹理、重载身份校验、roll 状态、总览等）。
- **限制**：这是 2D canvas compositor（源视角图像平面），**不是 Three.js/WebGL2 3D runtime**；“漫游”是 2D 平移/缩放与预设，不是真 3D 自由视角；M2-B 几何是代理；flipbook 不能重新绑定任意新姿态；手为抠图；roll 姿态推断。测试 `kynorbit-lab/tests/test_g001_m4_runtime.py`（7 项）；M4 仍 IN_PROGRESS（3D runtime、M5 验收未开始）。

### M4 — 场景组装与可玩运行时
生成 Scene Manifest / scene.json；使用 Three.js + WebGL 2；实现漫游、对象选择/变换、材质替换、角色行为和保存/加载。
不建设完整游戏引擎。

### M5 — 同机位渲染一致性与交互验收
严格按源视频相机、时间、宽高比、分辨率、裁切和色彩管理渲染；与源帧逐帧对照。
详细协议见 RENDER-FIDELITY-PROTOCOL.md。

## 7. 质量目标和硬门槛

- 源参考视角渲染一致性：硬门槛；必须经过人工视觉验收。
- 可编辑性：主要对象独立可选、变换、换材质、保存和重新加载。
- 可玩性：浏览器直接运行、相机漫游、基础空间约束、猫的可触发行为。
- 时间一致性：静态背景不漂移，猫的身份、位置和关键动作时间连续。
- 性能：记录 720p/24fps 源视角回放和 1080p 实时场景性能；1080p ≥30 FPS 作为目标，需要同时记录设备和测试设置。
- 复现性：记录代码 Commit、模型快照、配置、随机种子、资产 hash 和运行环境。

PSNR / SSIM / LPIPS 只能辅助，不能替代并排/叠加人工检查。M2 正式建模前必须完成 RENDER-FIDELITY-TESTSET.json：分清建模参考帧、开发调试帧、保留验证帧和动态关键帧；冻结帧 ID、mask、预处理和相机/色彩条件。指标阈值先通过 pilot 确定，再冻结；禁止训练后挑帧或降低门槛。V-only / I-only 对照不阻塞当前 VR 交付。

## 8. 真实性与失败/降级规则

- 几何重建、程序化/资产化补全、AI 生成资产必须分别标注。
- 遮挡背面和未观测区域若为推测或生成补全，必须在 Manifest 标记来源与置信度。
- 允许使用视角相关纹理/背景板帮助源视角保真，但必须明确标为 view-dependent / image-based layer；不能冒充真实 Mesh。
- 若仅能得到 2.5D，标记为降级结果，不得宣称完整三维重建。
- 若参考视角渲染与源图像明显不一致，不能以“可编辑”或“能运行”绕过视觉硬门槛。
- 若单目深度/分割导致墙地关系、主要布局或家具尺度严重错误，且无法通过参考资料或人工尺度锚点修复，则停止或降级。

## 9. 当前状态与下一步

- [x] 视频下载、元数据、SHA-256、抽帧和联系表。
- [x] 用户允许将视频与两张参考图公开上传到本仓库供 G-001 实验/专家讨论；上游许可证、版权链和商业权利仍未独立核验，不将上传授权表述为内容许可证。
- [x] G-001 与 DS-MGTV-CAT-VIDEO 登记。
- [x] Depth Anything V2 Small 首轮相对深度探针。
- [x] M1 场景解析第二步：背景板配准、静态语义分割、猫/人手实例掩码（30 帧）、相机几何证据与焦距-俯仰耦合表、深度不确定性代理、静态背景时序一致性、视差空间平面性检验。
- [x] **M1 收口（2026-12-18）**：用户确认 5 项收口条件（`09-dashboard/HUMAN-ACCEPTANCE.json#G-001-RUBRIC` = ACCEPTED）；可追溯绝对尺度锚点仍无（已明确 Arbitrary Scene Units 且用户接受）；焦距规划假设已记录为 `ESTIMATED/ASSUMED`（FOV_x 55°，范围 35°–75°，±20°；非标定），M2 仅在 build/dev 帧校准；f_021 已用 v8 改进，f_020 excluded、f_026 mask-limited 按用户确认保留。M1 Exit Criteria 6/6 满足 → **M1 COMPLETE，M2 READY**。
- [x] 在 M2 前冻结 RENDER-FIDELITY-TESTSET.json 的帧 split、mask、pilot 指标与阈值（2026-12-17，BM-005；LPIPS 阈值已于 2026-12-17 安装工具后冻结：full ≤ 0.143、static ≤ 0.073，dynamic 待 M2/M3 动态基线；2026-12-18 仅追加 `planning_focal_assumption` 与 `m1_closeout_confirmations` 协议元数据，帧/遮罩/阈值未变）。
- [x] M2 静态房间分件重建（COMPLETE 2026-12-18：**M2-A** dev 6/6 阈值通过、held-out 单次评价静态 3/3 通过（full_frame PSNR 22.963 dB 差 0.037 dB，不含动态主体与阴影），held-out 已消耗；**DEC-018 处置**：M2-A 以静态背景阈值 + 视觉检查验收（`G-001-M2A-GATE` = ACCEPTED），full_frame PSNR 判定移至 M3；**M2-B** 10 个独立对象、代理几何/材质/provenance，dev 无损复现 M2-A，纹理保真审计 10/10 逐像素精确；M3–M5 见下）。
- [~] M3 动态猫资产和动作（IN_PROGRESS：**M3-A** 三视图猫角色 2D 抠图 + 17 个 build 帧猫/手抠图 + 启发式状态轨 + dev 动态基线已交付（`artifacts/m3/m3a_scene_summary.json`；dynamic_subject 阈值冻结 13.0/0.399/0.305，DEC-019；纹理审计 17/17 抠图精确、设定图 vs 视频真猫 ΔE76 15.76/7.19/7.26）；**M3-B 首增量** 2D 骨架 LBS 绑定 + 可触发 idle/walk/pet/roll 状态机（与状态轨区间对齐）+ 11 个 build 帧观测阴影 sprite 已交付（`artifacts/m3b/m3b_scene_summary.json`）；dev 绑定渲染 7/9 阈值通过（full 3/3；dynamic PSNR 13.27/SSIM 0.3930 通过、LPIPS 0.291 未过；static PSNR 29.49 未过），held-out 未重评；剩余：像素级状态检测/定位、3D rig、手绑定、3D 阴影）。
- [~] M4 代码原生可编辑可玩 Runtime（**M4-A 首增量已交付**：`runtime/scene.json` + 零构建浏览器运行时（10 静态对象 + cat 可选可变换/材质覆盖 + 4 状态 flipbook + 保存/加载 + 身份校验），浏览器断言 18/18 PASS；2D canvas compositor 非 Three.js/WebGL2 3D runtime，3D 漫游/角色替换/运行内存记录未实现）。
- [ ] M5 源视角渲染一致性、时间一致性、交互和性能验收。
- [ ] 纹路与真实参考一致（ADR-0014 硬性要求，2026-12-18 用户指示；M5 人工检查含纹路一致性项 + 纹理保真审计；进展：M2-B 10/10 对象、M3-A 17/17 抠图逐像素精确；M3-B/M4 最终模型纹理未构建）。
