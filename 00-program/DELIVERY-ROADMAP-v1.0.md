# Kynorbit 分阶段交付路线图 v1.0

- 状态：APPROVED BY PROJECT OWNER（2026-12-23）
- 战略：长期混合 3D 世界技术平台；短期垂直切片优先
- 上位文件：[PROJECT-STRATEGY-v1.0.md](PROJECT-STRATEGY-v1.0.md)、[ARCHITECTURE-BLUEPRINT-v0.2.md](ARCHITECTURE-BLUEPRINT-v0.2.md)、[DEVELOPMENT-WORKFLOW-v1.0.md](DEVELOPMENT-WORKFLOW-v1.0.md)
- 本文件是阶段排序与交付出口的单一入口；不替代 REFERENCE-BASELINE、已接受 ADR、A–E/P0–P5/G0–G6 或实验注册表。

## 1. 总体原则

Kynorbit 是长期复杂平台项目，不以短期 demo 取代总体架构，也不以完成大量基础模块代替产品交付。

**固定方法：先整体设计，再阶段化实现；每个阶段同时交付一项技术能力、一个模块和一个真实端到端场景。**

每阶段遵循：

Product Goal → Architecture / Module Boundary → Scenario Requirement → ADR / Contract → Epic / Tasks → Implement → Integrate → Test → Real Run → Evidence → Human Acceptance → Release

- 总体架构先定义职责、边界、数据流、依赖、契约和可替换点；不提前建设没有真实需求的微服务或通用引擎。
- 模块设计先明确输入/输出、错误语义、状态、资源、测试、回滚和版本兼容。
- 端到端场景从阶段开始就参与设计，不允许等所有模块完成后才第一次集成。
- 每个阶段只实现当前场景需要的最小完整能力；通用化必须由至少两个独立用例或明确架构约束证明。
- 文档是工程产物：架构、需求、接口和验收标准应先于代码；实现后只更新必要状态和证据，禁止重复生成同义规划文档。
- CI PASS、代码合并、真实数据运行、视觉验收和用户接受是不同状态，不得互相替代。

## 2. 平台总体架构边界

长期逻辑分层（逻辑层，不代表独立微服务）：

1. **Intent & Product Layer**：用户目标、场景需求、约束、验收任务。
2. **Orchestration Layer**：确定性 Pipeline/Runner、任务计划、资源队列、执行状态和回滚。
3. **Specialist Capability Layer**：感知、相机/深度、重建、程序化建模、AI 视觉、动态人体/动作等专业能力。
4. **Asset & Scene Data Layer**：Asset Registry、Scene Graph/Runtime Scene、Manifest、Provenance、License、Quality、版本和数据集引用。
5. **Representation & Runtime Layer**：GLB/Mesh、Point Cloud、Gaussian、NeRF、Rig/Motion 等原生表示的 Adapter、Renderer、Viewer、编辑和持久化。
6. **Evaluation & Feedback Layer**：几何/外观/性能指标、自动测试、人工验收、缺陷定位、Repair 和重新运行。

稳定的是层职责、数据契约、证据规则和边界；模型、算法、权重、DCC、Renderer 和具体 Adapter 可以在评估后替换。先采用模块化单体/清晰包边界，不预先拆分微服务。C++ Native Core 继续遵守 ADR-0005 准入条件。

## 3. 当前优先级与阶段

### Stage 0 — RT-004 收口与平台基线（已完成核心交付）

**目标：** 建立 Runtime Scene 的生产契约，并将其纳入主线。

- RT-004 已于 2026-12-23 合并至 master，merge commit `2da814a8f1d2ddaa94f515be8575e747bf6e8d5d`。
- CI Run `51273879214` 成功。
- Python/TypeScript parity、Schema、fixtures 和 v1 回归进入 master。
- 这只代表契约生产化完成，不代表 Viewer Runtime、对象编辑或持久化已经完成。

**出口：** RT-004 合并与 CI 完成。状态：DONE。

### Stage 1 — Vertical Slice 001 定义与预检（当前第一优先级）

**目标：** 固定一个真实场景，明确从输入到交付的最短完整链路。

建议场景：经授权的一间室内空间（办公室/房间/工作室），使用一段手机视频或一组照片作为输入。该场景是技术验证，不提前锁定最终行业。

