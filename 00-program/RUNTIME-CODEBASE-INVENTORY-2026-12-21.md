# RT-001：Viewer / Manifest / Scene Package 代码盘点与调用图

- **状态：** 初步盘点完成，待 PR review；本报告只描述仓库证据，不代表 Runtime 功能已实现或人工验收通过。
- **盘点基准：** `master` @ `083b30a9ba771541936c8f8bae92f1b56fead3cc`（2026-12-21）。
- **关联任务：** PD-009 / RT-001。
- **变更边界：** 本任务为只读代码盘点；不修改运行时代码、Schema v1、Scene Package、实验数据或人工验收状态。

## 1. 结论摘要

仓库已经有一套可运行的 **Scene Package 技术预览 Viewer**，但它不是对象级编辑 Runtime。当前实现可以读取 Scene Manifest v1、Asset Manifest v1、PLY 点云、GLB 网格和 Quality Report，完成哈希校验、显示、相机 Orbit/Pan/Zoom/Fit、资产级可见性切换和性能采样。

对象级 Runtime 的关键能力目前缺失：

- Scene Manifest v1 只有 Asset 引用列表，没有 Scene Object Instance、Object ID、父子层级或实例 Transform。
- Viewer 将每个 Asset 加载成一个 Three.js Object3D 根对象，并以 Asset ID 作为记录键；没有 Scene Object 身份层。
- UI 只有资产 Layers 与可见性 checkbox，没有 Scene Tree、对象选择/聚焦/高亮、Raycasting 或 Transform Gizmo。
- Viewer 本地服务器只支持 GET/HEAD；没有 Save/Load 写入接口、Scene Version 管理或持久化 round-trip。
- 现有浏览器测试验证的是加载、渲染、相机交互和安全边界，不是对象编辑与持久化。

因此，**不应重写 Viewer，也不应直接在 Scene Manifest v1 中增加字段**。推荐以现有 Viewer、GLB loader、Scene Package Builder 和验证器为底座，新增独立、版本化的 Runtime Scene Document / Object Instance 层。任何新 Schema 与持久化实现仍须经过 ADR-0015 决策门。

## 2. 当前代码结构与调用路径

### 2.1 加载主路径

```text
Viewer URL (?package=/package/)
  └─ viewer/server/serve.mjs
      ├─ 只提供 viewer dist 与单一 package root
      ├─ 仅 GET / HEAD
      └─ 路径规范化、realpath、symlink escape 防护
          ↓
viewer/src/main.ts :: boot()
  ├─ GET scene.json
  ├─ validateSceneManifest()
  ├─ 遍历 SceneManifest.assets[]
  │   └─ loadAsset()
  │       ├─ GET Asset Manifest
  │       ├─ validateAssetManifest()
  │       ├─ 检查 Asset ID / coordinate_system
  │       ├─ GET binary + bytes + SHA-256
  │       ├─ PLY → parsePointCloudPly() → THREE.Points
  │       └─ GLB → parseGlb() → GLTFLoader → THREE.Group
  ├─ GET / validate Quality Reports
  ├─ render scene / asset / quality metadata
  └─ animate() / OrbitControls / performance sample
```

### 2.2 关键模块

| 模块 | 仓库路径 | 当前职责 |
|---|---|---|
| Viewer 主入口 | `viewer/src/main.ts` | 初始化 Three.js、读取 Scene Package、加载资产、显示元数据、相机控制与性能采样 |
| 类型 | `viewer/src/types.ts` | SceneManifest、AssetManifest、QualityReport、ViewerState 等 TypeScript 类型 |
| GLB Loader | `viewer/src/loaders/glb.ts` | 校验 GLB magic 后用 Three.js GLTFLoader 解析，返回 glTF scene Group |
| PLY Loader | `viewer/src/loaders/ply.ts` | 解析当前支持的二进制 PLY 点云 |
| Manifest 校验 | `viewer/src/validation.ts` | Scene / Asset / Quality v1 语义校验 |
| URI 安全 | `viewer/src/security.ts` | 相对 URI 规范化与包内路径限制 |
| 本地 HTTP Server | `viewer/server/serve.mjs` | 只读静态 Viewer + 单一 Scene Package 文件服务 |
| Scene Package Builder | `kynorbit-lab/src/kynorbit_lab/scene_package.py` | 从 Spec / Run 证据复制资产、计算 bytes/SHA-256、生成 v1 manifests 与 Quality Reports |
| Package Tests | `kynorbit-lab/tests/test_scene_package.py` | Spec 语义、非法 fixture、Package Builder、幂等性等测试 |
| Viewer Tests | `viewer/tests/` | Manifest 校验、URI 安全、PLY parser、本地 server 安全测试 |
| Browser Check | `viewer/scripts/browser-check.mjs` | Playwright 验证 WebGL2、资产加载、Quality Reports、Orbit/Zoom/Pan 与证据输出 |

