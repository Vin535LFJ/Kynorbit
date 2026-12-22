# 本地执行基线（Runtime v0.1 / RT-002 启动核验）

- **状态：** EVIDENCE SNAPSHOT / 历史快照（RT-002 启动时点；ADR-0015 后续已于 2026-12-21 获项目负责人批准为 ACCEPTED，RT-002 已基于最新 master 同步；RT-004 尚未开始。最新状态见 `RUNTIME-V0.1-BACKLOG.md` 与 `RT-002-DELIVERY-REVIEW.md`）
- **日期：** 2026-12-21
- **工作分支：** `feat/runtime-rt-002-scene-graph-design`（基于同步后的 `master` @ `7d159b828f209d16baa193bea263702470711cac`）
- **核验方式：** 本机 Git 工作树 + 实际运行测试/校验命令 + GitHub 公共 API（只读）
- **边界：** 本轮只做 Phase A 盘点与 RT-002 设计/提案；未修改运行时代码、未修改 Scene Manifest v1 / ADR-0012、未批准 ADR-0015、未运行 GPU、未下载数据、未执行新人工视觉验收。

## 1. HEAD 与工作区状态

| 项目 | 实际结果 | 证据/限制 |
|---|---|---|
| 同步前本地 `master` | `6b77bb8fbc59febd5b1ef5419bc5da2bcefd9fb2`，落后 `origin/master` 148 个提交 | `git status -sb`：`master...origin/master [behind 148]` |
| 远端 `master` HEAD | `7d159b828f209d16baa193bea263702470711cac`（`docs(strategy): unify Kynorbit strategy, architecture and development roadmap`） | `git fetch origin`、`git rev-parse origin/master`、GitHub API `/commits/master` 一致 |
| 本地同步动作 | `git merge --ff-only origin/master` 成功，快进到 `7d159b8` | 未产生 merge commit |
| 工作分支 | `feat/runtime-rt-002-scene-graph-design`，由 `7d159b8` 创建 | `git branch --show-current` |
| 工作区状态 | 干净（`git status -sb` 无未提交/未跟踪改动）；`.scratch/`、`review3d/assets/` 由 `.gitignore` 忽略，未触碰 | 本轮设计文件另见提交历史 |
| 远端分支状态 | 工作分支尚未 push / 未创建 PR | 本轮只做本地提交 |

### PR 合并历史核验

| PR | 状态 | 合并/关闭时间（UTC） | 实际提交 | 内容 |
|---|---|---|---|---|
| #16 | MERGED | 2026-12-21T10:35:17Z | `2a15316`（merge commit） | 统一 KF/BM/TR/PD 执行批次（v0.3） |
| #18 | MERGED | 2026-12-21T10:39:05Z | `083b30a` | Hybrid 3D 平台治理提案 v0.1 |
| #19 | MERGED | 2026-12-21T12:07:54Z | `5b2ca75` | C-001 v0.1.1 重生成 CI workflow（技术证据，不替代人工复评） |
| #20 | MERGED | 2026-12-21T12:08:31Z | `7d159b8` | 统一战略/架构/路线图/Workflow/Runtime Spec/Backlog/ADR-0015 等 15 个文档 |
| #17 | CLOSED, NOT MERGED | — | — | 与 #18 重复内容 |

### CI 状态（GitHub API 只读查询）

- `master` 最近 runs：run **221**（`7d159b8`，push）`completed/success`；run 220（`5b2ca75`）`cancelled`；run 201（`083b30a`）`success`。
- 注意：`validate.yml` 实际执行 Python 校验、Lab 单测、Viewer Vitest、Viewer server 测试和 `npm run build`；**不执行** `viewer/scripts/browser-check.mjs`（Playwright 浏览器检查）。CI success 不代表对象级 Runtime 或浏览器 E2E 已通过。

## 2. 已完成 / 未完成任务

### 已完成（有仓库/CI 证据）

