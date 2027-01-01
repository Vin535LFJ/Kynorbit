# Kynorbit 总体目标基线 v1.0

- **状态：** ACTIVE BASELINE（2027-01-01，经项目负责人授权采用有证据支持的推荐结论）
- **机器可读权威源：** [goal-baseline.json](goal-baseline.json) 与 [goal-baseline.schema.json](../schemas/goal-baseline.schema.json)
- **校验入口：** `python scripts/validate_goal_baseline.py`
- **标杆研究：** [TECHNICAL-BENCHMARK-BASELINE-v1.0.md](TECHNICAL-BENCHMARK-BASELINE-v1.0.md)
- **统一评估协议：** [evaluation-protocol-v1.0.json](../06-quality/evaluation-protocol-v1.0.json)
- **权威边界：** 本文定义 G01–G12 的长期目标、当前状态、依赖、总体阶段与第一阶段任务；现有 Stage 0–4、项目/实验/数据集 Registry、ADR 和人工验收仍是各自领域的权威源。总体阶段 Gate 与现有 Stage Gate 是两套不同维度，不能互相替代。

## 1. 现状审计

本轮以合并 PR #45 后的 `master` 提交 `7aec6f9e31e2e9e9f81c5cb58f01e957261aa80e` 为代码基线。PR #45 合并前 CI run `53001834037` 为 SUCCESS；合并后的 master Program Validation run `53123842646` 与 Pages 部署 run `53123842508` 均为 SUCCESS。

当前真实状态：

- Stage 1 完成，Gate PASSED；Stage 2 完成，Gate PASSED，但只覆盖 VS001 非商业研究型只读场景审查切片。
- VS2-04 当前为 `ACCEPTED / DONE`；第 1、2、3、6、7 项 PASS，第 4、5 项点云与 Mesh 已知质量限制由负责人接受并保留 PARTIAL。2026-12-27 的 PARTIAL 决定保留为历史。
- `R-001-VISUAL`、`R-001-MESH-GATE` 与 R-001 实验结论仍为 PARTIAL；点云 F1 不被写成 Mesh 质量指标。
- Stage 3 保持 `PLANNED` 且 `execution_authorized=false`；R-002 为 `PLANNED / NOT_RUN`，修复泄漏后的 R-003 新 run 尚未执行。
- VS2-05、VS2-06、编辑器、Studio 与 Save/Load 保持 `DEFERRED`。
- Issue #27 与 Issue #4 仍为 OPEN，本轮不关闭。
- 本机实测硬件为 RTX 4060 Laptop 8GB、8188 MiB 显存、7956 MiB 空闲；本轮未下载模型权重、未启动 GPU 实验、未使用付费资源。

主要审计发现及处置：

1. 门户当前字段仍含 VS2-04 PARTIAL / Stage 2 Gate 未通过旧文案。处置：只更新当前说明字段，保留历史决定，并加入校验与浏览器回归。
2. `schemas/README.md`、Runtime Transform Contract 与 `PACKAGE-MANIFEST.json` 对 RT-004 与人工验收描述过期。处置：更新当前状态头部与历史边界，不重写历史证据正文。
3. Project、Dataset、Task、Experiment/Run、Artifact、Review、Delivery 关系分散。处置：建立只读八实体关系模型和 VS001 真实追溯实例；通用反向查询仍为 `G03-02`。
4. 评估纪律分散在 ADR、质量文档和 Stage 3 预检。处置：新增机器可读统一评估协议；统一 Evaluator Registry/Runner 仍为 `G09-02`。
5. R-003 历史结果早于泄漏修复。处置：继续标记为历史基线，不用于证明修复后质量；新 run 需单独授权。

## 2. 状态与成熟度

目标状态只允许：`ACHIEVED`、`PARTIAL`、`IN_PROGRESS`、`PLANNED`、`BLOCKED`、`DEFERRED`、`UNVERIFIED`。

成熟度刻度：

