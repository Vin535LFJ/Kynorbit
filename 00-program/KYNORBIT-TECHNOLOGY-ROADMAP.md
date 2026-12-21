# Kynorbit 技术路线图

- **版本：** 1.0
- **日期：** 2026-12-21
- **性质：** 技术方向与准入条件，不是当前实现清单。当前状态以 [项目状态](KYNORBIT-PROJECT-STATUS.md) 和代码/CI 证据为准。

## 1. 总体技术路线

**数据驱动感知 + 参数化/程序化建模 + 专业三维重建 + 显式可编辑场景表示 + 实时渲染与交互。**

不是单一模型路线。根据问题选择神经网络、经典 CV、几何算法、数值优化、程序化规则和专业 DCC。

## 2. 技术栈分层

| 层 | 当前/目标技术 | 使用边界 |
|---|---|---|
| 产品 UI / Viewer | TypeScript、Three.js、WebGL2 | 当前浏览器 Viewer；逐步演进对象级 Runtime |
| API / 本地服务 | 当前轻量本地服务、JSON 契约 | 不提前建设微服务或远程服务集群 |
| Workflow / Runner | Python、CLI、RunSpec、Manifest | AI/CV 调度、可复现执行、评估和资产打包 |
| AI / 深度学习 | PyTorch、专用模型/权重 | 按任务与许可审查接入，不追求模型数量 |
| 传统 CV / 几何 | COLMAP、SfM/MVS、Open3D、数值优化 | 作为可靠基线和专业模块 |
| DCC / 内容制作 | Blender 与专业 DCC | 复杂资产创建/修复；工具代码与导出资产许可分别审核 |
| 资产格式 | GLB/glTF、PLY、点云、3DGS、NeRF、Rig/Motion | 原生表示并存，通过 Adapter 接入 |
| 契约与验证 | JSON Schema、TypeScript 类型、Python Validator、Fixtures、Golden Tests | 跨语言一致性与兼容性 |
| 未来 Native Core | C++20 | 遵守 ADR-0005：真实复用用例、稳定 API、profiling 证明瓶颈后再启动 |

## 3. 分阶段技术演进

### T0：可信数据与实验底座（已建立一部分，持续完善）
- Dataset/Subset/Split/Benchmark Registry。
- Resolver、Integrity、License Gate。
- Run Manifest、Runner、Scene Package、Quality Report。
- 统一错误状态、日志、hash 和资源记录。

### T1：显式 Scene & Runtime v0.1（当前产品优先线）
- Scene Graph 与 Object Instance。
- Asset ID / Object ID 分离。
- GLB Node 到稳定 Object ID 映射。
- Scene Tree、选择、聚焦、高亮。
- Transform Controller 与 golden tests。
- 版本化 Runtime Scene Save/Load。
- Playwright round-trip 与人工交互验收。

### T2：多表示 Renderer Adapter
- PLY 首期只读并显式声明能力。
- Gaussian Splatting 独立 Renderer Spike。
- NeRF 专用 Adapter，不强制转 Mesh。
- 对每种表示声明 load/render/pick/transform/edit/animate/persist 支持矩阵。
- 对真实 fixture 测量冷加载、FPS/frame time、RAM/VRAM、包大小。

### T3：动态对象与人物
- 真正 3D 的角色资产、独立眼球/面部/头发/服装等可检查结构。
- Rig、Skinning、Pose、Motion、时间戳和动态状态。
- 视频重建、跟踪、角色表示与 Runtime 的接口。
- 新独立数据与许可审计；不得复用已消耗 held-out。
- 观测表面纹理保真遵循 ADR-0014。

### T4：Agentic Build-Run-Check-Repair
- Runner 确定性、allowlist 和结构化失败分类。
- Quality Report、Golden Tests、License Gate、held-out protection。
- Agent 生成计划、执行受限任务、分析失败并提出 patch。
- 高风险修改人工批准；具备回滚和完整审计。
- 不允许 Agent 无约束修改 master、改变质量阈值或自行批准验收。

## 4. 关键架构决策约束

- Scene Manifest v1 不随意加字段；Runtime Scene 独立版本化。
- Asset ID 与 Object ID 分离。
- 已批准的 DEC-025/026 采用右手系、Y-up、米、Column Vector、(L=T\times R\times S)、父子世界变换 (W_c=W_p\times L_c)、JSON row-major 序列化、四元数 wxyz；实现必须有跨 Three.js/glTF/Runtime 的适配与 golden tests。正式状态需同步落盘到 ADR/决策台账。
- 资产坐标显式适配，不允许隐式换轴。
- Scene Persistence 独立 Scene Store、原子写入、版本检查。
- 删除父节点时子节点重挂并保持世界变换。
- GLB 完整对象编辑闭环；PLY 首期只读；Gaussian/NeRF 保留原生表示。
- 不修改 ADR-0012 已接受的 Manifest v1 契约。

## 5. 资源与硬件策略

- 目标本地 GPU 约束：RTX 4060 Laptop 8GB；重型 GPU 作业串行。
- CPU、前端、文档、Schema、单元测试可并行。
- 先用 Smoke/Small 验证资源，再扩展数据规模。
- 任何重型任务先估算显存、内存、磁盘、时间；运行后记录实测。
- 云算力、付费 API、数据采购和许可扩展必须另行批准。

## 6. 技术选型的退出条件

不因技术热度采用工具。每项候选至少回答：
1. 解决哪个明确问题？
2. 相比当前基线改善什么指标？
3. 对输入数据、显存、时间和依赖有什么要求？
4. code/weights/data/output 的权利是否分别明确？
5. 是否能通过固定 fixture 和可复现命令验证？
6. 失败时能否回滚，是否污染现有数据/契约？

新技术先 Spike，达到对照证据后再进入长期架构。
