# ADR-0015：Scene Graph、Object Instance 与 Runtime Persistence

- **状态：ACCEPTED / 项目负责人已批准（2026-12-21）**
- **日期：2026-12-21**
- **决策者：** 项目负责人
- **关联：** ADR-0002、ADR-0006、ADR-0007、ADR-0012、ADR-0014；Runtime v0.1
- **本 ADR 的架构决策已生效；Schema、Validator 和 Runtime 代码仍须经过 RT-004 及后续实现与测试，不得把决策批准等同于功能完成。**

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

## 4. 已批准决策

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

## 5. 契约要求（已批准的架构约束；具体 JSON 字段形状由 RT-004 评审）

新版本至少描述：
- scene_id、scene_version、schema_version。
- coordinate_system 与 conventions（兼容现有坐标规则）。
- object_id、asset_id、parent_object_id。
- local_transform（translation / rotation / scale 或固定矩阵表达，必须明确顺序）。
- visibility、name、components、renderer_hint（仅提示，不强制绑定实现）。
- provenance_ref、quality_report_refs、license_ref。
- source_manifest_version、created_from_scene_version。
- 可选的 extension namespace，必须声明版本和能力。

单位和尺度需区分 METRIC_VERIFIED / ARBITRARY / UNKNOWN；不得将任意单位伪装为米制。坐标字段具体名称和 JSON 结构由 RT-004 Schema 评审确定，不能由本 ADR 文本直接视为已实现字段。已批准的 Transform/坐标规范如下：

- 坐标系：右手系（Right-handed）、Y-up；Runtime 的规范长度单位为米。只有尺度已验证或来源提供明确换算因子时，才可将资产转换并声明为米制。若来源尺度为 ARBITRARY / UNKNOWN，必须保留该状态，不得伪称米制；坐标轴/单位转换均通过显式 Asset Coordinate Adapter 完成。
- 数学约定：Column Vector；局部矩阵组合为 `L = T × R × S`；子对象世界矩阵为 `W_child = W_parent × L_child`。
- JSON 矩阵数组序列化：Row-major。该序列化顺序不改变 Column Vector 数学约定；各库适配必须显式实现并通过 golden tests。
- 四元数序列化顺序：`wxyz`。
- 禁止隐式换轴、隐式单位缩放或把 ARBITRARY/UNKNOWN 标记为米制。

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
- Save 应通过独立 Scene Store 执行，并采用临时目录/原子替换或等价事务方式，避免半写入包。
- Save 必须执行 Scene Version / expected-version 检查；冲突时拒绝覆盖并返回可诊断的版本冲突，不得 last-write-wins 静默覆盖。
- Load 必须验证 Schema 版本、Asset URI、SHA-256 和 renderer support。
- 不支持的表示或操作显式返回 unsupported；不得静默丢弃字段。
- 删除带子节点的父对象时，子对象必须重新挂接到确定的父级（默认提升到被删除节点的父级/根级），并保持其删除前的世界变换。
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

## 12. 状态、批准记录与后续

**状态：ACCEPTED（2026-12-21）。** 项目负责人已明确批准 DEC-025 与 DEC-026 对应的推荐方案。本 ADR 是其正式架构记录。

批准范围：
- 采用独立、版本化的 Runtime Scene Document / Scene Graph；不修改 ADR-0012 的 Scene Manifest v1 封闭契约。
- Asset ID 与 Object ID 严格分离；同一 Asset 可被多个 Object Instance 引用。
- 采用本 ADR 第 5 节的右手系、Y-up、米制目标、Column Vector、`L=T×R×S`、父子世界矩阵组合、Row-major JSON 矩阵序列化和 wxyz 四元数约定；资产坐标转换必须显式。
- Scene Manifest/Scene Graph 的持久化数据与临时 Runtime State 分离；Scene Store 独立、原子写入并检查版本冲突。
- 删除父节点时子节点重挂并保持世界变换。
- v0.1 以 GLB/Mesh 为完整对象编辑目标；PLY 首期只读；Gaussian/NeRF 保留原生表示，不承诺 Mesh 式编辑。

**批准不等于实现完成。** RT-001 已完成；RT-002 设计交付仍需同步到可审查的远端分支并完成评审；RT-004 才负责正式 Schema、Validator、fixtures、跨语言一致性和 v1 兼容验证。RT-005～RT-009 依赖前序任务，不得跳过。

下一步：将 RT-002 本地设计交付推送/提交 PR 并完成设计审查；随后执行 RT-004。
