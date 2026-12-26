# Kynorbit Portal V3.2 — Information Design & Visual Language Refactoring 报告（2026-12-26）

> 状态更新（2026-12-27 修正）：**PR #37 已于 2026-12-26 合并到 `master`**（Squash 合并提交 `dcb6e83570dcea46ba67afdc7fe8b646960e6652`）；合并后 CI `Kynorbit Program Validation`（Run `51919002702`）与 `Deploy Kynorbit Project Portal`（Run `51919002663`）均为 **success**，线上 Pages 已验证更新到 `dcb6e83`。远端分支因仓库 `delete_branch_on_merge` 设置由系统自动删除。原“未合并”描述是 V3.2 报告生成时点的状态，已按实际结果修正。
> 改造前后截图对照：[portal-preview/v3.2-information/compare.html](portal-preview/v3.2-information/compare.html)（50 张图，全部可加载）。
> 设计系统：[DESIGN.md](../DESIGN.md) · 产品事实：[PRODUCT.md](../PRODUCT.md) · 权威架构：[ARCHITECTURE-BLUEPRINT-v0.2.md](../00-program/ARCHITECTURE-BLUEPRINT-v0.2.md) §3.1

## 0. 结论速览

本轮不是换色或换字体，而是对**信息表达与图形语言**做系统重构：让第一次访问的技术人员能看懂 Kynorbit 是什么、由哪些真实模块组成、模块如何协作、核心技术如何工作、VS001 如何从输入走到交付、哪些已完成/未完成、每个结论对应哪段代码或哪份证据。

- **P0 架构图**：保持 Layered Topology Map，但修正了三处事实性问题——① 层定义改回权威蓝图 §3.1（L4 表示加载/转换、L5 Viewer Runtime；评价与反馈改为非编号跨层带 **FB**，不再冒充 L5）；② 25 个模块全部列出实现代码文件，**规划/延后模块不伪造代码**（VGGT、Gaussian RT、原生 Poisson、对象编辑均无实现代码文件，以虚线框 + 成熟度标签区分）；③ 34 条依赖逐条标注证据等级：**代码实证 8 / Schema 契约 3 / 文档约定 18 / 规划未实现 5**，其中代码与 Schema 依赖由生成器在真实源码中匹配证据字符串（匹配失败则构建失败）。交互改为「点击层突出本层、弱化他层（保留上下文）」，新增「局部关系」视图与「规划依赖」开关。
- **P0 首页**：从「仪表盘式展示」改为产品叙事：Hero 直接给出 Create / Reconstruct / Organize / Experience 四项能力及**真实状态**（C-001 REJECTED、R-001 PARTIAL、VS2-01 DONE、VS2-03 DONE / VS2-06 DEFERRED），右侧为真实 Viewer 三维场景视口；新增「它解决什么问题 → 平台机制 → 真实实现/证据」三栏，以及「长期愿景 / 当前已交付 / 下一目标」三列明确分离；移除重复台账大表，首页高度 8,727 → 4,137 px。
- **P1 多模板技术原理图**（不再用一种模板解释所有问题）：表示分支流程（Images→Poses→点云/Mesh 两条分支→评价）、同机位几何对照（4 个真实相机预设 + 同步平移 + 1×–4× 缩放 + 局部放大镜 + 左右图层切换）、空间坐标与包围盒实测示意（读取审计 JSON，+Z-up→+Y-up、25,217 离群点如何拉大 AABB）、VS001 系统协作时序（6 泳道 / 8 消息，第 8 步尚未发生）、项目状态机（8 状态 / 9 Gate 迁移，节点内为注册表实时项目）、阶段 + Gate 路线图与 VS2 任务依赖链。
- **P1 VS001 流程**：保留 7 站 GSAP 流水线与真实材料胶片条；新增协作时序图，把「已执行」与「尚未发生的 VS2-04 人工验收」明确分开。
- **P2 页面**：`experiments.html`（三种原理图 + 7 实验筛选）、`roadmap.html`（阶段/Gate/任务依赖/静态详情）、`projects.html`（状态机 + 关键进展 + 人工验收记录 + 实验台账 + 项目组合）全部重构；`strategy.html` 与 `glossary.html` 仅统一到 spatial 主题与 masthead，内容未动。全站 8 页统一使用 `data-sheet="spatial"`，解决 V3.1 遗留的跨页主题不一致。
- **质量与验收**：`test_portal_browser.mjs` **PASS**（8 路由 × 1440/390，16 项版式检查，31 张测试截图，0 console error）；`validate_program.py` / `validate_portal.py` / `generate_dashboard.py --check` 全部 PASS；Hallmark `sloplint` **0 FAIL / 0 REFLEX / 0 WARN**；Impeccable 静态 6 页 **0 warnings**（6 advisories），渲染 URL 扫描 6 页 × 双视口仅剩 delivery 的数据驱动 `DONE` 重复 1 条（已接受例外），其余页面 **0 warnings**。
- **边界未变**：Stage 2 Gate `NOT_PASSED`、VS2-04 `WAITING_USER`、R-001 `PARTIAL`、C-001 `REJECTED`、H-001/D-001 `BLOCKED_LICENSE`、R-003 `BASELINE_ONLY`、R-002 `PLANNED`；F1@5cm 0.824972 仅属 fused point cloud；ETH3D 仅限非商业研究（CC BY-NC-SA 4.0）。未改任何注册表、Backlog、实验结论、人工验收或许可。

