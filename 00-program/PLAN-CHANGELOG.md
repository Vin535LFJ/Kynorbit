# Kynorbit 规划与路线变更记录

本文件是战略、架构执行顺序和阶段规划的连续变更记录。以后计划调整追加到本文件，并同步修改唯一权威文件；不要再创建按日期堆叠的同义 Roadmap、Execution Plan 或状态快照。

## 2026-12-17 — 从基础设施批次转为任务级多主线

早期统一 Backlog 将数据基础、Benchmark、专业技术实验和产品化分为 KF/BM/TR/PD 多组任务，便于基础设施和研究资产建设。它形成了大量有价值的 Dataset/Experiment/Schema/Runner 产物，但其“多主线任务状态”逐渐被误作当前产品阶段顺序。

处理：历史实验 ID、Registry、数据规则、质量证据和稳定契约继续保留；旧的执行 Tracker 和过时的阶段推进表不再作为当前 Backlog。

## 2026-12-21 — Runtime Scene Graph 和持久化边界

ADR-0015 被项目负责人接受，明确 Asset ID 与 Object ID 分离、Scene Manifest v1 保持封闭、独立版本化 Runtime Scene Document、持久化 Scene Graph 与临时 Runtime State 分离，以及版本化 Save/Load 边界。该 ADR 继续有效。

## 2026-12-23 — RT-004 生产契约合并

- PR #24 合并；合并提交 2da814a8f1d2ddaa94f515be8575e747bf6e8d5d。
- 生产 Runtime Scene Schema、Python/TypeScript Validator、共享 Fixtures、语义校验和跨语言 parity 进入 master。
- CI Run 51273879214 成功。
- 这只证明契约层完成，不代表 Viewer Runtime、Object 编辑或 Save/Load 已完成。

## 2026-12-23 — 项目负责人确认 Hybrid Platform + Vertical Slice First

长期方向继续是混合式 3D 世界创建、重建、组织与体验技术平台；近期开发以真实垂直切片为主要推进单位。每阶段必须同时完成一项技术能力、一个边界清晰模块、一个端到端真实场景及证据。

批准的开发顺序：
1. 总体架构和模块接口先设计；场景与验收从阶段开始就参与设计。
2. 完成 Vertical Slice 001 的场景、用户任务、素材权利、技术基线、数据协议和验收定义。
3. Stage 1 通过后，只实施切片必需的最小模块。
4. RT-005 不自动全量启动；仅在切片确需 GLB 节点与对象身份时启动 Lite。
5. RT-006 至 RT-009 根据端到端缺口重新裁剪；不机械按编号推进。
6. 每阶段以真实运行、质量/复现证据和人工验收结束。

## Qoder 外部审查建议的处理

采纳：垂直切片和真实用户验证；DA3/VGGT/COLMAP 受控比较；R-003 新 Dev run 标准 densification；G-001 素材权利门禁；代码/数据/模型/输出许可分项核验；Git 大文件治理；外部技术核验任务化；Web App 职责盘点；确认无独有内容后清理死分支。

修订：不冻结所有 RT-005+，而是 RT-005 Lite 按首个切片需要启动；算法比较必须对齐相机、坐标、尺度、split 和权利；不因“仓库文件很多”就盲目归档 Web Apps；大文件治理先做清单和迁移计划，不破坏 Git 历史。

不采纳：无条件合并全部 Web Apps；重用已消耗 held-out；为了减少文档而删除有效 ADR、实验失败证据、运行结果和人工验收；以机械比例限制文档工作。

## 仓库信息架构收敛（2026-12-23）

- 当前权威规划收敛为：PROJECT-STRATEGY、ARCHITECTURE-BLUEPRINT、DELIVERY-ROADMAP、ACTIVE-BACKLOG、DEVELOPMENT-WORKFLOW、PLAN-CHANGELOG。
- 技术经验集中到 01-knowledge；ADR、实验报告、数据/质量/人工验收继续作为事实证据。
- 删除被新路线取代的多份计划、执行 Tracker、PR 临时审查包和重复交接文件；不删除源码、Schemas、Fixtures、Dataset/Experiment Registry、原始实验结果、有效 ADR 或人工验收证据。
- 自动 Dashboard 不再读取旧 EXECUTION-PROGRESS.json；当前阶段由 Roadmap/Backlog 定义，实验和数据进度由各自 Registry 生成。
- 后续路线调整必须追加本文件并修改受影响的权威文档，不再产生新的平行计划体系。


### Git 分支清理执行记录（2026-12-23）

内容级核验结论：
- `docs/external-review-2026-12-23` 只有已经吸收到正式路线的 Qoder 审查报告。
- `proposal/hybrid-world-platform-v0.1` 对比 master 无独有文件；PR #17 未合并，后续 PR #18 已合并核心内容。
- `chore/project-information-architecture-cleanup` 在本次改造前与 master 指向同一提交。
- `chore/repository-consolidation-2026-12-23` 是当前 PR #25 的活动分支，不应删除。

