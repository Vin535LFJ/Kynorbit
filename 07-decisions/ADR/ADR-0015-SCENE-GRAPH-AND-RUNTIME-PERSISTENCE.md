# ADR-0015：Scene Graph、Object Instance 与 Runtime Persistence

- **状态：PROPOSED / 待项目负责人批准**
- **日期：2026-12-21**
- **决策者：** 项目负责人
- **关联：** ADR-0002、ADR-0006、ADR-0007、ADR-0012、ADR-0014；Runtime v0.1
- **本 ADR 不生效为规范，直到状态改为 ACCEPTED。**

## 1. 背景

Kynorbit 已有 Scene Manifest v1、Asset Manifest v1、Scene Package Builder 和 Three.js/WebGL2 Viewer。现有 Scene Manifest v1 主要以资产清单描述场景，尚不足以表达同一 Asset 在场景中的多个独立实例、稳定对象身份、父子层级、实例 Transform 和用户编辑后的版本化持久化。

ADR-0012 已接受的 Schema v1 是封闭契约（additionalProperties=false）。因此不能直接给 v1 增加 Object ID、Scene Graph 或编辑状态字段。

## 2. 需要解决的问题

1. Asset 本体身份与场景对象实例身份如何分离？
2. 一个 Asset 多次实例化时，如何保持每个实例独立选择和变换？
3. Scene Graph 如何表达层级、Transform、可见性和组件？
4. Manifest 如何与 Runtime 临时状态分离？
5. 用户保存时如何创建新 Scene Version，而不破坏源资产？
6. 新 Schema 如何与 Scene Manifest v1 兼容？

## 3. 候选方案

### A. 把对象字段直接加到 Scene Manifest v1
优点：短期改动少。缺点：违反 ADR-0012 的封闭 Schema 约束，破坏现有 fixtures 和消费者。**不推荐。**

### B. 新增版本化 Scene Graph / Runtime Scene Schema
保留 v1 读取能力；引入独立版本的 Scene Graph 持久化契约；旧 Scene Package 可通过兼容 Adapter 映射为只读/有限编辑场景。**推荐。**

### C. 完全使用 glTF 节点作为唯一 Scene Graph
优点：可复用 glTF hierarchy。缺点：无法完整承载 Kynorbit 的 Object ID、Provenance、Quality、License、外部表示和运行态；资产内部节点与场景实例层级也容易混淆。可将 glTF 节点作为 GLB Asset 内部结构，而不是唯一场景契约。

## 4. 建议决策

采用方案 B，并确立以下概念：

- **Asset ID**：资产本体的稳定身份；引用原生文件、Asset Manifest、哈希、许可、来源和质量。
- **Object ID**：某一 Scene Version 内对象实例的稳定身份；每个实例唯一，即使多个实例引用同一个 Asset ID。
- **Scene ID**：逻辑场景身份。
- **Scene Version**：不可变的持久化场景版本。
- **Scene Graph**：Object Instance、parent-child 关系、局部 Transform、可见性和组件引用。
- **Runtime State**：临时交互和执行状态，不默认持久化。
- **Scene Snapshot**：由 Manifest + Scene Graph + 被引用资产版本组成的可恢复状态。

建议的数据关系：

`Scene Version → Object Instances → Asset IDs → Asset Manifest → Native Asset Files`

Object Instance 的 Transform 是场景实例变换，不应修改 Asset 本体几何。对源几何的修改必须产生新的派生 Asset ID 和 Provenance 关系。

## 5. 契约要求（提案）

新版本至少描述：
- scene_id、scene_version、schema_version。
- coordinate_system 与 conventions（兼容现有坐标规则）。
- object_id、asset_id、parent_object_id。
- local_transform（translation / rotation / scale 或固定矩阵表达，必须明确顺序）。
- visibility、name、components、renderer_hint（仅提示，不强制绑定实现）。
- provenance_ref、quality_report_refs、license_ref。
- source_manifest_version、created_from_scene_version。
- 可选的 extension namespace，必须声明版本和能力。

单位和尺度需区分 METRIC_VERIFIED / ARBITRARY / UNKNOWN；不得将任意单位伪装为米制。坐标字段具体名称和 JSON 结构须在 Schema 设计评审中确定，不能由本 ADR 文本直接视为已实现字段。

## 6. Scene Manifest 与 Runtime State 边界

持久化：
- Scene Graph、Object ID、Asset 引用、父子关系、Transform、可见性、持久化组件、相机/环境配置。
- 用户确认保存的编辑操作。
- 场景版本和变更来源。

运行态：
- hover、selection highlight、临时 gizmo、鼠标/键盘状态、未保存的临时预览、帧缓存、GPU buffer、播放时钟（除非明确保存为 timeline position）。
- 运行态不得污染源 Asset Manifest。

## 7. Save / Load 语义

- Save 创建新的 Scene Version，不覆盖原始 Scene Package 或源 GLB。
- Save 必须校验 Schema、引用、哈希、关系无环和 Transform 合法性。
- Save 应采用临时目录/原子替换或等价事务方式，避免半写入包。
- Load 必须验证 Schema 版本、Asset URI、SHA-256 和 renderer support。
- 不支持的表示或操作显式返回 unsupported；不得静默丢弃字段。
- Round-trip 必须保持 Scene ID、Object ID、Asset ID、层级、Transform、来源和许可引用。
- 旧 v1 Scene Package 可只读加载；是否允许将其转换为新 Scene Graph 由兼容 Adapter 明确声明。

## 8. Renderer Adapter 能力模型

每种表示需声明 load / render / camera_control / pick / transform / edit / animate / persist / export 能力。v0.1 仅要求 GLB/Mesh 支持对象实例选择和 Transform；PLY 可只读。Gaussian/NeRF 不得假设支持 Mesh 式对象编辑。

## 9. 测试与验收

必须覆盖：
- 一个 Asset 创建两个 Object Instance，Object ID 不同，Asset ID 相同。
- 单实例 Transform 不影响另一实例和原始 Asset。
- Parent-child 关系无环，删除/重挂载行为确定。
- 局部/世界 Transform、矩阵序列化和坐标往返 golden tests。
- Save/Load Round-trip。
- 未知 Schema、损坏 Manifest、缺失资产、hash mismatch、unsupported renderer 的失败路径。
- v1 只读兼容测试。
- Playwright：load → select → transform → save → reload。

## 10. 后果与代价

正面：
- Scene Instance 与 Asset 本体分离。
- 多表示可以共享场景组织层而不统一几何。
- 用户编辑可持久化且可追溯。
- 旧 Schema 保持稳定。

代价：
- 新增 Scene Graph Schema、validator、fixtures、迁移和版本管理。
- Viewer 需引入 Scene Graph model 与持久化层。
- glTF 节点和场景实例之间需明确映射。

## 11. 不在本 ADR 范围

- 完整物理模拟、多人协作、云同步。
- 通用 World State 数据库。
- Gaussian/NeRF 内部编辑算法。
- 完整材质节点编辑器。
- Agent 自主修改和自动批准。

## 12. 状态与后续

本 ADR 当前为 PROPOSED。批准前不得修改 ADR-0012 或将新字段写入 Scene Manifest v1。下一步：Schema 草案、fixtures、兼容性测试、Viewer API 设计和 Runtime v0.1 实现计划评审。