## 1. Phase 1 现状审查：发现并修正的三处事实性问题

审查 `master`（经 V3.1 分支）页面、图解引擎、`portal-content.json`、`generate_dashboard.py`、权威架构蓝图、Schema、Viewer 源码与 `kynorbit_lab` 包后确认：

1. **层定义与权威蓝图不一致**：`ARCHITECTURE-BLUEPRINT-v0.2.md §3.1` 定义 L0 任务规格、L1 Runner、L2 专业管线、L3 资产/场景/溯源/许可/质量、L4 原生表示渲染/转换/校验、L5 Viewer/Runtime/Edit/Interact/Report，并在 L5 之后单列 `Evaluation Feedback → Repair Task → Re-run`。V3.1 门户把 L5 改成评价反馈、把 Viewer 塞进 L4，与蓝图冲突。V3.2 已改回：L0–L5 与蓝图逐层对齐，评价/CI/人工验收/修复重跑放入非编号 **FB 跨层反馈带**（详情明确标注「跨层闭环，非第 7 层」）。
2. **实现代码与模块状态被混写**：仓库中 **R-002（VGGT）、H-001（Pose/Rig）、D-001（KITTI-360）没有任何 Python 实现脚本**；`native_poisson`（VS2-05）与 `editing`（VS2-06）为 DEFERRED，`gaussian_runtime` 为 PLANNED。V3.2 为每个模块单列 `code_files`，上述 6 个模块代码文件为空并在节点/表格/详情中显式标注「仓库中暂无实现代码」；`C-001`（REJECTED）与 `R-003`（BASELINE_ONLY）虽有实验脚本，但成熟度分别标为「阻塞/未通过」「实验验证中」，不冒充平台能力。
3. **依赖关系缺少证据分级**：原 31 条 `depends_on` 全部画成同一种线。逐条核对后重写为 34 条带证据的依赖：`kynorbit_runner.py` 直接 `from kynorbit_lab import contracts`（代码实证）；`scene_package.py` 直接 import `contracts`、`DatasetResolver`、`build_runtime_scene_document`；`runtime_scene.py` 接收 `source_scene_manifest`；`run_r003_3dgs.py` 读取 COLMAP 位姿与 `points3D.txt`；`viewer/src/main.ts` 直接 import PLY/GLB loader、runtime-scene-adapter 并调用 `validateSceneManifest`。无法在代码中证实的跨进程/外部工具关系一律降为「文档约定」虚线；涉及 PLANNED/DEFERRED 模块的 5 条依赖降为「规划未实现」点线。

## 2. 修改文件与核心实现

### 2.1 数据与生成器

- `docs/data/portal-content.json`
  - `architecture_diagram` 重写：`source_ref`、6 个 `layers`（每层含 `tag_name` / `tag_role`）、`feedback_group`（FB）、25 个模块（新增 `code_files` / `contract_files` / `dep_details`）、8 条跨层边、每层职责说明。
  - 新增 `principles`：`sequence`（6 泳道 + 8 消息，m8 为 pending / `task:VS2-04`）、`state_machine`（8 状态 + 9 迁移，状态 `bind` 到真实注册表/任务状态）、`geometry_compare` 视图配置由生成器补齐、`spatial_frame` 由生成器从审计 JSON 读取。
