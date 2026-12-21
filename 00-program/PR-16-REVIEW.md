# PR #16 收口审查（P0 / v0.4 Execution Batch）

- **审查对象**：PR #16 `execution(v0.3): unified KF/BM/TR/PD execution batch`，分支 `execution/unified-kf-bm-tr-pd-v0.3`
- **审查时远端头提交**：`053f3d86b4e638e940f0c63d6343808f29ad4248`（Draft，mergeable = clean，49 commits ahead of `origin/master`，383 changed files；`origin/master` 无领先提交）
- **审查日期**：2026-12-19（P0 审查轮）
- **原则**：本轮只做审查与证据修正；**不合并 PR、不改 master、不扩大许可用途、不重构架构**。合并与分支保护核验需要用户确认（见 §5 / DEC-021）。

## 1. 结论摘要

| 项目 | 状态 | 说明 |
|---|---|---|
| PR-16-A C-001 生成器来源与复现报告 | **已修正**（本轮） | 发现 provenance 误记：pilot 包 `code_commit` 记为 `d76ef24`（当时分支 HEAD 标签），真实生成器代码在 `b5c1038` 才提交；旧复现脚本手工注入旧标签。已改为干净 worktree（`b5c1038`）无标签重跑、重新生成 pilot 包并重写 v2 复现脚本，18/18 字节一致且 `label_injection_used=false` |
| PR-16-B Tracker / Benchmark / G-001 状态同步 | **已修正**（本轮） | 清理 5 处过时的 “M4/M5 未开始 / M3-B/M4/M5 未开始” 描述（START_HERE、README、ROADMAP、G-001 README ×2、G-001-M1-CLOSEOUT-PLAN），与 M4-A 已交付的真实状态一致；未改任何验收/实验状态 |
| PR-16-C 素材来源、数据许可、Git 资产边界 | **通过，带保留项** | 无权重/checkpoint/原始数据入库；最大新增二进制为证据 PNG（556 KB）；G-001 资产 39 MB 为用户授权的视频/参考图派生物（权利 `RIGHTS_NOT_INDEPENDENTLY_VERIFIED`，仅限授权范围内使用）；保留项见 §3.3 |
| PR-16-D CI / 测试 / 分支保护 | **CI 通过；分支保护未验证** | 头提交 `053f3d8` 的 `validate` workflow（run 50333796990）success；单测 164 OK（1 skip，本轮后 166）；master 分支保护 / rulesets 需认证 API，匿名返回 401，**无法在本机无凭据情况下核实**，列为用户动作（§5） |
| PR #16 是否转 Ready for review / 合并 | **等待用户决定** | 见 DEC-021；本轮不代用户操作 |

## 2. PR-16-A：C-001 生成器来源与复现报告

### 2.1 发现的问题

1. **provenance 与真实代码版本不一致**：`pilot-runs/C001-T0{1,4,5}/run_report.json`、`assets/*.asset.json`（`provenance.code_commit`）、`reports/quality-automated.json`（`evaluation_method.commit`）均记为 `d76ef2476e4bfd5998cda909cb683f74a7ab8b0c`。但该 commit 只是生成时（2026-12-17 15:13 +0800）分支 HEAD 标签（其内容是 EXECUTION-TRACKER 下载大小记录）；`c001_task_suite.py` 当时尚未提交，首次提交于 `b5c1038`（2026-12-17 15:37，“fix(c001): per-material GLB primitives…”），pilot 输出中的 4696/5736 字节 GLB 正是 `b5c1038` 版本的产物。
2. **旧复现脚本（v1）用标签注入冒充来源**：`c001_reproducibility.py` 读取 `run_report["code_commit"]` 后作为参数传回 `suite.run_task(..., code_commit)`，即“当前代码 + 手工旧标签”复跑。18/18 字节一致只能证明“当前代码可复现内容”，**不能证明记录的 commit 的代码生成了这些产物**。

### 2.2 修正动作

