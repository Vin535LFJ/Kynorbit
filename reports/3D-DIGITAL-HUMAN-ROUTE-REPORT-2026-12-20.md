# 3D 数字人路线深度调研与对比报告

**Google GNM · AvatarForge_PAE · Kynorbit**

| 项 | 值 |
|---|---|
| 日期 | 2026-12-20 |
| 范围 | Google GNM（GNM Head / GNM Prediction）、本地 `E:\AI-Tools\GITCODE\AvatarForge_PAE`（HEAD `9de6a15`，2026-12-10）、本地 `E:\Downloads\Kynorbit`（HEAD `d914bf3`，2026-12-20） |
| 性质 | 独立分析报告；不替代任何项目的 ADR、Gate、状态板或人工验收；不构成验收结论 |
| 方法 | 公开资料检索（GitHub、arXiv、官方 README、媒体摘要）+ 本地仓库只读查阅；**未下载或运行 GNM**，未修改两仓库代码 |
| 证据标注 | `[本地]` 本地仓库文档/代码；`[公开]` 官方仓库/论文/README；`[报道]` 媒体或二手文章；`[推断]` 本文分析判断 |

---

## 0. 结论摘要

1. **三个项目不在同一层**：GNM 是“头部”的参数化统计模型 + 单目感知拟合套件（Google，Apache 2.0）；AvatarForge_PAE 是“完整角色生产 + Android 移动端运行时”；Kynorbit 是“三维场景/世界重建与运行时平台”。GNM 是部件级底座，PAE 是角色端侧产品，Kynorbit 是场景平台。
2. **GNM 的精细控制来自数据，不来自代码**：GNM Head 建立在大量高分辨率真实 3D 扫描 + 解剖专用的艺术家样本之上，用统计形变空间表达身份、表情、姿态，并把眼球、牙齿、舌头纳入模型；GNM Prediction 用 GLR/GMR/Fitter 把图像/视频反推成参数。它的“可控制”是模型属性，不是 UI 属性。
3. **PAE 后半段确实走了“读取已有 3D 模型 → 分析 → 编译成自己的 PAHT”这条路**（ADR-014 之后）：MakeHuman CC0 `base.obj` → 13,380 顶点模板；`wp7` 读取完整模型、应用 `asian-male-young` 宏观 target、绑定眼球，产出 20,222 顶点的 Stage1 头模；再做测量/逆求解、Rig V2、Top-4 权重。这条管线是真实且正确的。
4. **但 PAE 转化的是“网格”，还不是“形变空间”**：1,280 个 CC0 target 只验证 26 个、接入 18 个体型 target + 1 个脸部宏观 target；面部个体化 target（head/nose/chin/cheek）明确“可加但未加”；没有表情基/blendshape/面部骨/牙舌；`mhskel`/`mhw` 因许可 `PENDING_CONFIRMATION` 被排除，自建 20 骨 core；Stage1 头模停在 Host-only，未进 PAHT/Android。
5. **PAE 没达到 GNM 级控制，根因不是“没读现成模型”，而是四步没走完**：① 只取 mesh 未取 morph basis；② 未把 target 集合变成统计/解耦基；③ 面部/表情/内部解剖未作为独立子系统立项；④ 没有“图像/视频 → 参数”的拟合与定量评价闭环；此外还有运行时/格式前置冻结、许可切掉绑定知识、范围过大与注意力分散。
6. **即使 MakeHuman 全量接入，天花板也低于 GNM**：MakeHuman 是艺术家手写 morph 库，不是扫描统计模型，没有 GNM 的 382 维表情、内部解剖和单目拟合栈。要达到 GNM 级，只有接入 GNM Head（或同类扫描统计模型），或自建扫描/统计形变基。
7. **可行路线**：
   - **AvatarForge_PAE 主线（推荐先做 Spike）**：Route A —— GNM Head/Prediction 作为头/脸模块，PAE 保留身体与 Android 运行时；离线烘焙头模/表情参数/68 blendshape 到 PAE 资产格式（需新 ADR）。同时并行 Route B —— MakeHuman 全量 CC0 target 接入 + 统计分解 + 面部 rig/blendshape，作为许可最干净的自主路线。Route C（MetaHuman/Character Creator/Blender+授权资产）只在 A/B 视觉不达标且用户批准预算/许可后启用；停止继续在脸上做程序化调参。
   - **Kynorbit 主线**：保持场景平台定位，C 能力按 v0.4 推进 G-001 M3-C/M3-D 与 H-001；GNM 只作为未来“场景内数字人”候选组件登记为新实验，不混入 G-001 的保真评价，不替代 ADR-0014 的真实参考纹理要求。
8. **最需要拍板的不是技术细节，而是三个取舍**：① 头部走 GNM（外部统计模型）还是 MakeHuman 全量 target（自主、低天花板）；② 是否允许为 PAHT 新增面部/表情/更高精度资产的版本与 ADR；③ AvatarForge_PAE 与 Kynorbit 两条线的优先级与资源分配。

---

## 1. 调研范围、方法与证据等级

### 1.1 资料来源

- **Google GNM**
  - GitHub：<https://github.com/google/GNM>（README、`gnm/prediction/README.md`、LICENSE，2026-12-17 发布 Prediction）`[公开]`
  - 论文：*GNM Head: A Generative aNthropometric Model of the human head*，arXiv:2607.23687（v1 2026-07-26，v3 2026-09-11）`[公开]`
  - 二手报道：新浪财经、搜狐、腾讯云开发者社区、微博等（用于补充顶点数/参数维度口径）`[报道]`
- **AvatarForge_PAE**
  - 根 `README.md`、`AI_IMPLEMENTATION_BRIEF_2026-12-10.md`、`handoff/HANDOFF_AvatarForge_PAE_v2.0.md`、`handoff/3D数字人推进方案_骨骼_渲染_纹理_2026-12-06.md` `[本地]`
  - `repos/ProceduralAvatarEngine/docs/`：`ADR-014`、`ADR-012`、`roadmap/PAE-PROCEDURAL-HUMAN-GENERATION-MASTER-PLAN.md`、`PAE-HUMAN-GENERATION-STATUS.md`、`phases/VR-1B/10-geometry-recovery-stage1-head-face-report.md`、`phases/anatomy-driven-geometry-poc/07-open-issues.md` `[本地]`
- **Kynorbit**
  - `START_HERE.md`、`00-program/CHARTER.md`、`00-program/SCOPE.md`、`00-program/EXECUTION-STRATEGY-v0.4.md`、`00-program/REFERENCE-BASELINE-v1.2.md` `[本地]`
  - 当前分支 `p1a/tr-005-multicam`、HEAD `d914bf3`、工作树干净 `[本地]`

### 1.2 证据等级说明

| 等级 | 含义 | 本文用法 |
|---|---|---|
| `[本地]` | 本地仓库文档/代码直接可查 | 状态、哈希、参数、验收记录 |
| `[公开]` | 官方仓库、论文摘要、README | GNM 能力、组件、许可证 |
| `[报道]` | 媒体/二手文章 | 顶点数、参数维度等补充口径，未独立复现 |
| `[推断]` | 基于以上材料的分析判断 | 根因、路线建议、风险排序 |