- `scripts/generate_dashboard.py`
  - 新增 `MATURITY_META` / `maturity_of()`：由解析后的真实状态推导 `active / research / planned / blocked / waiting`。
  - `build_architecture_diagram`：校验 25 个模块、唯一 ID、所有代码/证据/契约路径存在；校验每条依赖的 `kind` 与证据文件；对 `code` / `schema` 依赖在真实源码中匹配 `pattern` 字符串，不匹配即抛 `RuntimeError`；推导有效 `kind`（规划模块的依赖自动降为 `planned`）；输出 `dep_relations`、`dependents`、`summary`（模块数、依赖数、各等级计数、成熟度分布、代码文件清单）。
  - 新增 `build_principles`：解析时序泳道/消息状态与证据；按 `bind` 把真实实验与 VS2 任务填入状态机各状态（当前：PLANNED=R-002、BLOCKED_LICENSE=H-001/D-001、IN_PROGRESS=G-001、BASELINE_ONLY=R-003、REJECTED=C-001、PARTIAL=R-001、WAITING_USER=VS2-04、DONE=VS2-01/02/03）；直接读取 `ply-glb-consistency-audit.json` 与 `review-captures.json` 生成 `spatial_frame` 与 `geometry_compare`（F1@5cm 0.824972、25,217 离群点、AABB、IoU、四元数、尺度状态均来自文件而非手写）。
  - 8 页全部生成 `data-sheet="spatial"` 并加载 `portal-principles.js`。

### 2.2 前端

- `docs/assets/portal-spatial.js`：架构图重写——7 条带（L0–L5 + FB）、节点成熟度样式（规划/延后虚线框、阻塞红边、等待琥珀边）、依赖分级线型与两个开关（「依赖连线」「规划依赖」）、8 步播放（6 层 + FB + 反馈闭环）、层聚焦（突出本层、弱化他层，`!important` 覆盖 GSAP 内联透明度）、局部关系视图（仅保留选中模块及其直接上下游与边）、全宽双列详情（职责/输入/输出、上下游依赖证据等级与跳转、实现代码、契约/证据）、移动端 7 段手风琴。
- `docs/assets/portal-principles.js`（新增，导出 `window.KynorbitPrinciples`）：6 个模板与共用播放器 `createPlayer`（GSAP 时间轴、播放/暂停/单步/重播/复位、reduced-motion 静态降级、键盘可操作）：
  1. `mountGeometryCompare`：真实同机位截图双面板、4 相机预设、左右图层切换（点云/GLB/同框）、同步平移（指针/方向键）、1×–4× 缩放、局部放大镜（默认落在主体区域，指针移动同步定位）、对照表与审计来源。
  2. `mountRepresentationFlow`：5 阶段分支流程（Poses 分叉到 Point Cloud 与 Mesh，再汇入 Evaluation），真实缩略图、指标与证据。
  3. `mountSequence`：6 泳道 / 8 消息时序图；第 8 步琥珀虚线并标注「尚未发生 · 等待人工」，点击消息/泳道查看输入输出与代码证据。
  4. `mountStateMachine`：8 状态 / 9 迁移，编号徽标 + 迁移条件清单，节点内实时项目；点击查看进入/离开条件与证据。
  5. `mountSpatialBounds`：按实测 AABB 等比例绘制俯视 X–Z 图，左侧 +Z-up → +Y-up 轴映射与四元数，4 步揭示源坐标、旋转、AABB 叠加、1%–99% 核心范围与离群点；图元可点击。
  6. `mountRoadmapFlow`：Stage 0–4 卡片 + Gate 菱形（PASS / NOT_PASSED / PLANNED 在卡片上方标注，不与下一阶段重叠）、9 条连接、点击阶段/Gate 查看完整详情。
- `docs/assets/portal.js`：重写 `home`、`architecture`、`experiments`、`projects`、`roadmap`，更新 `delivery`（插入时序章节）、`strategy` / `glossary`（统一 masthead）、`wire()`（新挂载）；新增 `renderTaskChain`（解析 Backlog `dependency` 字段生成 VS2 依赖链）；`badge()` 补充 `WAITING_USER` / `DONE` / `DEFERRED` 等中文标签；导航「项目组合」改为「项目状态」。
- `docs/assets/portal-spatial.css`：新增架构成熟度/分级依赖/层聚焦/局部关系、几何对照、6 个原理模板、首页新组件、状态页、任务链、移动端触控（全部交互控件最小 44×44px）与 reduced-motion 规则；V3.2 追加部分颜色全部 Token 化、间距统一 4px 栅格。

### 2.3 测试、校验与静态资源