必须形成：
- 输入采集说明：相机运动、覆盖范围、图像质量、尺度锚点（如有）、采集设备和素材权利。
- 场景任务说明：用户希望得到什么可用结果，谁会使用它，如何判断成功。
- 输出定义：场景资产、相机/坐标/尺度元数据、对象/实例身份、可加载的 Scene/Runtime 文档、质量与复现报告。
- 技术基线：COLMAP 作为传统基线；DA3/VGGT 作为候选 feed-forward 初始化/替代路线，具体模型、权重、许可和显存必须核验。
- 评估协议：相机/坐标系/尺度对齐；几何、外观、完整性、运行性能分开报告；held-out 不用于调参。
- 端到端验收：输入可追溯 → 重建/资产可生成 → Scene 可加载 → 必要对象可识别/编辑 → 保存重载一致 → 报告可复现。
- 用户发现：建议两周内访谈最多 10 名目标使用者，争取至少 3 名愿意拿真实任务试用原型；这是市场方向判断，不是技术切片开工的硬阻塞。

**Stage 1 Gate：** 场景素材权利明确；需求和验收可判定；至少一条可运行基线；资源/风险已知；任务拆分和接口冻结到足以开工。

### Stage 2 — Vertical Slice 001 实现（RT-005 Lite 由此驱动）

**目标：** 用最小模块集合跑通真实场景，不扩展成通用编辑器。

候选模块：
- Input/Ingestion + Provenance/License 记录。
- Reconstruction Adapter（先跑通一个基线，再做受控比较）。
- Coordinate/Scale Normalization（未验证尺度必须标 ARBITRARY/UNKNOWN）。
- Asset/Scene Packaging + Runtime Scene Adapter。
- GLB Node / Object ID Mapping（仅实现切片需要的映射和稳定身份）。
- Viewer Load/Select 与必要的一个编辑操作。
- Save/Load Round-trip（如果该场景的验收确实要求可编辑保存）。
- Quality/Run Report 与可复现入口。

**RT-005 决策：**
- RT-004 已合并；RT-005 不再因依赖问题阻塞。
- 启动 RT-005 Lite 的前提是 Stage 1 明确需要 GLB 节点/场景对象身份。
- 先实现确定性映射、同 Asset 多实例隔离、父子关系和契约校验；不提前做通用编辑器、完整对象生态或未被场景使用的抽象。
- RT-006～RT-009 逐项由切片需求决定是否启动、裁剪或合并；不机械照旧 Backlog 全量执行。

**Stage 2 Gate：** 一个真实场景端到端成功；关键失败路径可诊断；测试、运行日志、资产哈希、质量报告和人工验收记录齐全。

### Stage 3 — Reconstruction Capability Validation

**目标：** 确定 Kynorbit 应长期支持的重建能力组合。

- 在同一场景和统一协议下比较 COLMAP、DA3、VGGT。
- 明确相机内外参、坐标手性、up axis、尺度、单位和对齐方式；不得把相对深度直接宣称为米制尺度。
- 复用 R-001 evaluator，但区分点云、Mesh、Gaussian 和渲染质量指标。
- R-003 使用新 Dev run 测试标准 densification/pruning；不得重用已消耗 held-out 数据形成新结论。
- 核验具体 checkpoint、权重许可、商用限制、VRAM、耗时和硬件环境。

**Stage 3 Gate：** 对照实验可复现，能解释优劣和适用边界；至少有一条路线在目标场景中优于或明确补足平凡基线。

### Stage 4 — Platform Capability Expansion

按真实场景需求逐步扩展：
- Multi-Representation：PLY/Gaussian/NeRF 原生 Renderer 与能力声明。
- Dynamic World：Rig、Motion、时间一致性和动态场景。
- Procedural / Parametric Creation：Blender/bpy 与结构化资产。
- Agentic Build-Run-Check-Repair：受限工具、可审计计划、验证和回滚。

每个新增能力都必须配一个使用该能力的真实场景；未被场景使用的模块留在研究/Spike，不进入主干产品路线。

## 4. Qoder 外部复核建议的采纳矩阵

