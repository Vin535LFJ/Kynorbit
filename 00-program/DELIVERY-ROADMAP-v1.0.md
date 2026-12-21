# Kynorbit 整体规划与分阶段交付路线图 v1.0

- 状态：PROPOSED / 待项目负责人批准
- 日期：2026-12-21
- 规划编号 WP/Wave 不替代 P0–P5、G0–G6、历史执行 P0–P6 或 G-001 M1–M5。

## 1. 规划原则

Runtime 产品线与专业 AI 实验线并行；复用现有 Manifest/Resolver/Scene Package/Runner/Viewer；先做可验收纵切片；每阶段设输入、出口和证据；GPU 重型任务串行；不改变基线、ADR、人工验收和许可状态。

## 2. 当前开发起点

- master HEAD：083b30a9ba771541936c8f8bae92f1b56fead3cc。
- PR #16/#18 merged；master Program Validation run 50782292030 SUCCESS。
- PR #19 C-001 v0.1.1 regeneration OPEN，两个 checks SUCCESS；artifact 是技术证据，非人工视觉验收。
- 已有 Scene/Asset/Run/Quality Schema v1、Dataset Resolver/Integrity/License Gate、Scene Package Builder、Runner v0、Three.js/WebGL2 Viewer、GLB/PLY 加载和只读 Console。
- Viewer 尚未形成通用 Scene Graph、Object Instance、选择/变换和完整 Save/Load。
- R-001 TR-005 A–D 完成；TR-006 facade BLOCKED；视觉/Mesh Gate PARTIAL。
- R-003 controlled baseline 已完成、held-out 已评价一次、Dev scene 未运行；旧 held-out 不可复用。
- C-001 v0.1.0 Pilot 仍 REJECTED；PR #19 v0.1.1 技术证据不替代人工复评。
- G-001 M1/M2 完成、M3 进行中、M4-A 是 2D Canvas Compositor，不是真 3D Runtime；held-out 已消耗。
- R-002/H-001/D-001 受权重/数据许可与资源前置条件限制。
- EXECUTION-PROGRESS 文件时间戳为 2026-12-20；23 DONE/5 PARTIAL/3 BLOCKED/4 BLOCKED_LICENSE/2 NOT_STARTED 仅是历史快照。

## 3. 工作包

### WP-0 治理收口
PR #19 review/artifact/CI/状态核验；更新状态快照；核实 branch protection；清理过时入口文档；保留失败历史。
**出口：** PR/CI/master 证据清楚，未知项标 UNVERIFIED，未误改人工验收。

### WP-1 Runtime 需求与契约
盘点 Viewer/Manifest/Package API；设计 Asset ID 与 Object ID；定义 Scene Graph、Transform、Scene Version、Save/Load；提出 ADR-0015；建立 Schema 草案、fixtures、golden tests 和 Renderer capability contract。
**出口：** 用户批准范围，ADR/Schema/迁移策略评审通过，v1 保持兼容。

### WP-2 Runtime v0.1 GLB 编辑闭环
Scene Package/GLB 加载；Scene Tree；稳定 Object ID；对象选择；Move/Rotate/Scale；Inspector；新 Scene Version 保存；Reload；Playwright E2E；错误处理。
**出口：** 对象实例可独立编辑，原始 GLB 不变，重载后 ID/层级/Transform/Provenance 一致，CI 和人工交互检查通过。

### WP-3 Multi-Representation Runtime
先复用 PLY Renderer 并声明只读能力；Gaussian 独立 Spike；NeRF 专用 Adapter；每种表示声明 load/render/pick/transform/edit/animate/persist 能力。
**出口：** 真实 fixture、加载/性能/内存报告、unsupported 行为和能力矩阵齐全。