**执行限制：** 当前可用 GitHub 工具没有删除远端 Git ref 的接口，因此前三个冗余 refs 尚未实际删除。不能把内容审计等同于分支删除；需在 PR #25 验收后由仓库管理员手动删除，并同步把 DEC-028 由 PARTIAL 更新为 RESOLVED。


## 2026-12-23 — VS001 场景选定与 Stage 1 Gate 通过

- 依据项目负责人此前对 DS-ETH3D / delivery_area 的非商业研究授权，选定 ETH3D delivery_area 为首个真实室内场景。
- VS1-04 代码盘点确认已有 Dataset Resolver、COLMAP SfM/MVS、allowlisted Runner、Scene Package Builder/Validator、RT-004 Runtime Scene contract、Three.js Viewer 和真实 package E2E 证据。
- VS001 用户任务定为只读场景审查：浏览点云/GLB preview，检查来源、坐标/尺度、资产哈希和 Quality Report。
- Stage 1 Gate 于 2026-12-23 通过。该决定不改变 R-001 点云/Mesh 的 PARTIAL 人工验收，也不扩大 ETH3D 的 CC BY-NC-SA 4.0 非商业许可。
- Stage 2 首批任务 VS2-001 已建立 Issue #27；Runtime Scene builder / Viewer adapter 实现 PR #26 已打开，CI Run 51314164076 SUCCESS（含 Chromium synthetic browser E2E）。真实本机 package browser run 和人工视觉验收仍待完成。

## 2026-12-23 — 冗余远端分支清理完成

项目负责人确认已删除此前识别的外部审查、旧方案和旧信息架构分支。PR #25 合并分支已自动消失；远端分支清理事项关闭。历史提交保留，不改写 Git 历史。


## 2026-12-23 — Stage 2 首批实现合并与项目指挥台

- 项目负责人授权合并 PR #26（Runtime Scene builder + Viewer read-only adapter）与 PR #28（Stage 1/状态文档收敛）；两者均已 squash merge 至 master。
- PR #26 merge commit：`e5092631761f97d0008c3602ddd94ebab123d668`；PR #28 merge commit：`c5e5c33e33b241df7faaafc1cb64f76d8e9166f6`。
- PR #26 CI Run 51314164076 与 PR #28 CI Run 51314836621 均 SUCCESS；后者合并后 master push validation Run [51321258878](https://github.com/Vin535LFJ/Kynorbit/actions/runs/51321258878) SUCCESS。
- VS2-01/VS2-02 由 IN_PROGRESS 更新为 DONE；VS2-03 真实 package browser E2E、VS2-04 人工视觉验收仍 WAITING_USER。Stage 2 Gate 未通过。
- 新增可视化项目指挥台（`docs/index.html`），状态数据由 `03-projects/PROJECT-STATUS.json` 生成；权威细节仍以 Delivery Roadmap / Active Backlog 为准。
- 统一 README、START HERE、Roadmap、Backlog 和 Program Status 的当前阶段表述；历史实验和人工验收证据不删除。

## 2026-12-25 — VS2-03 真实 package 浏览器验证完成

- 浏览器检查补强（`3d39443`）：`browser-check.mjs --real-package` 默认强制要求 Runtime Scene 加载（legacy fallback 需显式 `--allow-legacy-real`），新增 `--scale-status` 显式断言、对象列表/层显隐检查、JS heap 内存与包/资产尺寸记录和 `summary.json` 汇总；新增 `RUNTIME_SCENE_SOURCE_MISMATCH`、`RUNTIME_SCENE_INVALID` 负向 fixture，`build_fixtures.py` 统一生成所有 runtime-scene fixture。
- 本机重建 `delivery_area` package 至仓库外 `D:/KynorbitScenes/vs001-delivery-area-runtime`（同次生成 `runtime-scene.json`：v0001、3 对象、`+Y`、`METRIC_VERIFIED`），Chrome 浏览器 E2E 通过（证据 `viewer/evidence/vs001-runtime-scene/`）。
- 状态同步：VS2-03 由 `WAITING_USER` 更新为 `DONE`（Backlog、Roadmap §5、VERTICAL-SLICE-001、PROJECT-STATUS、指挥台数据、PROGRAM-STATUS、START_HERE 同步）；VS2-04 人工视觉验收仍为 `WAITING_USER`，Stage 2 Gate 未通过，R-001 人工结论保持 PARTIAL。
- 不改变阶段顺序或 Gate 条件：VS2-04 完成并单独记录后，才关闭 VS2-001（Issue #27）和 Stage 2。

## 2026-12-25 — VS2-04 审查包纠偏与状态同步（VS2-03 DONE）