- `scripts/validate_portal.py`：校验所有页面 `data-sheet="spatial"` 与 `portal-principles.js`；架构 6 层 + FB、≥25 模块、8 种真实状态、5 种成熟度、4 个规划模块无代码文件、代码/规划依赖数量下限、依赖计数一致；时序 6 泳道/8 消息/唯一 pending 绑定 `WAITING_USER`；状态机 8 状态/9 迁移及每个状态的真实项目集合精确匹配；几何对照 4 预设 × 3 图层文件存在；空间审计 F1=0.824972、离群点=25,217。
- `scripts/test_portal_browser.mjs`：重写并扩展为覆盖 8 路由 × 双视口、7 类图解（loop / architecture / pipeline / sequence / representation / geometry / bounds / state / roadmap）的控制、点击、键盘、层聚焦透明度（实测计算样式）、局部关系、依赖开关、移动端手风琴与纵向堆叠、reduced-motion、无 JS 回退、内部链接 200。
- `.github/workflows/validate.yml`：增加 `node --check docs/assets/portal-principles.js`。
- 新增真实静态资源：`docs/assets/evidence/` 下 `pc-{iso,front,right,top}.png`、`glb-{iso,front,right,top}.png`、`both-{iso,front,right,top}.png`、`coordinate-scale-panels.png`，全部直接复制自 `viewer/evidence/vs001-runtime-scene/review-packet/`（无修改）。
- 截图对照：`09-dashboard/portal-preview/v3.2-information/`（`before/` 21 张、`after/` 30 张、`compare.html`）。

## 3. 六层架构真实模块清单及来源

- **层定义来源**：`00-program/ARCHITECTURE-BLUEPRINT-v0.2.md §3.1`（L0–L5 + Evaluation Feedback 闭环）。
- **模块与状态来源**：`scripts/generate_dashboard.py` 从 `PROJECT-STATUS.json`、`04-experiments/EXPERIMENT-REGISTRY.json`、`00-program/ACTIVE-BACKLOG.md`、`09-dashboard/HUMAN-ACCEPTANCE.json` 解析；`code_files` / `evidence` 为仓库真实路径，生成器逐一校验存在性。
- **汇总**：25 个模块；成熟度：已接入/平台活动 13、实验验证中 4、规划/延后 4、许可阻塞/未通过 3、等待人工验收 1；依赖 34 条（代码实证 8 / Schema 契约 3 / 文档约定 18 / 规划未实现 5）；涉及 32 个代码/契约文件。

