# Vertical Slice 001 — ETH3D delivery_area 室内重建场景审查

- 状态：**Stage 1 Gate PASSED（2026-12-23）**
- Stage 2：**DONE — Stage 2 Gate PASSED（2026-12-31）**。Runtime Scene → Viewer 只读集成与 PR #41 显示修复均已合并；VS2-03 真实 package 浏览器验证于 2026-12-25 通过（[证据](../viewer/evidence/vs001-runtime-scene/README.md)）；VS2-04 人工审查于 2026-12-27 记录 PARTIAL（历史保留），并在负责人于 **2026-12-31** 完成合并后复验后记录为 **ACCEPTED**（第 1、2、3、6、7 项 PASS，第 4、5 项已知质量限制正式接受并保留 PARTIAL），任务 **DONE**（[HUMAN-ACCEPTANCE.json](../09-dashboard/HUMAN-ACCEPTANCE.json)，详见 §7 末尾）。该 Gate 仅覆盖 VS001 非商业只读审查切片：R-001 维持 **PARTIAL**，VS2-05 保持 **DEFERRED**，任务 [#27](https://github.com/Vin535LFJ/Kynorbit/issues/27) 与 Issue #4 保持 **OPEN**
- 许可：ETH3D CC BY-NC-SA 4.0；仅限项目负责人已确认的非商业研究/实验范围。

## 1. 场景与输入

选定 ETH3D 官方多视图立体基准中的 `delivery_area` 室内场景。选择依据是 Kynorbit 已有真实采集数据、相机标定/位姿、激光扫描参考、COLMAP 重建结果、Scene Package 和真实 Viewer E2E 证据；本阶段不再为场景选择引入新的数据下载。

输入包括：
- 44 张 DSLR undistorted 图像，6208×4135。
- 官方相机标定和 44 条相机位姿。
- `scan1.ply`、`scan2.ply` 和 `scan_alignment.mlp` 参考。
- 数据归档 SHA-256：
  - `delivery_area_dslr_undistorted.7z`: `9acf5efec4b99a69b89ebb87b403259730756c1a510307c92e5f2ce2d22658f3`
  - `delivery_area_dslr_scan_eval.7z`: `8e07f7a7956a41c1ecc18ca8a61d3fff274c080050301a1b7dff12a3ca5ed5d2`
- 原始数据、缓存和运行目录在用户工作站仓库外；本切片不新增提交原始数据或大体积重建文件。

## 2. 权利边界