---

## 2. 三个项目的事实基线

### 2.1 Google GNM（Generative aNthropometric Model）

**时间线**

| 日期 | 事件 |
|---|---|
| 2026-07-26 | GNM Head 论文 arXiv v1 `[公开]` |
| 2026-07-28 | GNM Head 官方技术报告发布 `[公开]` |
| 2026-09-11 | 论文 v3 `[公开]` |
| 2026-12-17 | GNM Prediction 发布，感知栈首个组件 `[公开]` |

**GNM Head**

- 定位：统计式 3D 参数化人头模型，覆盖**头、脸、颈、眼球、牙齿、舌头**；论文摘要称其建立在“大量高分辨率 3D 扫描 + 高质量解剖专用艺术家样本”之上，并在拟合目标 3D 人脸扫描上达到 SotA `[公开]`。
- 参数口径：约 17,821 顶点；约 253 维身份 + 约 382/383 维表情 + 4 个关节（颈、头、双眼）；支持 NumPy/JAX/PyTorch/TensorFlow；带语义参数采样 `[报道]`（Prediction README 明确 `identity` 253、`expression` 383、`rotations` 4×3、`translation` 3）`[公开]`。
- 关键设计：身份/表情/姿态**解耦**；内部解剖（眼球、牙齿、舌头）为可控子模型；这是它与 FLAME/SMPL-X 等“只建外表面”的公开模型的主要差异 `[公开]`。
- 许可：Apache 2.0，适用非商业与商业用途 `[公开]`。

**GNM Prediction（2026-12-17）**

| 组件 | 功能 | 关键规格 |
|---|---|---|
| GLR（Landmarks Regressor） | 729 个稠密 2D 面部/口腔关键点 + 每点不确定性 | ViT-L 约 1.6GB；轻量 `edge_xxs` 约 33MB；输入 448×448 TFLite `[公开]` |
| GMR（Mesh Regressor） | 前馈回归初始身份/表情/姿态/平移 | ViT-L 约 1.9GB；输入 252×252 紧贴人脸 ROI；输出 253/383/4×3/3 `[公开]` |
| Fitter（FirstOrderFitter） | JAX 优化精修 | 2D 关键点重投影 + 参数先验 + 解剖约束 + 碰撞惩罚 + 时间平滑；PnP 热启动；支持非标定图像估计内参；多图/视频共享身份 `[公开]` |
| OpenXR Mapper | 383 维 PCA 表情 → 68 个 OpenXR blendshape | 约 2.7MB TFLite；可驱动 XR/引擎角色 `[公开]` |
| 渲染/可视化 | Mitsuba + Dr.Jit | `GNMMeshVisualizer`、`GNMStudioVisualizer`、`OpenXRAvatarVisualizer`；默认 CPU `llvm_ad_rgb`，需 LLVM `[公开]` |

- 环境：Python 3.12+；Windows 需 `libllvm-c19` 或设置 `DRJIT_LIBLLVM_PATH`；视频需 `ffmpeg`；权重可从 HTTP/Hugging Face/Kaggle 拉取 `[公开]`。
- 边界与限制：
  - 只做头颈，不含身体、头发、服装、全身 rig/weights、PBR 皮肤贴图、引擎运行时 `[公开]`。
  - GMR 需要紧贴人脸的 ROI 裁剪；单图表情存在固有歧义；精细结果依赖 Fitter `[公开]`。
  - 参数“不具唯一识别性、不得用于识别个人” `[公开]`。
  - Prediction 的技术报告尚未发布（README 标注 Coming Soon）`[公开]`。
  - 权重体积大（ViT-L 约 1.6–1.9GB），移动端直接运行不现实，需离线烘焙/蒸馏/量化 `[推断]`。

**生态现状**：路线图是“完整参数化人体模型生态”，但当前只发布了 GNM Head + GNM Prediction；GNM 是 32 位作者的 Google 团队项目，三大平台 CI `[公开]`。

### 2.2 AvatarForge_PAE

**仓库与职责**

- 单仓 monorepo（远端 `Vin535LFJ/AvatarForge_PAE`，`master`），两个子项目 `[本地]`：
  - `repos/AvatarForge`：角色创作与生产系统（CharacterSpec、风格配置、资产目录与许可、模型导入、离线编译编排、编辑与质量检查）。
  - `repos/ProceduralAvatarEngine`（PAE）：C++/Android NDK/OpenGL ES 运行时（几何、形态变形、Rig/Weights、动画、PAHT v3、渲染器、Android 真机）。
- 当前 HEAD `9de6a15`（2026-12-10 `feat(pae): sync Stage1 runtime and AI handoff`）；工作树有未提交改动（`03_单仓重组与远端迁移记录_2026-11-30.md` 修改、`preview/` 未跟踪）`[本地]`。

**历程（从文档可确认的节点）**

| 日期 | 节点 | 证据 |
|---|---|---|
| 2026-11-24 前 | 程序化人体：SDF/椭球/胶囊/扫掠/面片桥接；P1 三轮视觉被拒；肩/腋窝/手/足/面持续出现形态与接缝问题 | ADR-014 背景、`anatomy-driven-geometry-poc` `[本地]` |
| 2026-11-24 | PoC-SM 第 2 轮：语义参数驱动几何；测试 17/17 suites；Landmark 仅声明未放置；`spine-curve = 0.000 mm`；4 个测量字段未进入生成链 | `07-open-issues.md`、`project-status.md` `[本地]` |
| 2026-11-27 | ADR-014：MakeHuman CC0 `base.obj` + 逐文件确认 CC0 的 target 离线编译为 PAE 模板；排除 `mhskel`/`mhw`；自建 Rig V2 + 权重 | ADR-014 `[本地]` |
| 2026-11-28~29 | Master Plan M0–M8；Demo D1/D2、Level 2 程序化细化、PBR 皮肤贴图；状态板明确“脸触及程序化天花板”“多轮脸迭代不收敛” | `PAE-HUMAN-GENERATION-STATUS.md` `[本地]` |
| 2026-11-30 | 目录统一迁移 + 单仓重组 + 新 Git 历史 | `README.md`、`handoff v2.0` `[本地]` |
| 2026-12-06 | 《3D 数字人推进方案：骨骼、渲染、纹理真实性》：Stage1 灰模、PAHT v3、Android 运行时现状与 F1–F5 建议 | `handoff/3D数字人推进方案...md` `[本地]` |
| 2026-12-10 | AI 实施简报：目标“成年东亚男性、约 30 岁、帅气自然、半写实游戏风格”，Gate V0–V3；同步 Stage1 运行时与交接 | `AI_IMPLEMENTATION_BRIEF_2026-12-10.md` `[本地]` |

**当前资产与能力**

