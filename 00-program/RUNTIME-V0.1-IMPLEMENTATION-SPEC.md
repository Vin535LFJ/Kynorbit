# Runtime v0.1 开发规格（GLB 静态场景编辑纵切片）

> **范围提示（2026-12-23）：** 本文保留早期 Runtime 编辑器愿景与候选设计（选择、Transform、Save/Load 等），并非当前已批准的 VS001 Stage 2 任务。当前 Stage 2 是只读 Runtime Scene → Viewer 集成；编辑、语义对象操作和持久化均已明确 DEFERRED，除非新的用户任务和单独 Gate 改变范围。

- **状态：历史性/广义产品规格（PROPOSED）；不得作为当前 Stage 2 执行范围。** ADR-0015 的数据契约约束仍有效；当前 VS001 只读实现范围以 [DELIVERY-ROADMAP-v1.0.md](DELIVERY-ROADMAP-v1.0.md) 与 [VERTICAL-SLICE-001.md](VERTICAL-SLICE-001.md) 为准。
- **日期：2026-12-21**
- **目标：** 将现有 Scene Package Viewer 演进为可选择、可变换、可保存和可重新加载的静态 GLB 场景 Runtime。
- **前置：** ADR-0015 已于 2026-12-21 获项目负责人批准；不得破坏 ADR-0012 Scene Manifest v1。RT-002 设计交付仍须同步并审查，RT-004 负责最终 Schema/Validator/fixtures。

## 1. 用户故事

作为 Kynorbit 用户，我可以打开一个已验证的 Scene Package，查看场景对象层级，选择某个对象实例，调整其位置/旋转/缩放，将编辑保存为新的场景版本，关闭后重新打开，并看到对象身份、层级、变换、来源和许可信息保持一致。

## 2. v0.1 范围

### MUST
- 读取现有 Scene Package、Scene Manifest v1 和 GLB Asset。
- 构建可显示的 Scene Graph / Object Tree。
- 每个对象实例有稳定 Object ID；Asset ID 保持引用关系。
- 选择、取消选择、聚焦对象。
- Move / Rotate / Scale。
- 显示对象身份、资产引用、局部 Transform、坐标/单位状态和来源摘要。
- 保存为新的 Scene Version；不覆盖原始 GLB。
- 重新加载后 Round-trip 正确。
- 关键操作有 Playwright E2E。
- 失败/unsupported 有明确错误，不静默成功。

### SHOULD
- Transform 数值 Inspector。
- Undo/Redo 至少覆盖 Transform 操作。
- dirty-state 提示与保存确认。
- 场景版本差异摘要。

### OUT OF SCOPE
- Gaussian/NeRF 编辑。
- PLY 点云对象级编辑（先只读）。
- 材质节点编辑、复杂光照编辑。
- 物理模拟、碰撞系统、多人协作、云同步。
- 时间轴、Rig/Motion 编辑。
- Agentic 自动修复和大型 Studio。

## 3. 现有能力复用

优先复用：
- `schemas/scene-manifest.schema.json` / `asset-manifest.schema.json`（v1 只读契约）。
- `kynorbit-lab/src/kynorbit_lab/scene_package.py` 与 Scene Package Builder。
- `viewer/src/main.ts`、GLB loader、PLY loader、validation、安全 URI 解析和现有 UI 状态。
- Viewer 的 browser-check、Vitest、server tests。
- 现有错误 fixture（missing asset / hash mismatch / invalid manifest）。

不得另建第二套 Asset Registry、Resolver 或 Quality Report。

## 4. 建议逻辑模型（非最终 JSON Schema）

```ts
type AssetId = string;
type ObjectId = string;
type SceneId = string;
type SceneVersion = string;

interface SceneObject {
  objectId: ObjectId;
  assetId: AssetId;
  parentObjectId: ObjectId | null;
  name: string;
  localTransform: {
    translation: [number, number, number];
    rotation: [number, number, number, number];
    scale: [number, number, number];
  };
  visible: boolean;
  components: Record<string, unknown>;
}

interface RuntimeSceneDocument {
  schemaVersion: number; // new versioned contract; not Scene Manifest v1
  sceneId: SceneId;
  sceneVersion: SceneVersion;
  objects: SceneObject[];
  sourceManifestUri: string;
}
```

此模型仅用于讨论。最终字段、Transform 表达和 schema_version 必须经 ADR-0015 和 Schema review 决定。

## 5. 场景与资产加载流程

1. 读取 Scene Package root。
2. 校验 Scene Manifest v1 与 Asset Manifest。
3. 校验 URI 仅位于 package root 允许范围。
4. 校验资产文件长度/哈希（沿用现有校验逻辑）。
5. 加载 GLB。
6. 建立 GLB 内部节点与场景 Object Instance 的映射。
7. 生成/读取稳定 Object ID。
8. 建立 parent-child graph，拒绝重复 ID、悬空 parent 和环。
9. 建立 Renderer capability record。
10. 完成加载后输出可供测试读取的 runtime state。

## 6. 编辑行为

