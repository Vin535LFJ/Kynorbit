# VS001 PR #41 候选复验包

> 当前口径：**TECHNICALLY READY — WAITING FOR OWNER ACCEPTANCE**
>
> 本目录只承载 PR #41 的候选复验证据。它不代替项目负责人作出人工验收决定，不修改 `09-dashboard/HUMAN-ACCEPTANCE.json`，也不改变 Stage 2 Gate、Issue #27 / #4 或 PR #41 的合并状态。

## 1. 本轮复验范围

项目负责人已于 2026-12-27 记录 `VS2-04 = PARTIAL`：第 1、3 项 PASS；第 2、4、5、6、7 项 PARTIAL。PR #41 只处理其中可直接修复的 Viewer 展示缺口：

- 相机联动 XYZ 三态轴：实心端点表示 `toward`，空心实线圆环表示 `in-plane`，空心虚线圆环表示 `away`。
- 每个可渲染图层可独立调整透明度与颜色，并执行 `Reset display`。
- Reset 恢复的是 **Viewer 初次加载后的材质基线**，不是重新读取或恢复 GLB 文件声明的材质属性。
- 显示操作只修改内存材质，不改变 Scene Package、几何、transform、可见性、对象数、质量报告数或资产 SHA-256。

本轮没有实现原始 Poisson PLY 原生渲染，也没有处理 fused 离群点、局部覆盖限制、Poisson 非水密或简化 GLB 等第 4、5 项限制。

## 2. 本机复验入口

优先使用：

```text
http://127.0.0.1:4175/?package=/package/
```

任务书指定的标准地址也已恢复为同一候选构建：

```text
http://127.0.0.1:4173/?package=/package/
```

历史 `review-packet/` 是 PR #40 人工审查时的受保护快照，继续保留原样。候选复验不要通过旧的 4174 审查页或历史截图判断 PR #41 的新控件。

### 可复现启动命令

```powershell
cd E:\Downloads\Kynorbit\viewer
npx tsc --noEmit
npx vite build --outDir ..\.scratch\viewer-review-controls-v5-dist --emptyOutDir
node server/serve.mjs --package-root D:/KynorbitScenes/vs001-delivery-area-runtime --dist-dir ../.scratch/viewer-review-controls-v5-dist --port 4175 --host 127.0.0.1
```

将 `--port 4175` 改为 `--port 4173` 即可恢复任务书指定的标准地址。重启后按需启动其中一个端口；当前两个地址均运行同一候选构建。

候选 Viewer 代码提交为 `08fc610696c89a2cb3dd4752a066fba2928a2648`，建立在 `f2fe6a3`、`f627b6a` 与 `941ccce` 之上。构建产物的文件名、字节数与 SHA-256 见 [`build-manifest.json`](build-manifest.json)。

## 3. 负责人复验步骤

1. 打开候选 Viewer，依次切换 `front`、`top`、`iso`、`back`。确认 X 红 / Y 绿 / Z 蓝，以及 `Runtime axes · +Y up` 图注。
   - `front`：+X、+Y 为 `in-plane`，+Z 为实心 `toward`。
   - `top`：深度占优的 +Y 为实心 `toward`。
   - `back`：+Z 为虚线空心 `away`。
2. 同时显示 fused 点云与派生 GLB。分别设置高对比颜色和不同透明度，观察双层贴合；再依次点击两层各自的 `Reset display`，确认只重置对应图层，另一层保持当前外观。
3. 对第 2、6、7 项给出新的明确判断，并单独说明是否接受第 4、5 项的已知质量限制。自动截图、画布哈希和 CI 均不能替代这一人工判断。

### 3.1 标准机位

打开候选页后按 `F12`，在 Console 中逐条输入以下命令，可切换到与候选截图一致的标准机位：

```js
window.__KYNORBIT_VIEW__.setView("front")
window.__KYNORBIT_VIEW__.setView("top")
window.__KYNORBIT_VIEW__.setView("iso")
window.__KYNORBIT_VIEW__.setView("back")
```

输入 `window.__KYNORBIT_VIEW__.views` 可列出当前支持的视角名称。手动旋转可用于自由观察；与截图逐项核对时，先切换到上述标准机位。

### 3.2 第 4、5 项历史证据入口

PR #41 没有改变 fused 点云、原始 Poisson Mesh、派生 GLB 或质量报告。历史 [`../review-packet/`](../review-packet/README.md) 仍是第 4、5 项未变化事实的有效证据；PR #41 的新轴指示器和图层显示控件只在 `4173` / `4175` 候选页判断。