- PR #16 合并：执行批次 v0.3（23/37 DONE 的历史快照；本轮未重算）。
- PR #18 合并：Hybrid 3D 平台治理提案文档入库（合并不等于接受提案）。
- PR #19 合并：C-001 v0.1.1 重生成 workflow 入库；C-001 Pilot 人工验收仍 `REJECTED`，不因 CI 改变。
- PR #20 合并：战略 v1.0、架构蓝图 v0.2、交付路线图 v1.0、研发工作流 v1.0、Runtime v0.1 Spec/Backlog、RT-001 代码盘点、Requirement Traceability v0.2、ADR-0015（PROPOSED）入库。
- RT-001 只读代码盘点报告已在 `master`（`00-program/RUNTIME-CODEBASE-INVENTORY-2026-12-21.md`），其描述的模块/调用边界经本轮读码复核与当前代码一致（见 §4）。

### 未完成 / 待决策

| 项目 | 状态 | 说明 |
|---|---|---|
| ADR-0015（DEC-025） | **PROPOSED / PENDING_USER_DECISION** | 未批准；批准前不得将 Runtime Scene Schema 作为生产契约接入运行时加载/持久化 |
| Runtime v0.1 范围（DEC-026） | **PENDING_USER_DECISION** | 战略/架构/Runtime Spec 均为 PROPOSED |
| RT-001 关闭 | PARTIAL（待项目负责人 review 确认） | 报告已合并、CI 通过；DoD 最后一项“项目负责人 review 本报告”无显式记录，不能自行标为已验收 |
| RT-002 | 本分支交付设计包，状态建议 `DESIGN_DELIVERED / WAITING_ADR` | Schema/fixtures/Transform 契约/任务拆分为 PROPOSED；不代表 ADR 批准或功能实现 |
| RT-003 | WAITING_USER | ADR-0015 评审与批准，见 `ADR-0015-REVIEW-PROPOSAL.md` |
| RT-004～RT-009 | BLOCKED_BY_ADR / BLOCKED_BY_RT004 等 | 任务单见 `RUNTIME-V0.1-IMPLEMENTATION-TASKS.md` |
| 对象级 Runtime 功能 | **未实现** | Viewer 仍为资产级只读技术预览：无 Scene Graph、Object ID、选择、Gizmo、Save/Load |
| C-001 重评（DEC-024） | PENDING_USER_DECISION | 本轮未触碰 |
| G-001 M3-C/M3-D（DEC-022/023） | PENDING_USER_DECISION | 本轮未触碰、未运行 GPU |

## 3. 当前测试与校验真实结果（本机 2026-12-21 执行）

环境：Windows + Git Bash；Node `v22.23.4`；npm `10.9.9`；Python `3.13.14`（CI 使用 Python 3.11 / Node 22，版本略有差异）；Viewer 依赖已安装（`viewer/node_modules` 存在）。

| 命令 | 结果 | 说明 |
|---|---|---|
| `python scripts/validate_program.py` | **PASS**（exit 0） | 必需文件、注册表映射、150 个 Markdown 相对链接均通过 |
| `python scripts/generate_dashboard.py` | **PASS** | 生成 `09-dashboard/PROJECT-OVERVIEW.md`，与已提交内容无 diff（仅 CRLF 提示） |
| `python -m unittest discover -s kynorbit-lab/tests` | **Ran 254 tests in 9.411s, OK (skipped=2)** | 含真实合成归档等测试；2 skipped |
| `cd viewer && npm test` | **3 files / 8 tests passed** | Vitest：security 3、ply 2、validation 3 |
| `cd viewer && npm run test:server` | **4 tests pass** | Node test runner：静态服务、缺失资产、路径穿越、非 GET 拒绝 |
| `cd viewer && npm run build` | **PASS** | `tsc --noEmit && vite build`，15 modules，产物约 659 kB JS（有 chunk >500 kB 警告） |
| `node viewer/scripts/browser-check.mjs` | **NOT RUN（本轮）** | 需要本机 Chrome/Edge；CI validate.yml 也不运行它 |
| GPU / 真实数据 / 渲染实验 | **NOT RUN** | 本轮为纯 CPU 设计与文档工作 |
| 新设计 fixtures / golden tests | **13 tests OK**（`python -m unittest kynorbit-lab/tests/test_runtime_scene_design.py`） | 只验证设计期 Schema/fixture/Transform 数学，不是 Runtime 功能测试；加入后 Lab 全套为 **Ran 267 tests, OK (skipped=2)** |

## 4. 代码与文档一致性核验

### 4.1 RT-001 盘点报告与当前代码对照