- 模板：MakeHuman `base.obj` → PAHT v3 `13,380` 顶点 / `13,378` 全四边形 / 20 骨；`13,380` 顶点、`20` 骨、`64B` 顶点打包、`UBO[22]`、JNI 签名冻结 `[本地]`。
- Stage1 头模：`east-asian-male-01-body-eyes.obj`，20,222 顶点 / 14,398 面（Host-only）；来自完整 `base.obj`（19,158 顶点，含 helper/joint 组）+ `asian-male-young` 宏观 target（移动 4,271 个头部顶点，最大 51.5mm）+ `eyes/high-poly` proxy（1,064 顶点/1,020 面，按 `.mhclo` 重心绑定）`[本地]`。
- 形变：18 个模板 target 与源资产逐值一致；9 个 wired 参数有实测位移（`shoulder-girdle-height` 最大 68.20mm、`pelvis-volume` 27.56mm 等）；`spine-curve` 0.000mm；组合非加性由 WP3-R2 逆求解器处理 `[本地]`。
- Rig/权重：LegacyRigV1（22 骨）冻结；PAHT core（20 骨）；Rig V2 Full92 仅 Host；生产 20 骨 core + Top-4 权重；握拳约 714 翻面、肩外展约 3 倍边拉伸；面部/眼球/手指/脚趾/扭转骨缺失 `[本地]`。
- 外观：PBR 皮肤贴图管线（CC0 MakeHuman Toigo bronze 2048²，UV 匹配，SSS）；程序化衣服/头发/眼睑/眉；Android mode-5 约 48–55 FPS（Mali-T860，1920×1080，2GB，报告记录）`[本地]`。
- 视觉现状：整体读作“风格化原型”；眼白贴面无眼窝（PAHT 脸网格平面）；脸几何是主导剩余差距；负责人灰模/视觉 Gate 未签 `[本地]`。
- 工具限制：本机无 Blender/Substance（“离线雕刻资产本机不可行”）；仅有单张 CC0 皮肤贴图；Stage1 头模未进 PAHT/Android `[本地]`。

**当前主线**：F1 —— Stage1 人脸 OBJ → PAE Runtime → Android 真机 Spike；AvatarForge 侧 Gate V0–V3（先拿到完整可审阅角色，再修整、资产化、裁定 PAE 接入）`[本地]`。

### 2.3 Kynorbit

**定位**

- AI 原生三维数字世界创造/重建/组织/体验平台：Create · Reconstruct · Organize · Experience `[本地]`。
- 长期能力 A–E：A Create、B Reconstruct、C Dynamic Human、D AI Visual Generation、E Experience `[本地]`。
- 不是专门的数字人头模项目；“动态人”是 C 能力之一，第一阶段优先恢复动作并驱动现有角色，不直接要求电影级数字演员重建 `[本地]`。

**当前状态（2026-12-20）**

| 实验 | 状态 | 关键事实 |
|---|---|---|
| R-001 ETH3D | 点云视觉 PARTIAL；Mesh 门槛 PARTIAL；TR-005 A–D 已完成 → DONE | 三场景统一报告；courtyard 独立 SfM 38/38、F1@5cm 0.736094；TR-006 facade 仍 BLOCKED `[本地]` |
| G-001 单视频场景 | M3 IN_PROGRESS；M4-A 已交付 | M1/M2 COMPLETE；M3-A 猫三视图/17 build 帧抠图；M3-B 2D 骨架 LBS + 状态机，dev 7/9（fail static PSNR 29.49<30、dynamic SSIM 0.393<0.399）；M4-A 为 2D canvas compositor，非 Three.js/WebGL2；M3-T0 审计：361 帧 30 已用/331 未用，保护带 ±12 候选 0，无法组独立验证集 `[本地]` |
| C-001 程序化任务 | PILOT REJECTED | 自动断言全过，但用户 rubric editability=0、reproducibility=1 低于门槛；返工证据已备，待重评 `[本地]` |
| R-003 3DGS | PARTIAL | delivery_area held-out 一次：PSNR 18.363 / SSIM 0.6968 / LPIPS 0.7114，许可 ALLOWED_RESEARCH_ONLY `[本地]` |
| R-002 / H-001 / D-001 | PLANNED | VGGT-Omega；AIST++ 动作/rig retargeting（许可阻塞）；KITTI-360 `[本地]` |

- 战略 v0.4（2026-12-19，PROPOSED）：从基础设施转向核心三维能力验证；P0 收口 → P1 TR-005/C-001 恢复 → P2 G-001 M3-C 真 3D 角色（Blender + GLB/glTF + 浏览器运行时）/M3-D 自动检测跟踪 → P3 M4-B 3D Runtime → P4 M5 六维验收 → P5 有条件扩展；待决 DEC-021..024 `[本地]`。
- 硬约束：ADR-0014 观测表面必须使用真实参考像素、未观测区域只能标 inferred；Arbitrary Scene Units；held-out 单次评价纪律；GPU 作业串行（RTX 4060 Laptop 8GB）`[本地]`。

---

## 3. 三者关系：一张图看懂

```text
                    ┌──────────────────────────────────────────────┐
                    │  Google GNM（2026-07 Head / 2026-12 Prediction）│
                    │  统计头部模型 + 单目感知拟合 + 内部解剖        │
                    │  输出：头颈网格 / 身份·表情·姿态 / 68 blendshape│
                    └───────────────┬──────────────┬───────────────┘
                                    │ 可复用        │ 可参考
                    头部先验/拟合（未接入）          动态人 C 能力候选（未接入）
                                    ▼              ▼
        ┌────────────────────────────────┐   ┌────────────────────────────────┐
        │ AvatarForge_PAE（角色层）        │   │ Kynorbit（场景/世界层）         │
        │ 角色生产 + PAE Android 运行时    │   │ 三维重建 + 场景组织 + 浏览器运行时│
        │ 全身 / Rig / Weights / 真机 GLES │   │ G-001 / R-001 / C-001 / H-001   │
        │ MakeHuman CC0 基模 → PAHT v3    │   │ 猫 2D cutout → M3-C 真 3D 角色  │
        └────────────────────────────────┘   └────────────────────────────────┘
```

- **GNM 与 PAE**：GNM 补的是 PAE 最缺的“头/脸/表情/内部解剖 + 拟合”；PAE 补的是 GNM 没有的“身体、绑定、材质、Android 运行时”。两者是上下游互补，不是替代。
- **GNM 与 Kynorbit**：GNM 可作为 Kynorbit C 能力（动态人）的候选感知栈/头部先验，但 Kynorbit 当前评价的是“从视频重建场景的渲染保真”，GNM 的统计先验不能替代真实参考纹理与重建评价。
- **PAE 与 Kynorbit**：同一位负责人的两条线；PAE 是“角色深挖 + 端侧运行时”，Kynorbit 是“场景平台 + 实验体系”。资产格式（PAHT/GLB）、渲染栈（GLES/Three.js）、验收体系（Gate/五档 Benchmark）都不同，短期没有直接代码复用；长期若要“场景中的数字人”，可在 Kynorbit 侧以 GLB/glTF 角色资产接入。

---

## 4. 深度对比