| 分组 | 模块 | 成熟度 | 真实状态 | 实现代码（简名） | 关键依赖（证据等级） | 主要证据 |
|---|---|---|---|---|---|---|
| L0 | `brief` 任务目标 | 已接入 / 平台活动 | ACTIVE | 无（规划/延后/阻塞） | — | `VERTICAL-SLICE-001.md`、`run-spec.schema.json` |
| L0 | `rights` 权利边界 | 已接入 / 平台活动 | ACTIVE | 无（规划/延后/阻塞） | brief(文档) | `DATASET-REGISTRY.json`、`SCOPE.md` |
| L1 | `preflight` 预检 | 已接入 / 平台活动 | ACTIVE | `datasets.py`、`contracts.py` +1 | rights(文档) | `G0-CLOSEOUT-REPORT.md`、`dataset-manifest.schema.json` |
| L1 | `runner` Runner | 已接入 / 平台活动 | ACTIVE | `kynorbit_runner.py` | brief(Schema)、preflight(代码) | `kynorbit_runner.py`、`DEVELOPMENT-WORKFLOW-v1.0.md` |
| L1 | `resource` 资源记录 | 已接入 / 平台活动 | ACTIVE | 无（规划/延后/阻塞） | runner(文档) | `DEVELOPMENT-WORKFLOW-v1.0.md`、`GPU-JOB-STATUS.json` |
| L2 | `colmap` COLMAP | 实验验证中 | PARTIAL | `run_colmap_sparse.py`、`run_r001_mvs.py` | preflight(文档) | `README.md`、`G0-CLOSEOUT-REPORT.md` |
| L2 | `vggt` VGGT | 规划 / 延后 | PLANNED | 无（规划/延后/阻塞） | rights(规划)、preflight(规划) | `README.md`、`ACCEPTANCE.md` |
| L2 | `gaussian` 3DGS | 实验验证中 | BASELINE_ONLY | `run_r003_3dgs.py`、`r003_lpips_eval.py` | colmap(代码) | `README.md`、`TR-003-3DGS-CONTROLLED-RUN.md` |
| L2 | `blender` Blender | 许可阻塞 / 未通过 | REJECTED | `c001_editability_audit.py`、`c001_task_suite.py` | brief(文档) | `README.md`、`ACCEPTANCE.md` |
| L2 | `video_scene` 视频场景 | 实验验证中 | IN_PROGRESS | `g001_m2_static_scene.py`、`g001_m3_dynamic_subject.py` | rights(文档) | `README.md`、`ACCEPTANCE.md` |
| L2 | `pose_rig` Pose/Rig | 许可阻塞 / 未通过 | BLOCKED_LICENSE | 无（规划/延后/阻塞） | rights(文档) | `README.md`、`ACCEPTANCE.md` |
| L2 | `road_scene` 道路融合 | 许可阻塞 / 未通过 | BLOCKED_LICENSE | 无（规划/延后/阻塞） | rights(文档)、preflight(文档) | `README.md`、`ACCEPTANCE.md` |
| L3 | `scene_package` Scene Pkg | 已接入 / 平台活动 | DONE | `build_scene_package.py`、`scene_package.py` +1 | preflight(代码)、governance(代码) | `RT-004-PRODUCTION-CONTRACT.md`、`README.md` |
| L3 | `runtime_scene` Runtime Scene | 已接入 / 平台活动 | DONE | `runtime_scene.py`、`build_runtime_scene_document.py` +1 | scene_package(Schema) | `RT-004-PRODUCTION-CONTRACT.md`、`GEOMETRY-AUDIT.md` |
| L3 | `governance` 契约校验 | 已接入 / 平台活动 | ACTIVE | `contracts.py` | preflight(代码) | `DATASET-REGISTRY.json`、`HUMAN-ACCEPTANCE.json` |
| L3 | `registries` Registry | 已接入 / 平台活动 | ACTIVE | `project-registry.schema.json`、`validate_program.py` | brief(文档) | `PROJECT-REGISTRY.json`、`EXPERIMENT-REGISTRY.json` |
| L4 | `pointcloud_glb` PLY/GLB | 已接入 / 平台活动 | DONE | `ply.ts`、`glb.ts` +2 | colmap(文档) | `GEOMETRY-AUDIT.md`、`README.md` |
| L4 | `native_poisson` 原生 Poisson | 规划 / 延后 | DEFERRED | 无（规划/延后/阻塞） | pointcloud_glb(规划) | `ACTIVE-BACKLOG.md`、`GEOMETRY-AUDIT.md` |
| L4 | `gaussian_runtime` Gaussian RT | 规划 / 延后 | PLANNED | 无（规划/延后/阻塞） | gaussian(规划) | `DELIVERY-ROADMAP-v1.0.md`、`README.md` |
| L5 | `viewer` Viewer | 已接入 / 平台活动 | DONE | `main.ts`、`runtime-scene-adapter.ts` +2 | pointcloud_glb(代码)、runtime_scene(代码)、scene_package(代码) | `README.md`、`README.md` |
| L5 | `editing` 对象编辑 | 规划 / 延后 | DEFERRED | 无（规划/延后/阻塞） | viewer(规划) | `ACTIVE-BACKLOG.md`、`PROJECT-STRATEGY-v1.0.md` |
| FB | `ci_tests` CI 测试 | 已接入 / 平台活动 | ACTIVE | `validate.yml`、`validate_program.py` +1 | runner(文档)、viewer(文档) | `validate.yml`、`pages.yml` |
| FB | `quality_reports` 质量报告 | 实验验证中 | PARTIAL | `quality-report.schema.json`、`contracts.py` | colmap(文档)、governance(Schema) | `G0-CLOSEOUT-REPORT.md`、`GEOMETRY-AUDIT.md` |
| FB | `human_acceptance` 人工验收 | 等待人工决定 | WAITING_USER | `HUMAN-ACCEPTANCE.json` | viewer(文档)、quality_reports(文档) | `HUMAN-ACCEPTANCE.json`、`HUMAN-ACCEPTANCE-FORM.md` |
| FB | `repair_loop` 修复重跑 | 已接入 / 平台活动 | ACTIVE | 无（规划/延后/阻塞） | human_acceptance(文档)、ci_tests(文档) | `DEVELOPMENT-WORKFLOW-v1.0.md`、`PLAN-CHANGELOG.md` |

> 说明：`depends_on` 语义为「本模块运行/实现所依赖的上游模块」。`contract` 表示文档/工作流/外部工具 argv 约定，未见代码直接 import，绘制为虚线，不冒充代码级依赖；`planned` 表示任一端为 PLANNED/DEFERRED 的声明依赖，绘制为紫色点线，默认显示但可一键隐藏。