以下路径/行为经本轮实际读取确认，RT-001 报告在模块边界上仍准确：

| RT-001 描述 | 当前代码核验 | 结论 |
|---|---|---|
| `viewer/src/main.ts` 读取 `scene.json`、校验 Scene/Asset/Quality、加载 GLB/PLY、OrbitControls、性能采样 | `main.ts` 存在且实现一致；`loadedObjects: Array<{assetId, object, visible}>` 仅按 asset 记录 | 一致 |
| `viewer/src/loaders/glb.ts` 校验 GLB magic 后 GLTFLoader 解析返回 `gltf.scene` Group | 一致（`parseGlb`） | 一致 |
| `viewer/src/loaders/ply.ts` 解析 binary little-endian PLY | 存在，测试 2 项 | 一致 |
| `viewer/src/validation.ts` 校验 Scene/Asset/Quality v1 | 一致（含 `schema_version !== 1` 拒绝） | 一致 |
| `viewer/src/security.ts` 相对 URI 限制 | 一致 | 一致 |
| `viewer/server/serve.mjs` 只读 GET/HEAD、单 package root、realpath 防逃逸 | 一致；非 GET/HEAD 返回 405 | 一致 |
| `kynorbit-lab/src/kynorbit_lab/scene_package.py` Scene Package Builder | 存在，生成 v1 manifests | 一致 |
| `viewer/scripts/browser-check.mjs` 只测加载/相机，不测对象编辑 | 一致；且不在 CI `validate.yml` 中 | 一致（并确认 CI 缺口） |
| 无 Runtime Scene Schema / 对象级编辑代码 | `schemas/` 无 runtime-scene schema；`viewer/src` 无 scene graph/selection/gizmo/persistence 模块 | 一致 |

### 4.2 文档与代码/远端事实不一致清单

| 编号 | 文档/位置 | 文档记录 | 实际事实 | 处理建议（本轮不擅自改写历史） |
|---|---|---|---|---|
| D-01 | `PROJECT-STATUS-BASELINE-2026-12-21.md` §1 | master HEAD `083b30a`；PR #19 OPEN, NOT MERGED | 当前 master `7d159b8`；PR #19 已于 2026-12-21T12:07:54Z 合并（`5b2ca75`） | 该文件声明为时间点快照；不覆写，由后续快照/状态同步处理 |
| D-02 | `DELIVERY-ROADMAP-v1.0.md` §2 | master HEAD `083b30a`；PR #19 OPEN | 同上，已过时 | 路线图为 PROPOSED；在 RT-002 文档中记录，不擅自重写其基线段落 |
| D-03 | `RUNTIME-V0.1-BACKLOG.md` RT-001 | `PARTIAL（报告已提交，待 review/CI）`；DoD `[ ] 报告提交 PR，CI 通过` | PR #20 已合并，run 221 CI SUCCESS | 本轮更新 Backlog：记录 CI/合并证据，保留“待项目负责人 review”未闭合 |
| D-04 | `ARCHITECTURE-BLUEPRINT-v0.2.md` §3.4 | “右手系、+Y up、米、列向量、column-major、四元数 XYZW” | ADR-0012 已接受契约允许 `row_major`/`column_major` 与 `wxyz`/`xyzw` 显式声明；现有 golden 与 Scene/Asset fixtures 使用 `wxyz`，fixture 的 `transform_layout` 为 `row_major`；Three.js 内部四元数为 XYZW | **重要契约冲突风险**：RT-002 明确固定 Runtime Scene Document 为 column-vector 数学 + row-major 序列化 + wxyz 四元数，glTF/Three.js 边界显式转换；在 ADR-0015 review proposal 中要求项目负责人确认 |
| D-05 | `ARCHITECTURE-BLUEPRINT-v0.2.md` §3.4 “+Y up、米” vs ADR-0012 / G-001 | 蓝图倾向 +Y/米；ADR-0012 允许 `+Z` 与 `arbitrary`；G-001 为 Arbitrary Scene Units | 坐标/单位必须按 Scene Manifest 声明，不得隐式换轴或把 arbitrary 当米制 | RT-002 设计保留 up_axis/unit/scale_status 显式声明；禁止隐式转换 |
| D-06 | `IMPLEMENTATION-BACKLOG-v0.2.md` §8 状态快照（2026-12-17） | 称 DP0–DP3 Viewer/Runner 尚未实现 | 当前已有 Viewer/Scene Package Builder 等 | 历史快照；以当前代码与 RT-001 为准，不据此重写历史 |
| D-07 | CI `validate.yml` | 运行 Viewer 单测/server/build | 未运行 `browser-check.mjs`；RT-009 需决定是否把 Playwright 加入 CI（注意 runner 无 GPU 时的 WebGL2 限制） | 在 RT-009 任务单中列为待定项，不假称已覆盖 |
| D-08 | `START_HERE.md` / `00-program/README.md` | 战略/架构/Runtime 文档均为 PROPOSED | 仍准确；ADR-0015 PROPOSED、DEC-025/026 PENDING | 本轮不改其状态，仅补充 RT-002 设计文档索引 |

