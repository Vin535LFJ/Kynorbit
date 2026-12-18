# C-001 Procedural Task Suite v0.1

- **状态：** FROZEN（2026-12-17，BM-010）
- **生成器：** `kynorbit-lab/scripts/c001_task_suite.py`（纯 Python 标准库，确定性 xorshift64* RNG，无外部资产/模型/贴图）
- **任务集清单：** [TASK-SUITE-MANIFEST.json](TASK-SUITE-MANIFEST.json)（5 个任务规格 SHA-256、版本、seed、pilot 标记）
- **视觉 rubric：** [visual-rubric.json](visual-rubric.json)
- **数据集登记：** `DS-C001-PROCEDURAL-TASKS` 尚未登记（按 ADR-0011）。

## 五个任务

| 任务 | 类型 | Seed | 规格 | 首轮 Pilot |
|---|---|---|---|---|
| C001-T01 | 室内房间 | 101 | [tasks/C001-T01.task.json](tasks/C001-T01.task.json) | 是 |
| C001-T02 | 小型街区 | 202 | [tasks/C001-T02.task.json](tasks/C001-T02.task.json) | 否 |
| C001-T03 | 地形与自然 | 303 | [tasks/C001-T03.task.json](tasks/C001-T03.task.json) | 否 |
| C001-T04 | 参数化道具编辑 | 404 | [tasks/C001-T04.task.json](tasks/C001-T04.task.json) | 是 |
| C001-T05 | 组合场景与相机交付 | 505 | [tasks/C001-T05.task.json](tasks/C001-T05.task.json) | 是 |

每个任务规格包含：task_id、version、suite_version、input_brief、可判定 constraints、deterministic seed、parameters、output_format、auto_checks、visual_rubric_uri、allowed_external_assets（空）、timeout_seconds、resource_budget、generator 命令。

## 输出格式

每次运行生成 Kynorbit 兼容的 Scene Package（可被现有 Viewer 加载）：

```
scene.json                     Scene Manifest v1
assets/<asset>.glb             程序化 GLB（命名节点 + 材质）
assets/<asset>.asset.json      Asset Manifest v1
reports/quality-automated.json Quality Report v1（仅自动检查；human_acceptance = PENDING）
task_result.json               参数、对象、相机、灯光、输出哈希
assertions.json                自动断言逐项 PASS/FAIL
run_report.json                运行报告（commit、spec 哈希、输出哈希、SUCCESS/FAILED）
```

## 首轮 Pilot 结果（T01 + T04 + T05）

| 任务 | 自动断言 | 输出 GLB SHA-256（前 16 位） | 状态 |
|---|---|---|---|
| C001-T01 | 9/9 PASSED | 见 `pilot-runs/C001-T01/run_report.json` | SUCCESS |
| C001-T04 | 14/14 PASSED | 见 `pilot-runs/C001-T04/run_report.json` | SUCCESS |
| C001-T05 | 13/13 PASSED | 见 `pilot-runs/C001-T05/run_report.json` | SUCCESS |

复现命令：

```bash
python kynorbit-lab/scripts/c001_task_suite.py --pilot
python kynorbit-lab/scripts/c001_task_suite.py --task T02 --out-root <dir-outside-git>
python kynorbit-lab/scripts/c001_task_suite.py --task T03 --out-root <dir-outside-git>
```

T02（8/8）与 T03（7/7）已在临时目录验证通过，输出未提交（首轮 pilot 仅 T01/T04/T05）。

### 首轮 Pilot 人工视觉 Rubric 结果（2026-12-18，`C-001-PILOT-RUBRIC` = **REJECTED**）

用户通过人工验收包给出评分（`09-dashboard/HUMAN-ACCEPTANCE.json#C-001-PILOT-RUBRIC`、`visual-rubric.json#human_acceptance_record`）：

| 任务 | instruction_following | visual_quality | editability | reproducibility | 记录结论 |
|---|---:|---:|---:|---:|---|
| C001-T01 | 2 | 2 | 0 | 1 | **REJECTED** |
| C001-T04 | 2 | 2 | 0 | 1 | **REJECTED** |
| C001-T05 | 2 | 2 | 0 | 1 | **REJECTED** |

- 通过条件是四个维度均 ≥2；`editability=0`、`reproducibility=1` 低于门槛，因此首轮 pilot 记录为 **REJECTED（未通过）**（用户摘要里总体单选曾为 ACCEPTED，经用户澄清按 REJECTED 记录）。
- 返工方向（TR-008）：让“对象可独立选中/编辑”可被直接验证（例如提供可交互查看与逐对象编辑证据，0 → ≥2）；补齐可复现性证据（同 spec + seed 重跑逐字节对比与哈希记录，1 → ≥2）；重跑 T01/T04/T05 pilot 并重新提交 rubric 评审。
- **C-001 正式实验保持未启动**；`DS-C001-PROCEDURAL-TASKS` 仍不登记。