| 建议 | 决定 | 执行方式 |
|---|---|---|
| 垂直切片与真实用户验证 | ACCEPT | Stage 1/2；用户反馈与技术验收分开 |
| DA3/VGGT/COLMAP 对照 | ACCEPT WITH PROTOCOL | 统一相机、坐标、尺度、指标和许可 |
| R-003 标准 densification 重跑 | ACCEPT | 新 Dev run；保护已消耗 held-out |
| G-001 源视频权利风险 | ACCEPT / HIGH PRIORITY | 公开分发/继续使用前先确认权利；权利不清时隔离或替换素材 |
| 选定 LICENSE | ACCEPT AS DECISION TASK | 先明确代码/文档/数据/权重/输出的权利边界；不擅自选择许可证 |
| 1.3GB 跟踪文件治理 | ACCEPT | 盘点大文件、区分源码/fixture/实验产物；制定 LFS 或仓库外 manifest 迁移方案，不破坏 Git 历史 |
| 外部技术核验任务化 | ACCEPT | 一手来源、模型/版本、许可证、显存、用途、截止日期和决策结果 |
| Issue #3/#4 状态收敛 | ACCEPT | 对照实际验收证据更新；不自动关闭未确认事项 |
| 合并/归档四个 Web Apps | MODIFY | 先盘点职责、调用者和独立价值；无真实用户价值再归档，不盲目合并 |
| 冻结 RT-005+ 直到 3 个场景 | MODIFY | RT-005 Lite 可由首个切片驱动；通用扩展等待多场景证据 |
| 删除死分支 | ACCEPT | 只删除确认已被取代、无独有提交/未合并工作且 PR 已关闭的分支 |
| 停止所有 ADR/治理 | REJECT AS WRITTEN | 架构边界变化仍需 ADR；普通实现不新增 ADR/DEC；避免重复状态文档 |
| 纯文档提交必须低于 10% | MODIFY | 不设机械比例；架构/需求先于代码，之后以必要状态更新为主 |
| 把 30+ 规划文档压成两页 | MODIFY | 不批量删除；指定本路线图为阶段入口，保留 ADR、研究、实验和证据的权威历史 |

## 5. 近期执行队列

P0（先做）：
1. 本路线图和项目战略进入 master，统一 RT-004 合并后的状态。
2. 完成 Vertical Slice 001 场景需求、素材权利、输入输出和验收标准。
3. 盘点现有 Viewer、Scene Package、Runner、重建脚本和质量报告，列出可复用/缺口。
4. 对 G-001 公开源视频执行权利核验；在结论前不得扩大分发或商业用途。
5. 明确首个切片的用户任务与可接触的试用者。

P1（切片实施）：
1. RT-005 Lite（仅切片必需范围）。
2. 单一重建基线端到端集成。
3. Scene/Asset/Runtime 适配与 Viewer 必要交互。
4. 保存/重载和质量报告（按场景验收要求）。
5. 真实运行、截图/状态、日志、hash、性能和用户反馈。

P2（并行但受控）：
1. DA3/VGGT/COLMAP 受控比较。
2. R-003 新 Dev run。
3. License 与数据/权重/输出权利清单。
4. 大文件治理计划与技术核验任务清单。

P3（暂缓）：
- 非切片必需的 RT-006～RT-009 通用功能扩展。
- 全量 Gaussian/NeRF 编辑、完整 Studio、微服务、C++ Core。
- 没有用户任务或可证伪假设支撑的模型探索。

## 6. 阶段交付模板（所有阶段必填）

- **Outcome：** 用户/系统最终能完成什么任务？
- **Scenario：** 使用哪一个真实场景、输入数据和运行环境？
- **Capability：** 本阶段新增哪项技术能力？
- **Module：** 哪个模块负责，输入/输出/边界是什么？
- **Architecture:** 依赖哪些层、接口、契约和 ADR？
- **Acceptance:** 可判定的成功/失败条件。
- **Tests:** 单元、集成、浏览器、真实数据、性能和负向测试。
- **Evidence:** Commit、配置、数据/资产 hash、日志、报告、截图/视频。
- **License:** code、weights、dataset、assets、outputs 的使用/分发限制。
- **Risks / Rollback:** 失败影响和回退方式。
- **Human Acceptance:** 谁验收、结果是什么；未验收不得标 ACCEPTED。

## 7. 变更控制

- 本路线图定义优先级，不自动批准付费服务、云算力、数据下载、许可证选择、商业用途或人工验收。
- 修改已接受 ADR、held-out split、实验身份、权威基线或公开数据权利，仍按既有审批规则。
- 新技术先做可证伪 Spike；未证明价值前不进入核心架构。
- 每阶段复盘实际耗时、返工、用户反馈、质量和可复现性，允许调整下一阶段，不允许无记录地改变验收标准。