## 3. 身份模型现状与缺口

### 3.1 现有 Manifest 语义

- `schemas/scene-manifest.schema.json` 的 Scene v1 是封闭 Schema（`additionalProperties: false`）。
- `SceneManifest.assets[]` 每项只有 `asset_id` 与 `manifest_uri`。
- `schemas/asset-manifest.schema.json` 的 Asset v1 定义资产本体、表示类型、原生格式、URI、bytes、SHA-256、坐标系、rights 与 provenance。
- Scene 引用 Asset；当前契约没有表达同一个 Asset 在场景中的多个独立实例。

### 3.2 Viewer 当前对象映射

`viewer/src/main.ts` 中的 `loadedObjects` 是：

```ts
Array<{ assetId: string; object: THREE.Object3D; visible: boolean }>
```

PLY 资产对应一个 `THREE.Points`；GLB 资产对应一个 `THREE.Group`。GLB 内部节点由 GLTFLoader 保留在 Group 子树中，但当前 Viewer 把整个 Group 当成一个资产级对象登记。Layers checkbox 只切换整个资产对象的 `visible`。

这意味着：
- Asset ID 不能承担 Object ID 的语义。
- GLB 内部 Node 不自动等于 Kynorbit Scene Object。
- 同一 Asset 的多次实例化、独立选择和独立 Transform 尚无数据模型。
- 不应通过把 GLB node name 当作稳定 ID 来规避身份模型；name 可缺失、重复或随资产重导出改变。

## 4. 当前已有能力与尚未实现能力

| 能力 | 当前状态 | 证据 / 说明 |
|---|---|---|
| Scene Package 读取 | 已有 | `boot()` 读取 `scene.json` 与引用文件 |
| Scene / Asset / Quality v1 校验 | 已有 | `viewer/src/validation.ts` |
| PLY 点云显示 | 已有 | `parsePointCloudPly()` → `THREE.Points` |
| GLB 网格显示 | 已有 | `parseGlb()` → `THREE.Group` |
| Asset bytes / SHA-256 校验 | 已有 | Viewer 在渲染前校验 |
| Scene / Asset / Quality 元数据 | 已有 | Scene meta、Layers、Quality Reports |
| 相机 Orbit / Zoom / Pan / Fit / Reset | 已有 | OrbitControls 与顶部按钮 |
| Asset 可见性 | 已有 | Layers checkbox，粒度为 Asset |
| Scene Object Tree | 未实现 | 当前 UI 仅有 Layers |
| Object ID / Asset ID 分离 | 未实现 | 当前运行时记录只有 assetId |
| 同 Asset 多实例 | 未实现 | 当前没有独立 Object Instance 数据层 |
| 对象选择 / 取消选择 / 聚焦 / 高亮 | 未实现 | 未发现 Raycaster / Selection Controller |
| Move / Rotate / Scale | 未实现 | 未发现 Transform Controller / Gizmo |
| Undo / Redo | 未实现 | 无编辑命令栈 |
| Scene Save / Load | 未实现 | Server 只支持 GET / HEAD |
| Scene Version / 原子保存 / dirty state | 未实现 | 当前无持久化层 |
| 编辑后的 Playwright round-trip | 未实现 | Browser Check 只测 Viewer 加载与相机操作 |

## 5. 测试与验证现状

### Viewer 自动化测试

- `viewer/tests/validation.test.ts`：接受合法 Scene / Asset / Quality fixture；拒绝非法 fixture 与不支持的 Schema version。
- `viewer/tests/security.test.ts`：覆盖相对 URI 与安全解析规则。
- `viewer/tests/ply.test.ts`：覆盖 binary little-endian PLY 位置 / RGB 解析、unsupported format 与 truncated file。
- `viewer/tests/server.test.mjs`：覆盖静态文件服务、缺失资产、路径穿越、非 GET/HEAD 方法和目录列表拒绝。
- `viewer/scripts/browser-check.mjs`：检查 WebGL2、至少两个资产加载、点云和 Mesh、Quality Reports、相机 Orbit/Zoom/Pan；不是对象选择/Transform/Save/Load 测试。