| 分数 | 含义 |
|---:|---|
| 0 | 无实现或仅设想 |
| 1 | 只有文档或方案 |
| 2 | 原型、局部实现或单次证据，主要能力仍缺失 |
| 3 | 有真实实现、自动测试与明确证据，但覆盖有限或存在结构缺口 |
| 4 | 在明确范围内完整可用，真实运行、质量、人工验收与边界齐全 |
| 5 | 跨多个场景、硬件与任务达到标杆级，可持续验证和复用 |

## 3. G01–G12 状态矩阵

| 目标 | 状态 | 成熟度 | 已有实现与证据 | 主要差距 | 下一任务 |
|---|---|---:|---|---|---|
| **G01 行业标杆级门户体验** | PARTIAL | 4 | 8 页、9 类标杆、8×8 维度审计、三视口、搜索/筛选/移动折叠、真实 Chrome 证据；本轮新增 12 目标与依赖视图 | 缺 axe/WCAG、完整 tablet 回归、正式性能预算与更大范围真实用户验证 | G01-03 |
| **G02 专业 3D Viewer** | PARTIAL | 3 | Three.js Viewer、PLY/GLB、Orbit/Reset、XYZ 三态轴、逐层显隐/透明度/颜色/Reset、真实 package 与像素测试 | 无多成果比较、剖切、测量、拾取、标注、Gaussian Renderer；性能覆盖有限 | 由真实审查任务再拆 |
| **G03 完整项目工作空间** | PARTIAL | 3 | 现有 Registry/验收与只读聚合；新增八实体关系模型和 VS001 追溯实例 | Artifact/Run 未全部进入统一索引；缺任意产物反向查询与历史 | G03-02 |
| **G04 统一空间数据规范** | PARTIAL | 4 | ADR-0015、Runtime Schema、Python/TS Validator、golden、parity；机器化已支持/缺失清单 | 缺地理坐标、通用 Adapter Registry、更多相机模型与路线原生帧 smoke 契约 | G04-02 |
| **G05 多路线 AI 重建** | PARTIAL | 2 | COLMAP 3.13.0 真实验证；DA3/VGGT-1B/VGGT-Omega 元数据、许可与资源预检 | 学习型路线未运行；无同场景横向对照；8GB 可行性未测 | Stage 3 授权后执行 |
| **G06 高质量点云处理** | PARTIAL | 3 | COLMAP fusion、Viewer PLY、ETH3D 点云指标、离群点/AABB/体素诊断 | 通用配准、融合、去噪、法线、密度与流式处理尚未模块化 | 真实任务驱动 |
| **G07 高质量 Mesh 建设** | PARTIAL | 2 | Poisson Mesh 真实验证、Open3D 派生 GLB、拓扑/边界/连通性诊断 | 原始 Mesh 非水密；缺清理、孔洞/非流形修复、纹理与独立定量 Gate | 真实任务驱动 |
| **G08 3D Gaussian Splatting** | PARTIAL | 2 | gsplat 1.5.3、历史固定 Gaussian、隔离修复与 CPU 测试、许可审计 | 缺 densification/pruning、有效新 run、多 seed、Gaussian Viewer 与 ADOPT 决定 | 授权后新 run |
| **G09 统一实验评估体系** | PARTIAL | 3 | ADR-0009、Gate/指标目录、Stage 3 预检；新增机器可读五类协议与语义校验 | 尚无统一 Evaluator Registry/Runner；R-002/R-003 无新有效结果；Mesh 缺定量 Gate | G09-02 |
| **G10 真实端到端应用** | ACHIEVED（VS001 范围） | 4 | 44 张 ETH3D 图像 → COLMAP → PLY/Poisson/GLB → 质量 → Runtime/Viewer → 审查 → 负责人接受 | 仅一个非商业只读切片；不证明跨场景、商业许可、编辑或原始 Poisson 原生渲染 | 保持范围边界 |
| **G11 性能与规模化** | PARTIAL | 2 | R-001、R-003 与 Viewer 有真实耗时、显存、点数、Mesh、FPS、heap 记录 | 指标分散；无统一性能 Schema/基线；Viewer 缺 GPU VRAM、RSS、长期稳定性与规模实验 | 纳入 G09/G03 后执行 |
| **G12 资产、许可与可复现性** | PARTIAL | 3 | Dataset/License Registry、哈希、provenance、Run/Scene/Quality Schema、R-003 许可审计 | 仓库许可开放；VGGT-Omega gate/哈希与 VGGT-1B 商业条款未取得；依赖锁与资产谱系查询不足 | 随 G03/G09 逐步补齐 |