| 维度 | Google GNM | AvatarForge_PAE | Kynorbit |
|---|---|---|---|
| 问题层次 | 头部参数化 + 单目感知 | 完整角色生产 + 移动端运行时 | 场景/世界重建与运行时 |
| 形状来源 | 大量高分辨率 3D 扫描 + 解剖专用艺术家样本，统计建模 | 早期程序化几何；后期 MakeHuman CC0 `base.obj` + 少量 target 离线编译 | 多视角图像/视频 → SfM/MVS/3DGS/分层资产；角色可为 2D cutout 或 3D GLB |
| 形变控制 | 253 身份 + 383 表情 + 4 关节；统计解耦；眼球/牙/舌子模型 | 18 体型 target + 1 脸部宏观 target；9 个 wired 参数；`ShapeParameterVector` 手工映射；无表情基 | 场景对象 transform/material；G-001 角色状态机（idle/walk/pet/roll）；非参数化人脸 |
| 内部解剖 | 有（眼球、牙齿、舌头） | 仅独立眼球 proxy（R3 PARTIAL：66 皮肤面穿眼球、29 隐藏衬里面） | 无（猫角色） |
| 感知/拟合 | GLR 729 关键点 + GMR ViT 回归 + Fitter JAX 优化 + OpenXR 映射 | 离线测量 + 体型逆求解；无图像/视频 → 参数拟合 | 检测/跟踪/状态识别（G-001 M3-D 规划）；重建 SfM/MVS |
| 绑定/驱动 | 4 关节（颈/头/双眼）+ 68 OpenXR blendshape；无全身 rig | 自建 20 骨 core + Top-4 权重；面部/眼球/手指/脚趾/扭转骨缺失；无 blendshape | 2D 骨架 LBS（基线）；M3-C 计划 3D Armature/Skinning；H-001 动作 retarget 规划 |
| 运行时 | Python 离线；OpenXR/引擎消费参数 | C++/NDK/OpenGL ES 真机；PAHT v3 冻结（13,380 顶点/20 骨/64B/UBO[22]/JNI） | 浏览器零构建运行时（M4-A 2D canvas；M4-B 计划 Three.js/WebGL2） |
| 评价闭环 | 扫描 ground truth + 拟合指标 + SotA 报告 | 人工视觉 Gate + 少量几何检查；无定量拟合目标 | PSNR/SSIM/LPIPS + 人工 rubric + held-out 纪律；C-001 4 维 rubric |
| 许可 | 代码 Apache 2.0（含商用）；非识别性条款；权重 HF/Kaggle | MakeHuman 资产 CC0（逐文件登记）；`mhskel`/`mhw` PENDING 不可用；软件 AGPL 不入 PAE；无 Blender/Substance | 代码/权重/数据/输出四类分别核验；G-001 视频权利 `RIGHTS_NOT_INDEPENDENTLY_VERIFIED`；AIST++/KITTI-360 BLOCKED_LICENSE |
| 成熟度 | 2026-07 头模论文；2026-12 Prediction 首发；Prediction 技术报告未发 | 风格化原型 + 真机 Demo；F1 进行中；Stage1 头模 Host-only；视觉 Gate 未签 | 基础设施 + 实验平台；TR-005 DONE；G-001 M3/M4 进行中；C-001 返工中 |
| 规模/组织 | Google 团队 32 作者；三平台 CI；生态路线图 | 单人 + AI Agent；治理/ADR/Gate 密集；两子项目契约 | 单人 + AI Agent；五档 Benchmark、37 项任务、PR 流程 |

### 4.1 关键差异一：静态网格 vs 形变空间

“读取已有 3D 模型并转成自己的东西”有两种深度：

1. **几何转化**：读取顶点/面/UV/材质 → 重新打包成自有格式。产出是一张**静态资产**。
2. **形变空间转化**：读取 morph target/ blendshape/骨架/权重/统计基 → 建立“参数 → 形状”的可控模型，并保持解耦与可拟合。产出是一个**参数化模型**。

PAE 的 ADR-014 / `wp1_compiler` / `wp7` 完成了第 1 层，并在身体上做了少量第 2 层（18 个 target + 测量/逆求解）；但在脸上只做了 1 个宏观 target，没有表情、没有内部解剖、没有面部 rig，也没有统计分解。因此它得到的是“自己的网格”，还不是“自己的模型”。

### 4.2 关键差异二：MakeHuman 的天花板

MakeHuman 的 1,280 个 CC0 target 是艺术家手写的 morph 库，覆盖体型与部分面部特征，但：

- 不是从高分辨率扫描统计分解得到的正交基，target 之间相关、叠加非加性（PAE 自己记录了“组合非加性”“armShape 零空间”）；
- 没有 GNM 式的 382 维表情系统、眼球/牙齿/舌头内部解剖、4 关节解耦；
- 没有单目图像/视频 → 参数的感知栈；
- `mhskel`/`mhw`（含面部/眼球/手指/脚趾骨与权重）许可为 `PENDING_CONFIRMATION`，不能进分发链。

所以“把 MakeHuman 全量接进来”最多达到 MakeHuman 级参数化人模；要 GNM 级，必须引入扫描统计模型（GNM 或自建）。

### 4.3 关键差异三：运行时约束的位置

- GNM：模型与感知栈先做对；运行时/引擎/XR 是下游消费者（OpenXR 68 blendshape 就是为下游准备的接口）。
- PAE：PAHT v3（13,380 顶点/20 骨/64B/UBO[22]/JNI）在模型做好之前就冻结；Stage1 头模 20,222 顶点只能 Host-only；面部/表情/第二调色板没有格式通道。运行时约束保护了旧路径，也锁死了建模上限。
- Kynorbit：M4-A 2D canvas compositor 先跑通，M4-B 3D runtime 后置；这是“先验证再升级”，但与 PAE 的“格式先冻结”不同。

### 4.4 关键差异四：评价与拟合闭环

- GNM：扫描 ground truth → 统计模型 → 关键点/参数回归 → 优化拟合 → 指标报告，闭环完整。
- PAE：人工看渲染 + Gate；没有“关键点重投影误差/扫描误差”的定量目标；迭代靠“看—调—再看”，文档自述“多轮脸迭代不收敛”。
- Kynorbit：PSNR/SSIM/LPIPS + 人工 rubric + held-out 单次评价；评价纪律最严，但当前对象是场景/猫，不是人头。

---

## 5. 为什么 PAE 没达到 GNM 级控制：根因链

> 说明：以下基于 PAE 自己的文档（ADR-014、`wp7` 报告、状态板、OQ 登记）与 GNM 公开资料归纳，属于 `[推断]`，不是对任何人的评价。