- Viewer 增加只读 Reference Grid（顶部开关，默认关闭；1 m 单元格，置于场景最低包围面；不是 Scene Asset，不出现在 Layers，不计入 `visibleObjectCount`、Runtime Scene 对象数与质量统计）；新增 `viewer/src/reference-grid.ts` 及 5 个单元测试，`browser-check.mjs` 与 `review-packet.mjs` 增加网格默认关闭/开关不影响计数的自动断言。
- 修复质量报告表格 Family 列截断（固定列宽 + 单元格换行），`review-packet.mjs` 断言两张质量卡片 `scrollWidth <= clientWidth` 且无单元格溢出；重新生成 20 张截图（含 `07-grid-off-*` / `07-grid-on-*` 同相机对照）。
- 新增只读 PLY/GLB 几何一致性审计脚本 `kynorbit-lab/scripts/audit_ply_glb_consistency.py`（stdlib only）及单测，输出 `viewer/evidence/vs001-runtime-scene/review-packet/ply-glb-consistency-audit.json` 与简明结论 `GEOMETRY-AUDIT.md`：Runtime transform 一致（共享刚体旋转 +Z→+Y、scale 1、translation 0、GLB 节点无额外变换）；GLB 与源 Poisson PLY 包围盒差 ≤ 2.25 cm，99.251% 融合点在 GLB AABB 内、0.5 m 体素双向覆盖 97.10% / 97.93%，预览未丢失主体；融合点云 25,217 点（0.749%）离群点导致 AABB 偏大（74.27 × 51.95 × 7.21 m vs 41.60 × 39.70 × 5.67 m），已列为人工验收限制；未修改任何 transform/scale。
- 状态纠偏：`PROJECT-STATUS.json` 的 `overall_acceptance` / `verification` 更新 VS2-03 DONE，删除“真实 package 浏览器 E2E pending”过期 blocker，`last_verified_master_commit` 更新为 `5316680`（CI run `51766295275`），保留 `current_evidence_commit = 3d39443` 为真实运行代码基线；同步 `docs/data/project-dashboard.json`（canonical generator）、`START_HERE.md`、`PROGRAM-STATUS.md`；Issue #27 更新实际进度并保持 OPEN，Issue #4 仅补充新证据评论，R-001 PARTIAL 不变。
- 边界不变：VS2-04 仍 `WAITING_USER`，Stage 2 Gate 未通过，`HUMAN-ACCEPTANCE-FORM.md` 保持空白，不启动 RT-005 / Stage 3 / 新 GPU 实验，不扩大 ETH3D 数据用途。

## 2026-12-27 — VS2-04 人工验收记录为 PARTIAL（Stage 2 Gate 仍未通过）

- 项目负责人确认接受七项人工确认建议并授权写入验收记录；权威记录新增到 `09-dashboard/HUMAN-ACCEPTANCE.json`（`VS2-04`，`status = PARTIAL`，`decided_at = 2026-12-27`，审查人：项目负责人）。
- 七项结论：1 Viewer 只读审查任务 PASS；2 坐标转换方向 PARTIAL（Viewer 缺清晰 XYZ 三轴方向指示器，未充分目视确认，非判定转换错误）；3 米制尺度证据 PASS；4 融合点云 PARTIAL（0.749% / 25,217 离群点、局部孔洞/覆盖限制、0.12 m 点径遮挡 GLB）；5 原始 Poisson Mesh 与派生 GLB PARTIAL（非水密：87 边界环、86,200 边界边、171 连通分量；Viewer 不原生渲染；GLB 为 43,873 顶点 / 79,999 三角形简化预览）；6 点云与 GLB 对齐 PARTIAL（可双层显示但缺透明度/颜色区分控制，未充分目视核对；几何审计 transform 一致、GLB 与源 Poisson 包围盒差 ≤ 2.63 cm，非判定错位）；7 VS001 Stage 2 整体决定 PARTIAL。
- R-001 处置：维持既有 `R-001-VISUAL`（`known_pose` = PARTIAL、`independent_sfm` = PARTIAL）与 `R-001-MESH-GATE` = PARTIAL；不另行记录新决定，Issue #4 第 3 问不因本次改变。
- 状态同步：`ACTIVE-BACKLOG.md` 的 VS2-04 由 `WAITING_USER` 更新为 `PARTIAL`（Issue #27 保持 OPEN）；`DELIVERY-ROADMAP-v1.0.md`、`VERTICAL-SLICE-001.md`、`PROJECT-STATUS.json`、`START_HERE.md`、`PROGRAM-STATUS.md`、门户内容/图解与生成器/校验器/浏览器测试同步；Stage 2 保持 `IN_PROGRESS`，**Stage 2 Gate 保持 `NOT_PASSED`**。
- 边界不变：Issue #27 与 #4 保持 OPEN；PR #40 保持 OPEN 未合并；不新建分支；不自动启动 VS2-05、最小修复或编辑器/Studio/Save-Load，修复范围待项目负责人另行确认；真实 Scene Package 未修改，R-001 既有 PARTIAL 与 C-001 REJECTED 等历史结论不变。