1. 在关闭换行转换的干净 worktree（`git -c core.autocrlf=false worktree add --detach <tmp> b5c1038`）中按默认路径运行 `python kynorbit-lab/scripts/c001_task_suite.py --pilot`（**不传 `--code-commit`**，标签来自 worktree 自身 HEAD），将生成结果拷回仓库：
   - 内容文件（GLB、`scene.json`、`task_result.json`、`assertions.json`）**逐字节不变**；
   - 仅 provenance 字段变化：3 任务 ×（`run_report.json` 的 `code_commit` + `generated_at`、`assets/*.asset.json` 的 `code_commit`、`reports/quality-automated.json` 的 `commit`）= 9 个文件 12 行；`code_commit` 由 `d76ef24` 更正为 `b5c1038cb189713726bc1b0e160a8d9dcb07d946`。
2. 重写 `kynorbit-lab/scripts/c001_reproducibility.py`（schema_version 2）：
   - 读取已提交 `run_report.json` 的 `code_commit` → 校验 commit 存在、且该 commit 下 `kynorbit-lab/scripts/c001_task_suite.py` 与 `kynorbit-lab/src/kynorbit_lab/contracts.py` 的 SHA-256 与工作树一致（不一致即判失败）；
   - 在该 commit 的**两个全新干净 worktree**（`core.autocrlf=false`）中运行 `c001_task_suite.py --task <T> --out-root <fresh>`，**不使用 `--code-commit` 覆盖**；
   - 逐文件比对 SHA-256（`run_report.json` 因含 `generated_at`/`output_dir` 排除于字节比对，但单独校验其 `code_commit`/`spec_sha256`/GLB 与 scene 哈希）；
   - 报告记录 `generator_sources_worktree`、`generator_sources_at_commit`、`commit_subject`、`label_injection_used: false`、环境（Python 3.13.14 / Windows-11）。
3. 结果（`04-experiments/C-001-PROCEDURAL-ENVIRONMENT/TASK-SUITE/pilot-runs/reproducibility-check.json`）：
   - `all_passed = true`，`summary = {tasks_checked: 3, tasks_passed: 3, files_checked: 18, files_byte_identical: 18, label_injection_used: false}`；
   - 生成器源码 SHA-256：`c001_task_suite.py = cc37788796f0e3b3b6dd1b3c843a1e68485ceecbf0ee57fd3f0def5e8d136120`；`contracts.py = 93260debd085432945009f0025b5631245add3ef45ac1aa4d7b3548b31913968`；
   - `recorded_code_commit = b5c1038…`（3 任务一致），spec SHA-256 与 `TASK-SUITE-MANIFEST.json` 一致。
4. 测试：`kynorbit-lab/tests/test_c001_task_suite.py` 新增 3 项（provenance 指向真实生成器 commit、与 asset/quality 字段一致、复现报告 v2 无标签注入且 18/18）。
5. 文档同步：`TASK-SUITE/README.md`（复现证据改写 + 来源更正说明）、C-001 `README.md`、`HUMAN-ACCEPTANCE-PACKET.md/.html`。
6. 冻结的生成器 `c001_task_suite.py` 本身**未改动**（v0.1 冻结；内容哈希 `cc377887…` 与 `b5c1038` 相同），避免破坏“当前代码复现已提交产物”的一致性。

### 2.3 残留说明

- `C-001-PILOT-RUBRIC` 保持 **REJECTED**，等待用户用 `c001-edit/index.html` + 新复现报告重评（DEC-024）。
- 视觉质量（visual_quality=2）不因本轮修正自动提升；T01/T04/T05 的固定相机/光照/规格重跑与重评属于 P1-B（TR-008-C/D）。

## 3. PR-16-B / PR-16-C / PR-16-D

### 3.1 PR-16-B：状态一致性修正

已修正的过时表述（均为 M4-A 交付后遗留）：

