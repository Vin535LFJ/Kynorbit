# C-001 — 自然语言到程序化环境

## 目标

评估 AI Agent 是否能从简短但明确的视觉 brief 创造一个有结构、可交互、可控制和可复现的 3D 环境。

## 启动前置条件：C-001 Procedural Task Suite

正式启动 C-001 实验前，必须先建立并冻结 **C-001 Procedural Task Suite**（设计见 [Benchmark Suite 规划 v0.1 §2.5](../BENCHMARK-SUITE-PLAN-v0.1.md)）：

- 任务集保留 5 个任务：T01 室内房间、T02 小型街区、T03 地形与自然、T04 参数化道具编辑、T05 组合场景与相机交付。
- 正式启动前必须具备：任务规格（输入 brief、可判定约束、随机种子、输出格式、超时/资源预算）、自动检查与通过条件、视觉 rubric、任务集版本与文件哈希。
- 首轮选择 2–3 个 Pilot 任务验证自动检查与人工 rubric，再扩展到其余任务。
- 本轮不创建 `DS-C001-PROCEDURAL-TASKS` 的 Dataset Registry 条目；待任务集规格确定并进入正式实验准备阶段后再登记。
- 当前状态：Task Suite v0.1 已建立并冻结（2026-12-17，`TASK-SUITE/`）；首轮 Pilot T01/T04/T05 已生成并通过自动断言；**人工视觉 rubric 2026-12-18 记录为 REJECTED（未通过）**：T01/T04/T05 均为 instruction_following=2、visual_quality=2、editability=0、reproducibility=1（后两项低于 ≥2 门槛）；需按低分项返工并重跑 pilot 再评审；C-001 正式实验与 `DS-C001-PROCEDURAL-TASKS` 登记保持未启动。详见 `TASK-SUITE/README.md` 与 `09-dashboard/HUMAN-ACCEPTANCE.json#C-001-PILOT-RUBRIC`。**返工证据（2026-12-18）**：交互式编辑验证页 `c001-edit/index.html`（点选/只改单个对象/导出状态/重载校验身份，浏览器断言 12/12 通过，截图 `c001-edit/evidence/`）与逐字节重跑校验 `kynorbit-lab/scripts/c001_reproducibility.py`（v2，2026-12-19：在记录的生成器 commit `b5c1038` 的两个全新干净 worktree 中无标签重跑，18/18 文件与已提交 pilot 包字节一致；同时更正了首轮 pilot 误记的 `code_commit` 来源 d76ef24 → b5c1038，见 `TASK-SUITE/README.md` 与 `TASK-SUITE/pilot-runs/reproducibility-check.json`）；等待用户重评，状态保持 REJECTED。**TR-008-B 可编辑性复核（2026-12-20）**：对象身份审计（`c001_editability_audit.py` → `pilot-runs/editability-audit.json`，T01/T04/T05 的 GLB 节点名与 `task_result.json` `object_id` 完全一致，13/13/16 个对象，T04 仅 `table` 被改，3/3 PASS）与 `c001-edit/check.mjs` 复跑 12/12 通过，详见 `TASK-SUITE/EDITABILITY-EVIDENCE.md`。**TR-008-C 固定相机/光照渲染（2026-12-20）**：`c001-render/index.html` + `c001-render/render.mjs` 从冻结 pilot GLB 真实渲染 T01/T04/T05 × `camera_main`/`overview` 共 6 张截图与 `pilot-runs/renders/render-meta.json`（0 console/page 错误，复跑逐字节一致），详见 [TASK-SUITE/VISUAL-RENDER-EVIDENCE.md](TASK-SUITE/VISUAL-RENDER-EVIDENCE.md)；`C-001-PILOT-RUBRIC` 仍为 REJECTED，待用户按 DEC-024 重评。

## 最小范围

选择一个小型街区，而不是整座城市。至少包含道路、若干不同建筑类型、窗/立面构件、路面材质、局部光源、环境光、相机和一个可控变化参数。

## 资产规则

验收场景中的主要几何与材质由代码/程序生成。允许使用成熟渲染框架和通用库。若使用外部模型、贴图、HDRI、字体或音效，必须单独登记，且不能用于“无外部场景资产”验收变体。

## AI 迭代流程

Brief → 计划 → 代码 → 真实运行 → GPU 渲染截图 → 视觉评审 → 问题分类 → 修改 → 回归渲染。至少保存每轮截图、配置、Commit 和评语。