## 4. 新旧架构图对比

| 维度 | V3.1（改造前） | V3.2（改造后） |
|---|---|---|
| 层定义 | 自定 6 层：L4 含 Viewer，L5 被改为 Evaluation & Feedback | 与蓝图 §3.1 一致：L4 表示加载/转换/校验，L5 Viewer/Runtime；评价/CI/人工验收/修复重跑为非编号 FB 跨层带 |
| 节点与信息 | 25 个节点，仅状态码与色调；未区分是否有实现代码 | 25 个节点 + 成熟度标签（已接入/实验/规划/阻塞/验收）；规划/延后为虚线框；点击显示实现代码/契约/证据与依赖等级 |
| 依赖 | 31 条同一种细曲线 | 34 条，4 种证据等级（代码 8 实线 / Schema 3 点划线 / 文档 18 虚线 / 规划 5 点线），生成器逐条校验源码字符串；两个开关 |
| 层交互 | 点击层折叠其余五层（只渲染本层 7 个模块） | 点击层突出本层、弱化其余层（保留全部 25 个模块上下文，实测不透明度 1.0 vs 0.2）；另有「局部关系」仅保留选中模块直接上下游 |
| 播放 | 6 步（仅 6 层） | 8 步：L0→L1→L2→L3→L4→L5→FB→反馈闭环（橙色 FB→L1、紫色 L0→FB） |
| 追溯 | 仅模块证据链接 | 新增 25 行「模块—代码—证据追溯表」+ 概览中的成熟度/依赖等级统计 |
| 移动端 | 6 层手风琴 | 7 段手风琴（6 层 + FB），节点显示机器状态 + 成熟度 |

对照截图：[compare.html](portal-preview/v3.2-information/compare.html)（architecture 首屏/整页/移动 + 播放/选中/层聚焦前后并排 + 局部关系）。

## 5. 首页与核心页面截图

全部位于 `09-dashboard/portal-preview/v3.2-information/`，对照页并排展示：

- **首页**：`before/index-{hero-viewport,desktop,mobile}.jpg` ↔ `after/index-{hero-viewport,desktop,mobile}.jpg`。新增四能力真实状态轨、问题→机制三栏、愿景/已交付/下一目标三列；高度 8,727 → 4,137 px。
- **架构**：`after/architecture-{hero-viewport,desktop,mobile,playing,selected,local-relation,layer-focus}.jpg`。
- **VS001 交付**：`after/delivery-{hero-viewport,desktop,mobile,pipeline,sequence}.jpg`。
- **实验地图**：`after/experiments-{hero-viewport,desktop,mobile,representation-flow,geometry-compare,geometry-active,spatial-bounds}.jpg`。
- **路线**：`after/roadmap-{hero-viewport,desktop,mobile,flow}.jpg`。
- **项目状态**：`after/projects-{hero-viewport,desktop,mobile,state-machine}.jpg`。

## 6. 动态交互演示证据（真实浏览器）

- **架构图**：8 步播放/暂停/单步/重播/复位；粒子沿 6 条主干 + 反馈路径运动，暂停即停；层聚焦突出 L2 并弱化其余 6 带；选中 Viewer 后「局部关系」仅保留 Viewer + 3 个上游（PLY/GLB、Runtime Scene、Scene Pkg）与 3 条代码实证边；「依赖连线」「规划依赖」开关分别隐藏 34 条/5 条曲线。
- **同机位对照**：4 预设切换真实 `pc-*` / `glb-*` 截图；左右可切换 点云 / GLB / 同框；缩放 1×→2×（测试校验 1.5× 状态）与同步平移；放大镜默认在主体区域显示真实放大像素，移动指针同步更新两侧；复位恢复 Front + 1× + 点云/GLB。
- **表示分支流程**：5 阶段播放/单步，点云与 Mesh 并列分叉；点击 Point Cloud 显示 F1 0.824972「仅适用于 fused point cloud」，点击 Mesh 显示「没有官方 F1」且不出现点云 F1 指标。
- **系统协作时序**：8 步逐条绘制；第 8 步为琥珀虚线 pending，`data-state` 与详情明确「尚未发生 · 等待人工」；点击泳道查看对应模块职责/状态/代码。
- **状态机**：9 步按 Gate 条件迁移；编号 1–9 与下方条件清单对应；点击 PARTIAL 显示 R-001 与离开条件，点击 WAITING_USER 显示 VS2-04 与「负责人独立验收 PASS」条件。
- **空间包围盒**：4 步揭示 +Z-up、绕 X −90° 四元数、真实 AABB、1%–99% 核心范围与 25,217 离群点；点击图元显示实测 min/max/尺寸。
- **路线图**：5 阶段 + 5 Gate 顺序点亮；点击 Stage 2 显示「为什么做 / 出口 Gate / VS2-04 / 前置依赖」，点击 Gate 显示 NOT_PASSED；VS2 任务链 6 节点（VS2-05/06 虚线延后，VS2-06 另标外部输入）。
- **VS001 流水线**：保留 7 站时间轴、真实胶片条、点云/Mesh 证据切换、预处理对齐图与 `userPinned` 行为。
- **降级**：`prefers-reduced-motion` 下 9 个时间轴图解全部直接到达终态（7/8/7/8/5/4/5/9），粒子层 `display:none`，点击仍可用；几何对照为静态；无 JS 时 `<noscript>` 保留关键事实与仓库链接。