### 返工证据（2026-12-18，针对 `editability=0` / `reproducibility=1`）

1. **可编辑性 · 交互验证页 `c001-edit/index.html`**（也可从统一控制台 `http://127.0.0.1:8140/console/index.html#/c001edit` 打开）：
   - 加载 T01/T04/T05 冻结 GLB，列出全部独立对象（T01/T04 13 个、T05 16 个；**GLB 节点名 = `object_id`**，类别来自 `task_result.json`）。
   - 点选单个对象（画布点击或右侧列表）→ 仅修改它：位置 X/Y/Z、绕 Y 旋转、缩放倍率、颜色；提供“室内视角 / 外观视角”。
   - 点“导出编辑状态 JSON”得到 `{task_id, edited_ids, objects:{object_id:{position, rotation_y_deg, scale, color}}}`；点“重新加载并应用（校验身份）”会从磁盘重新加载 GLB、应用状态并逐项校验：重载后所有 `object_id` 仍存在、被编辑对象的位置/旋转/缩放/颜色与导出状态一致、未编辑对象保持原始值、T04 只有 `table` 被修改。
   - 证据：`node c001-edit/check.mjs`（本机 Chrome headless，经 `console/server.mjs` 静态服务）**12/12 断言通过、0 console/page/request 错误**；截图与结果在 `c001-edit/evidence/`（`01-t01-table-selected.png`、`02-t01-table-edited.png`、`03-t01-reload-verified.png`、`04-t04-verify.png`、`05-t05-verify.png`、`check-result.json`）。修改只发生在浏览器内存，不写仓库。
2. **可复现性 · 逐字节重跑校验 `kynorbit-lab/scripts/c001_reproducibility.py`**：
   - 对 T01/T04/T05 各自用冻结任务规格 + seed + 记录的 `code_commit` 重新生成**两次**到全新临时目录（`c001_task_suite.run_task`，含 `deterministic_rerun` 断言），与已提交 pilot 包逐文件比对 SHA-256。
   - 结果（`pilot-runs/reproducibility-check.json`）：3 任务 × 6 文件（`scene.json`、`assets/*.asset.json`、GLB、`reports/quality-automated.json`、`task_result.json`、`assertions.json`；`run_report.json` 因含 `generated_at` 排除）= **18/18 字节一致**，且 `asset_glb_sha256` / `scene_manifest_sha256` 与 `run_report.json` 记录一致。
   - 重跑命令：`python kynorbit-lab/scripts/c001_reproducibility.py`（纯标准库，退出码 0 表示全部一致）。
3. **重评方式**：用户用交互页自行点选/编辑/重载验证后，按原四项 rubric 重新给分；在用户重新给出结论前 `C-001-PILOT-RUBRIC` 保持 `REJECTED`，本页不自行改状态。

## Viewer 加载验证（2026-12-17）

- GLB 生成器已修正为每节点按材质索引引用独立 mesh primitive（此前所有节点共用 material 0），资产 `representation_type` 改为 `mesh`，与 `native_format: glb` 一致；pilot 输出已用当前 commit 重新生成并更新哈希。
- 三个 pilot 包（C001-T01/T04/T05）通过本地 Viewer 实际加载：`status=ready`、0 console error、网格顶点/三角数可读、1 份 Quality Report、orbit/zoom/pan 可用（T01 156 tris，冷加载 ~133 ms，60 FPS）。
- 证据：`viewer/evidence/c001/c001-T0{1,4,5}-viewer.{png,state.json}`；截图脚本 `viewer/scripts/screenshot-package.mjs --package-root <pkg> --label <name> --out-dir viewer/evidence/c001`。
- 仍为技术加载验证，不是视觉验收；视觉 rubric 结果见上节（2026-12-18：**REJECTED**，`visual-rubric.json#human_acceptance = REJECTED`）。

## 限制

- 自动断言只检查可判定约束与确定性；**不构成视觉验收**。首轮 pilot 的人工视觉 rubric 已由用户给出：**REJECTED**（2026-12-18，`editability=0`、`reproducibility=1` 低于门槛），返工后再评审。
- GLB 为盒体节点组成的程序化示意几何，用于约束/确定性/加载链路验证，不是写实场景。
- 未使用任何外部模型、贴图、HDRI 或 AI 生成资产。