| 文件 | 原过时表述 | 修正 |
|---|---|---|
| `START_HERE.md`（G-001 重要入口段） | “M3-B …；M4/M5 未开始”；“M2 资产创建与运行时未开始” | 补 M4 IN_PROGRESS / M4-A 已交付（2D canvas compositor，非 Three.js/WebGL2）；同步 6f69a92 精修后的 dev 指标 |
| `README.md`（G-001 行） | “M3-B/M4/M5 未开始” 与同句后文 “M4-A 已交付” 自相矛盾 | 改为 “M4 IN_PROGRESS：M4-A … 已交付；M4 后续/M5 未开始” |
| `00-program/ROADMAP.md`（G-001 行） | “M3-B 后续/M4/M5 未开始” | 同上 |
| `04-experiments/G-001-VIDEO-GAME-SCENE/README.md`（状态行、M2-B 结论） | “M4/M5 未开始”、“M3-B/M4/M5 未开始” | 改为 M4 IN_PROGRESS / M4-A 已交付 / M4 后续与 M5 未开始 |
| `04-experiments/G-001-VIDEO-GAME-SCENE/G-001-M1-CLOSEOUT-PLAN.md`（当前状态行） | “M3-B/M4/M5 未开始” | 同上 |

未改动：任何 `WAITING_USER / PARTIAL / REJECTED / BLOCKED_LICENSE` 状态、任何冻结阈值、任何实验指标；`EXECUTION-PROGRESS.json` 的 TR-007 备注为按时间追加的历史日志，最后一条已含 M4-A，保持原样。任务完成度仍为 22/37 DONE（TR-007/TR-008/TR-005 等状态不变）。

### 3.2 PR-16-C：素材来源、许可与 Git 边界

核查方法与结果：

- **权重/模型/原始数据**：分支 diff 中无 `.pt/.pth/.ckpt/.safetensors/.onnx/.bin/.zip` 等；`data/` 仅提交 `README.md`，`data/datasets/`（2.7 GB 本地 ETH3D 数据）被 `.gitignore` 忽略；`review3d/assets/`（约 17 MB 生成资产）忽略。
- **敏感信息**：无 `.env`、密钥、token、凭据文件被提交（`git ls-files` 核查）。
- **二进制体积**：新增/修改二进制均为证据 PNG（最大 `review3d/evidence/04-r001-inside.png` 556 KB；其余 70–414 KB）；G-001 `artifacts/` 共 39 MB、`runtime/` 6.3 MB（36 张 PNG + scene.json），为小尺寸真实视频帧/裁切/抠图，无视频原文件入库（原 mp4 10.4 MB 在 `.gitignore` 的 `*.mp4` 规则下未入库，但 SHA-256 已登记）。
- **新增外部素材来源**：分支内新增的均为项目自有派生（G-001 视频帧/参考图派生物、C-001 程序化输出、R-001/R-003 官方数据结果、schemas/fixtures、浏览器证据截图）；无新下载的第三方图片/模型/贴图入库。
- **权利记录**：`05-datasets/DATASET-REGISTRY.json` 登记 `DS-MGTV-CAT-VIDEO`（`RIGHTS_NOT_INDEPENDENTLY_VERIFIED`；`intended_use` 限定为 G-001 实验与用户授权范围内的专家讨论；参考图 `bg_2k.png` / `cat_2_2k.png` 含 SHA-256 清单）；`DS-ETH3D` 为 `USER_CONFIRMED_NONCOMMERCIAL_EXPERIMENTATION`（CC BY-NC-SA 4.0）；`DS-AISTPP`/`DS-KITTI360` 为 `LEGAL_REVIEW_REQUIRED`；R-003 输出 `ALLOWED_RESEARCH_ONLY`（再分发/商用 BLOCKED）；C-001 输出 `PROJECT_OWNED_PROCEDURAL`。
- **ADR-0014 纹路来源**：观测表面纹理全部来自 build 帧真实像素（M2-B 10/10、M3-A 17/17 审计精确）；猫三视图设定图仅作未见视角/形状参考并标 `reference_sheet_derived`，未用于观测视角纹理。