每项目标的完整定义、用户问题、预期能力、证据、风险、许可风险、依赖和验收标准以 [goal-baseline.json](goal-baseline.json) 为机器可读源；门户 Strategy 页直接读取同一数据。

## 4. 四条建设主线与依赖拓扑

| 主线 | 目标 |
|---|---|
| 产品体验线 | G01、G02、G03 |
| 3D 技术能力线 | G04、G05、G06、G07、G08 |
| 验证与应用线 | G09、G10 |
| 工程成熟度线 | G11、G12 |

基础依赖是 G04 空间契约、G09 评估协议、G11 性能与 G12 许可/复现。G01、G03、G04、G09 组成第一阶段；G05–G08 在统一契约和评估约束下推进；G02 与 G10 由真实审查任务驱动；G11、G12 是贯穿所有阶段的工程约束。

完整 39 条依赖边保存在 `goal-baseline.json#goal_dependencies`。按被依赖目标汇总如下：

| 目标 | 直接前置目标 |
|---|---|
| G01 | G03、G04、G09 |
| G02 | G03、G04、G06、G07、G08 |
| G03 | G04、G09、G12 |
| G04 | 无 |
| G05 | G04、G09、G11、G12 |
| G06 | G04、G09、G11、G12 |
| G07 | G04、G05、G06、G09、G11、G12 |
| G08 | G04、G09、G11、G12 |
| G09 | G04、G12 |
| G10 | G02、G03、G04、G09、G12 |
| G11 | G04、G09、G12 |
| G12 | 无 |

关键决策点：G04 的 Adapter 与地理坐标能力必须由真实用例证明；G05–G08 的模型/算法必须经过许可、资源和同协议实验后再作 ADOPT/DEFER/REJECT；G02 只实现真实审查任务所需能力；G10 的 VS001 成就不得扩张为商业、编辑或跨场景结论。

## 5. 四阶段总体路线

总体阶段与现有 Stage 0–4 分开计数，所有总体 Gate 当前均为 `NOT_PASSED`。

| 总体阶段 | 目标 | 状态 | 出口 Gate | 当前出口判断 |
|---|---|---|---|---|
| 第一阶段：产品与技术基础 | G01、G03、G04、G09 | IN_PROGRESS | 零状态矛盾；八实体关系可校验；空间契约机器化；评估协议绑定表示/划分/泄漏/人工边界；测试与浏览器通过 | 需要负责人复核，不由基线自动判通过 |
| 第二阶段：3D 重建和成果处理能力 | G05、G06、G07、G08 | PLANNED | 同 Dev 场景多路线对照；三表示各自评价；R-003 新 run 无泄漏；资源/许可/复现完整；形成技术决定 | Stage 3 新 GPU 实验和权重下载仍需单独授权 |
| 第三阶段：专业 Viewer 与端到端应用 | G02、G10 | IN_PROGRESS | 真实任务驱动审查能力；至少一个真实闭环；保留 VS001 范围与质量限制 | VS001 已形成受限切片；G02 未完成，因此总体 Gate 不通过 |
| 第四阶段：工程成熟度 | G11、G12 | IN_PROGRESS | 固定硬件/规模性能基线；资产分类许可；可重跑或明确非确定性；长期谱系与备份 | G11/G12 均 PARTIAL，Gate 不通过 |

## 6. 第一阶段可执行 Backlog

状态：`DONE` 表示任务出口证据齐全，不自动代表其支撑目标或总体 Gate 已通过。