1. **转化对象错位**：PAE 把 MakeHuman 当“拓扑来源”，不是“形变模型来源”。`wp7` 明确写：“Male 01 目前只有 ethnic macro target；head shape、nose、chin、cheek target 存在，可在接受 base 后加入。” 这一步没有发生。
2. **没有建立统计/解耦基**：18 个体型 target + 9 个 wired 参数 + 手工 `ShapeParameterVector` 映射；没有对 1,280 个 target 做全量接入、PCA/正交化、区域分组或去相关；`spine-curve` 实测 0.000mm。控制是“名义”的，不是“因果”的。
3. **面部/表情/内部解剖未立项**：无面部骨、无 blendshape、无 jaw/eye/lip/tongue、无牙舌；眼球是独立 proxy 且有隐藏相交；眼白贴面无眼窝。PAE 把脸当“人体区域”，GNM 把脸当“独立产品”。
4. **许可切掉绑定知识**：`mhskel`/`mhw` PENDING → 自建 20 骨 core + Top-4 权重；面部/眼球/手指/脚趾/扭转骨缺失。原模型自带的“绑定知识”被挡在门外，即使几何接上也驱动不了精细表情。
5. **Stage1 停在 Host**：`wp7` 产出 Host-only OBJ + 12 张 clay 渲染；PAHT/Android 仍是旧模板。读入/分析/改进的成果没有进入运行时。
6. **运行时/格式前置冻结**：PAHT v3 的顶点数、骨数、64B 格式、UBO[22]、JNI 在模型做好前冻结；新增面部/表情通道需要新 ADR/版本，但一直没有立项。
7. **评价与拟合闭环缺失**：没有图像/视频 → 参数的拟合（GLR/GMR/Fitter 类），没有定量误差目标；只有视觉 Gate 与少量几何检查。
8. **范围过大与注意力分散**：同时追全身、Rig、Weights、衣服、头发、皮肤、Android 实时、视频驱动；后又分叉出 Kynorbit 场景平台；文档/治理/迁移（目录迁移、单仓重组、新 Git 历史、PR 流程）消耗大量精力。
9. **工具/资产限制**：无 Blender/Substance、仅一张 CC0 皮肤贴图、无扫描数据、无发型/服装/法线资产；做拟真人角色的原材料不足。

**但 PAE 也做对了关键的一半**：离线编译、逐字节确定性、哈希/许可溯源、target 测量与逆求解、眼球 `.mhclo` 绑定、自建 Rig/Weights、Android GLES 真机运行时。这些是 GNM 不提供、也不能替代的交付侧资产。PAE 缺的是“模型内容”，不是“工程管线”。

---

## 6. 用户历程与想法复盘

> 依据：PAE 的 ADR/状态板/交接文档与 Kynorbit 的 START_HERE/v0.4 战略。以下是对文档中体现出的取向的归纳，不是对用户口述的替代。

### 6.1 历程（两条线并行）

**线一：AvatarForge_PAE（角色/数字人）**

1. **程序化起点**：试图用 C++/GLES 从零生成人体与角色，强调“零外部 3D 美术资产”、移动端实时、真机 Demo。
2. **反复受挫**：P1 三轮视觉被拒；肩/腋窝/手/足/面接缝与形态问题；解剖驱动 PoC 的语义参数“未接线”；脸多轮迭代不收敛。
3. **转向现实资产**：ADR-014 引入 MakeHuman CC0 基模 + target；Stage1 头模有了真实眼窝/眼睑/眼球；PBR 皮肤贴图、程序化衣服/头发/眼睑/眉；Android mode-5 真机 48–55 FPS。
4. **明确目标**：2026-12-10 简报——要一个“真正 3D、可旋转、完整头脸/眼睛/发型/皮肤/现代服装的成年东亚男性，约 30 岁、帅气自然、半写实游戏风格”；停止无边界参数微调；Gate V0–V3。
5. **当前卡点**：脸几何/眼窝/眼睑/表情/内部解剖/面部骨缺失；Stage1 Host-only；`mhskel`/`mhw` 许可不可用；无 Blender/Substance；负责人视觉 Gate 未签。

**线二：Kynorbit（场景/世界平台）**

1. **平台化起点**：AI 原生三维世界创造/重建/组织/体验；A–E 五能力；五档 Benchmark；37 项任务；PR/CI/人工验收/控制台。
2. **快速推进**：R-001 ETH3D（TR-005 三场景 DONE）、G-001 视频场景（M1/M2/M3/M4-A）、C-001 程序化任务（Pilot 被拒返工）、R-003 3DGS。
3. **战略转段**：v0.4 从基础设施转向核心三维能力验证；G-001 M3-C 真 3D 角色（Blender+GLB+浏览器运行时）、M3-D 自动驱动、M3-T0 测试集重规划；DEC-021..024 待决。
4. **当前卡点**：held-out 已消耗且无独立验证集（M3-T0 结论：需新视频）；C-001 待重评；M3-B 2D cutout 仅作基线；M4-A 非真 3D；GPU 8GB 串行。

### 6.2 想法与原则（从文档提炼）

| 原则 | 体现 |
|---|---|
| **真实纹路一致** | ADR-0014：观测表面必须使用真实参考像素；未观测标 inferred；M5 人工验收含纹路一致性 |
| **证据与可复现** | 哈希/SHA、逐字节复现、held-out 单次评价、不伪造 last_verified_at/测试结果 |
| **许可合规** | 代码/权重/数据/输出四类分别核验；CC0/逐文件登记；AIST++/KITTI-360 BLOCKED_LICENSE |
| **视觉验收权在用户** | 人工 rubric、PASS/PARTIAL/FAIL；AI 不代签“帅/自然/拟真” |
| **反对“漂亮截图”** | 不接受单张渲染图、裸身灰模、程序化占位体；要求多视角、可旋转、可编辑、可重载 |
| **反对无边界调参** | 简报明确“停止无边界的参数微调”“两轮修整不达标就换路线” |
| **免费/开源优先** | 付费资源需先说明差距、预算、收益，等待批准；不使用私人照片 |
| **平台化/生态化** | Kynorbit 的多能力、多实验、五档 Benchmark、控制台；GNM 的生态路线图对用户有吸引力 |
| **工程化工作流** | Superpowers 需求/设计/计划/验证 + Matt Pocock Spec/Tickets；PR/CI/注册表/验收包 |

### 6.3 内在张力（需要正视）

1. **“自主创造/零外部资产” vs “拟真质量”**：拟真人角色需要扫描数据、专业 DCC、发型/服装/贴图资产；纯程序化在脸上已被证伪。ADR-014 是一次松绑，但松得不够（只放开 MakeHuman 基模 + 少量 target，`mhskel`/`mhw` 仍不可用）。
2. **“移动端实时/格式冻结” vs “高精度建模”**：PAHT v3 的 13,380 顶点/20 骨/64B 是为运行时稳定设计的，不是为脸部精度设计的；模型没做好就冻结格式，导致 Stage1 头模进不去。
3. **“严格 Gate/证据纪律” vs “快速看到结果”**：治理密度很高（ADR/OQ/WP/证据包/迁移记录），但核心缺口（形变基、面部系统、拟合闭环）迟迟没有立项；流程的严谨掩盖了能力的空白。
4. **“场景平台 Kynorbit” vs “角色深挖 AvatarForge_PAE”**：两条线都需要深度投入；Kynorbit 的 v0.4 已明确要 G-001 真 3D 角色，PAE 的 Gate V0 要完整拟真角色——两者对“角色”的要求不同（猫 vs 人），但会争抢时间与 GPU。
5. **“程序化可控” vs “数据驱动统计模型”**：程序化给的是白盒可控，但覆盖不了人脸的高维相关性；统计模型给的是数据驱动的解耦控制，但需要数据/权重/许可。GNM 的出现把这条张力摆到了台面上。