## 2026-12-27 — VS001 候选 Viewer 修复与操作性状态纠偏

- PR #40 已合并为 `2dbd9e9`；master 验证基准更新为 `29b633d`，GitHub CI run `52105165072` SUCCESS。
- PR #41 保持 OPEN，作为项目负责人复验候选：增加相机联动 XYZ 三态轴（toward / in-plane / away）与逐层透明度、颜色、Reset 控制；显示操作只改内存材质，不改变包文件、几何、transform、可见性、对象数或质量报告数。
- 与初始候选代码 `f627b6a` 一致的隔离构建已通过合成包、5 个负向包和真实 `delivery_area` package 的浏览器 E2E：0 unexpected console errors，front/top/back 轴语义断言通过，点云与 GLB 的 styled 画布哈希发生变化且 Reset 精确恢复，计数保持 `3 / 3 / 2`。
- 状态纠偏仅更新当前操作性事实（PR #40 已合并、PR #41 未合并、候选自动证据状态）并同步生成看板；`HUMAN-ACCEPTANCE.json` 中作决定时的历史事实不改。
- 边界不变：VS2-04、R-001-VISUAL、R-001-MESH-GATE 仍为 PARTIAL，Stage 2 Gate 仍为 NOT_PASSED，Issue #27/#4 仍为 OPEN；不自动合并 PR #41、不修改人工验收记录、不启动 VS2-05，真实 Scene Package 未修改。

## 2026-12-27 — PR #41 候选复验包与入口状态收敛

- Viewer 代码提交 `08fc610` 统一 Reset 语义为“恢复 Viewer 初次加载后的材质基线”，新增多材质 GLB 独立基线单测，并把浏览器自动验证扩展为“双层同时样式化 → 仅重置点云 → 再重置 GLB → 画布逐字节恢复基线”；最终 46/46 Viewer 单测、4/4 server 测试、TypeScript 检查、隔离 Vite build、合成包、5 个负向包和真实包 E2E 全部通过。
- 新增受 Git 跟踪的 [`viewer/evidence/vs001-runtime-scene/candidate-review/`](../viewer/evidence/vs001-runtime-scene/candidate-review/README.md)：纳入 23 张候选采集中的 6 张精选图、2× back 轴细节、两层控件面板、真实浏览器 E2E 摘要、候选采集摘要和构建哈希；以 `.gitattributes` 禁止该目录 EOL 转换，保证 `SHA256SUMS.txt` 在 Windows 新克隆仍可逐字节校验。历史 `review-packet/` 20 张快照保持不变。
- 本机 `4173` 与 `4175` 恢复为同一最终候选构建，负责人可从 `http://127.0.0.1:4175/?package=/package/` 或任务书标准地址 `http://127.0.0.1:4173/?package=/package/` 复验。
- 状态入口同步：README、START_HERE、ACTIVE-BACKLOG、DELIVERY-ROADMAP、VERTICAL-SLICE-001、PROJECT-STATUS、PROGRAM-STATUS、门户内容与生成结果统一为“PR #41 候选自动验证完成、等待负责人复验、尚未合并”；Stage 2 退出去向改为条件式 Stage 3 默认路径，VS2-05 与 RT-005 Lite 仍须真实任务和负责人决定。
- 同步清理门户与项目内视觉/QA 规范中仍写 `VS2-04 = WAITING_USER` 或“最小修复范围待定”的过期指引，使其与当前验证器、浏览器测试和人工验收记录一致。
- 边界不变：`09-dashboard/HUMAN-ACCEPTANCE.json` 未修改；VS2-04、R-001-VISUAL、R-001-MESH-GATE 仍为 PARTIAL；Stage 2 Gate 仍为 NOT_PASSED；Issue #27/#4 仍为 OPEN；PR #41 未合并；真实 Scene Package 未修改。

## 2026-12-27 — PR #41 复验决策入口与状态元数据同步

