# C-001 可编辑性证据复核（TR-008-B，2026-12-20）

- **状态归属**：`C-001-PILOT-RUBRIC` 保持 **REJECTED**（2026-12-18 用户决定）；`TR-008` 保持 `PARTIAL`。本页只补充可编辑性的自动化与交互证据，不改变任何验收状态，也不代表视觉质量通过。
- **目标**：让“对象可独立选中 / 只改选中对象 / 保存重载后身份保持”可被直接核查，并证明交互页列出的对象 ID 与冻结 Scene Package / `task_result.json` 的对象身份逐一对齐。

## 1. 对象身份审计（stdlib，自动）

- 脚本：`kynorbit-lab/scripts/c001_editability_audit.py`
- 证据：`pilot-runs/editability-audit.json`（`project_id = KYN-LAB`、`experiment_id = C-001`；`tool.code_commit = 7d79cfa…` 为新增本审计脚本的提交，`tool.pilot_package_code_commit = b5c1038…` 为 C-001 生成器/冻结 pilot 包记录的代码提交；确定性输出，无时间戳）
- 命令：`python kynorbit-lab/scripts/c001_editability_audit.py`（退出码 0 表示 3 任务全部通过）
- 审计内容（对 T01 / T04 / T05 逐任务）：
  - 解析 GLB JSON chunk，比较 **GLB 节点名** 与 `task_result.json` 的 `object_id` 集合：必须完全相等、无缺失、无多余、无重复；
  - 逐对象核对 `category` 与 `translation/scale`（= `task_result` 的 `center`/`size`，容差 1e-6）；
  - 核对 Scene / Asset / Quality Manifest 的 `scene_id`、`asset_id`、URI、GLB 字节数与 SHA-256、`scene.json` 哈希、`source_dataset_id`/`source_run_id`、provenance `code_commit` 与 `run_report.json` 一致；
  - 对 T04 额外核对 `edit` 元数据：只有 `table` 被修改，且 `table` 的新尺寸 `[1.8, 0.76, 0.8]` 与新颜色 `[0.35, 0.22, 0.12]` 生效（`before_objects` vs `objects` 其余 12 个对象完全相同）。

| 任务 | GLB 节点数 = object_id 数 | 类别分布 | 编辑目标检查 | 结果 |
|---|---:|---|---|---|
| C001-T01 | 13 | structure 5 / door 1 / window 2 / furniture 5 | — | PASS |
| C001-T04 | 13 | structure 5 / door 1 / window 2 / furniture 5 | 仅 `table` 变化；新尺寸/颜色生效 | PASS |
| C001-T05 | 16 | structure 5 / door 1 / window 2 / furniture 5 / prop 3 | — | PASS |

- 负向测试（`kynorbit-lab/tests/test_c001_editability_audit.py`，12 项）：重命名 GLB 节点（`table`→`table_renamed`）与重复节点名（`sofa`→`table`）都会被审计判失败并指出 missing/extra/duplicate；GLB 解析拒绝非 GLB/截断文件；报告可确定性重生成且与已提交 JSON 完全一致。

## 2. 交互编辑验证（浏览器，真实重跑）

- 命令（在仓库根目录）：`node c001-edit/check.mjs`（本机 Chrome headless，经 `console/server.mjs` 本地静态服务；需要 `viewer/node_modules/playwright-core`）
- 结果（2026-12-20 复跑，`c001-edit/evidence/check-result.json`）：**12/12 断言通过、0 console/page/request 错误**。
- 覆盖：T01 13 个对象 / T05 16 个对象加载；点选 `table` → 导出 `edited_ids = ["table"]`、颜色与 1.5× 缩放；未编辑对象保持原值；从磁盘重新加载 GLB 并应用状态后逐项校验 `object_id` 仍存在、被编辑对象状态一致；T04 仅 `table` 被改。
- 截图：`c001-edit/evidence/01-t01-table-selected.png`、`02-t01-table-edited.png`、`03-t01-reload-verified.png`、`04-t04-verify.png`、`05-t05-verify.png`。

## 3. 这证明了什么 / 没证明什么

- **证明**：三个 pilot 包的 GLB 对象身份与 `task_result.json`/Manifest 严格一致；编辑页可对单个对象做 Transform/颜色修改，导出状态、重新加载后对象身份与修改保持，未编辑对象不变。
- **未证明**：视觉质量（instruction_following / visual_quality 仍需用户按 rubric 打分）；T02/T03 未纳入；编辑仅发生在浏览器内存，不改仓库文件。
- **用户重评（DEC-024）**：打开 `c001-edit/index.html`（或控制台 `#/c001edit`）点选/编辑/重载，并对照本页审计结果与 `pilot-runs/reproducibility-check.json` v2（TR-008-A，干净 worktree 无标签重跑 18/18 字节一致），按原四项 rubric 给 T01/T04/T05 重新打分；在你给出新结论前 `C-001-PILOT-RUBRIC` 保持 `REJECTED`。