## 5. 风险清单（进入 RT-002/RT-003 前）

1. **契约未批准风险：** ADR-0015 仍为 PROPOSED；若在批准前把 Runtime Scene Schema 接入 Viewer 加载/持久化或 `contracts.SCHEMA_FILES`，会违反 ADR-0012/工作流门禁。本轮 Schema 仅作设计提案，未接入生产加载路径。
2. **Transform 约定冲突风险：** 蓝图 §3.4（XYZW / column-major）与已接受 ADR-0012 golden/fixtures（wxyz / row_major 声明）不一致；若实现阶段各写一套，会产生静默旋转/平移错误。必须由 RT-003 明确并在 RT-007 用 golden tests 锁定。
3. **GLB 与场景坐标/单位差异风险：** glTF 规范为右手系、+Y up、米；Scene Manifest 可能声明 +Z 或 arbitrary（如 G-001）。不得隐式“转 90°”或把 arbitrary 当米；适配器需显式记录并测试。
4. **身份模型风险：** 当前 Viewer 以 Asset ID 记录对象；若直接用 GLB node name 或 assetId 充当 Object ID，会破坏多实例、删除/重命名稳定性。需按 RT-002 的 `obj_` 稳定 ID 规则实现。
5. **持久化安全风险：** 现有 server 只读（GET/HEAD）。Save 需要独立可写 store、路径白名单、原子写、并发冲突处理；不能把只读 server 直接改成任意文件写入。
6. **版本/兼容风险：** Scene Manifest v1 封闭；Runtime 文档必须有独立 `schema_version`/`kind`，未知版本 fail-closed，旧 v1 包只读兼容；扩展字段需可保留、不可静默丢弃。
7. **测试缺口风险：** 当前 CI 无对象级 Runtime 测试、无浏览器 E2E；设计期 fixtures 只能证明契约/数学，不等于运行成功。
8. **范围膨胀风险：** v0.1 只做 GLB 对象级编辑闭环；PLY 只读、Gaussian/NeRF 不承诺 Mesh 式编辑；不得引入数据库/微服务/ECS/C++ Core。
9. **文档状态风险：** 多个 2026-12-21 快照早于 PR #19/#20 合并；后续报告必须引用真实 commit/run，不能把“文档合并/CI 通过”写成“ADR 已批准/功能已实现/人工验收通过”。
10. **硬件/资源风险：** 本轮未运行 GPU；Runtime 开发/测试优先 CPU/小型 fixture；GPU 作业继续串行，不因架构设计要求大显存。

## 6. 本轮 Phase A 结论

- 本地已与远端 `master` 同步（`7d159b8`），PR #16/#18/#19/#20 合并事实清楚；工作分支为 `feat/runtime-rt-002-scene-graph-design`。
- 基线测试全部通过（Lab 254 OK/2 skipped；Viewer 8/8 + server 4/4 + build PASS；program validation PASS），但浏览器 E2E 与任何对象级 Runtime 功能均未运行/未实现。
- RT-001 盘点在模块/能力边界上仍准确；存在若干状态快照过时与一处坐标/四元数文档冲突（D-04/D-05），需在 ADR-0015 review 中决策。
- 可以继续 Phase B（纯设计、Schema 提案、fixtures、golden 规格、任务拆分），但在 DEC-025/ADR-0015 获批前不得把新 Schema 接入生产运行时。
