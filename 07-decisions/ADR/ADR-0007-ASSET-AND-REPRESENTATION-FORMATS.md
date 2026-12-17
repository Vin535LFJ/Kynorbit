# ADR-0007：资产与场景表示格式策略

- 状态：ACCEPTED
- 日期：2026-12-17

## 决策

在保留 [ADR-0002](ADR-0002-MULTIPLE-REPRESENTATIONS.md) 多表示并存的前提下，确认以下格式策略：

- **Manifest**：JSON + JSON Schema（Scene / Asset / Run / Quality / Dataset）。
- **Mesh**：glTF 2.0 / GLB 为主，保留必要的 Blender `.blend` 源资产；OBJ/PLY 可作中间格式。
- **Point Cloud**：PLY 为基础格式；超大规模或地理空间点云必要时评估 LAS / LAZ。
- **Gaussian / NeRF / COLMAP**：保留各自原生表示与必要元数据，不强制转 Mesh。
- **Rig / Motion**：保留骨架与动作原生数据，显式登记关节名称/顺序、骨架层级、帧率、时间戳/时间基准、单位、坐标约定与 Retargeting 映射。
- **OpenUSD**：未来候选，不设为当前强制依赖；仅当复杂场景组合/非破坏性编辑出现真实需求时再评估。

## 原因

不同表示在几何、外观、实时性、编辑性与保真度上各有取舍；统一强制转 Mesh 会丢失信息。JSON + Schema 作为语言中立契约便于校验、版本化和审计。

## 后果

- 任何跨表示转换都创建新资产并记录工具、版本、参数与来源；许可随资产走。
- 资产以 SHA-256 标识内容，Manifest 记录路径 + 哈希。
- 当前仓库尚无 Scene/Asset/Run Schema 实现；Schema 版本策略与校验入口留待后续 ADR（建议 ADR-0012）。
- 详细字段草案保留在 [ARCHITECTURE-TECH-STACK-PROPOSAL-v0.1.md](../../00-program/ARCHITECTURE-TECH-STACK-PROPOSAL-v0.1.md) §5，未确认细节仍属 Proposal。