---

## 7. 背景：3D 数字人技术版图

| 路线 | 代表 | 优点 | 局限 | 许可/成本 |
|---|---|---|---|---|
| 统计参数化人头（3DMM） | GNM Head、FLAME、SMPL-X、BFM | 解耦控制、可拟合、可驱动、学术/工业成熟 | 需要扫描数据；表情/内部解剖覆盖不一；部分模型许可限制商用 | GNM Apache 2.0；FLAME/SMPL-X 通常需核验学术/商业条款；BFM 有历史许可争议 |
| 艺术家 morph 人模 | MakeHuman、MPFB2、VRoid/VRM | 资产许可清楚（MakeHuman CC0 数据）、易用、可导出 | 天花板较低；表情/内部解剖有限；target 手工相关 | MakeHuman 数据 CC0、工具 AGPL；VRM 生态 MIT/CC0 混合 |
| 专业 DCC/商业角色 | MetaHuman、Character Creator、Blender + 扫描/雕刻 | 视觉质量最高、发型/服装/皮肤/表情完整 | 工具链重、导出/运行时限制、许可/费用、学习成本 | MetaHuman 随 Unreal EULA；CC 付费；需逐项核验 |
| 生成式 image-to-3D / 视频生成 | Tripo、Meshy、Rodin、扩散模型 | 快、创意发散 | 拓扑/绑定/一致性/可编辑性差；不确定；纹理可能“生成”而非真实 | 多为付费/API；输出许可需核验 |
| 重建（摄影测量/3DGS/NeRF） | COLMAP、3DGS、VGGT | 真实场景/人物还原；Kynorbit 的 B 能力 | 需要多视角；动态/遮挡难；纹理与几何受采集限制 | 工具开源；数据许可另计 |
| 驱动/动画 | ARKit/OpenXR blendshape、MediaPipe/ML Kit、AIST++、Rig Retargeting | 实时、生态成熟 | 依赖上游角色有 blendshape/rig；动作恢复有脚滑/遮挡问题 | 多为开源/免费；数据集许可需核验 |

**对当前项目的含义**：

- GNM 是“统计参数化人头”路线里**许可最友好（Apache 2.0）+ 内部解剖最完整**的公开选项，但它只做头。
- MakeHuman 是“许可最干净 + 可离线编译”的全身基模选项，但面部/表情天花板低。
- MetaHuman/CC 是“视觉最快达标”的选项，但与“自主/免费/Android 自研运行时”的目标冲突，需用户明确批准。
- Kynorbit 的重建/场景能力与上述“角色生成”是互补的：场景里需要角色时，角色可以来自 GLB/VRM/GNM/MakeHuman，不必自己训练头模。

---

## 8. 可行技术路线

### 8.1 AvatarForge_PAE：四条路线对比

| 维度 | Route A：GNM 头 + PAE 身体/运行时 | Route B：MakeHuman 全量 target + 自建面部系统 | Route C：商业/DCC 资产 → 离线烘焙 | Route D：自建扫描统计头模 |
|---|---|---|---|---|
| 头部质量上限 | 高（GNM 级） | 中（MakeHuman 级） | 很高（MetaHuman/CC 级） | 高（取决于数据） |
| 身体/绑定 | PAE 现有 MakeHuman 身体 + 20 骨 | 同左 + 需扩展面部骨 | 可整套导入/重定向 | 需自建 |
| 许可 | Apache 2.0（需核验权重/输出条款） | CC0 资产；避开 `mhskel`/`mhw` | 需付费/EULA 核验 | 需扫描数据授权 |
| 工作量 | 中（集成/拓扑/烘焙/ADR） | 大（target 全量接入 + 统计分解 + 面部 rig + 表情） | 中（学习/导出/烘焙） | 很大（数据/训练/标注） |
| 自主性 | 中（依赖 Google 模型） | 高 | 低 | 最高 |
| Android 运行时 | 需离线烘焙头模/表情到 PAHT 新版本 | 需扩展 PAHT（面部骨/表情通道） | 需重定向/烘焙 | 同 B |
| 主要风险 | 头身拓扑/颈缝/发型服装/权重许可 | 天花板、表情 target 不足、牙舌缺失 | 费用、许可、导出限制、与“自研”目标冲突 | 数据获取与周期 |
| 建议 | **先做 Spike（1–2 周）** | **并行做基座/兜底** | 仅 A/B 视觉不达标且用户批准后 | 暂不 |

### 8.2 Route A 的具体 Spike（建议）

**目标**：用最小成本回答“GNM 头能否成为 PAE 的头部来源”。

1. **环境**：WSL `dl_gpu` 或新建 conda env（Python 3.12）；安装 GNM（`pip install -e ".[predict-all]"`）；处理 LLVM（Linux 通常自带；Windows 用 `libllvm-c19`）；权重缓存到本地（GLR ViT-L ~1.6GB、GMR ViT-L ~1.9GB、OpenXR mapper ~2.7MB）。
2. **输入**：3 张原创参考图（正面/3/4/侧面）+ 1 段 5–10 秒视频；不使用私人照片；记录来源/许可。
3. **运行**：GLR → GMR → Fitter（单图 `single_image_preset`、视频 `video_preset`）；导出：头颈网格（OBJ/PLY）、身份/表情/姿态参数、68 blendshape（OpenXR mapper）；用 Mitsuba 或 PAE Host 渲染固定视角。
4. **评估**：
   - 定量：关键点重投影误差、Fitter 收敛、网格拓扑/非流形、UV、贴图、运行时间/显存；
   - 视觉：正面/3/4/侧面/近景，与参考图并排；用户 rubric（像不像、自然不自然、表情是否可用）；
   - 兼容性：与 PAE 身体/颈部的接缝、坐标系/单位、拓扑能否重定向/蒙皮；Android 离线烘焙可行性（头模面数/贴图/表情通道）。
5. **许可**：逐项记录代码（Apache 2.0）、权重（HF/Kaggle 模型卡）、数据（同意的数据/合成数据）、输出（非识别性条款）；确认商用/再分发边界。
6. **停止条件**：若 2 轮修整仍无法达到“可接受的头/脸”，停止 Route A，转 Route B/C；不进入无限调参。
7. **产物**：`GNM-HEAD-SPIKE-REPORT.md` + 证据图 + 参数/哈希/许可表；不直接改 PAHT/Android 冻结路径。

**集成设计要点（Spike 通过后）**：

- 新增 ADR：PAHT 新版本/扩展字段（头模高精度顶点、面部骨/第二调色板、blendshape 通道、贴图/法线/材质），保留旧 PAHT v3 读取兼容；
- 头身连接：颈部接缝、比例、肤色/材质统一；头模可独立 LOD；
- 表情驱动：68 OpenXR blendshape → PAE 面部骨/形态目标；离线烘焙为 PAE 资产；Android 侧只做查表/插值/蒙皮，不跑 Python/TFLite；
- 评估：固定相机/光照/视角 + 关键点/轮廓误差 + 用户 rubric。