- [`candidate-review/README.md`](../viewer/evidence/vs001-runtime-scene/candidate-review/README.md) 增加 `front` / `top` / `iso` / `back` 标准机位 Console 命令、第 4/5 项历史证据直接入口和可复制的负责人决定模板。模板把第 2/6/7 项判断、第 4/5 项限制处置、R-001、PR #41 合并、Issue #27/#4 关闭、Stage 2 Gate、VS2-05 与下一阶段范围拆成独立字段。
- 明确 `HUMAN-ACCEPTANCE.json` 中“PR #40 未合并”是决定时历史事实，历史 `review-packet/` 是受保护快照；PR #40 后来合并为 `2dbd9e9` 不回写旧验收记录。
- Issue [#27](https://github.com/Vin535LFJ/Kynorbit/issues/27) 与 [#4](https://github.com/Vin535LFJ/Kynorbit/issues/4) 已追加事实评论，说明 VS2-04 / R-001 已记录 PARTIAL、PR #41 是未合并候选、Stage 2 Gate 仍为 NOT_PASSED；两个 Issue 保持 OPEN，关闭仍需单独授权。
- 状态元数据同步实时核验结果：PR #41 已完成验证的基线 head `ce933e6`、mergeable clean，CI run `52112337790` SUCCESS，随后的复验说明与状态同步提交由下一次 PR CI 覆盖；Viewer 功能代码基线仍为 `08fc610`。GitHub Pages 最新部署 run `52105165019`、attempt 2、master `29b633d` SUCCESS，线上 `/data/site-build.json` 与部署记录一致。
- 边界不变：`09-dashboard/HUMAN-ACCEPTANCE.json` 未修改；VS2-04、R-001-VISUAL、R-001-MESH-GATE 仍为 PARTIAL；Stage 2 Gate 仍为 NOT_PASSED；Issue #27/#4 仍为 OPEN；PR #41 未合并；真实 Scene Package 未修改。

## 2026-12-27 — VS001 复现安全与无脚本门户纠偏

- 修正 [`VERTICAL-SLICE-001.md`](VERTICAL-SLICE-001.md) §11 的复现命令，构建报告、browser-check 输入包与输出目录均改用独立复现路径，不再覆盖生产包、原始构建报告或已提交的 VS2-03 证据。主证据 README 明确历史命令不可直接照抄，并指出历史 `review-packet/README.md` 的重定向与采集命令同样只用于追溯。
- 候选复验 README 补充将 `--port 4175` 改为 `--port 4173` 的启动说明；legacy fixture 运行明确标注为 gitignored `.scratch` 中的本地补充证据，不纳入候选 `SHA256SUMS.txt`。
- 修复门户无脚本回退：当 `WAITING_USER` 任务为空但 `next_gate` 仍要求项目负责人行动时，不再显示“等待项目负责人：—”，改为显示“PR #41 复验与后续授权”；`validate_portal.py` 与 Portal 浏览器测试加入回归断言。
- 状态元数据记录最近已完成验证的提交 `86b604f`、CI run `52114171012` SUCCESS，并说明随后文档/工具提交由下一次 PR CI 覆盖。PR 状态、人工验收、Gate 与 Issue 边界保持不变。

## 2026-12-28 — PR #41 合并后状态同步与 VS2-04 收尾准备

- 主干基线核对：PR #41 已合并为 `eab52bb1a676bd71d97658f02b3671450dbb45f9`；master 验证 CI run `52135058180` SUCCESS，Pages 部署 run `52135058153` SUCCESS；远端无其他开放 PR。部署内容仍带合并前 PR #41 状态文案，本同步合并后需由后续 Pages 部署刷新。
- 当前状态收敛：`START_HERE.md`、`README.md`、`PRODUCT.md`、`ACTIVE-BACKLOG.md`、`DELIVERY-ROADMAP-v1.0.md`、`VERTICAL-SLICE-001.md`、`PROJECT-STATUS.json`、`PROGRAM-STATUS.md`、`docs/README.md`、门户内容/图解与项目视觉规范统一为“PR #41 已合并，Viewer 显示控制已进入 master；VS2-04 仍为 PARTIAL，负责人仍需合并后复验第 2、6、7 项并决定第 4、5 项限制”。活动文档不再要求决定是否合并 PR #41。
- [`VERTICAL-SLICE-001.md`](VERTICAL-SLICE-001.md) 增加 PR #41 合并后的七项差距表与最小后续工作包：第 2、6 项已有技术条件复验；第 4、5 项点云/Mesh 质量限制保持不变；第 7 项与 Stage 2 Gate 等待负责人决定；VS2-05 保持 DEFERRED，当前无充分理由自动启动。
- 门户无脚本回退改为“VS2-04 合并后复验与后续授权”；`scripts/validate_portal.py` 增加合并后状态回归断言，拒绝 `PR_41_OPEN`、`PR #41 remains OPEN`、`PR #41 尚未合并/未合并`、`是否合并 PR #41` 等过期当前状态文案；`scripts/test_portal_browser.mjs` 同步断言。
- 生成结果已刷新：`docs/data/command-center.json`、`docs/data/project-dashboard.json` 与 8 个门户 HTML 页面。生成器/校验器、Portal 浏览器测试与三引擎检查均通过。
- 验证结果：`validate_program.py` PASS（142 Markdown）；`generate_dashboard.py --check` PASS；`validate_portal.py` PASS；`verify_review_packet.py` PASS；Lab 全量 335 tests OK（2 skipped）；Runtime Scene Python/TypeScript parity PASS（25 fixtures + 5 adversarial probes）；Viewer 46/46 unit、4/4 server、build PASS；真实 `delivery_area` package + synthetic + 5 个负向包浏览器 E2E PASS，0 unexpected console errors，独立 Reset 与计数断言通过；Portal 8 路由/16 布局 PASS，Chrome / Firefox / WebKit 三引擎 PASS；真实 package Schema/哈希校验 PASS（`runtime-scene.json` v0001、3 objects、`METRIC_VERIFIED`）；受保护 `candidate-review` 10 个文件与 `review-packet` 28 个文件 SHA-256 全部匹配。
- 边界不变：`09-dashboard/HUMAN-ACCEPTANCE.json`、`viewer/evidence/vs001-runtime-scene/review-packet/` 与合并前 `candidate-review/` 均未修改；VS2-04、R-001-VISUAL、R-001-MESH-GATE 仍为 PARTIAL；Stage 2 Gate 仍为 NOT_PASSED；Issue #27/#4 仍为 OPEN；VS2-05 仍为 DEFERRED；真实 Scene Package 未修改。

## 2026-12-31 — VS2-04 合并后人工复验通过与 Stage 2 Gate 闭环

- 主干与远端基线：PR #41 已合并为 `eab52bb1a676bd71d97658f02b3671450dbb45f9`；PR #42（合并后状态同步）已合并为 `a16f0d9382e403f864a84c76283ffb1863aeda1d`。`a16f0d9` 上 master Program Validation CI run `52964381525` 与 Pages deploy run `52964381467` 均 SUCCESS，线上 `site-build.json` 与 HTTP 200 已实测核验。远端无开放 PR；本轮收尾修改集中在 `docs/vs001-vs204-closure` 分支，提交独立 PR，**不自行合并**。
- 项目负责人决定：负责人于 **2026-12-31** 在合并后的 Viewer 上完成 VS2-04 复验，并原话指示：“效果目前都符合要求，都按照你的建议推进吧”。
- 人工验收更新（`09-dashboard/HUMAN-ACCEPTANCE.json`）：`VS2-04` 由 `PARTIAL`（2026-12-27）更新为 **`ACCEPTED`**（`decided_at = "2026-12-31"`，`decision.overall = "PASS"`，`decision.stage2_gate = "PASSED"`）；第 1、2、3、6、7 项 `PASS`，第 4、5 项已知点云/Mesh 质量限制正式接受并保留 `PARTIAL`。2026-12-27 原决定完整保存在 `previous_decision_2026_12_27` 字段，历史 `review-packet/` 与合并前 `candidate-review/` 快照均未改动。
- 任务与 Gate 同步：`ACTIVE-BACKLOG.md` 中 `VS2-04` 由 `PARTIAL` 改为 `DONE`（审查并处置限制的流程出口已达成，不代表第 4、5 项质量改判 PASS）；Stage 2 状态改为 `DONE`，Stage 2 Gate 改为 `PASS`（机器字段 `PASSED`）。该 PASS 仅针对 VS001 非商业研究型只读场景审查切片（Gate 原文条件：真实包 Runtime Scene 加载、来源/hash/坐标/尺度/Quality Report/日志/性能与人工验收证据齐全）。
- 不变边界：`R-001-VISUAL`（`known_pose` / `independent_sfm`）与 `R-001-MESH-GATE` 保持 `PARTIAL`；点云 F1@5cm `0.824972` 仅归属 fused point cloud，绝不作为 Mesh 指标；`delivery.flow` 的 `quality` 节点保持 `PARTIAL`；ETH3D `CC BY-NC-SA 4.0` 仅限非商业研究；`VS2-05` 保持 `DEFERRED`（负责人确认 GLB 预览满足当前审查任务）；Issue #27 与 Issue #4 保持 `OPEN`（本次未获关闭授权）；`Stage 3` 保持 `PLANNED`，须先完成统一协议对照、权重许可/VRAM 预检与 R-003 新 Dev run 方案并经负责人明确授权后才开工。真实 Scene Package `D:\KynorbitScenes\vs001-delivery-area-runtime` 未修改。
- 门户与校验同步：`generate_dashboard.py` 补齐 `ACCEPTED`/`PASS`/`PASSED` 标签与成熟度映射、无 `IN_PROGRESS` 阶段时回退到最后一个 `DONE` 阶段作为当前阶段、`human_gate`/`vs2_viewer` 动态说明与 `<noscript>` 回退；`portal-content.json`、`portal.js`、`portal-principles.js`、`portal-spatial.js`、`validate_portal.py`、`test_portal_browser.mjs` 及架构成熟度计数（`active:14 / research:4 / planned:4 / blocked:3`）同步更新，并在 `validate_portal.py` 中锁死第 4、5 项与 R-001 保持 `PARTIAL` 的反向约束。
- 补充闭环索引与三组独立维度结论：在 `HUMAN-ACCEPTANCE.json` 的 `VS2-04.decision.dimension_reviews` 中显式记录 A 融合点云 = `PARTIAL`（限制正式接受）、B Poisson Mesh / 派生 GLB = `PARTIAL`（限制正式接受）、C Runtime Scene / Viewer = `PASS`（关联第 1、2、3、6 项），与七项 verdict 完全一致；`validate_portal.py` 增加对应反向断言。在 `00-program/VERTICAL-SLICE-001.md` 末尾追加 §12「VS001 最终交付闭环索引」，锚定目标书七项最终交付物、A/B/C 三组结论、Stage 2 Gate 条件逐条核对表、本轮端到端验证清单与下一阶段开工门禁，不新建重复报告文档。同步向 Issue #27 与 Issue #4 追加最新状态说明评论（二者均保持 `OPEN`，未关闭）。


## 2026-12-31 — PR #43 经负责人授权合并与线上 Pages 发布核验

- 负责人明确合并授权原话：“全权授权，采纳你的建议，你说合并就合并”。
- PR [#43](https://github.com/Vin535LFJ/Kynorbit/pull/43) 已通过 GitHub API 以 merge commit 方式合并入 `master`，merge commit 为 `4ed3c80ee67668ac78076f58ad51e1811008590f`；远端分支 `docs/vs001-vs204-closure` 按仓库设置由 GitHub 自动删除，本地未擅自删除任何分支。本地 `master` 已 fast-forward 到 `4ed3c80`，与 `origin/master` 一致，工作树干净。
- `4ed3c80` 上 master Program Validation CI run [`52972241783`](https://github.com/Vin535LFJ/Kynorbit/actions/runs/52972241783) 为 **SUCCESS**；Pages 部署 run [`52972241678`](https://github.com/Vin535LFJ/Kynorbit/actions/runs/52972241678) 为 **SUCCESS**（含 `Verify deployed portal routes and build identity` 步骤全部通过）。
- 线上核验（2026-12-31）：`https://vin535lfj.github.io/Kynorbit/data/site-build.json` 返回 HTTP 200，`commit = "4ed3c80ee67668ac78076f58ad51e1811008590f"`、`run_id = "52972241678"`、`run_attempt = "1"`；`command-center.json` 返回 `current_stage = Stage 2 / DONE`、`stage2_gate = PASSED`、`VS2-04 = ACCEPTED`。在真实 Chrome 浏览器中打开线上首页与项目页，确认页脚与标题块显示 `Stage 2 / DONE`、`PASSED`、`VS2-04 ACCEPTED / R-001 PARTIAL`、`VS2-04 已完成 DONE / VS2-04 已接受 ACCEPTED`，`consoleErrors = []`（截图与日志保存在本机 `.scratch/vs204-closure-logs/live-portal-verify.log`、`live-index-after-pr43.png`）。
- 本机 `master`（`4ed3c80`）复测：`validate_program.py` PASS、`generate_dashboard.py --check` PASS、`validate_portal.py` PASS、`verify_review_packet.py` PASS、Runtime Scene parity PASS（25 fixtures + 5 probes）、Lab 335 tests OK（skipped=2）、真实包 `D:\KynorbitScenes\vs001-delivery-area-runtime` 校验 `ok: true`、本机 Viewer `http://127.0.0.1:4173/?package=/package/` 实测 `Runtime axes · +Y up` 与 PR #41 控件正常加载、`0 console errors`。
- 不变边界：`R-001-VISUAL`（`known_pose` / `independent_sfm`）与 `R-001-MESH-GATE` 仍为 `PARTIAL`；第 4、5 项质量限制保留 `PARTIAL`；`VS2-05`、`VS2-06` 保持 `DEFERRED`；Issue [#27](https://github.com/Vin535LFJ/Kynorbit/issues/27) 与 Issue #4 保持 **`OPEN`**（合并授权不包含关闭 Issue 授权，任务书要求关闭须单独明确授权）；Stage 3 保持 `PLANNED` 未获开工授权；未启动 VS2-05、RT-005 或编辑器/Studio。
- 收尾一致性：将合并前写入 `PROJECT-STATUS.json`、`PROGRAM-STATUS.md`、`DELIVERY-ROADMAP-v1.0.md` 与 `VERTICAL-SLICE-001.md` 的“收尾 PR 待合并 / 合并后 Pages 才会刷新”预期描述更新为上述已实测合并与发布结果，并在 `scripts/validate_portal.py` 中加入防回退断言（禁止当前门户的 `active_work` / `publishing` 再出现“收尾 PR 合并后才会发布”的旧表述）。上方 2026-12-31 早前的历史日志段落保留原貌。

## 2027-01-01 — 建立 G01–G12 总体目标体系并同步第一阶段入口

- 以 `master` 提交 `7aec6f9e31e2e9e9f81c5cb58f01e957261aa80e` 为审计基线，建立唯一总体目标基线 `00-program/GOAL-BASELINE-v1.0.md` 与机器可读源 `00-program/goal-baseline.json`。基线完整记录 G01–G12 的定义、状态、成熟度、当前实现、证据、差距、依赖、下一步和验收标准，并给出四条主线、39 条目标依赖边、四阶段总体路线、9 项第一阶段 Backlog 及 Project Workspace 八实体/八关系/VS001 真实追溯实例。
- 总体阶段 Gate 全部保持 `NOT_PASSED`。G10 仅在既有 VS001 非商业研究型只读审查切片范围标记 `ACHIEVED`，不扩张为整个平台或商业交付通过；其余目标保持有证据支撑的 `PARTIAL`。现有 Stage 2 Gate 与 R-001 人工结论不回写，Issue #27/#4 保持 `OPEN`，VS2-05、编辑器、Studio、Save/Load 保持 `DEFERRED`。
- 新增 `06-quality/evaluation-protocol-v1.0.json` 与 Schema，将数据划分、对齐、尺度、指标 family、聚合、泄漏与人工验收边界机器化；更新 Stage 3 最小启动方案与预检，记录 VGGT-Omega 公开元数据/许可/显存预检及 R-003 泄漏修复后的新 Dev run 方案。Stage 3 仍为 `PLANNED`，未下载大型权重、未运行新 GPU 实验。
- 同步 `START_HERE.md`、战略、交付路线图、活动 Backlog、项目状态、质量文档和门户生成/校验器。门户 Strategy、Roadmap、Projects 现从同一目标基线渲染 G01–G12 矩阵、四阶段 Gate、目标依赖拓扑、9 项任务和项目工作空间；全局搜索覆盖目标与目标任务，目标深链会自动展开详情，浏览器测试锁定 12 目标、4 阶段、39 依赖、9 任务、8 实体与 VS001 追溯。
- 同步 R-002 README、验收标准、实验 Registry、License Gate、门户说明与 G12 剩余风险：当前活动计划固定为 `courtyard` Dev、VGGT-Omega manual gate 放行后的 1–2 帧目标机资源 smoke、冻结 6 帧窗口与已审阅 VGGT-1B 非商业 fallback；保留历史 4–6 图建议与 2026-12-16 登记记录，不将其改写为已运行结果。

## 2027-01-01 — 总体目标基线严格收尾与 PR #46 合并后同步

- 主干基线：PR #46（`docs/goal-system-g01-g12`）已合并为 `41ea03776136120a1d143da501e4f98dd56803f1`；PR validation run `53169313390`、master Program Validation run `53169713808` 与 Pages deploy run `53169713791` 均为 SUCCESS，线上 `site-build.json` 与 `command-center.json` 已核验匹配。本次收尾分支创建前，开放 PR 为 0，远端分支仅 `master`；Issue #27/#4 保持 OPEN。
- 严格完成审计补齐：`goal-baseline.json`、Schema、校验器、Markdown 与门户新增每项目标必填 `next_step`；新增 `dependency_guidance`，显式区分基础目标、可并行工作包、硬依赖序列、技术路线选择、真实数据/GPU 工作及负责人验收/授权；新增 `branch_state_at_baseline` 记录基线分支、远端分支、ahead/behind 与工作树边界。
- 四阶段总体路线现为每阶段显式提供十维 Gate（功能验收、数据正确性、质量评价、测试覆盖、实际运行证据、性能和资源成本、许可与来源、文档和状态同步、已知限制、用户决定）、阶段风险、跨阶段约束与可并行研究任务；门户使用默认折叠的十维 Gate 详情，浏览器测试锁定 12 个下一步、六类依赖指引、4×10 Gate 维度和三类阶段列表。
- 合并后状态快照：`PROJECT-STATUS.json`、生成门户元数据与旧版 `delivery_dashboard` 的 master/CI/Pages 身份统一到 `41ea037`、run `53169713808`、run `53169713791`，同时明确这是“最后核验快照”，不会因后续合并自动前进。Goal baseline 的 `audit_snapshot` 仍保留 `7aec6f9` 为变更前历史审计基线，不伪装成最新 HEAD。
- 边界不变：四个总体阶段 Gate 仍为 `NOT_PASSED`；G10 仍只在 VS001 非商业只读范围 ACHIEVED；G01/G03/G04/G09 等仍为 PARTIAL；Stage 2 Gate 的 VS001 范围、VS2-04 ACCEPTED（第 4/5 项限制保留 PARTIAL）、R-001 PARTIAL、VS2-05 DEFERRED、Issue OPEN 与 Stage 3 PLANNED 均未改变；未下载权重、未启动 GPU 实验、未关闭 Issue、未启动 VS2-05。