ETH3D 官方网站声明数据采用 **CC BY-NC-SA 4.0**（[Creative Commons 法律文本](https://creativecommons.org/licenses/by-nc-sa/4.0/)）；仓库 `04-experiments/R-001-ETH3D/artifacts/NOTICE.md` 记录数据及其衍生材料仅限非商业实验、研究和讨论；再分发须署名并采用相同许可，不授权商业使用。

项目负责人已于 2026-12-15 确认 `DS-ETH3D / delivery_area` 用于非商业实验和研究，`commercial_use_authorized=false`。因此：
- 允许当前项目的非商业技术研发、实验、内部评审和符合 CC BY-NC-SA 4.0 的研究展示。
- 不允许商业客户交付、商业营销/演示、商业训练或超出许可的再分发。
- 不得把本切片描述为“商业可用”。
- 第三方代码、库、模型权重和其他资产的许可证独立审查。

来源：[ETH3D 官方网站](https://www.eth3d.net/)；仓库权利记录：[R-001 NOTICE](../04-experiments/R-001-ETH3D/artifacts/NOTICE.md)。

## 3. 用户与任务

**用户角色：** 三维重建工程师 / 场景质量审查者。

**核心任务：** 打开由真实室内多视图数据重建得到的 Scene Package，在浏览器中浏览场景、切换点云与网格预览，查看来源、坐标/尺度、资产哈希和质量报告，判断重建结果适合继续研究的部分及其缺陷。

成功结果是用户能区分输入/运行证据、点云几何指标、Mesh 诊断和视觉人工判断，并在 Viewer 中检查资产，而不需要手工拼接多个文件夹。

不属于 VS001：语义级物体分割、任意对象编辑、撤销/重做、持久化编辑、通用 Studio、Gaussian/NeRF 编辑、商业客户交付。当前输入没有可靠语义对象分割，不能把资产节点包装成家具/建筑构件级可编辑对象。

## 4. 已有技术基线与真实证据

### 重建基线
- 独立 CPU COLMAP 3.13 SfM：44/44 图像注册，15,773 个稀疏点。
- 与 ETH3D 参考相机中心对齐：mean 3.877 mm / median 3.522 mm。
- Independent SfM → Dense MVS 2400 px：3,368,012 个 fused 点，并产生 Poisson Mesh。
- ETH3D 官方 evaluator 对 2400 px fused point cloud 的 F1：1 cm = 0.451177，5 cm = 0.824972，10 cm = 0.891357。该指标只适用于 fused point cloud，不适用于 Poisson Mesh。
- 用户此前对 R-001 Known-Pose / Independent SfM 点云视觉验收均记录 PARTIAL；Poisson Mesh gate 也是 PARTIAL。Stage 1 Gate 不改变该状态。

权威证据：`04-experiments/R-001-ETH3D/G0-CLOSEOUT-REPORT.md`、`ACCEPTANCE.md`、`artifacts/independent-dense-2400/evaluation/results.json`。

### Scene Package → Viewer 已有 E2E
2026-12-17 G3 E2E 记录：
- `r001.scene-package` Runner 成功，Scene Package 构建成功。
- 资产 bytes 与 SHA-256 校验全部通过。
- Viewer 加载 fused point cloud 与派生 GLB preview，显示两个 Quality Report，Orbit/Zoom/Pan 正常。
- 首次 cold load 2054.3 ms、31.7 FPS；重开 2585.6 ms、33.0 FPS；无 console errors。
- 原始 Poisson PLY Mesh 仍 unsupported；派生 GLB preview 可加载。
- 这是技术验证，不等于用户视觉验收或商业产品验收。

证据：`04-experiments/R-001-ETH3D/artifacts/g3-e2e/e2e-evidence.json` 和 `run-report.json`。

## 5. 端到端数据流与模块边界

```text
ETH3D images + calibration + scan reference
  → Dataset Resolver / license preflight
  → COLMAP independent SfM + reference alignment
  → COLMAP CUDA Dense MVS / fused point cloud / Poisson mesh
  → Run Manifest + official point-cloud evaluation + mesh diagnostics
  → Scene Package Builder (scene.json + asset manifests + quality + evidence + hashes)
  → Scene Package Builder (optional runtime_scene config → runtime-scene.json, explicit scale status, +Y-up transforms)
  → Viewer (validate → verify hashes → instantiate scene graph → render supported assets)
  → Reviewer inspects quality, provenance and limitations
```

| 模块 | 责任 | 输入 → 输出 | 当前结论 |
|---|---|---|---|
| Dataset Resolver | 数据集版本、路径和许可门禁 | Dataset ID/subset/version → resolved root | 已有；ETH3D 仅研究许可 |
| Reconstruction | COLMAP SfM/MVS | 图像/相机/参考 → PLY、日志、manifest、指标 | 已有真实运行；本次不重写 |
| Runner / Scene Package | 受控运行、资产复制、哈希和报告 | Run + Scene Package Spec → package | 已有；Runner 仅 allowlist `r001.scene-package` |
| Runtime Scene Builder | 生成 versioned scene graph | scene.json + 显式 scale decision → runtime-scene.json | PR #26 已合并实现 |
| Runtime Scene Validator | Schema + 语义校验 | Runtime Scene + source manifest → issues | RT-004 已有；PR #26 已合并接入 Viewer |
| Viewer | 校验、渲染、浏览和元数据检查 | Scene Package → interactive review | 已有 PLY point cloud + GLB mesh；PR #26 接入 Runtime Scene |

## 6. 契约与接口

- Scene Manifest v1 保持封闭；不添加 Runtime Scene 字段。
- Asset Manifest 通过 `asset_id` 和相对 `manifest_uri` 引用资产；二进制资产记录 bytes 与 SHA-256。
- Quality Report 按表示类型绑定指标；点云 F1 不得附到 Mesh 报告。
- Runtime Scene 文件名为 `runtime-scene.json`，位于 package 根目录。优先在 Scene Package Spec 中声明可选 `runtime_scene` 配置，由 Scene Package Builder 在同一次构建中生成并验证；旧 Spec 可使用独立 CLI 迁移。
- `source.scene_manifest_uri` 固定为 `scene.json`；`scene_manifest_sha256` 必须等于该文件精确字节 SHA-256；`source_scene_id` 必须与 Scene Manifest 一致。
- Runtime 坐标系为右手 +Y-up；源 +Z-up 通过对象局部四元数显式转换，不修改源 Scene Manifest 或源资产。
- `scale_status` 必须由调用者明确给出：`METRIC_VERIFIED`、`ARBITRARY` 或 `UNKNOWN`；禁止从单位标签推断米制尺度。
- `objects[]` 只表达资产实例、父子关系、TRS 和可见性；不声称具备语义级对象身份。
- Viewer 在 Schema、source hash 或 source scene ID 不匹配时 fail closed；没有 Runtime Scene 的旧 package 继续走 Scene Manifest v1 fallback。
- 不支持的表示显示 unsupported，不伪装为 loaded。

## 7. 验收标准

### 自动与技术验收
1. 数据集版本、归档 SHA-256、来源和 CC BY-NC-SA 4.0 权利范围可追溯。
2. 重建 Run Manifest、COLMAP 配置、相机对齐、官方 evaluator 输出和 Mesh diagnostics 可定位。
3. Scene/Asset/Quality/Run contracts 通过校验；加载资产 bytes/SHA-256 正确。
4. Runtime Scene builder 生成符合生产 Schema 的文件；source manifest hash 精确匹配。
5. +Z-up 源数据转换为 +Y-up；尺度状态显式，不自动宣称 METRIC_VERIFIED。
6. Viewer 显示 Runtime Scene 版本、坐标/尺度状态和对象清单；层级、TRS、visibility 生效。
7. Viewer 支持本切片所需 fused PLY point cloud 和 GLB preview；Poisson PLY Mesh 明确显示 unsupported。
8. 浏览器无 console errors；Orbit/Zoom/Pan、层显隐、质量报告和元数据正常。
9. 对 source hash mismatch、schema invalid、asset hash mismatch 和缺失资产有负向测试。
10. 记录 cold load、FPS、内存和资产大小；历史 2.05–2.59 秒、31.7–33 FPS 仅作比较基线，不直接视为新代码验收。

### 人工验收（当前状态：2026-12-31 已记录 ACCEPTED，Stage 2 Gate PASSED；下方保留 2026-12-27 PARTIAL 历史记录）
项目负责人查看真实 package 的点云和 GLB 预览，分别审查点云、Mesh、坐标转换、尺度、覆盖率、漂浮点/孔洞、纹理和整体可用性。不得覆盖 R-001 既有 PARTIAL 结论；只有新的负责人验收记录才能改变状态。

**2026-12-27 项目负责人人工视觉验收记录（历史记录，当时 VS2-04 = PARTIAL；最新生效结论见本节末尾 2026-12-31 最终决定）：** 权威记录见 [`09-dashboard/HUMAN-ACCEPTANCE.json`](../09-dashboard/HUMAN-ACCEPTANCE.json) 的 `VS2-04` 条目（审查人：项目负责人；日期：2026-12-27）。

| 编号 | 验收项 | 结论 | 依据 / 限制 |
|---|---|---|---|
| 1 | Viewer 是否成功完成只读审查任务 | PASS | 可浏览 fused 点云与 GLB 预览、查看来源/坐标尺度/质量报告、切换图层与交互；自动化测试与本地检查支持 |
| 2 | 坐标转换方向是否正确 | PARTIAL | Viewer 缺少清晰 XYZ 三轴方向指示器，未能充分目视确认；文档/自动检查显示源 +Z-up → Runtime +Y-up，非判定转换错误 |
| 3 | Metric scale 证据是否充分 | PASS | 官方米制扫描参考、`scan_alignment.mlp`、R-001 G0 对齐记录与 `METRIC_VERIFIED` 证据充分 |
| 4 | 点云是否可用于本阶段研究审查 | PARTIAL | 有几何参考价值，但 0.749%（25,217 点）离群点拉大 AABB、局部孔洞/覆盖缺失/漂浮点/噪声、0.12 m 点径远看遮挡 GLB |
| 5 | 原始 Poisson Mesh 与派生 GLB 是否满足审查要求 | PARTIAL | 原始 PLY 非水密（边界环 87、边界边 86,200、连通分量 171）且 Viewer 不原生渲染；GLB 为 43,873 顶点 / 79,999 三角形简化预览 |
| 6 | 点云与 GLB 是否正确对齐 | PARTIAL | 双层可同时显示，但缺透明度/颜色区分控制，未能充分目视核对；几何审计显示 transform 一致、GLB 与源 Poisson 包围盒差 ≤ 2.63 cm，非判定错位 |
| 7 | 对 VS001 Stage 2 的整体决定 | PARTIAL | 审查链路可用，但尚不足以宣布整体通过；Stage 2 Gate 保持 NOT_PASSED，Issue #27 保持 OPEN |

- **R-001 处置：** 维持既有 `R-001-VISUAL`（`known_pose` = PARTIAL、`independent_sfm` = PARTIAL）与 `R-001-MESH-GATE` = PARTIAL；不另行记录新决定，Issue #4 第 3 问不因本次改变。
- **Gate 与任务（2026-12-27 记录时）：** Stage 2 Gate 保持 **NOT_PASSED**；Stage 2 保持 IN_PROGRESS；Issue #27 与 #4 保持 OPEN。PR #40 已合并为 `2dbd9e9`；PR #41 当时仍是等待项目负责人复验的候选修复，尚未合并。
- **候选修复状态（2026-12-27 记录时）：** PR #41 当时增加相机联动 XYZ 三态轴（toward / in-plane / away）和逐层透明度、颜色、Reset 控制，精确候选构建已通过合成包、5 个负向包、真实包 E2E 与双图层独立 Reset；受跟踪证据见 [`viewer/evidence/vs001-runtime-scene/candidate-review/README.md`](../viewer/evidence/vs001-runtime-scene/candidate-review/README.md)。自动验证不改变上述人工结论；负责人仍需复验第 2、6、7 项并决定是否接受第 4、5 项限制。
- **VS2-05 边界：** 是否启动原始 Poisson 原生渲染另行决定；不自动扩展编辑器/Studio/Save-Load。

### 2026-12-28 — PR #41 合并后的 VS2-04 差距复盘（决定前快照，已被 2026-12-31 最终决定取代）

> 注：本节为 2026-12-31 负责人复验**之前**的差距分析快照，表中的“已有人工结论 / 建议状态”反映当时尚未复验的状态，保留作追溯；当前生效结论以本节末尾「2026-12-31 — 合并后人工复验与 VS2-04 最终决定」及 `HUMAN-ACCEPTANCE.json` 为准。

PR #41 已合并为 `eab52bb1a676bd71d97658f02b3671450dbb45f9`。以下复盘只更新当时的技术条件与待办，**不修改 2026-12-27 项目负责人已记录的七项人工结论**。

| 编号 | 合并后实现与自动证据 | 已有人工结论 | 尚缺少的证据或决定 | 建议状态 | 需负责人亲自操作 |
|---|---|---|---|---|---|
| 1 | Viewer 已加载真实 Runtime Scene、图层、来源/坐标尺度、质量报告和交互；VS2-03 与合并后 Viewer 单测/E2E 均通过 | **PASS**（2026-12-27） | 无新增缺口；除非合并后复验发现回归 | 保持 **PASS** | 否，除非发现回归 |
| 2 | 合并后的 Viewer 提供相机联动 XYZ 三态轴（toward / in-plane / away）、`Runtime axes · +Y up` 图注及 front/top/back 自动断言 | **PARTIAL**（记录时缺少 XYZ 方向指示，并非发现转换错误） | 负责人基于最新 master 的目视复验与新结论 | 暂维持 **PARTIAL** | **是** |
| 3 | `METRIC_VERIFIED`、官方米制扫描参考、`scan_alignment.mlp`、R-001 G0 对齐证据与几何审计完整 | **PASS**（2026-12-27） | 无新增缺口 | 保持 **PASS** | 否 |
| 4 | fused 点云 3,368,012 点；25,217 / 0.749% 盒外离群点、局部孔洞/噪声与 0.12 m 点径遮挡仍是真实数据限制 | **PARTIAL**（2026-12-27） | 负责人决定接受限制、维持 PARTIAL 或要求修复；Viewer 改进不会消除数据限制 | 暂维持 **PARTIAL** | **是** |
| 5 | 原始 Poisson PLY 为 4,820,312 顶点 / 9,554,102 三角形，非水密（87 边界环、86,200 边界边、171 分量）且不原生渲染；派生 GLB 为 43,873 顶点 / 79,999 三角形预览 | **PARTIAL**（2026-12-27） | 负责人决定接受限制、维持 PARTIAL 或要求修复；是否启动 VS2-05 另决 | 暂维持 **PARTIAL**；VS2-05 保持 **DEFERRED** | **是** |
| 6 | 合并后的 Viewer 支持逐层透明度、颜色覆盖、双层组合与独立 Reset；自动断言双层独立恢复且计数不变；几何审计显示共享刚体变换，GLB 与源 Poisson 的 min/max 边界差 ≤ 2.25 cm、轴向尺寸差 ≤ 2.63 cm | **PARTIAL**（记录时缺少透明度/颜色区分，并非发现错位） | 负责人基于最新 master 的目视复验与新结论 | 暂维持 **PARTIAL** | **是** |
| 7 | Viewer 显示缺口已随 PR #41 进入 master；自动 E2E 与几何审计只能支持技术判断 | **PARTIAL**（2026-12-27） | 第 2、6 项复验与第 4、5 项限制处置后再由负责人决定整体与 Gate | 暂维持 **PARTIAL**；Stage 2 Gate **NOT_PASSED** | **是** |

**最小后续工作包（2026-12-28 提出，已于 2026-12-31 完成第 1–4 项中关于复验与限制处置的执行；VS2-05 未启动）：**

1. 当前未发现必须先修复的 Viewer 阻塞缺陷；合并后的 Viewer 已具备完成第 2、6 项复验的技术条件，不继续扩展编辑器、Studio、Save/Load 或泛化平台能力。
2. 项目负责人在最新 master 上复验第 2、6 项，并分别给出第 2、6、7 项决定与第 4、5 项限制处置；自动截图、CI 与几何指标不得代替该人工决定。
3. 本轮无需改写或覆盖真实 Scene Package、历史 `review-packet/` 或合并前 `candidate-review/` 证据；只有负责人报告新缺陷时，才以最小范围补充证据并修复。
4. 第 4、5 项可保留 `PARTIAL`；点云 F1@5cm `0.824972` 只属于 fused point cloud，不能写成 Mesh 质量指标。没有充分理由自动启动 VS2-05；只有负责人确认 GLB 预览无法完成审查任务时再单独立项。

### 2026-12-31 — 合并后人工复验与 VS2-04 最终决定（当前生效）

PR #41 已合并为 `eab52bb`（Viewer XYZ 三态轴、逐层透明度/颜色与独立 Reset 进入 master），PR #42 已合并为 `a16f0d9`（合并后状态同步）。项目负责人在合并后的 Viewer 上完成复验，并于 **2026-12-31** 给出明确指令原话：**“效果目前都符合要求，都按照你的建议推进吧”**。

据此正式更新 [`HUMAN-ACCEPTANCE.json`](../09-dashboard/HUMAN-ACCEPTANCE.json) 的 `VS2-04` 条目：`status = "ACCEPTED"`，`decided_at = "2026-12-31"`，`decision.overall = "PASS"`，`decision.stage2_gate = "PASSED"`。2026-12-27 的原始 PARTIAL 决定完整保存在 `previous_decision_2026_12_27` 字段，上方 2026-12-27 记录表与下方决定前差距复盘表均作为历史证据保留，不回写、不删除。

| 编号 | 验收项 | 2026-12-27 结论（历史） | 2026-12-31 最终决定 | 依据与边界 |
|---|---|---|---|---|
| 1 | Viewer 只读审查任务 | PASS | **PASS** | 浏览点云/GLB、来源/坐标尺度/质量报告、图层控制与交互均正常 |
| 2 | 坐标方向与 XYZ 指示 | PARTIAL | **PASS** | PR #41 相机联动 XYZ 三态轴与 `Runtime axes · +Y up` 已进入 master，合并后目视复验确认方向正确 |
| 3 | Metric scale | PASS | **PASS** | 官方米制扫描、`scan_alignment.mlp`、G0 对齐与 `METRIC_VERIFIED` 证据充分 |
| 4 | 点云质量与局部缺陷 | PARTIAL | **PARTIAL**（限制正式接受） | 0.749%（25,217 点）离群点、局部孔洞/覆盖缺失/漂浮点/噪声、0.12 m 点径遮挡仍存在；负责人正式接受用于本切片审查，质量结论保留 PARTIAL |
| 5 | 原始 Poisson Mesh 与派生 GLB | PARTIAL | **PARTIAL**（限制正式接受） | 原始 Poisson 非水密（87 边界环、86,200 边界边、171 分量）且不原生渲染、GLB 为 79,999 三角简化预览；限制正式接受，质量结论保留 PARTIAL，VS2-05 保持 DEFERRED |
| 6 | 点云与 GLB 对齐目视检查 | PARTIAL | **PASS** | 借助图层透明度/颜色覆盖/独立 Reset 完成双层贴合目视核对，确认对齐正确（与共享刚体变换几何审计一致） |
| 7 | VS001 Stage 2 整体决定 | PARTIAL | **PASS** | 非商业研究型只读审查链路闭环成立；Stage 2 Gate = **PASS**（`PASSED`）；R-001 仍 PARTIAL，Issue #27/#4 仍 OPEN |

- **VS2-04 任务状态（`ACTIVE-BACKLOG.md`）：** 由 `PARTIAL` 更新为 `DONE`——任务定义为“完成人工审查并明确处置限制”，该流程出口已达成；`DONE` **不代表**第 4、5 项点云/Mesh 质量指标变成 PASS。
- **Stage 2 与 Stage 2 Gate：** Stage 2 状态为 **DONE**；Stage 2 Gate = **PASS**（机器字段 `PASSED`）。Gate 原文条件（真实包 Runtime Scene 加载、来源/hash/坐标/尺度/Quality Report/日志/性能与人工验收证据齐全）均已满足。该 PASS 仅覆盖 VS001 非商业研究型只读审查切片，与 Stage 1 Gate 一样，**不改变** `R-001-VISUAL`（`known_pose` / `independent_sfm`）与 `R-001-MESH-GATE` 的 PARTIAL 结论，也不放宽 `CC BY-NC-SA 4.0` 非商业许可。
- **Issue 与后续范围：** Issue [#27](https://github.com/Vin535LFJ/Kynorbit/issues/27) 与 Issue #4 保持 **OPEN**（关闭须单独明确授权）；VS2-05 保持 **DEFERRED**（负责人确认当前 GLB 预览满足审查任务，无充分理由启动原生 Poisson 渲染）；不自动启动 Stage 3 重型实验、编辑器或 Studio。

## 8. 风险、限制与回滚

- ETH3D 仅非商业研究；商业化切换必须换用权利清晰的数据并重新验收。
- R-001 点云与 Mesh 视觉结论为 PARTIAL；本切片目标是可审查和可追溯，不宣称重建完美。
- Viewer 当前不直接渲染 Poisson PLY Mesh；首轮使用已生成 GLB preview。
- PR #26 是只读 Runtime Scene 接入，不含编辑/保存。真实任务证明需要编辑时再另立 RT-005 Lite。
- 真实 package 位于用户工作站仓库外；远程 CI 不能声称完成了本机真实 package 的新浏览器运行。
- 回滚：移除 package 中的 `runtime-scene.json` 即可回到 Scene Manifest v1 兼容读取路径。

## 9. Stage 1 Gate 决议

**PASS — 2026-12-23。**

| Gate 条件 | 证据/结论 |
|---|---|
| 真实场景和输入明确 | ETH3D delivery_area；44 张图像、官方相机信息和扫描参考 |
| 权利明确 | 用户已确认非商业研究；官方 CC BY-NC-SA 4.0；商业用途未授权 |
| 用户任务和结果明确 | 场景审查者浏览点云/GLB、检查质量和来源证据 |
| 可运行技术基线 | COLMAP Independent SfM-Dense 1200/2400 和官方点云评价已完成 |
| 端到端基础能力存在 | Scene Package Runner + Viewer 的 2026-12-17 真实 package E2E 成功 |
| 架构与接口明确 | Scene Manifest v1 封闭；Runtime Scene v0.1 独立版本化；模块边界和错误语义已定义 |
| 验收和风险明确 | 自动/技术验收与人工视觉验收分开；PARTIAL 与研究许可限制保留 |

该 PASS 只授权本文件定义的研究型只读场景审查切片；不代表 R-001 视觉质量 PASS、商业许可 PASS、Runtime 编辑/持久化完成或平台总体架构最终冻结。

## 10. Stage 2 执行入口

- Issue [#27 — VS2-001 Runtime Scene v0.1 to Viewer](https://github.com/Vin535LFJ/Kynorbit/issues/27)
- Implementation PR [#26](https://github.com/Vin535LFJ/Kynorbit/pull/26) **已合并**；CI Run [51314164076](https://github.com/Vin535LFJ/Kynorbit/actions/runs/51314164076) SUCCESS（含 Chromium synthetic browser E2E）
- 对真实 delivery_area package，必须使用与 VS2-03 生产包一致的 **`g3-r001-independent-2400.spec.json`** 运行 Scene Package Builder；Spec 内的 `runtime_scene` 配置会自动生成 Runtime Scene。不要用 `independent-2400.spec.json` 重建 VS001 正式包：它生成的 `scene_id` 为 `r001-delivery-area-independent-2400`（而非 `g3-r001-delivery-area-independent-2400`）且不含 `inputs/official_calibration/cameras.txt`（共 22 个文件而非 23 个），生成的 `scene.json` 与 `runtime-scene.json` SHA-256 与生产包不同。然后执行本机 browser-check。

## 11. Stage 2 本机执行步骤（PR #26 合并后执行）

以下源目录映射来自 2026-12-17 成功的 G3 E2E `run-report.json`。如果本机目录已移动，先以新的 Run Manifest / 目录实际位置为准，不要静默改用其他数据。

> **防覆盖与字节复现约束（2026-12-27 实测核验）：**
> 1. `build_scene_package.py` 直接写入 `--package-root` 且无防覆盖确认。VS001 正式审查包 `D:\KynorbitScenes\vs001-delivery-area-runtime` 正在被 VS2-04 审查（绑定 `scene.json` SHA-256 `799a0d6f…`、`runtime-scene.json` `5cb77efa…`），**复现验证请输出到独立的新目录（如 `D:\KynorbitScenes\vs001-repro-check`），不要直接覆盖正在审查的目录**。
> 2. `--code-commit` 会被写入 `.asset.json`（`provenance.code_commit`）和 `.run.json`。若写当前 HEAD（例如 `8ce35ff`），`scene.json` 与 `runtime-scene.json` 仍与生产包一致，但会有 4 个 JSON 的 SHA-256 与生产包不同。若需与生产包 **23/23 个文件逐字节完全一致**，须显式传 `--code-commit 3d39443fde828dc7419c7849dfa60f326ea0aff1`（2026-12-27 在隔离目录实测 23/23 哈希一致，且 `browser-check.mjs` PASS）。

在仓库根目录 PowerShell 执行：

```powershell
python .\kynorbit-lab\scripts\build_scene_package.py `
  --spec .\04-experiments\R-001-ETH3D\scene-packages\g3-r001-independent-2400.spec.json `
  --package-root D:\KynorbitScenes\vs001-repro-check `
  --source-root R001_RUN=D:\KynorbitRuns\R001\independent-sfm-dense-2400\R-001_20261216T121257Z `
  --source-root R001_ARTIFACTS=E:\Downloads\Kynorbit\04-experiments\R-001-ETH3D\artifacts\independent-dense-2400 `
  --source-root R001_DIAGNOSTICS=D:\KynorbitHandoff\R001\closeout `
  --source-root R001_PREVIEW=D:\KynorbitScenes\g3-preview-staging `
  --data-root D:\KynorbitData `
  --code-commit 3d39443fde828dc7419c7849dfa60f326ea0aff1 `
  --link-mode copy `
  --report D:\KynorbitRuns\G3\vs001-repro-check-build-result.json
```

由于 Spec 已声明 `runtime_scene`，成功构建后 package 根目录应自动包含 `runtime-scene.json`；构建结果的 `runtime_scene` 字段应显示 `scene_version=v0001`、对象数量和 `METRIC_VERIFIED`。若缺少该文件或 package validation 非 PASS，先停止，不进入 Viewer 验收。上述命令的 `--report` 已指向独立复现报告，不会覆盖现有 `vs001-runtime-scene-build-result.json`。

然后执行本机浏览器 E2E：

```powershell
Set-Location .\viewer
npm ci
npm run build
node .\scripts\browser-check.mjs --real-package D:/KynorbitScenes/vs001-repro-check --scale-status METRIC_VERIFIED --out-dir ..\.scratch\vs001-repro-check-browser
```

该命令会检查合成 fixture 和独立复现 package，结果写入 gitignored 的 `.scratch/vs001-repro-check-browser`，不会覆盖已提交的 VS2-03 证据。`viewer/evidence/vs001-runtime-scene` 下的状态 JSON、截图和运行结果继续作为历史 VS2-03 证据。此本机步骤不能由 GitHub synthetic E2E 代替。

**2026-12-25 执行记录（VS2-03 已完成）：** 历史运行使用当时的生产包路径完成构建与本机 Chrome browser-check；上方安全复现命令保留等价参数，仅将报告、输入包和输出改到独立路径。浏览器检查代码 commit `3d39443`，`--scale-status METRIC_VERIFIED` 用于显式断言 scale；现版脚本对 `--real-package` 默认强制要求 Runtime Scene 加载，`npm ci` 未重复执行因 `npm ls` 确认依赖已齐备。结果摘要：`runtime-scene.json` v0001 / 3 对象 / `+Y` / `METRIC_VERIFIED`；fused PLY 3,368,012 点与 GLB preview 均 loaded，原生 Poisson PLY 按预期 unsupported；0 console errors；cold load 951 ms、FPS 21.64（headless Chrome + Intel UHD D3D11）、JS heap 约 177.3 MiB；5 个负向错误包均返回预期错误码。完整证据见 [`viewer/evidence/vs001-runtime-scene/README.md`](../viewer/evidence/vs001-runtime-scene/README.md)。内存指标仅为 JS heap、headless 帧率非交互窗口实测，限制已在证据 README 记录。（2026-12-25 执行时，下一步为 VS2-04 人工审查，Stage 2 Gate 当时尚未通过。）**后续记录（2026-12-27，历史）：VS2-04 记录为 PARTIAL，Stage 2 Gate 当时为 NOT_PASSED，Issue #27 保持 OPEN，R-001 维持既有 PARTIAL。** **最终决定（2026-12-31）：PR #41 合并后负责人完成复验并确认效果符合要求，VS2-04 = ACCEPTED / 任务 DONE（第 1、2、3、6、7 项 PASS，第 4、5 项限制保留 PARTIAL），Stage 2 Gate = PASS（`PASSED`），Stage 2 DONE；R-001 仍 PARTIAL，VS2-05 仍 DEFERRED，Issue #27/#4 仍 OPEN。**

## 12. VS001 最终交付闭环索引（2026-12-31）

本节不新建重复报告文件，而是把目标书要求的七项最终交付物锚定到仓库已有的权威文件、受跟踪证据与本轮实际验证日志上，便于负责人逐项核对。

### 12.1 七项最终交付物索引

| 目标书交付物 | 权威落点 | 核心结论 |
|---|---|---|
| 1. VS001 最终交付报告 | 本节 §12、`09-dashboard/HUMAN-ACCEPTANCE.json`（`VS2-04.decision`）、`03-projects/PROJECT-STATUS.json`（`current_phase` / `next_gate`）、`09-dashboard/PROGRAM-STATUS.md` | 端到端只读场景审查链路已闭环：真实输入 → 重建 → 融合点云 → Poisson Mesh / 派生 GLB → Scene Package → Runtime Scene → Viewer → 质量验证 → 负责人人工验收。VS2-04 = `ACCEPTED`、任务 `DONE`，Stage 2 Gate = `PASS`（`PASSED`）。仅覆盖 VS001 非商业研究型只读审查切片，不等于 R-001 或点云/Mesh 质量 PASS。 |
| 2. 人工验收结果 | [`09-dashboard/HUMAN-ACCEPTANCE.json`](../09-dashboard/HUMAN-ACCEPTANCE.json)（`VS2-04.decision` 与 `previous_decision_2026_12_27`） | 审查人：项目负责人；生效日期：2026-12-31；负责人原话：“效果目前都符合要求，都按照你的建议推进吧”。七项 verdict：第 1、2、3、6、7 项 `PASS`，第 4、5 项 `PARTIAL`（限制正式接受）。三组独立维度结论记录于 `decision.dimension_reviews`（见 §12.2）。2026-12-27 `PARTIAL` 原记录完整保留在 `previous_decision_2026_12_27` 与 §7 历史表。 |
| 3. 缺陷与修复记录 | `HUMAN-ACCEPTANCE.json` 的 `decision.defects` 与 `decision.accepted_limits`、`viewer/evidence/vs001-runtime-scene/README.md` §8、PR [#41](https://github.com/Vin535LFJ/Kynorbit/pull/41)（merge `eab52bb`） | Viewer 显示侧缺陷（缺 XYZ 三态方向指示、缺图层透明度/颜色与独立 Reset）已通过 PR #41 修复合并，负责人合并后目视复验通过（第 2、6 项转 `PASS`）。剩余第 4、5 项点云/Mesh 缺陷属于已知数据质量与范围限制，已正式接受并保留 `PARTIAL`，`follow_up_minimal_fixes = []`，不启动 VS2-05。 |
| 4. 端到端验证报告 | [`viewer/evidence/vs001-runtime-scene/README.md`](../viewer/evidence/vs001-runtime-scene/README.md)（VS2-03 历史证据与 §8 复验清单）、[`review-packet/README.md`](../viewer/evidence/vs001-runtime-scene/review-packet/README.md)、[`candidate-review/README.md`](../viewer/evidence/vs001-runtime-scene/candidate-review/README.md)、`04-experiments/R-001-ETH3D/`、本节 §12.4 | 静态/契约/单元/集成/parity/真实包只读校验/隔离输出真实包浏览器 E2E/门户多路由与三引擎 E2E/远端 CI 全部 PASS。历史 `review-packet/`、`candidate-review/` 与真实包 `D:/KynorbitScenes/vs001-delivery-area-runtime` 均未修改。 |
| 5. 状态同步记录 | `09-dashboard/HUMAN-ACCEPTANCE.json`、`03-projects/PROJECT-STATUS.json`、`00-program/ACTIVE-BACKLOG.md`、`00-program/DELIVERY-ROADMAP-v1.0.md`、`00-program/PLAN-CHANGELOG.md`（2026-12-31 追加小节）及门户生成产物 | PR #42（`a16f0d9`）已完成 PR #41 合并后的状态同步；收尾 PR [#43](https://github.com/Vin535LFJ/Kynorbit/pull/43)（`docs/vs001-vs204-closure`）在负责人明确授权（“全权授权，采纳你的建议，你说合并就合并”）下已合并入 `master`（merge commit `4ed3c80`），master CI（run `52972241783`）与 Pages 部署（run `52972241678`）均 SUCCESS，线上门户已实测为 Stage 2 Gate `PASSED`。Issue #27 / #4 已同步最新评论说明新决定与边界，保持 `OPEN`（未关闭，合并授权不包含关闭 Issue）。 |
| 6. Stage 2 Gate 评估报告 | 本节 §12.3（逐条 Gate 条件核对）、`00-program/DELIVERY-ROADMAP-v1.0.md` Stage 2 Gate 小节、`HUMAN-ACCEPTANCE.json`（`decision.stage2_gate = "PASSED"`） | **Stage 2 Gate = PASS（机器字段 `PASSED`）**。Gate 条件逐条满足：真实包 Runtime Scene 加载成功、来源/资产 hash、坐标/尺度、Quality Report、运行日志、性能与负向路径证据齐全、人工视觉验收已单独记录且整体决定 `PASS`。 |
| 7. 下一阶段执行计划 | `00-program/DELIVERY-ROADMAP-v1.0.md`「下一阶段计划（Phase 6 / Stage 3 — 状态 PLANNED，须负责人明确授权开工后才启动）」、`03-projects/PROJECT-STATUS.json`（`next_gate`）、本节 §12.5 | Stage 3 保持 `PLANNED`，未授权开工；先做“先方案后重跑”的最小启动包（COLMAP / DA3 / VGGT 统一协议对照、权重许可与 RTX 4060 8GB VRAM 预检、R-003 新 Dev run 协议），经负责人审批后再启动。VS2-05 / VS2-06 / RT-005 保持 `DEFERRED`。 |

### 12.2 A / B / C 三组独立人工验收结论（2026-12-31 生效）

三组结论互不替代，也不因 C 组通过而改写 A、B 组的质量结论；机器可读记录见 `HUMAN-ACCEPTANCE.json` 的 `VS2-04.decision.dimension_reviews`：

| 维度 | 范围 | 关联七项条目 | 最终人工结论 | 负责人判断依据与保留限制 |
|---|---|---|---|---|
| **A. 融合点云** | fused PLY（3,368,012 点）覆盖率、孔洞、离群点/漂浮点、噪声、边界缺失、米制尺度 | 第 3 项（`PASS`）、第 4 项（`PARTIAL`） | **`PARTIAL`（限制正式接受）** | 米制尺度与主体几何可用（第 3 项 `PASS`），但 0.749%（25,217 点）离群点拉大 AABB、局部孔洞/覆盖缺失、漂浮点/噪声、0.12 m 点径遮挡仍存在。负责人确认效果符合本切片审查并正式接受限制，质量结论保留 `PARTIAL`。点云 F1@5cm `0.824972` 仅属融合点云。 |
| **B. Poisson Mesh** | 原始 Poisson PLY（4,820,312 顶点 / 9,554,102 三角形）孔洞、鼓包、边界/水密性/拓扑，及派生 GLB（43,873 顶点 / 79,999 三角形）差异 | 第 5 项（`PARTIAL`） | **`PARTIAL`（限制正式接受）** | 原始 Poisson 非水密（86,200 边界边、87 边界环、171 连通分量）且 Viewer 不原生渲染；派生 GLB 为 79,999 三角形简化预览。负责人确认满足本切片只读审查并正式接受限制，Mesh 质量结论保留 `PARTIAL`。Mesh 无官方 F1，绝不把点云 F1 当作 Mesh 指标。 |
| **C. Runtime Scene / Viewer** | 坐标系、尺度、Transform、对象数量、资产加载、层级/可见性、点云与 GLB 对齐、交互与显示控制 | 第 1、2、3、6 项（全部 `PASS`） | **`PASS`** | 合并后的 Viewer 只读加载 Runtime Scene `v0001`（3 objects、`+Y-up`、`METRIC_VERIFIED`）正常；负责人复验确认 XYZ 方向、点云/GLB 贴合与交互显示符合要求。该 `PASS` 指 Runtime Scene 与 Viewer 审查能力通过，不提升底层点云/Mesh 质量结论。 |

### 12.3 Stage 2 Gate 逐项核对表（PASS / `PASSED`）

| Stage 2 Gate 原文条件（`DELIVERY-ROADMAP-v1.0.md`） | 对应证据 | 判定 |
|---|---|---|
| 新 Runtime Scene 在真实 `delivery_area` package 上成功加载 | VS2-03 证据（`viewer/evidence/vs001-runtime-scene/README.md` §3–4）：`runtime-scene.json` `v0001`、3 objects 加载成功；PR #41 合并后 viewer 单测与真实包 E2E 复跑 PASS | 满足 |
| 来源/资产 hash 证据齐全 | Scene/Asset manifest SHA-256 绑定；`verify_review_packet.py` PASS；`validate_scene_package.py` 对本机真实包返回 `ok: true` | 满足 |
| 坐标/尺度证据齐全 | `+Z-up → +Y-up`、右手系、`METRIC_VERIFIED`、`scan_alignment.mlp` 与官方米制扫描参考；负责人第 2、3 项判 `PASS` | 满足 |
| Quality Report 证据齐全 | 门户与 Viewer 展示两个独立 Quality Report；点云指标与 Mesh 诊断分开，Mesh 无官方 F1；第 4、5 项限制已正式记录 | 满足 |
| 运行日志、性能证据齐全 | `viewer/evidence/vs001-runtime-scene/` 的 `summary.json` 与运行记录（cold load、headless FPS、JS heap、0 console errors 等）原样保留 | 满足 |
| 失败/负向路径证据齐全 | 5 个负向错误包（source hash mismatch、asset hash mismatch、schema invalid、missing asset 等）均返回预期错误码并通过 E2E | 满足 |
| 人工视觉验收证据齐全且负责人给出整体决定 | 2026-12-27 首次记录 `PARTIAL`；PR #41 合并后负责人于 2026-12-31 复验并给出原话确认，`VS2-04.decision.overall = "PASS"` | 满足（AI 自动化未替代人工决定） |

### 12.4 2026-12-31 本轮端到端验证清单（本机实测）

本轮全部验证日志位于本机 gitignored 目录 `.scratch/vs204-closure-logs/`，隔离输出与截图位于 `.scratch/` 下对应目录，不覆盖任何受跟踪历史证据：

| 验证层 | 命令 / 内容 | 实测结果 | 日志 |
|---|---|---|---|
| 项目静态与契约校验 | `scripts/validate_program.py` | PASS（142 个 Markdown 链接扫描通过） | 本轮终端输出 |
| 门户生成一致性 | `scripts/generate_dashboard.py --check` | PASS（生成产物无未提交 diff） | 本轮终端输出 |
| 门户状态与反向边界校验 | `scripts/validate_portal.py` | PASS（含第 4、5 项与 R-001 保持 `PARTIAL` 的反向断言） | 本轮终端输出 |
| 历史审查包完整性 | `kynorbit-lab/scripts/verify_review_packet.py` | PASS（SHA-256、嵌入哈希、表单 1–7 项逐字一致且默认空） | 本轮终端输出 |
| Lab 单元测试 | `python -m unittest discover -s kynorbit-lab/tests` | 335 tests OK（skipped=2） | `lab-tests.log` |
| Runtime Scene Python/TS parity | `kynorbit-lab/scripts/check_runtime_scene_parity.py` | PASS（25 fixtures + 5 adversarial probes） | `parity.log` |
| Viewer 测试与构建 | `npm test` / `npm run test:server` / `npm run build`（`viewer/`） | 46/46 PASS、4/4 PASS、build PASS | `viewer-unit.log`、`viewer-server.log`、`viewer-build.log` |
| 合成 + 5 负向 Chromium E2E | `npm run test:browser -- --chrome $CHROME_PATH --out-dir ...` | PASS | `ci-synthetic-e2e.log` |
| 真实 Scene Package 只读校验 | `validate_scene_package.py D:\KynorbitScenes\vs001-delivery-area-runtime` | `ok: true` | `package-validation.log` |
| 隔离输出真实包 + 合成 + 负向 E2E | Viewer `browser-check`（输出到 `.scratch` 隔离目录） | PASS，0 console errors | `real-package-browser-e2e.log` |
| Portal 完整浏览器 E2E | `node scripts/test_portal_browser.mjs` | PASS（8 路由、桌面/移动、reduced-motion、无脚本回退、30 张截图，`consoleErrors: []`） | `portal-browser.log`，截图 `.scratch/portal-closure-evidence` |
| Portal 三引擎检查 | `node scripts/test_portal_engines.mjs` | Chrome `159.0.8154.58`、Firefox `162.0`、WebKit `27.2` 全部 PASS | `portal-engines.log` 与 `.scratch/portal-closure-engines` |
| 远端 CI（PR #43） | `Kynorbit Program Validation` | run [52969339267](https://github.com/Vin535LFJ/Kynorbit/actions/runs/52969339267)（`4af6ab7`）与 run [52971097926](https://github.com/Vin535LFJ/Kynorbit/actions/runs/52971097926)（`8c2ed45`）均 `SUCCESS` | `pr43-ci.log`、`pr43-ci-r2.log` |
| master CI 与 Pages 发布（PR #43 合并后） | `4ed3c80` 上 master CI + `Deploy Kynorbit Project Portal` | run [52972241783](https://github.com/Vin535LFJ/Kynorbit/actions/runs/52972241783) `SUCCESS`；Pages run [52972241678](https://github.com/Vin535LFJ/Kynorbit/actions/runs/52972241678) `SUCCESS`（线上 `site-build.json` = `4ed3c80` / `52972241678`，真实浏览器核验通过） | `master-post-merge-ci-pages.log`、`live-portal-verify.log` |

未执行项：未重跑重型 GPU 重建/MVS，未改写真实 Scene Package，未在 macOS Safari 应用本体测试（三引擎中的 WebKit 是 Playwright 同源内核移植版）。

### 12.5 下一阶段真实路线与开工门禁（Phase 6，未授权开工）

1. **VS001 非商业只读审查垂直切片已闭环**，但 `R-001` 的质量 `PARTIAL`（`known_pose` / `independent_sfm` / `R-001-MESH-GATE`）和已接受的第 4、5 项限制仍是真实存在的技术事实。后续不应为了“好看”伪造数据或放宽验收条件。
2. **Stage 3（Reconstruction Capability Validation）保持 `PLANNED`**。按 `DELIVERY-ROADMAP-v1.0.md`，启动任何 GPU 重型实验前，先交付纯方案层的 Stage 3 最小启动包供负责人审批：
   - **统一协议对照设计（CROSS-01）**：限定 Dev 场景子集（保护已消耗的 facade held-out），统一相机内外参、坐标手性、up axis、尺度对齐方式与 evaluator 协议，比较 COLMAP（已有基线）与 DA3、VGGT；相对深度未经尺度标定不得宣称为米制尺度；点云、Mesh、Gaussian 与渲染指标分开评价。
   - **权重与资源预检**：核实 DA3 / VGGT 精确 checkpoint 版本、代码与权重许可、商用与再分发限制，以及本机 RTX 4060 Laptop（8GB VRAM）显存预算与预计耗时，形成可证伪的预检表。
   - **R-003 新 Dev run 协议（CROSS-02）**：仅在全新 Dev run 上评估标准 densification/pruning，严格隔离 Dev / Validation / Held-out，绝不重用已消耗 held-out 形成新结论。
   - 上述最小启动包本身未经本轮授权编写或执行；须负责人明确指示“授权准备 Stage 3 最小启动方案”后再开展，且准备方案也不等于授权运行 GPU 实验。
3. **不建议启动 VS2-05**：负责人已确认派生 GLB 预览满足当前审查任务；只有当新的真实用户任务证明简化 GLB 不足以完成 Mesh 细节检查、且负责人批准时，才单独立项原生 Poisson PLY 渲染。
4. **Issue 收敛规则**：Issue [#27](https://github.com/Vin535LFJ/Kynorbit/issues/27)（VS2-01~04 Runtime Scene 接入）的实现与验收条件已满足，但其关闭仍需负责人单独明确授权；Issue [#4](https://github.com/Vin535LFJ/Kynorbit/issues/4)（R-001 人工验收最终收尾）因 R-001 仍为 `PARTIAL` 继续保持 `OPEN`。
