# Kynorbit 活动 Backlog

- 状态：当前唯一可执行任务入口
- 战略依据：[PROJECT-STRATEGY-v1.0.md](PROJECT-STRATEGY-v1.0.md)
- 阶段依据：[DELIVERY-ROADMAP-v1.0.md](DELIVERY-ROADMAP-v1.0.md)
- 流程依据：[DEVELOPMENT-WORKFLOW-v1.0.md](DEVELOPMENT-WORKFLOW-v1.0.md)
- 更新规则：只维护当前 Stage 和已获准的下一阶段任务；历史完成项与实验事实留在 Registry/报告，不复制到本 Backlog。

## 状态定义

- READY：范围、输入、依赖、权限和验收明确，可开工。
- IN_PROGRESS：已有执行者和实际工作记录。
- WAITING_USER：需要项目负责人提供场景、素材、决定或人工验收。
- BLOCKED：有明确技术、资源、许可或依赖阻塞。
- DEFERRED：有意延后，不得作为当前任务领取。
- DONE：任务定义的出口证据齐全；不自动代表整体阶段通过。

## Stage 1 — 定义 Vertical Slice 001（当前优先级）

目标：选定一个有权利边界的真实场景，设计从输入到可用场景资产/Runtime/质量报告的完整最小链路。此阶段以需求、证据盘点和设计交付为主，不先做大规模 UI 或完整 RT-005。

| ID | 任务 | 状态 | 依赖 | 完成标准 |
|---|---|---|---|---|
| VS1-01 | 选定首个真实场景与输入素材 | WAITING_USER | 无 | 明确场景类型、视频/照片来源、采集设备/参数、覆盖范围、是否自采及可公开范围 |
| VS1-02 | 定义用户任务和产品结果 | READY | VS1-01 | 明确谁使用、用户要完成什么、输出能解决什么问题、成功/失败可观察条件 |
| VS1-03 | 完成素材与依赖许可审查 | WAITING_USER | VS1-01 | 分别记录素材、数据集、算法代码、模型权重、标注、第三方资产和输出用途；权利不清不进入公开演示 |
| VS1-04 | 盘点端到端可复用能力和真实缺口 | READY | 无（可与 VS1-01 并行） | 以当前 HEAD 检查 Runner、Scene Package、Viewer、GLB/PLY、Schema/Runtime Contract、重建工具和质量报告；形成能力/缺口表和文件/测试证据 |
| VS1-05 | 确定重建基线与评估协议 | READY | VS1-01, VS1-03, VS1-04 | 选一条可运行基线；COLMAP 作为传统对照候选，DA3/VGGT 仅在精确模型、许可、资源可行性核验后纳入；明确相机、坐标、手性、尺度、split、几何/外观指标 |
| VS1-06 | 完成系统/模块设计和接口冻结 | READY | VS1-02 至 VS1-05 | 绘制端到端数据流；定义模块职责、输入输出、错误语义、状态、Provenance、License、Quality、测试、资源、回滚；只设计此场景需要的模块 |
| VS1-07 | Stage 1 设计 Gate 评审 | READY | VS1-06 | 用户确认场景、权利边界和验收；基线可运行或风险有证据化替代方案；模块和任务达到 DoR；决定 Stage 2 的最小实现范围 |

## Stage 2 — 实现 Vertical Slice 001（Stage 1 Gate 后）

**本阶段不是立即开工许可。** Stage 1 通过后，依据 VS1-06 设计将下列候选模块裁剪成一个可实现批次，并建立独立 Task IDs/PR。

| 候选模块 | 仅在场景确实需要时实现 |
|---|---|
| Input / Ingestion | 采集输入、验证格式和元数据、记录来源/授权 |
| Reconstruction Adapter | 优先完成一条端到端基线，再做受控候选对比 |
| Coordinate / Scale Normalization | 显式记录相机、手性、up axis、单位、尺度状态及不确定性 |
| Asset / Scene Package | 将资产、实例、版本、Provenance 和 Quality 组织成标准包 |
| Runtime Scene Adapter | 将生产契约接入实际 Viewer 场景加载 |
| GLB Node / Object ID Mapping（RT-005 Lite） | 仅当切片要求对象级选择/编辑/保存时实施稳定 ID、必要节点映射、同 Asset 多实例隔离 |
| Viewer Interaction | 只做用户任务必需的查看、选择与一种必要编辑 |
| Save / Load | 仅当验收要求编辑可持续保存时纳入；要求版本化、无损往返和不覆盖源资产 |
| Quality / Reproducibility Report | 记录输入输出哈希、配置、环境、运行日志、质量、性能和限制 |

Stage 2 只有在一个真实场景端到端运行、对象身份/编辑/保存（若属于需求）通过、质量和复现证据齐全、人工验收记录明确后才能结束。

## 横向受控任务（不得挤占当前切片）

| ID | 任务 | 当前规则 |
|---|---|---|
| CROSS-01 | DA3 / VGGT / COLMAP 比较 | 统一相机/坐标/尺度/数据 split；核实精确模型、权重许可、VRAM 和性能；围绕切片选择而非刷模型清单 |
| CROSS-02 | R-003 标准 densification | 使用新的 Dev run；不复用已消耗 held-out 作新结论；训练/验证/测试隔离 |
| CROSS-03 | G-001 媒体来源权利 | 保持 BLOCKED/限制状态，直到上游内容权利独立核实；不扩大公开或商业使用 |
| CROSS-04 | 代码/依赖/数据/模型/输出 License 决策 | 先分类型清单与权利审查，不擅自选择统一许可证 |
| CROSS-05 | Git 大文件与实验产物治理 | 盘点源码、fixture、真实数据、生成产物和历史对象；另行制定迁移方案，不破坏历史 |
| CROSS-06 | Web Apps 职责评估 | 逐个核实调用者、独立价值与复用，再决定保留/归档/整合；不盲目合并 |
| CROSS-07 | 项目 Registry / Issue 状态收敛 | 只按可查验的实现、许可和人工验收证据更新；不因规划完成就关闭事项 |

## 明确延后

- RT-006 至 RT-009 不按旧任务顺序自动启动；Stage 2 需求明确后再拆分。
- 完整通用对象编辑器、Gaussian/NeRF 编辑、完整 Studio、微服务、C++ Core、通用 World Orchestrator 不属于首个切片。
- 未被当前切片或至少两个真实用例证明需要的能力停留在研究/Spike，不进入主干实施。

## 每个阶段必须交付

Outcome（用户任务）／Scenario（真实输入与环境）／Capability（新增技术能力）／Module（边界与接口）／Architecture（依赖和 ADR）／Acceptance（成功失败条件）／Tests（单元、集成、E2E、负向）／Evidence（commit、配置、哈希、日志、报告、截图）／License／Risks & Rollback／Human Acceptance。