- 融合点云多视角与质量面板：[`02-pointcloud-front.png`](../review-packet/02-pointcloud-front.png)、[`02-pointcloud-right.png`](../review-packet/02-pointcloud-right.png)、[`02-pointcloud-top.png`](../review-packet/02-pointcloud-top.png)、[`02-pointcloud-iso.png`](../review-packet/02-pointcloud-iso.png)、[`06-quality-pointcloud.png`](../review-packet/06-quality-pointcloud.png)。
- 派生 GLB 多视角与质量面板：[`03-glb-front.png`](../review-packet/03-glb-front.png)、[`03-glb-right.png`](../review-packet/03-glb-right.png)、[`03-glb-top.png`](../review-packet/03-glb-top.png)、[`03-glb-iso.png`](../review-packet/03-glb-iso.png)、[`06-quality-mesh.png`](../review-packet/06-quality-mesh.png)。
- 原始 Poisson Mesh 与派生 GLB：[`REVIEW-ENTRY.html#materials-b`](../review-packet/REVIEW-ENTRY.html#materials-b) 含原始 955 万面 Mesh、Known-Pose 对照与派生 GLB 的完整目视材料；独立几何审计见 [`GEOMETRY-AUDIT.md`](../review-packet/GEOMETRY-AUDIT.md)、[`ply-glb-consistency-audit.json`](../review-packet/ply-glb-consistency-audit.json)。

### 3.3 负责人决定回复模板

完成目视后，可复制以下纯文本模板，填写后发回：

```text
reviewer:
decided_at:
item_2_verdict: PASS / PARTIAL / FAIL
item_2_note:
item_4_limit: ACCEPT_KNOWN_LIMIT / KEEP_PARTIAL / REJECT
item_4_note:
item_5_limit: ACCEPT_KNOWN_LIMIT / KEEP_PARTIAL / REJECT
item_5_note:
item_6_verdict: PASS / PARTIAL / FAIL
item_6_note:
item_7_verdict: PASS / PARTIAL / FAIL
item_7_note:
r001_disposition: KEEP_EXISTING_PARTIAL / NEW_DECISION
r001_note:
merge_pr_41: YES / NO
close_issue_27: YES / NO
close_issue_4: YES / NO
stage2_gate_request: KEEP_NOT_PASSED / RE_EVALUATE
stage2_gate_note:
start_vs2_05: YES / NO
next_stage_scope:
authorize_human_acceptance_update: YES / NO
```

若 `r001_disposition` 为 `NEW_DECISION`，再填写以下三项：

```text
r001_known_pose: PASS / PARTIAL / FAIL
r001_independent_sfm: PASS / PARTIAL / FAIL
r001_mesh_gate: PASS / PARTIAL / FAIL
r001_baseline: YES / NO
```

`ACCEPT_KNOWN_LIMIT` 只记录负责人接受对应已知限制，不会自行把第 4、5 项升级为 `PASS`。该模板只记录负责人意图，不会自动修改仓库。收到后仍需按证据检查 Stage 2 Gate 条件，并且只在 `authorize_human_acceptance_update: YES` 时更新人工验收记录。PR #41 合并、Issue #27 / #4 关闭、VS2-05 启动和下一阶段范围均保留各自独立开关，不能由其中任一项推定其他授权。任何未明确填写的授权字段均不得推定为同意。

## 4. 受 Git 跟踪的精选证据

### 4.1 总览与 back 视角

![候选总览](01-overview-both-iso.png)

`01-overview-both-iso.png`：最终候选构建的真实 `delivery_area` 包，fused 点云与派生 GLB 同时显示，侧栏包含 Runtime Scene 与 Layers。

![back 视角](04-both-back.png)

`04-both-back.png`：back 视角下，+X 与 +Y 为 in-plane，+Z 使用虚线空心 away 标记。

![back 轴细节](08-candidate-back-axis.png)

`08-candidate-back-axis.png`：以 2× 像素密度单独采集的 back 轴细节，清楚展示 `+Z` 的虚线空心 `away` 圆环及三态图例。

### 4.2 两层显示控件

![两层显示控件](08-candidate-layers.png)

`08-candidate-layers.png`：同一视口中完整展示 fused 点云与派生 GLB 的透明度、颜色覆盖、Reset display 和 Reset 语义说明。原始 Poisson PLY 仍明确标为 `not rendered`。

### 4.3 自动样式结果

![点云样式画布](r001-2400-viewer-styled.png)

`r001-2400-viewer-styled.png`：fused 点云设为 55% / `#ff8a4c` 时的真实画布，仅为自动证据。

![GLB 样式画布](r001-2400-viewer-mesh-styled.png)

`r001-2400-viewer-mesh-styled.png`：派生 GLB 设为 45% / `#38d6ff` 时的真实画布，仅为自动证据。

## 5. 自动验证结果

- Viewer 单测：9 个测试文件、46/46 PASS；包含多材质 GLB 的独立 Viewer-loaded 基线恢复。
- `tsc --noEmit`、隔离 Vite build：PASS。
- `browser-check.mjs`：synthetic fixture、5 个负向错误包、真实 `D:/KynorbitScenes/vs001-delivery-area-runtime` 全部 PASS；0 个非预期 console errors。真实包仅保留 1 条预期的原始 Poisson PLY `unsupported` 警告。
- 真实包仍加载 Runtime Scene `v0001`、3 objects、`METRIC_VERIFIED`、`+Y`；fused PLY 3,368,012 点；GLB 43,873 顶点 / 79,999 三角形；原始 Poisson PLY 保持 `unsupported / not rendered`。
- 双层同时样式化后，`visibleObjectCount = 3`、Runtime Scene object count = 3、quality report count = 2 均不变。
- 画布 SHA-256：基线 `260473728fd88ff2b154d488283b0aa7da2f2420aad579194c4f3a2c84af06c5`；点云样式 `c1756d85396b980211c70b396cd44feaf41bacfc571221982e5c6cec06bb45d1`；GLB 样式 `c0c84c934bd97fb0f4322b227c0a0b18e7917edd6bb047debbc992fb71f81f26`；双层同时样式 `8ea758403f9b74d827de23447e019efdb0e3265e135b56f063fc22b2b30f777e`。仅重置点云后，GLB 样式保持不变；再重置 GLB 后，画布逐字节恢复基线。
- 上述 styled 静态帧哈希对应本次受跟踪候选采集；同一次运行内的 Reset 恢复为逐字节断言。独立复跑中观察到点云 styled 帧出现 1 个像素、单通道 1 级的光栅化差异，因此跨运行的 styled 静态哈希不作为硬性字节身份；Reset、双层独立性、计数与几何断言保持有效。
- 本次最终 headless 运行记录：cold load `1334.3 ms`、FPS `30.25`、JS heap `186,644,977 B`。这些数值只记录当前工作站自动运行，不代表人工交互性能验收。
- 完整机器可读摘要：[`browser-e2e-summary.json`](browser-e2e-summary.json)（含 synthetic、5 个负向包与真实包）、[`review-captures.json`](review-captures.json)（23 张候选采集的元数据；其中 6 张精选图纳入本目录）、[`build-manifest.json`](build-manifest.json)（构建文件与摘要）。

## 6. 证据与状态边界

- 历史 [`../review-packet/`](../review-packet/README.md) 保持 2026-12-27 人工验收时快照不变，不覆盖其 20 张截图或 `SHA256SUMS.txt`。
- `09-dashboard/HUMAN-ACCEPTANCE.json` 中的 VS2-04 记录写于 2026-12-27，当时 PR #40 尚未合并。记录中的“PR #40 未合并”属于决定时历史事实。PR #40 随后已合并为 `2dbd9e9`，该验收记录不回溯改写。
- 历史 [`../review-packet/REVIEW-ENTRY.html`](../review-packet/REVIEW-ENTRY.html) 是人工决定前的受保护快照。当前候选状态和 PR #41 控件以本目录、`4173` 与 `4175` 为准；第 4、5 项未变化事实仍可引用该历史证据。
- 真实生产包 `D:/KynorbitScenes/vs001-delivery-area-runtime` 为只读输入，未重跑、未覆盖、未修改。
- `VS2-04`、`R-001-VISUAL`、`R-001-MESH-GATE` 仍为 `PARTIAL`；`Stage 2 Gate` 仍为 `NOT_PASSED`；Issue #27 与 #4 仍为 OPEN；PR #41 仍未合并。
- 是否合并 PR #41、是否启动 VS2-05、是否关闭 Issue #27 / #4，以及是否在负责人复验后更新人工验收和 Stage 2 Gate，均需项目负责人单独明确指示。

文件完整性见 [`SHA256SUMS.txt`](SHA256SUMS.txt)。