### Scene Package 自动化测试

`kynorbit-lab/tests/test_scene_package.py` 覆盖 Spec 合法/非法 fixture、真实 R-001 Spec、未知字段、重复 package URI、派生来源引用、自动视觉审查证据、Builder 生成有效 Package 与幂等性。Builder 生成的仍是 ADR-0012 的 Scene / Asset / Run / Quality v1 契约。

### 当前测试不能证明的事项

现有 CI 通过不能证明对象级 Runtime 已实现，也不能证明多实例身份、Transform 数学约定、持久化原子性、版本迁移或编辑 round-trip。

## 6. 建议的增量扩展边界

以下是 RT-002 设计输入，不是本轮已批准的最终 API：

1. **保留现有 Asset Registry / Resolver / Scene Package Builder。** 不创建第二套资产注册或完整性校验体系。
2. **新增独立 Runtime Scene Document。** Scene Manifest v1 继续作为只读 Package 元数据契约；Runtime Scene Document 采用独立 schema/version，引用既有 Asset ID。
3. **引入 Object Instance 层。** 每个实例拥有稳定 Object ID、Asset ID 引用、parent Object ID、local Transform、visibility 与必要的组件声明。
4. **GLB node 与 Scene Object 分层。** GLB 内部节点作为 Asset 内部结构；只有明确的 Scene Object Instance 才能独立选择/变换。若未来支持拆分 GLB node，应另行定义 node path / source identity / derived asset provenance。
5. **Viewer 内模块化，不拆微服务。** 设计阶段评估 Scene Document、Scene Graph、Object Identity、Selection、Transform、Persistence、Renderer Capabilities 等职责；先盘点已有状态管理和模块边界，避免机械照搬文件名。
6. **持久化由明确的写入边界承担。** 当前只读 server 不应被悄悄改成任意文件写入 API；先确定保存位置、原子写入、路径白名单、版本号和失败恢复策略。
7. **保持表示原生性。** GLB 首期支持对象级编辑；PLY 可先只读；Gaussian / NeRF 不承诺 Mesh 式编辑。

## 7. 风险与待决事项

- ADR-0012 已接受且 Scene Manifest v1 封闭；不得通过“向 v1 增加可选字段”绕过版本规则。
- ADR-0015 仍为 PROPOSED；新 Scene Graph / Object Instance / Runtime Persistence 的 schema 与行为在用户决策前不得视为批准。
- Transform 的矩阵布局、四元数顺序、坐标手性、up-axis、单位和 local/world 语义必须建立 golden tests；不能仅依赖 Three.js 默认约定。
- GLB 导入时材质、节点层级、skin / animation、多个 scene、实例化与资源释放策略需要在 RT-002/后续任务中逐项明确；本轮不对它们作兼容承诺。
- 当前 server 是只读安全边界；Save/Load 必须重新评审安全模型，不应开放任意路径写入。
- 当前项目状态文档中部分 DP0–DP3 状态描述比代码目录中的 Viewer 实际实现更滞后；后续状态同步必须区分“技术预览 Viewer 已有”与“完整产品纵切片未完成”，不能将其中一者替代另一者。

## 8. RT-001 出口建议

- [x] 确认 Viewer、Scene Package Builder、Schema、fixtures 与测试路径。
- [x] 确认 Scene Manifest v1 与 Asset Manifest v1 的身份语义。
- [x] 确认 GLB Loader 输出结构及当前 assetId → Object3D 映射边界。
- [x] 确认现有 UI、浏览器自动化与 server 的实际能力边界。
- [x] 给出最小增量设计输入与风险。
- [ ] 由项目负责人 review 本报告，并确认是否进入 RT-002。
- [ ] 在 ADR-0015 获批前，不实现新 Runtime Schema / Save/Load 契约。

**结论：** RT-001 的只读盘点结果支持继续推进 Runtime v0.1 的增量设计；它不支持重写 Viewer，也不支持直接修改 Scene Manifest v1。下一项应是 RT-002 设计与 ADR-0015 review，而不是立即开始持久化代码。