### 8.3 Route B 的具体路径（并行/兜底）

1. **全量 target 审计**：对 1,280 个 CC0 target 做逐文件许可/SHA/数据行/影响区域登记（ADR-014 已扫 1,280/1,280，当前只验证 26 个）。
2. **接入面部 target**：head/nose/chin/cheek/eye/mouth/ear 等，建立 face profile；先做 3–5 个命名脸型，再扩到个体化。
3. **统计分解**：对 target 位移向量做 PCA/正交化/区域分组，得到 PAE 自己的 identity 基；处理非加性（逆求解/正则化）。
4. **表情与内部解剖**：优先用 MakeHuman 现有 expression/pose target（若有，需逐文件核验 CC0）；不足则自建 blendshape 或接入 GNM；牙/舌/眼球内构需单独建模。
5. **面部 rig/权重**：jaw/eye/lip/brow 骨或 blendshape；扩展 PAHT；与现有 20 骨 core 兼容。
6. **拟合与评价**：2D 关键点检测（MediaPipe/ML Kit 或 GLR）+ 参数优化；固定视角/关键点误差/用户 rubric。
7. **现实预期**：这条路线得到的是“MakeHuman 级”可控人模，不是 GNM 级；它的价值是许可最干净、可自主迭代、可与 PAE 现有管线融合。

### 8.4 Route C（备选）

- 用 MetaHuman/Character Creator/Blender + 授权扫描/雕刻资产制作目标角色；导出 GLB/FBX → 离线重定向/烘焙到 PAE（或 Kynorbit 浏览器运行时）。
- 前提：用户明确批准费用/EULA；逐项核验导出与商用条款；保留“离线编译、运行时不依赖 DCC”的边界。
- 适合：先拿到“视觉上站得住”的样板（Gate V0），再决定是否自研替代；不适合作为“自主创造”的长期答案。

### 8.5 Kynorbit 侧的路线

- **不改变当前 P1/P2 主线**：TR-005 已 DONE；C-001 返工重评；G-001 M3-C/M3-D/M3-T0；M4-B；M5。
- **C 能力（Dynamic Human）**：H-001（AIST++）仍许可阻塞；G-001 的猫角色是“场景内动态主体”的验证，不是人头。若要做“场景中的人”，建议新实验（如 H-002）：
  - 输入：GLB/VRM 角色（GNM 头 + MakeHuman 身体，或 VRM Avatar Maker）→ Kynorbit Manifest/Three.js 运行时；
  - 评价：与场景的尺度/遮挡/光照/编辑性/性能；不套用 G-001 的猫阈值；不替代 ADR-0014。
- **GNM 在 Kynorbit 的定位**：候选头部/表情先验与拟合工具；需登记权重/许可/体量；只作为实验工具，不作为“真实纹理”的来源。

---

## 9. 分阶段行动建议

### 阶段 0（1 周）：决策与审计

- 产出 `DECISION-MEMO`：三选一（A 主 / B 主 / C 主）+ 是否允许 PAHT 新版本/新 ADR + AvatarForge_PAE 与 Kynorbit 的资源优先级。
- 许可审计表：GNM（代码/权重/数据/输出/非识别条款）、MakeHuman（CC0 资产/AGPL 工具/`mhskel`/`mhw`）、MetaHuman/CC（EULA/费用）。
- 环境预检：WSL Python 3.12 + LLVM；磁盘/显存（ViT-L 权重 ~3.5GB + 缓存）；网络可达性。
- 仓库纪律：所有 Spike 在新分支/独立目录；不改 PAHT v3/Android 冻结路径；不提交权重/大资产。

### 阶段 1（2–3 周）：GNM 头 Spike

- 3 图 + 1 视频；GLR/GMR/Fitter/OpenXR；导出头模/参数/68 blendshape。
- 证据：固定视角渲染、关键点误差、拓扑/UV/贴图检查、运行时间/显存、许可记录。
- 用户视觉评审：正面/3/4/侧面/近景；给出“可用/需修/不可用”。
- 决策：进入集成设计，或转 B/C。

### 阶段 2（3–4 周）：集成与面部子系统设计

- 头身接缝/比例/材质；PAHT 扩展 ADR（顶点/骨/表情/贴图/LOD/兼容策略）；
- 离线烘焙链路：头模 + blendshape → PAE 资产；Android GLES 验证；性能预算（Mali-T860/目标设备）。
- 并行：MakeHuman 全量 target 审计 + 面部 target 接入（Route B 基座）。

### 阶段 3（2–4 周）：视觉 Gate 与收敛

- 固定相机/光照/背景/曝光；正面/左右 3/4/侧面/全身/脸近景；
- 用户 rubric；最多两轮可归因修整；不达标即换路线（停止条件）；
- 产出 Gate V0/V1 证据与决策记录。

### 并行：Kynorbit

- 不打断 P1/P2；C-001 重评、G-001 M3-C/M3-D/M3-T0 按 v0.4；
- 若要做“场景中的人”，单独立项（H-002），复用 GNM/GLB 资产，独立评价。

---

## 10. 风险与未决问题

| # | 风险/未决 | 影响 | 建议 |
|---|---|---|---|
| R1 | GNM Prediction 技术报告未发布，精度/鲁棒性/东亚人脸表现未知 | 高 | Spike 实测；用原创参考图；记录失败案例 |
| R2 | GNM 权重/数据许可细节（Apache 2.0 代码 ≠ 权重/数据条款；非识别性条款） | 高 | 逐项读模型卡/LICENSE/NOTICE；商用/再分发前法务核验 |
| R3 | GNM 头模拓扑与 PAE 身体/PAHT 不兼容；颈缝/比例/材质 | 高 | 先做离线转换/重定向 Spike；新 ADR；保留旧格式 |
| R4 | 发型/服装/皮肤/审美仍不在 GNM 范围 | 高 | 不期待 GNM 解决；Route B/C 或资产管线补齐 |
| R5 | MakeHuman `mhskel`/`mhw` 许可 PENDING；表情/内部解剖不足 | 中高 | 只用 CC0 数据；自建 rig/blendshape；核验 expression target |
| R6 | PAHT v3/20 骨/64B/UBO[22]/JNI 冻结，面部通道无位置 | 高 | 新 ADR/新版本；旧路径兼容；不在旧格式上硬塞 |
| R7 | 本机无 Blender/Substance、8GB VRAM、GPU 串行 | 中 | 明确工具链；必要时安装/批准；任务排队 |
| R8 | Kynorbit held-out 已消耗、M3-T0 无独立验证集；C-001 被拒 | 中高 | 新视频/独立序列；先冻结再评价；不混用 GNM 指标 |
| R9 | 两条线争抢时间/注意力；治理开销 | 中高 | 明确优先级；阶段 0 决策；减少并行大改 |
| R10 | GNM 生成/拟合结果被误当作“真实参考” | 中 | 遵守 ADR-0014；GNM 输出标 inferred/生成，不替代观测像素 |
| R11 | FLAME/SMPL-X/MetaHuman 等许可误判 | 中 | 逐项核验；不把“可下载”当“可商用” |