### Selection
- 点击对象选择唯一 Object ID。
- 选中对象显示 outline/highlight。
- 同一 Asset 的多个实例必须能独立选择。
- 点选不支持 pick 的 Renderer 时显示明确提示。

### Transform
- Move/Rotate/Scale 支持 local/world 模式，默认 local。
- Transform 只作用于 Object Instance，不修改源 Asset。
- 严格遵循 ADR-0015：右手系、Y-up、米；Column Vector；`L=T×R×S`；`W_child=W_parent×L_child`；JSON 矩阵 Row-major；Quaternion `wxyz`。资产坐标必须显式适配，不得隐式换轴或缩放。
- 非法数值（NaN/Infinity/非正 scale 如不支持）必须拒绝。
- 编辑状态必须可撤销（SHOULD），并更新 dirty-state。

### Persistence
- 保存生成新的 scene version。
- 保存前校验引用、ID、关系、Transform、Schema 和 Provenance。
- 写入应原子化；保存失败不能留下看似成功的半成品。
- 重载后必须恢复 Scene Graph 与所有持久化 Transform。
- 原始 GLB SHA-256 不变。

## 7. API / 模块边界建议

建议在 Viewer 内部拆分而非微服务：
- `scene/scene-document.ts`：版本化 Scene Document 类型和校验。
- `scene/scene-graph.ts`：节点关系、查找、遍历、无环校验。
- `scene/object-identity.ts`：Object ID / Asset ID 映射。
- `editor/selection-controller.ts`：选择、聚焦和高亮。
- `editor/transform-controller.ts`：Gizmo 与 Transform。
- `persistence/scene-store.ts`：Save/Load、版本、dirty-state。
- `renderers/capabilities.ts`：表示能力声明。
- `tests/fixtures/scene-runtime-v0.1`：固定场景、错误和 round-trip fixtures。

上述文件名为建议，不代表仓库已有这些文件；实现前应先核查现有目录，避免重复抽象。

## 8. 测试矩阵

| 测试层 | 用例 | 验收 |
|---|---|---|
| Contract | Runtime document valid/invalid fixtures | validator 接受合法包、拒绝非法包 |
| Unit | ID 唯一性、父子关系、环检测 | 所有边界 case 通过 |
| Unit | Transform / matrix / quaternion | golden 往返一致 |
| Integration | Manifest + Asset + GLB mapping | 真实 fixture 可加载 |
| Integration | 多实例共享 Asset | 每个 Object 独立 Transform |
| Persistence | Save/Load round-trip | Object ID、层级、Transform 不丢失 |
| Security | path traversal / missing asset / hash mismatch | fail-closed |
| Browser | select / gizmo / save / reload | Playwright 全链路通过 |
| Performance | cold load / FPS / frame time / memory | 先建立 baseline，再设阈值 |
| Human | 操作可理解性、视觉/交互质量 | 独立人工评价 |

## 9. 验收标准（v0.1 Alpha）

- [ ] 至少一个固定 Scene Package fixture 可加载。
- [ ] Scene Tree 展示层级与 Object ID。
- [ ] 同一 Asset 的两个实例具有不同 Object ID。
- [ ] 单实例选择和 Transform 不影响其他实例。
- [ ] local/world Transform 行为有 golden tests。
- [ ] Save 产生新 Scene Version，不覆盖原资产。
- [ ] Reload 后对象身份、层级、Transform、来源和许可引用一致。
- [ ] invalid manifest / missing asset / hash mismatch 有明确错误。
- [ ] Playwright 覆盖 load → select → transform → save → reload。
- [ ] CI 通过，未运行的 GPU/真实实验测试明确标注。
- [ ] 人工交互检查记录 ACCEPTED / PARTIAL / REJECTED；自动化通过不能代替人工接受。

## 10. 开发任务切片

1. RT-001：Viewer/Manifest/Package 现状盘点和调用图（COMPLETED）。
2. RT-002：Scene Graph/Object Instance 类型、Runtime Scene 契约和 Transform 设计（本地交付，尚待同步/审查）。
3. RT-003：ADR-0015 评审与批准（ACCEPTED，2026-12-21）。
4. RT-004：Runtime Scene Document Schema、Python Validator、TypeScript 类型/验证接口、valid/invalid fixtures、跨语言一致性与 Scene Manifest v1 兼容测试。
5. RT-005：GLB 节点到 Object ID 映射及稳定 ID tests。
6. RT-006：Scene Tree、选择和聚焦。
7. RT-007：Transform controller、local/world 模式和 golden tests。
8. RT-008：versioned Save/Load 与原子持久化。
9. RT-009：Playwright E2E、性能基线和人工验收包。

正式创建任务前先检查现有 PD Backlog/Tracker 是否可扩展；RT 编号目前只是本规格的提案 ID。

## 11. 开发启动 Gate

RT-001 已完成。RT-002 的本地交付尚未推送到远端，须先同步并评审。ADR-0015 已接受；RT-004 在 RT-002 契约审查后进入 READY，负责正式 Schema/Validator/fixtures 与兼容测试。RT-005 及后续 UI 编辑任务必须依赖 RT-004 的通过证据。