| ID | 优先级 | 状态 | 目标 | 任务 | 依赖 |
|---|---|---|---|---|---|
| G01-01 | P0 | DONE | G01 | 修复门户当前状态矛盾并加入防回退校验 | 无 |
| G01-02 | P0 | DONE | G01 | 发布 12 项目标矩阵、依赖拓扑与技术标杆基线 | G01-01 |
| G03-01 | P0 | DONE | G03 | 建立项目工作空间关系模型与 VS001 可追溯实例 | 无 |
| G03-02 | P1 | READY | G03 | 将 Artifact/Run 纳入可查询的关系索引 | G03-01 |
| G04-01 | P1 | DONE | G04 | 机器化空间契约已支持/缺失清单 | 无 |
| G04-02 | P1 | READY | G04 | 设计地理坐标与多路线 Asset Coordinate Adapter 契约 | G04-01 |
| G09-01 | P0 | DONE | G09 | 发布机器可读统一评估协议 v1.0 | G04-01 |
| G09-02 | P1 | READY | G09 | 实现只读 Evaluator Registry 与统一结果校验 | G09-01 |
| G01-03 | P1 | READY | G01 | 补齐门户可访问性与性能自动化预算 | G01-02 |

### 任务详情

**G01-01 — 修复门户当前状态矛盾并加入防回退校验**

- 前置：权威 HUMAN-ACCEPTANCE、Backlog 与 PROJECT-STATUS 可读取。
- 工作：清理非历史字段的旧文案；同步 Schema/Transform 状态；加入门户、生成器和浏览器防回退断言。
- 输出与测试：`portal-content` 与生成物一致；运行 `generate_dashboard.py --check`、`validate_portal.py` 与 Portal browser。
- 验收：当前展示零矛盾；2026-12-27 历史决定保持原貌；回归能阻断旧口径。

**G01-02 — 发布 12 项目标矩阵、依赖拓扑与技术标杆基线**

- 前置：完成代码/Registry/远端/CI 审计并确认状态词汇与成熟度。
- 工作：建立 Markdown、JSON 与 Schema；在 Strategy/Roadmap 展示目标、成熟度和依赖；登记标杆来源、版本、许可与边界。
- 输出与测试：本文件、`goal-baseline.json`、Goal Schema、门户目标视图；运行 Goal/Portal 校验与浏览器回归。
- 验收：G01–G12 各一次且词汇受控；依赖无悬空或环；每项目标字段完整；门户与 JSON 同源。

**G03-01 — 建立项目工作空间关系模型与 VS001 可追溯实例**

- 前置：现有 Project/Experiment/Dataset/Human Registry 与 VS001 证据。
- 工作：定义八类实体、关系基数、字段和来源；绑定 VS2-03 → R-001 → Run/Artifact → VS2-04 → Stage 2 Gate；在 Projects 页展示并校验。
- 输出与测试：`project_workspace_model`、Projects 关系视图、跨 Registry/路径校验。
- 验收：八段关系齐全；ID/路径真实存在；不引入数据库、写后台或卡片墙。

**G03-02 — 将 Artifact/Run 纳入可查询的关系索引**

- 前置：G03-01；统一 Run Manifest 与 Artifact 路径约定。
- 工作：建立只读索引；支持 Artifact 反向追溯；诊断孤立、缺失和哈希不匹配。
- 输出与测试：只读索引、完整性报告、深链；覆盖单元、VS001/R-001 集成与浏览器反向追溯。
- 验收：任选真实产物可定位完整链路；受限数据只保留受控引用/哈希；不新增通用数据库或写后台。

**G04-01 — 机器化空间契约已支持/缺失清单**

- 前置：ADR-0015、Runtime Scene Schema/Validator/Golden。
- 工作：登记手性、Up Axis、单位、尺度、相机、TRS、格式与地理坐标覆盖；绑定证据或缺口；登记路线原生坐标系 smoke。
- 输出与测试：`spatial_contract_audit`；Goal 路径/覆盖校验、Runtime parity 与 golden。
- 验收：每项状态/证据/缺口/任务明确；RT-004 状态一致；规划不被写成实现。