### WP-4 Dynamic World
G-001 M3-C 真 3D 角色、M3-D 检测/跟踪/状态驱动、新独立验证数据/权利、M4-B Three.js/WebGL2 Runtime、Rig/Motion/时间轴/动态持久化。
**出口：** 合法独立数据、时间一致性、真实 3D Runtime、纹理保真和 M5 验收证据齐全。不得重用已消耗 held-out；现有 361 帧不可简单视作独立 held-out。

### WP-5 Agentic Build-Run-Check-Repair
前置 Runner 确定性、失败分类、Quality Report、Golden tests、held-out protection、License Gate、回滚机制。Agent 只能在 allowlist 范围提出/执行修复，高风险变更人工批准。

## 4. 专业实验并行泳道

| 实验 | 近期动作 | 禁止事项 |
|---|---|---|
| R-001 | 保留 TR-005 多场景成果，核查 TR-006 前置条件 | 点云 F1 不得用于 Mesh |
| R-002 | 精确 repo/model card/weights/license/8GB 预算审查后 Smoke | 不先下载大权重 |
| R-003 | train/validation 调参，新 Dev run | 不复用 held-out |
| C-001 | PR #19 artifact + v0.1.1 新输出独立人工复评 | CI 不等于视觉接受 |
| G-001 | M3-T0/M3-C/M3-D 与独立数据/权利 | M4-A 2D 不等于 3D Runtime |
| H-001 | AIST++/动作数据许可审查 | BLOCKED_LICENSE 时不下载训练 |
| D-001 | KITTI-360 权利、子集、资源审查 | 不假设可商用 |

## 5. 30/60/90 天目标（规划目标，不是承诺）

- **0–30 天：** WP-0 完成；WP-1 需求/ADR/Schema/测试设计；RT-001～RT-006 逐步实现 Scene Graph、Object ID、GLB mapping、选择和 Transform。
- **31–60 天：** Save/Load、Round-trip、Playwright、性能基线；PLY capability；C-001 人工复评；R-003 Dev run 条件评估；G-001 数据/许可有结论。
- **61–90 天：** 条件满足时 Gaussian Renderer Spike；G-001 真 3D 角色与 Runtime 集成计划；只读质量门户；受限 Agent repair prototype。

## 6. 依赖关系

```mermaid
flowchart TD
 A[WP-0 Governance] --> B[WP-1 Contracts and ADR]
 B --> C[WP-2 Runtime v0.1]
 C --> D[WP-3 Multi-Representation]
 C --> E[WP-4 Dynamic World]
 F[Professional Experiments] --> G[Verified Asset Adapters]
 G --> C
 G --> D
 G --> E
 C --> H[WP-5 Agentic Repair]
 D --> H
 E --> H
```

## 7. Runtime 第一批 Backlog（提案 ID，正式登记前需查重）

| ID | 工作项 | 依赖 | 验收 |
|---|---|---|---|
| RT-001 | Viewer/Manifest/Package 现状盘点 | WP-0 | 调用图与缺口表 |
| RT-002 | Scene Graph/Object Instance 数据模型 | RT-001 | Schema/Type + fixtures |
| RT-003 | ADR-0015 评审与批准 | RT-002 | 兼容策略批准 |
| RT-004 | GLB 节点到 Object ID 映射 | RT-002 | 稳定 ID tests |
| RT-005 | Scene Tree + Selection | RT-004 | Playwright |
| RT-006 | Move/Rotate/Scale | RT-005 | Transform golden |
| RT-007 | Save/Load versioned scene | RT-003/006 | Round-trip |
| RT-008 | E2E + 性能基线 | RT-007 | CI、浏览器和资源报告 |

正式登记前先检查 PD Backlog/Tracker，不重复创建任务。

## 8. 开发启动 Gate

首个 Runtime 实现前完成 Viewer/Scene Package 盘点、Scene Graph/Object ID 语义、ADR-0015 评审、Transform 坐标约定、GLB fixture、Acceptance Criteria、Playwright 测试计划、资源估计和回滚策略。满足后 RT-001/RT-002 可 READY；大规模 UI 实现不得先于契约决策。