## 7. 桌面端与移动端验收结果

**自动浏览器测试**（`node scripts/test_portal_browser.mjs`，Chrome 159 headless，1440×1000 与 390×844）：

- **PASS**：8 路由 × 双视口 = **16 项版式检查**；**31 张测试截图**；**0 console error / pageerror**；8 个内部 `.html` 链接全部 200；键盘 Tab 焦点环、Enter 激活节点通过；数据加载失败回退框通过；无 JS 回退通过；移动端导航切换通过。
- **版式与可读性实测**（`v32-metrics`）：8 页全部 `data-sheet="spatial"`；正文对比度 **17.29:1**、h1 **18.64:1**、抽样次级文字 **7.50–16.06:1**（均 ≥ WCAG AA 4.5）；桌面与移动横向溢出均为 **0**；IBM Plex Sans / Mono 均 `document.fonts.check = true`。
- **移动端触控**：8 页所有可见按钮 / `.btn` / `.sp-media-tab` 最小高度 **44px**、最小宽度 **44px**（已修复几何图层标签 28px 与 `.btn` 39px 的问题）。
- **移动端图解**：loop 与 pipeline 仍为纵向 SVG；架构 7 段手风琴（L0 默认展开，切到 L2 展开 7 模块，点击 COLMAP 显示详情）；时序 8 条消息按钮，点击 m8 显示「尚未发生」；表示流程 5 阶段堆叠；空间包围盒 4 步摘要；几何对照两面板纵向堆叠；路线 5 阶段列表；状态机 8 状态列表可点开 R-001。
- **性能（本机 headless，仅记录）**：DCL 14–97 ms；JS 传输约 364.6 KB（含 GSAP、旧 `portal-diagrams.js` 兼容加载、spatial 与 principles）；总传输首页 1.06 MB、架构/路线/项目约 0.81 MB、实验 2.16 MB、交付 2.75 MB（真实截图与字体占主要部分）。未测真机、Safari、Firefox 或 GPU 帧率。

**截图证据**：`after/` 30 张（6 页 1440 首屏 + 整页、6 页 390 整页、架构 5 状态、7 个新图解、几何激活态）；`before/` 21 张；对照页 50 张图全部 `naturalWidth > 0`。

## 8. 自动化测试、校验与 Skill 实际参与

### 8.1 必跑命令

| 命令 | 结果 |
|---|---|
| `python scripts/generate_dashboard.py` | PASS（projects=7 experiments=7 datasets=4 stages=5） |
| `python scripts/generate_dashboard.py --check` | PASS |
| `python scripts/validate_program.py` | PASS |
| `python scripts/validate_portal.py` | PASS（6 层架构 + FB、7 节点流程、5 阶段原理、时序/状态机/几何/审计校验全部通过） |
| `node --check docs/assets/portal.js` / `portal-spatial.js` / `portal-principles.js` / `portal-diagrams.js` / `scripts/test_portal_browser.mjs` | PASS |
| `node scripts/test_portal_browser.mjs` | **PASS**（16 项版式检查、31 张截图、0 错误） |
| `git diff --check` | PASS |

### 8.2 Hallmark / Impeccable 实际参与