**G04-02 — 设计地理坐标与多路线 Asset Coordinate Adapter 契约**

- 前置：G04-01 与首个真实地理坐标或新格式任务。
- 工作：比较 WGS84/EPSG 到 ENU/ECEF；定义 capability、错误语义和 provenance；设计神经路线原生帧 smoke。
- 输出与测试：Adapter ADR/契约、地理与原生表示 golden、跨语言测试。
- 验收：真实用例证明必要性后才实现；拒绝隐式换轴/缩放；明确精度、区域、基准面与失败边界。

**G09-01 — 发布机器可读统一评估协议 v1.0**

- 前置：ADR-0009、ACCEPTANCE-GATES、METRICS-CATALOG、Stage 3 预检。
- 工作：绑定五类指标 family；固定划分、对齐、尺度、聚合、泄漏与人工规则；交叉引用 R-001/R-002/R-003。
- 输出与测试：评估协议 JSON/Schema；语义/路径校验与跨表示误用负向断言。
- 验收：五类 family 明确；路线边界与 Registry 一致；不改 Gate、不授权 GPU/权重。

**G09-02 — 实现只读 Evaluator Registry 与统一结果校验**

- 前置：G09-01 与明确 evaluator 版本、输入/输出契约。
- 工作：登记点云、Mesh、Gaussian evaluator；校验 family、表示、划分与路径；生成逐场景/路线/容差汇总。
- 输出与测试：Registry JSON/Schema、结果校验器与规范结果；正负向和哈希/路径测试。
- 验收：禁止跨表示指标；每项结果可追溯到版本、输入与运行；不改历史、不启动实验。

**G01-03 — 补齐门户可访问性与性能自动化预算**

- 前置：G01-02 与稳定 Portal browser 测试。
- 工作：加入 axe/WCAG 与关键键盘路径；覆盖 1024px tablet；建立资源、DOM 与加载预算。
- 输出与测试：跨浏览器/视口测试、基线与阈值、残差清单。
- 验收：无严重/关键自动违规；核心路径键盘可完成且焦点可见；性能回归可阻断 CI。

## 7. 标杆、评估与工程决策

- 门户逐页与技术标杆详见 [TECHNICAL-BENCHMARK-BASELINE-v1.0.md](TECHNICAL-BENCHMARK-BASELINE-v1.0.md)。门户 8 页内部审计 after 均 ≥4/5，但 G01 仍为 PARTIAL；内部评分不等于用户研究或无障碍认证。
- COLMAP 保持已实测 `3.13.0` 基线，官方 `4.2.1` 单列为待评估升级。
- R-002 首选条件式候选为 `VGGT-Omega-1B-416-Reproduction`；manual gate 未申请/未放行、权重未下载、未运行。VGGT-1B 保留为已审阅的非商业 fallback；任何 6 帧窗口前先做目标机 1–2 帧 smoke。
- gsplat `DefaultStrategy` / `MCMCStrategy` 只作实现参考；Kynorbit 预登记阈值必须显式冻结，不能静默继承库默认值。
- 点云 F1、Mesh 拓扑诊断、Gaussian 图像指标与人工验收分别归属不同 family；统一协议不追溯改写 R-001 或旧 R-003。

## 8. 暂缓与需要单独授权的事项

以下事项不在本轮授权内：新的 GPU 重实验、下载大型权重、付费资源、改变既有 Stage Gate 或人工结论、删除历史、关闭 Issue、删除远端分支、启动 VS2-05/编辑器/Studio/Save-Load。

下一项建议：先完成 `G01-03`、`G03-02` 与 `G09-02` 的低风险只读工作，分别补齐门户质量预算、Artifact/Run 反向追溯和 Evaluator Registry。它们能在不启动 GPU 实验的前提下提高真实场景证据的可信度与可查询性；Stage 3 执行仍等待独立资源/许可授权。