### 3.3 PR-16-C 保留项（不阻塞合并，但需登记）

1. `LICENSE-DECISION.md` 仍为未决（DEC-003）：仓库无默认开源许可，与“公开发布前先定许可”一致；合并到 master 不会改变这一点。
2. 用户授权公开上传供专家讨论 ≠ 上游内容许可或商业使用许可：`DS-MGTV-CAT-VIDEO` 的 `RIGHTS_NOT_INDEPENDENTLY_VERIFIED` 保持不变；P2 若引入新视频/新序列必须先完成权利审查并登记（见 v0.4 计划 P2 风险）。
3. `artifacts/raw/reference/cat_2_2k.png` 为设定图（用户提供），已登记于 `DS-MGTV-CAT-VIDEO.sha256_manifest`，不单独作为外部数据集登记。
4. 若后续 M3-C 引入 Blender 或新的模型权重，须按 AGENTS.md 记录体量、来源、用途与许可，并新增/更新 `LICENSE-GATES.json`（见 v0.4 计划 P2 风险 R-08）。

### 3.4 PR-16-D：CI、测试与分支保护

- **CI**：远端头提交 `053f3d86…` 的 GitHub Actions `validate`（run `50333796990`）**completed / success**（PR #16 唯一必需工作流；重型 GPU 步骤在 CI 中被 skip，不代表真实 GPU 实验重跑）。
- **本地验证**：`python scripts/validate_program.py` PASS；`python -m unittest discover -s kynorbit-lab/tests` 见提交说明（164 OK → 本轮新增测试后 166 OK, 1 skip）；`git diff --check` 干净。
- **分支保护 / rulesets**：GitHub 匿名 API 返回 401（`Requires authentication`），本机无 GitHub 凭据可用，**无法核实** master 是否启用必需检查/PR 审查/rulesets。列为 P0 出口前用户动作（§5）。
- **PR 体积**：49 commits / 383 files / +57k 行；按用户方案保持单一 Execution Batch，不追溯拆分；合并方式建议 merge commit 或 squash 由用户决定（建议 merge commit 以保留实验历史提交与证据链）。

## 4. 本轮修改文件清单

- 代码/测试：`kynorbit-lab/scripts/c001_reproducibility.py`（重写 v2）、`kynorbit-lab/tests/test_c001_task_suite.py`（+3 tests）
- C-001 证据：`04-experiments/C-001-PROCEDURAL-ENVIRONMENT/TASK-SUITE/pilot-runs/C001-T0{1,4,5}/{run_report.json,assets/*.asset.json,reports/quality-automated.json}`（仅 provenance 字段）、`pilot-runs/reproducibility-check.json`（v2）
- 文档：`START_HERE.md`、`README.md`、`00-program/ROADMAP.md`、`04-experiments/G-001-VIDEO-GAME-SCENE/{README.md,G-001-M1-CLOSEOUT-PLAN.md}`、`04-experiments/C-001-PROCEDURAL-ENVIRONMENT/{README.md,TASK-SUITE/README.md}`、`HUMAN-ACCEPTANCE-PACKET.{md,html}`、`09-dashboard/OPEN-DECISIONS.md`、`00-program/EXECUTION-STRATEGY-v0.4.md`、`00-program/PR-16-REVIEW.md`（本文件）

## 5. P0 出口条件与用户动作

| 出口项 | 状态 |
|---|---|
| PR-16-A 修正 C-001 生成器来源与复现报告 | [x] 本轮完成 |
| PR-16-B 同步 Tracker / Benchmark / G-001 历史状态 | [x] 本轮完成 |
| PR-16-C 素材来源、许可、Git 边界核查 | [x] 通过（4 项保留项已登记） |
| PR-16-D CI 通过 + 本地测试通过 | [x] 本轮验证 |
| 核实 master 必需检查 / 分支保护 / rulesets | [ ] **需要用户**在 GitHub 仓库 Settings → Branches / Rules 确认（或提供凭据） |
| PR #16 转 Ready for review | [ ] **等待用户决定**（DEC-021） |
| 合并 PR #16 进 master | [ ] **等待用户决定**（DEC-021）；本轮不合并 |