- **Hallmark v2.0.0**：沿用「Precision Digital Twin Workbench」方向并对新增模板执行 `sloplint docs/assets/portal-spatial.css --genre modern-minimal --json`：V3.2 初稿 4 FAIL（3 处颜色字面量 + uppercase eyebrow）/ 28 REFLEX（间距不在 4px 栅格）；全部整改后 **0 FAIL / 0 REFLEX / 0 WARN**（新增颜色进 `:root` Token、间距归 4px、等宽标签改无衬线、eyebrow 去掉大写与字距）。
- **Impeccable v4.13.20**：`detect` 静态 6 页 → **0 warnings**（仅 6 条非阻塞 `design-system-color` advisory）；渲染 URL 扫描（1440×900 与 390×844）实际驱动了以下修复：
  - 首页 `.sp-cap-now` 11.5px → 12.5px、`.sp-col-tag` 10.5px → 11px；
  - 架构 `details.sp-trace-details` 嵌套卡片 → 去掉外框改为顶部细线分区；移动端模块状态 10.5px → 11px；追溯表链接 hover 15px 位移 → 改为下划线颜色过渡；
  - 实验页占位符对比度 4.0:1 → 使用 `--sp-muted`；`exp-id` 11px → 12px；`.metric-chip span` 10.5px → 11px；移动端指标芯片嵌套卡片 → 去框改左侧细线；几何对照详情补 `<h3>` 修正 skipped-heading；长段落 `max-width: 68ch`；
  - 项目页 `.project-id` / `.proj-node span` 11px → 12px；图例 11px → 12px；
  - 修复后渲染扫描：index / architecture / experiments / roadmap / projects 双视口均 **0 warnings**；delivery 保留 1 条 `repeated-container-text`（"DONE" 6×，因流水线 5 个真实 DONE 站点 + 详情徽章，属数据驱动例外）。
- 未使用隔离子代理做 multi-context critique；本轮以静态 + 渲染检测、人工截图审阅和浏览器实测为依据。

## 9. 未完成事项与风险

| 类别 | 内容 |
|---|---|
| **待人工验收** | 项目负责人对 V3.2 信息表达与视觉结果的主观验收；VS2-04 独立视觉验收仍未完成（自动测试/截图不替代）。 |
| 旧文件仍加载 | `portal-diagrams.js` 仍被 HTML 加载以兼容旧校验/缓存，但页面已不再调用其 `KynorbitDiagrams` 挂载；后续可移除脚本标签并同步 validator（约节省 30–40 KB JS）。 |
| delivery 1 条 warning | `repeated-container-text` "DONE" 6× 为真实数据重复，保留为已接受例外。 |
| 长页面 | experiments 移动端整页约 10,540px、delivery 约 7,914px；内容完整但可考虑后续给实验卡加折叠摘要。 |
| 架构依赖曲线 | 跨多层 `depends_on` 曲线默认仍穿过中间层带（已用低透明度 + 分级线型 + 开关 + 局部关系缓解），未实现 lane 路由；无模块搜索/方向键遍历。 |
| 数据/许可 | ETH3D 仅限非商业研究；G-001 视频来源权利未独立核实；H-001/D-001 仍 BLOCKED_LICENSE。 |
| 未测环境 | 仅 Chromium 159 headless（1440/390），未测 Safari / Firefox / 真机 GPU 性能；字体 latin 子集，中文依赖系统 CJK。 |

## 10. 下一步建议

1. **先做人工评审**：按 [compare.html](portal-preview/v3.2-information/compare.html) 检查架构图、首页、三种原理图、时序与状态机是否符合预期；确认后再合并 PR #37 并让 Pages 上线。
2. **完成 VS2-04**：由项目负责人独立查看真实 Viewer 场景并记录人工结论；只有该步完成后 Stage 2 Gate 才可能从 NOT_PASSED 改变。
3. **小步后续**：移除对 `portal-diagrams.js` 的加载；为实验卡增加移动端折叠；为 34 条依赖补 lane 路由与模块搜索；为实验/阶段增加深链（`#exp-R-001` 已支持）。
4. **数据治理**：把 R-002 / H-001 / D-001 的下一步 Gate 与许可审查计划同步到路线图；若 R-003 进入平台化，再补 `gaussian_runtime` 的真实代码与依赖证据。

## 11. 复现命令

```bash
python scripts/generate_dashboard.py
python scripts/generate_dashboard.py --check
python scripts/validate_program.py
python scripts/validate_portal.py
node --check docs/assets/portal.js
node --check docs/assets/portal-spatial.js
node --check docs/assets/portal-principles.js
node --check scripts/test_portal_browser.mjs
CHROME_PATH="<chrome>" PORTAL_EVIDENCE_DIR="<dir>" node scripts/test_portal_browser.mjs
python -m http.server 8000 --directory docs
```