**待用户拍板**：

1. AvatarForge_PAE 头部主路线：A（GNM 头）/ B（MakeHuman 全量 target）/ C（商业 DCC）？
2. 是否批准为 PAHT 新增面部/表情/高精度资产版本与新 ADR？
3. AvatarForge_PAE 与 Kynorbit 的资源优先级（阶段 1–3 期间）？
4. 是否允许为 Route C 评估付费工具/资产（仅在 A/B 不达标时）？
5. Kynorbit 是否要立项“场景内数字人”（H-002），还是保持 G-001 猫/H-001 动作？

---

## 11. 结论

- **GNM 证明了“数据驱动统计模型 + 感知拟合”是头部精细控制的正确范式**；它的成功来自数据、解耦、内部解剖、拟合闭环与聚焦（先只做头），不是来自某个算法技巧。
- **PAE 的“读取 MakeHuman → 编译成自己的 PAHT”方向是对的**，工程管线（离线编译、溯源、确定性、真机运行时）也是真实资产；但它只转化了网格与少量 target，没有把 MakeHuman 的 morph 库变成统计形变基，没有建立面部/表情/内部解剖子系统，也没有拟合/评价闭环；许可证又切掉了原模型的 rig/weights，运行时格式在模型做好前冻结，Stage1 头模停在 Host。
- **Kynorbit 与两者不在同一层**：它是场景/世界平台，C 能力当前是 2D cutout 猫与规划中的 H-001；GNM 可作为未来场景内数字人的候选组件，但不应混入 G-001 的保真评价。
- **下一步不是继续在脸上做程序化调参**，而是：① 做 GNM 头 Spike（Route A）；② 并行补 MakeHuman 全量 target/统计基（Route B）；③ 为面部/表情/PAHT 新版本立 ADR；④ 建立定量拟合与评价闭环；⑤ 用用户 rubric 和停止条件控制收敛；⑥ 明确 AvatarForge_PAE 与 Kynorbit 的优先级。

> 一句话：**PAE 已经学会了“读模型”，下一步要学的是“读形变空间、建面部系统、做拟合闭环、让运行时为模型让路”。**

---

## 附录 A：证据索引

### A.1 公开资料

- GNM 仓库：<https://github.com/google/GNM>
- GNM Prediction README：<https://github.com/google/GNM/blob/main/gnm/prediction/README.md>
- GNM Head 论文：<https://arxiv.org/abs/2607.23687>（v3, 2026-09-11）
- GNM 项目页：<https://google.github.io/GNM/>
- 二手报道：新浪财经《谷歌发布GNM Prediction 开放GNM Head模型》；搜狐《谷歌推出GNM模型》；腾讯云开发者社区《GNM：给人体写一份「基因组」，先从一颗头开始》（2026-12-19）；百家号《Google GNM: 636 个参数捏出一张会动的脸》

### A.2 本地：AvatarForge_PAE

- `README.md`
- `AI_IMPLEMENTATION_BRIEF_2026-12-10.md`
- `handoff/HANDOFF_AvatarForge_PAE_v2.0.md`
- `handoff/3D数字人推进方案_骨骼_渲染_纹理_2026-12-06.md`
- `repos/ProceduralAvatarEngine/docs/architecture-decisions/ADR-014-offline-compiled-human-base-topology.md`
- `repos/ProceduralAvatarEngine/docs/roadmap/PAE-PROCEDURAL-HUMAN-GENERATION-MASTER-PLAN.md`
- `repos/ProceduralAvatarEngine/docs/roadmap/PAE-HUMAN-GENERATION-STATUS.md`
- `repos/ProceduralAvatarEngine/docs/phases/VR-1B/10-geometry-recovery-stage1-head-face-report.md`
- `repos/ProceduralAvatarEngine/docs/phases/anatomy-driven-geometry-poc/07-open-issues.md`
- `repos/ProceduralAvatarEngine/tools/human-template-poc/host/src/wp7_face_recovery_main.cpp`

### A.3 本地：Kynorbit

- `START_HERE.md`
- `00-program/CHARTER.md`
- `00-program/SCOPE.md`
- `00-program/EXECUTION-STRATEGY-v0.4.md`
- `00-program/REFERENCE-BASELINE-v1.2.md`
- `04-experiments/G-001-VIDEO-GAME-SCENE/README.md`
- `04-experiments/R-001-ETH3D/TR-005-MULTI-SCENE-REPORT.md`

### A.4 关键数字速查

| 项 | 值 | 来源 |
|---|---|---|
| GNM Head 顶点 | 约 17,821 | `[报道]` |
| GNM 身份/表情/关节 | 253 / 383（报道 382）/ 4×3 | `[公开]` / `[报道]` |
| GNM GLR 关键点 | 729 + sigma | `[公开]` |
| GNM GMR 权重 | ViT-L ~1.9GB；GLR ~1.6GB；edge_xxs ~33MB | `[公开]` |
| GNM OpenXR | 383 → 68 blendshape | `[公开]` |
| PAE PAHT v3 | 13,380 顶点 / 13,378 quad / 20 骨 | `[本地]` |
| PAE Stage1 头模 | 20,222 顶点 / 14,398 面（Host-only） | `[本地]` |
| PAE MakeHuman target | 1,280/1,280 CC0 命中；验证 26；接入 18 体型 + 1 脸部宏观 | `[本地]` |
| PAE wired 参数 | 9 个；`spine-curve` 0.000mm | `[本地]` |
| PAE 眼球 proxy | 1,064 顶点 / 1,020 面；R3 PARTIAL（66 穿面/29 隐藏） | `[本地]` |
| Kynorbit G-001 M3-B dev | full 25.321/0.9348/0.1021；static 29.491；dynamic 14.184/0.3930/0.2906；7/9 | `[本地]` |
| Kynorbit M3-T0 | 361 帧 / 30 已用 / 331 未用 / 保护带候选 0 | `[本地]` |

---

## 附录 B：术语表

- **3DMM**：3D Morphable Model，参数化统计形变模型；用低维参数表示形状/表情变化。
- **blendshape**：预定义的形变目标，按权重混合驱动表情/口型；OpenXR 定义 68 个面部通道。
- **GNM**：Generative aNthropometric Model，Google 的参数化人体模型生态；当前含 GNM Head 与 GNM Prediction。
- **GLR / GMR**：GNM 的 2D 关键点回归器 / 3D 网格参数回归器。
- **Fitter**：GNM 的 JAX 优化拟合器。
- **PAHT**：PAE 自有二进制人体模板格式（当前 v3）。
- **PAE**：ProceduralAvatarEngine，AvatarForge_PAE 的 C++/Android 运行时子项目。
- **ADR / Gate / held-out**：架构决策记录 / 验收门 / 冻结后只评一次的留出集。
- **ADR-0014**：Kynorbit 的纹理真实性硬性要求。