## 6. 2026-12-21：三个代码审查 finding 的修复

本节为后续代码修复记录；不改写 §1–§5 对 2026-12-19 审查快照的历史描述。

| Finding | 修复位置 | 修复内容 | 回归测试 | 状态 |
|---|---|---|---|---|
| R3GS-LEAK-001 | `kynorbit-lab/src/kynorbit_lab/r003.py`、`scripts/run_r003_3dgs.py` | 归一化 center/radius 仅由 dev/train 相机计算；训练和 checkpoint selection 阶段只加载 train/validation 图像，held-out 像素和归一化 view matrix 在 checkpoint 冻结后才物化；COLMAP sparse point 仅保留完整 track 全部属于 train image IDs 的点，防止 held-out/validation 观测影响高斯初始化 | `tests/test_r003_train_isolation.py`：held-out/validation 位置扰动不改变归一化、退化相机拒绝、track split 隔离 | CODE FIXED；CI 待验证 |
| DATA-INTEGRITY-001 | `kynorbit-lab/src/kynorbit_lab/datasets.py` | 一旦 Manifest 声明 Integrity Report URI，报告必须存在、可读、位于项目根目录内且 tree 校验通过；缺失、损坏、symlink 越出项目根目录均 fail-closed。未声明报告的历史兼容路径不变 | `tests/test_dataset_manager.py`：缺失报告、无效 JSON、symlink 越界负向测试 | CODE FIXED；CI 待验证 |
| C001-NORMAL-001 | `kynorbit-lab/scripts/c001_task_suite.py` | 修正 unit box z=-1 / z=+1 两面法线；工具版本从 0.1.0 升至 0.1.1 | `tests/test_c001_task_suite.py`：六面法线方向与三角形 winding 点积为正 | CODE FIXED；CI 待验证 |

### 6.1 C-001 历史证据处理

- 2026-12-17 pilot 包及其 `code_commit=b5c1038...` 是历史 v0.1.0 输出，保持不变，不将其重标为由 0.1.1 生成。
- 新生成器修正后，旧的 v2 复现脚本若要求“当前源码等于历史 commit 源码”会错误失败。已升级 `c001_reproducibility.py` 到 schema v3：按历史复现报告中记录的源文件哈希验证原始 commit，并在该 commit 的干净 worktree 重跑；当前修正源码与历史源不同是预期状态。
- 已提交的 `reproducibility-check.json` 仍是 v2 历史结果；新运行脚本会写出 v3 报告。历史 pilot 的视觉验收仍为 REJECTED，未自动改变。
- 旧 pilot GLB 未在本次远端代码编辑中重新生成。新的视觉重评前必须在独立输出目录用 generator 0.1.1 重新生成，并登记新的 commit/hash；不能将旧 GLB 声称为已修复。

### 6.2 验证状态与合并门槛

- 修复通过 GitHub Contents API 提交到 PR #16 分支；本环境未运行本地 Python 测试，改由 GitHub Actions 验证。
- **GitHub Actions：** `Kynorbit Program Validation` run [50781140876](https://github.com/Vin535LFJ/Kynorbit/actions/runs/50781140876) 对代码 HEAD `1d4ad9f` **completed / success**：程序校验、Dashboard 生成一致性、Python compileall、JSON/TOML、**254 tests OK（1 skipped）**、whitespace check、Viewer **8/8 tests**、Viewer build 全部通过；重型 R-001 下载/重建步骤按 workflow 条件 skipped。
- R-003 的真实 GPU 训练、LPIPS/PSNR 重新评估不属于这次 CPU 回归测试；历史 held-out 已消耗，不得复用来调参。
- 合并前还须确认 PR #16 的 review threads 已处理；若 GitHub 分支保护要求额外人工批准，不能绕过。
