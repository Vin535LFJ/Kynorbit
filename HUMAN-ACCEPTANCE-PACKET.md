# Kynorbit 人工验收包（HUMAN ACCEPTANCE PACKET）

- **网页版（推荐）：** [HUMAN-ACCEPTANCE-PACKET.html](HUMAN-ACCEPTANCE-PACKET.html) — 可切换查看 R-001 对比图、逐项说明参数与验收标准、在线打分并生成决定摘要
- **日期：** 2026-12-17（表单版）；2026-12-18 已收到并记录决定
- **适用：** 当前执行批次 `execution/unified-kf-bm-tr-pd-v0.3`
- **状态来源：** [09-dashboard/HUMAN-ACCEPTANCE.json](09-dashboard/HUMAN-ACCEPTANCE.json)（由 `scripts/generate_dashboard.py` 同步到 [PROJECT-OVERVIEW.md](09-dashboard/PROJECT-OVERVIEW.md)）
- **原则：** 人工验收状态由用户决定；自动测试、CI、AI 目视判断都不能代替用户验收。用户给出决定后，由维护者更新 `HUMAN-ACCEPTANCE.json` 并重新生成看板，不在文档里直接改写状态。

> **2026-12-18 已记录决定**（来源：网页版“决定摘要”，生成于 2026-12-18T10:51:19Z；落库 `09-dashboard/HUMAN-ACCEPTANCE.json`）：
> - `R-001-VISUAL` = **PARTIAL**（`known_pose` = PARTIAL，`independent_sfm` = PARTIAL）
> - `R-001-MESH-GATE` = **PARTIAL**（Mesh 仅作为展示资产带保留地接受，未定义定量门槛）
> - `ADR-0012` = **ACCEPTED**
> - `G-001-RUBRIC` = **ACCEPTED**（5 项 M1 收口确认全部同意 → G-001 M1 COMPLETE、M2 READY；最终 M5 视觉验收仍 PENDING）
> - `C-001-PILOT-RUBRIC` = **REJECTED**（T01/T04/T05 均为 instruction_following=2、visual_quality=2、editability=0、reproducibility=1；后两项低于 ≥2 门槛。摘要里总体单选为 ACCEPTED，经用户澄清按 REJECTED 记录；需返工 editability / reproducibility 后重评）
> - 权利三项（AIST++ / KITTI-360 / G-001 内容权利）保持 `BLOCKED_LICENSE`。
>
> **2026-12-18 追加决定（用户指示：“待决定的都采纳你的推荐，另外，我的要求就是模型的纹路一定要跟真实一致”）**：
> - `G-001-M2A-GATE` = **ACCEPTED**（DEC-018：M2-A 以静态背景阈值 + 视觉检查验收；full_frame PSNR 阈值判定移到 M3 加入动态主体与阴影后；held-out 已消耗、不重评）
> - `G-001-DYNAMIC-THRESHOLDS` = **ACCEPTED**（DEC-019：冻结 dynamic_subject 阈值 PSNR ≥13.0 dB / SSIM ≥0.399 / LPIPS ≤0.305）
> - `G-001-TEXTURE-REALISM` = **HARD_REQUIREMENT**（ADR-0014：模型纹路必须与真实参考一致；观测表面必须使用真实参考像素，禁止程序化/风格化/生成式替换；未观测区域只能标 inferred；纹理保真审计 + M5 人工检查）

> **2026-12-19 下一阶段路线图（v0.4）与待决事项**（详见 [00-program/EXECUTION-STRATEGY-v0.4.md](00-program/EXECUTION-STRATEGY-v0.4.md)、[00-program/PR-16-REVIEW.md](00-program/PR-16-REVIEW.md)）：
> - 战略转段：从工程基础设施建设转向核心三维能力验证；P0 收口 → P1 TR-005 多相机多场景 + C-001 Pilot Recovery → P2 G-001 M3-C 3D 动态角色 + M3-D 自动驱动 → P3 M4-B 3D 可编辑 Runtime → P4 M5 六维验收 → P5 有条件扩展。
> - P0 审查已完成：PR-16-A 更正 C-001 pilot provenance（`code_commit` = 真实生成器 commit `b5c1038`，复现脚本 v2 在干净 worktree 无标签重跑 18/18 字节一致）；PR-16-B 清理 5 处过时状态；PR-16-C 许可/Git 边界通过（4 项保留项）；PR-16-D CI success，master 分支保护需认证 API 未核实。
> - 待你决定：**DEC-021** PR #16 转 Ready/合并方式/分支保护确认；**DEC-022** G-001 M3-C 路线（Blender 离线构建 + GLB/glTF + 浏览器运行时）；**DEC-023** 新独立验证数据（原 8 帧 held-out 已消耗）；**DEC-024** C-001 T01/T04/T05 重评。

## 0. 验收清单与回复方式

| 验收项 | HUMAN-ACCEPTANCE ID | 当前状态（2026-12-18） | 需要你给出 |
|---|---|---|---|
| R-001 视觉与 Mesh 质量门槛 | `R-001-VISUAL`、`R-001-MESH-GATE` | **PARTIAL** / **PARTIAL** | 点云视觉 PASS / PARTIAL / FAIL；Mesh 质量门槛 PASS / PARTIAL / FAIL（或定义独立门槛） |
| C-001 首轮 Pilot 视觉 Rubric | `C-001-PILOT-RUBRIC` | **REJECTED** | T01 / T04 / T05 各维度 0–4 分与总体结论 |
| ADR-0012 契约评审 | `ADR-0012` | **ACCEPTED** | ACCEPTED 或 REQUEST_CHANGES（附修改点） |
| G-001 测试集与 M1 收口确认 | `G-001-RUBRIC` | **ACCEPTED**（5 项确认；M1 COMPLETE） | 确认/否决下列 M1 收口假设（见 §4） |
| G-001 M2-A 验收门槛 | `G-001-M2A-GATE` | **ACCEPTED**（DEC-018） | 已采纳：静态背景阈值 + 视觉检查验收；full_frame PSNR 判定移至 M3 |
| G-001 动态主体阈值冻结 | `G-001-DYNAMIC-THRESHOLDS` | **ACCEPTED**（DEC-019） | 已采纳：PSNR ≥13.0 / SSIM ≥0.399 / LPIPS ≤0.305 已冻结 |
| G-001 纹路真实性要求 | `G-001-TEXTURE-REALISM` | **HARD_REQUIREMENT**（ADR-0014） | 已记录：观测表面必须使用真实参考像素；纹理保真审计 + M5 人工检查 |
| AIST++ / KITTI-360 / G-001 内容权利 | `AISTPP-RIGHTS`、`KITTI360-RIGHTS`、`G-001-CONTENT-RIGHTS` | BLOCKED_LICENSE | 权利核验完成前保持阻塞，本轮不需决定 |

回复示例（直接按行填写即可）：`R-001 点云: PASS；R-001 Mesh: PARTIAL；C-001 T01: [4,3,3,4] ...；ADR-0012: ACCEPTED`。

---

## 1. R-001 — Known-Pose 与 Independent SfM-Dense 预览（点云与 Mesh 分开验收）

**背景：** ETH3D `delivery_area` 44 图；Known-Pose Dense 与 Independent SfM-Dense 各自 1200 px / 2400 px 共四组独立运行，均完成官方 fused 点云评价（官方 evaluator 只评价 fused 点云，不评价 Poisson Mesh）。详见 [TR-001-FINAL-CLOSURE.md](04-experiments/R-001-ETH3D/TR-001-FINAL-CLOSURE.md) 与 [G0-CLOSEOUT-REPORT.md](04-experiments/R-001-ETH3D/G0-CLOSEOUT-REPORT.md)。

### 1.0 3D 交互查看（解决“单张图看不到遮挡和内部”）

单张渲染图只有一个角度。新增 [review3d/](review3d/README.md) 3D 交互评审页：浏览器里用鼠标旋转 / 缩放 / 平移，同时开关灰色激光真值、彩色重建点云（Independent 1200）、金色 Poisson Mesh，可切到“进到建筑里”视角，并可查看 C-001 T01/T04/T05 的真实 3D 场景包。

- 打开方式（本机）：`cd viewer && npm ci`（若未装依赖）→ 按 [review3d/README.md](review3d/README.md) 用 `kynorbit-lab/scripts/prepare_review3d.py` 生成 `review3d/assets/`（约 17 MB，gitignore）→ `node review3d/serve.mjs` → 打开 `http://127.0.0.1:8137/review3d/index.html`。
- 不打开服务时直接看真实浏览器截图：[GT + 重建点云](review3d/evidence/01-r001-gt-fused.png) · [仅 Poisson Mesh](review3d/evidence/02-r001-mesh-only.png) · [仅激光真值](review3d/evidence/03-r001-gt-only.png) · [进到建筑里](review3d/evidence/04-r001-inside.png) · [C-001 T01](review3d/evidence/05-c001-T01.png) · [T04](review3d/evidence/05-c001-T04.png) · [T05](review3d/evidence/05-c001-T05.png)；校验记录 [check-result.json](review3d/evidence/check-result.json)（0 错误）。
- 限制：显示副本经过降采样（GT 24.9M → 233,195 点，体素 8.54 cm；fused 930,779 → 415,878 点，体素 3.80 cm；Mesh 3,330,103 → 200,000 面；源 SHA-256 见 [review3d/stats.json](review3d/stats.json)），只用于观察结构 / 遮挡 / 空洞，不用于测量，不替代下方官方指标；页面只含 Independent 1200 一组。

### 1.1 四组预览直达链接

**A. Known-Pose Dense 1200 px**（目录 [previews-1200](04-experiments/R-001-ETH3D/artifacts/previews-1200)）
- 点云： [perspective_overview](04-experiments/R-001-ETH3D/artifacts/previews-1200/fused_perspective_overview.png) · [top](04-experiments/R-001-ETH3D/artifacts/previews-1200/fused_top.png) · [front](04-experiments/R-001-ETH3D/artifacts/previews-1200/fused_front.png) · [detail](04-experiments/R-001-ETH3D/artifacts/previews-1200/fused_detail.png)
- Mesh： [perspective_overview](04-experiments/R-001-ETH3D/artifacts/previews-1200/mesh_perspective_overview.png) · [top](04-experiments/R-001-ETH3D/artifacts/previews-1200/mesh_top.png) · [front](04-experiments/R-001-ETH3D/artifacts/previews-1200/mesh_front.png) · [detail](04-experiments/R-001-ETH3D/artifacts/previews-1200/mesh_detail.png)
- 与 GT 同机位对照： [perspective_overview](04-experiments/R-001-ETH3D/artifacts/previews-1200/verify/compare_perspective_overview.jpg) · [top](04-experiments/R-001-ETH3D/artifacts/previews-1200/verify/compare_top.jpg)

**B. Known-Pose Dense 2400 px**（目录 [previews-2400](04-experiments/R-001-ETH3D/artifacts/previews-2400)）
- 点云： [perspective_overview](04-experiments/R-001-ETH3D/artifacts/previews-2400/hi_fused_clean_perspective_overview.png) · [top](04-experiments/R-001-ETH3D/artifacts/previews-2400/hi_fused_clean_top.png) · [front](04-experiments/R-001-ETH3D/artifacts/previews-2400/hi_fused_clean_front.png) · [detail](04-experiments/R-001-ETH3D/artifacts/previews-2400/hi_fused_clean_detail.png)
- Mesh： [perspective_overview](04-experiments/R-001-ETH3D/artifacts/previews-2400/hi_mesh_perspective_overview.png) · [top](04-experiments/R-001-ETH3D/artifacts/previews-2400/hi_mesh_top.png) · [front](04-experiments/R-001-ETH3D/artifacts/previews-2400/hi_mesh_front.png) · [detail](04-experiments/R-001-ETH3D/artifacts/previews-2400/hi_mesh_detail.png)
- 与 GT 同机位对照： [perspective_overview](04-experiments/R-001-ETH3D/artifacts/previews-2400/compare_hi_perspective_overview.jpg) · [top](04-experiments/R-001-ETH3D/artifacts/previews-2400/compare_hi_top.jpg) · [front](04-experiments/R-001-ETH3D/artifacts/previews-2400/compare_hi_front.jpg) · [detail](04-experiments/R-001-ETH3D/artifacts/previews-2400/compare_hi_detail.jpg)

**C. Independent SfM-Dense 1200 px**（目录 [previews-indep-1200](04-experiments/R-001-ETH3D/artifacts/previews-indep-1200)）
- 点云： [perspective_overview](04-experiments/R-001-ETH3D/artifacts/previews-indep-1200/indep_fused_clean_perspective_overview.png) · [top](04-experiments/R-001-ETH3D/artifacts/previews-indep-1200/indep_fused_clean_top.png) · [front](04-experiments/R-001-ETH3D/artifacts/previews-indep-1200/indep_fused_clean_front.png) · [detail](04-experiments/R-001-ETH3D/artifacts/previews-indep-1200/indep_fused_clean_detail.png)
- Mesh： [perspective_overview](04-experiments/R-001-ETH3D/artifacts/previews-indep-1200/indep_mesh_perspective_overview.png) · [top](04-experiments/R-001-ETH3D/artifacts/previews-indep-1200/indep_mesh_top.png) · [front](04-experiments/R-001-ETH3D/artifacts/previews-indep-1200/indep_mesh_front.png) · [detail](04-experiments/R-001-ETH3D/artifacts/previews-indep-1200/indep_mesh_detail.png)
- 与 GT 同机位对照： [perspective_overview](04-experiments/R-001-ETH3D/artifacts/previews-indep-1200/compare_indep_1200_perspective_overview.jpg) · [top](04-experiments/R-001-ETH3D/artifacts/previews-indep-1200/compare_indep_1200_top.jpg)

**D. Independent SfM-Dense 2400 px**（目录 [previews-indep-2400](04-experiments/R-001-ETH3D/artifacts/previews-indep-2400)）
- 点云： [perspective_overview](04-experiments/R-001-ETH3D/artifacts/previews-indep-2400/indep_hi_fused_clean_perspective_overview.png) · [top](04-experiments/R-001-ETH3D/artifacts/previews-indep-2400/indep_hi_fused_clean_top.png) · [front](04-experiments/R-001-ETH3D/artifacts/previews-indep-2400/indep_hi_fused_clean_front.png) · [detail](04-experiments/R-001-ETH3D/artifacts/previews-indep-2400/indep_hi_fused_clean_detail.png)
- Mesh： [perspective_overview](04-experiments/R-001-ETH3D/artifacts/previews-indep-2400/indep_hi_mesh_perspective_overview.png) · [top](04-experiments/R-001-ETH3D/artifacts/previews-indep-2400/indep_hi_mesh_top.png) · [front](04-experiments/R-001-ETH3D/artifacts/previews-indep-2400/indep_hi_mesh_front.png) · [detail](04-experiments/R-001-ETH3D/artifacts/previews-indep-2400/indep_hi_mesh_detail.png)
- 与 GT 同机位对照： [perspective_overview](04-experiments/R-001-ETH3D/artifacts/previews-indep-2400/compare_indep_2400_perspective_overview.jpg) · [top](04-experiments/R-001-ETH3D/artifacts/previews-indep-2400/compare_indep_2400_top.jpg)

### 1.2 官方 fused 点云指标（供对照，不替代视觉验收）

| 运行 | F1@0.01 m | F1@0.05 m | F1@0.2 m | 结果文件 |
|---|---:|---:|---:|---|
| Known-Pose 1200 | 0.239 | 0.751 | 0.916 | [evaluation-1200/results.json](04-experiments/R-001-ETH3D/artifacts/evaluation-1200/results.json) |
| Known-Pose 2400 | 0.459 | 0.821 | 0.936 | [evaluation-2400/results.json](04-experiments/R-001-ETH3D/artifacts/evaluation-2400/results.json) |
| Independent 1200 | 0.242 | 0.754 | 0.916 | [independent-dense-1200/evaluation/results.json](04-experiments/R-001-ETH3D/artifacts/independent-dense-1200/evaluation/results.json) |
| Independent 2400 | 0.451 | 0.825 | 0.938 | [independent-dense-2400/evaluation/results.json](04-experiments/R-001-ETH3D/artifacts/independent-dense-2400/evaluation/results.json) |

Mesh 质量报告（17 项拓扑/连通性/边界/面积诊断，**无点云 F1**）：本机 `D:/KynorbitScenes/r001-delivery-area-independent-2400-v2/reports/quality-mesh.json`（不入 Git）；诊断结论见 [G0-CLOSEOUT-REPORT.md](04-experiments/R-001-ETH3D/G0-CLOSEOUT-REPORT.md) §9.3（Poisson Mesh 非水密、有孔洞与边缘外扩）。

### 1.3 请你给出的决定

1. **`R-001-VISUAL`**：看完 A–D 四组点云与 GT 对照后，给 Known-Pose 与 Independent 分别判 **PASS / PARTIAL / FAIL**。
2. **`R-001-MESH-GATE`**：Poisson Mesh 的独立质量门槛目前未定义（官方 evaluator 不评价 Mesh）。请判 **PASS / PARTIAL / FAIL**，或给出 Mesh 门槛（例如水密性/连通性/边界环要求）。
3. 可选：用浏览器打开真实 Scene Package（本机 `D:/KynorbitScenes/r001-delivery-area-independent-2400-v2`，通过 `viewer/` 本地服务）。

---

## 2. C-001 — 首轮 Pilot（T01 / T04 / T05）视觉 Rubric

**背景：** [C-001 Procedural Task Suite v0.1](04-experiments/C-001-PROCEDURAL-ENVIRONMENT/TASK-SUITE/README.md)：T01 创建室内房间 → T04 编辑道具 → T05 组合场景 + 相机。三个 pilot 自动断言全部通过（9/9、14/14、13/13），并通过 Viewer 加载验证（`status=ready`、0 console error、1 份 Quality Report）。自动断言不构成视觉验收。

### 2.1 预览直达链接

| 任务 | 内容 | Viewer 截图 | 状态/哈希记录 | 自动断言 |
|---|---|---|---|---|
| C001-T01 | 创建室内房间（156 tris） | [c001-T01-viewer.png](viewer/evidence/c001/c001-T01-viewer.png) | [state.json](viewer/evidence/c001/c001-T01-viewer-state.json) | [run_report.json](04-experiments/C-001-PROCEDURAL-ENVIRONMENT/TASK-SUITE/pilot-runs/C001-T01/run_report.json) |
| C001-T04 | 编辑道具（156 tris） | [c001-T04-viewer.png](viewer/evidence/c001/c001-T04-viewer.png) | [state.json](viewer/evidence/c001/c001-T04-viewer-state.json) | [run_report.json](04-experiments/C-001-PROCEDURAL-ENVIRONMENT/TASK-SUITE/pilot-runs/C001-T04/run_report.json) |
| C001-T05 | 组合场景 + 相机（192 tris） | [c001-T05-viewer.png](viewer/evidence/c001/c001-T05-viewer.png) | [state.json](viewer/evidence/c001/c001-T05-viewer-state.json) | [run_report.json](04-experiments/C-001-PROCEDURAL-ENVIRONMENT/TASK-SUITE/pilot-runs/C001-T05/run_report.json) |

说明：GLB 为盒体节点组成的程序化示意几何，用于约束/确定性/加载链路验证，不是写实场景；未使用外部模型、贴图、HDRI 或 AI 生成资产。Viewer 默认相机从房间外俯视，墙体遮挡部分室内对象；T01/T04/T05 的参数差异见俯视平面示意图：[T01 平面](viewer/evidence/c001/c001-t01-plan.svg)、[T04 平面](viewer/evidence/c001/c001-t04-plan.svg)、[T05 平面](viewer/evidence/c001/c001-t05-plan.svg)（由 `task_result.json` 绘制，脚本 `kynorbit-lab/scripts/c001_plan_svg.py`）。可自行重放截图：`node viewer/scripts/screenshot-package.mjs --package-root 04-experiments/C-001-PROCEDURAL-ENVIRONMENT/TASK-SUITE/pilot-runs/C001-T01 --label c001-T01-viewer --out-dir viewer/evidence/c001`。

### 2.2 四项视觉 Rubric（来源 [visual-rubric.json](04-experiments/C-001-PROCEDURAL-ENVIRONMENT/TASK-SUITE/visual-rubric.json)）

**评分标准（每项 0–4 分）：** `0 = absent/broken`，`1 = major problems`，`2 = acceptable with issues`，`3 = good`，`4 = excellent`。**通过条件：四个维度均 ≥ 2，且由用户记录 `human_acceptance`；自动检查永不单独判 PASS。**

| 维度 | 名称 | 判据 |
|---|---|---|
| `instruction_following` | 指令与约束遵循 | 所有可判定约束（尺寸、数量、布局、材质、相机）在视觉上被满足 |
| `visual_quality` | 视觉质量 | 构图、光照、材质对比、无明显瑕疵 |
| `editability` | 可编辑性 | 对象相互独立、可选可编辑；重新加载后身份保持 |
| `reproducibility` | 可复现性 | 相同 spec 与 seed 复现完全一致输出；哈希已记录 |

### 2.4 返工证据（2026-12-18，针对 editability=0 / reproducibility=1）

- **可编辑性**：[c001-edit/index.html](c001-edit/index.html)（也可从控制台 `#/c001edit` 打开）——T01/T04 13 个、T05 16 个独立对象（GLB 节点名 = object_id）；点选单个对象后只改它的位置/旋转/缩放/颜色，导出编辑状态 JSON，再“重新加载并应用（校验身份）”验证 object_id 与修改保持、未编辑对象不变、T04 只有 table 改变。本机 Chrome headless 断言 12/12 通过、0 错误；截图：[选中](c001-edit/evidence/01-t01-table-selected.png)、[只改 table](c001-edit/evidence/02-t01-table-edited.png)、[重载校验通过](c001-edit/evidence/03-t01-reload-verified.png)、[T04 仅 table](c001-edit/evidence/04-t04-verify.png)、[T05 道具](c001-edit/evidence/05-t05-verify.png)；记录 [check-result.json](c001-edit/evidence/check-result.json)。
- **可复现性**：`kynorbit-lab/scripts/c001_reproducibility.py`（v2，2026-12-19 来源更正）对 T01/T04/T05 从已提交 `run_report.json` 读取 `code_commit`（`b5c1038`，即真实生成器版本），校验该 commit 的生成器源码与工作树一致后，在该 commit 的两个全新干净 worktree 中**不传 `--code-commit`** 重跑生成器，与已提交 pilot 包逐文件 SHA-256 比对：3 × 6 文件（`run_report.json` 因含时间戳排除于字节比对、单独校验 commit/spec/输出哈希）= **18/18 字节一致**；结果 [reproducibility-check.json](04-experiments/C-001-PROCEDURAL-ENVIRONMENT/TASK-SUITE/pilot-runs/reproducibility-check.json)。说明：首轮 pilot 曾把 provenance `code_commit` 误记为生成时分支 HEAD 标签 `d76ef24`（生成器脚本当时未提交，首次提交于 `b5c1038`），已用真实生成器版本重新生成 pilot 包，内容文件字节不变，仅 provenance 字段更正（PR-16-A）。
- 状态仍为 `REJECTED`，等待用户用交互页/校验结果重评后给出新的 0–4 分。

### 2.3 请你给出的决定（`C-001-PILOT-RUBRIC`）

请对 T01 / T04 / T05 分别给出 4 个维度的 0–4 分，以及是否接受首轮 pilot（`ACCEPTED` / `REJECTED` + 理由）。

---

## 3. ADR-0012 — 最小 Manifest 契约评审（PROPOSED）

**文档：** [ADR-0012-MINIMAL-MANIFEST-SCHEMA-CONTRACT.md](07-decisions/ADR/ADR-0012-MINIMAL-MANIFEST-SCHEMA-CONTRACT.md)（含 KF-002 修订附录）。**状态仍为 PROPOSED，需你决定 ACCEPTED 或 REQUEST_CHANGES。**

### 3.1 关键契约规则

1. JSON + JSON Schema **Draft 2020-12**，UTF-8；每个 Manifest 必须带整数 `schema_version = 1` 与 `kind`；v1 为**封闭契约**（`additionalProperties: false`），新增/删除/改义字段必须升级版本。
2. **Scene**：`coordinate_system`（`frame_id`/`handedness`/`up_axis`/`unit` ∈ m/cm/mm/arbitrary）、`conventions`（`transform_layout`/`pose_direction`/`quaternion_order`/`pixel_center`）、`assets`（`{asset_id, manifest_uri}`）、`quality_report_uris`（**点云与 Mesh 报告分开登记，不得合并**）。
3. **Asset**：`representation_type` 枚举（point_cloud/mesh/gaussian/nerf/colmap/rig_motion/video/image/procedural/other）、`native_format`、相对 `uri`、`bytes`、`sha256`；派生资产 `is_derived: true` 必须带 `derived_from`（源 URI/哈希/工具/参数），**派生不得覆盖源资产**。
4. **Run**：`status` ∈ SUCCESS/FAILED/PARTIAL/BLOCKED/RUNNING/PLANNED；FAILED 必须带 `failure`；`code_commit`、`config_hash`、`inputs`/`outputs`（uri/bytes/sha256）、`logs`。
5. **Quality**：`evaluated_representation` 绑定规则——每条 metric 的 `representation_type` 必须等于报告表示；`mesh` 报告禁止 `point_cloud_geometry` 家族指标（官方 fused F1 只能出现在点云报告）；`human_acceptance` 只能由用户写 `ACCEPTED`。
6. **相对 URI 与安全**：只允许包内相对 URI，禁止绝对路径/盘符/scheme/反斜杠/`.`/`..`/百分号编码；解析后做规范化与符号链接逃逸检查。
7. **缺失/损坏/未知表示**：明确错误码 `ASSET_FILE_MISSING` / `ASSET_HASH_MISMATCH` / `ASSET_SIZE_MISMATCH` / `SCHEMA_VALIDATION_FAILED` / `UNSUPPORTED_REPRESENTATION`，Viewer 显示错误面板，不静默跳过。
8. **Dataset / Benchmark 扩展（附录）**：许可一致性、校验值来源（上游未发布 SHA-256 只能 `LOCAL_HASH_PINNED*`）、状态不夸大、Split 四组互斥与冻结哈希、held-out 必须 `requires_config_freeze` + `single_evaluation`、Mesh 不得复用点云指标名、完整性生命周期（`RESOLVABLE` 要求归档测试/预检全过）。

### 3.2 Schema 与 fixtures 证据

- **12 个 Schema**（`schemas/`）：DP0 4 个（[scene](schemas/scene-manifest.schema.json)、[asset](schemas/asset-manifest.schema.json)、[run](schemas/run-manifest.schema.json)、[quality](schemas/quality-report.schema.json)）+ 数据集/基准 5 个（[dataset](schemas/dataset-manifest.schema.json)、[dataset-subset](schemas/dataset-subset-manifest.schema.json)、[split](schemas/split-manifest.schema.json)、[benchmark-definition](schemas/benchmark-definition.schema.json)、[dataset-integrity](schemas/dataset-integrity-manifest.schema.json)）+ 纵切片 2 个（[scene-package-spec](schemas/scene-package-spec.schema.json)、[run-spec](schemas/run-spec.schema.json)）+ 既有 [project-registry](schemas/project-registry.schema.json)。
- **Fixtures**：`schemas/fixtures/valid/` 13 个有效样例；`schemas/fixtures/invalid/` 21 个无效样例（绝对路径、路径穿越、坏 SHA-256、未知表示、派生缺源、点云 F1 写进 Mesh、held-out 无冻结策略、许可门禁冲突、伪官方校验值、split 泄漏、RESOLVABLE 含失败预检、human_acceptance 被预填 ACCEPTED 等）。
- **Golden**：[coordinate-conversions.golden.json](schemas/fixtures/golden/coordinate-conversions.golden.json)（单位换算、刚体逆变换、位姿方向、主点约定）。
- **校验器**：`kynorbit-lab/src/kynorbit_lab/contracts.py`（纯标准库）+ CLI `kynorbit-lab/scripts/validate_scene_package.py`。
- **测试**：`test_contracts.py` 20 项、`test_dataset_contracts.py` 8 项、`test_scene_package.py` 18 项、`test_kynorbit_runner.py` 9 项（全仓 119 项通过、1 项 Windows symlink skip）。
- **真实包验证**：R-001 `independent-2400` Scene Package（点云 18 项指标 + Mesh 17 项诊断，`validate_scene_package` ok=true）。

### 3.3 待决问题（请你选择 ACCEPTED 或 REQUEST_CHANGES）

1. v1 封闭契约（拒绝未知字段）是否接受？未来兼容扩展是否必须走新 ADR？
2. 数据集/基准 5 个 Schema 与语义规则是否并入本 ADR 一并 ACCEPTED？
3. 旧 v0.1 subset manifest 不再被 Resolver 接受（需迁移为 v1）是否接受？
4. 坐标系/相机约定（右手系、显式 up_axis/unit、pose 方向与四元数顺序显式声明、像素中心 `half_integer`/`integer`）是否接受？
5. 错误码分类与 Viewer 错误面板策略是否接受？
6. 是否需要调整字段命名/枚举值/必填项（请列具体项）。

---

## 4. G-001 — 冻结测试集、关键帧遮罩与 M1 限制

**冻结测试集：** [RENDER-FIDELITY-TESTSET.json](04-experiments/G-001-VIDEO-GAME-SCENE/RENDER-FIDELITY-TESTSET.json)（`status: FROZEN`，2026-12-17T14:48:25+08:00）。收口计划：[G-001-M1-CLOSEOUT-PLAN.md](04-experiments/G-001-VIDEO-GAME-SCENE/G-001-M1-CLOSEOUT-PLAN.md)。

### 4.1 冻结内容

- **361 帧**视频全部枚举（`frame_001..frame_361`，时间戳、帧索引）。
- **30 个带遮罩的 2fps 采样帧**（`f_001..f_030`）划分：**11 build / 8 dev(development) / 8 held-out / 3 excluded（mask-limited）**；held-out 前后 ±6 帧 guard band 内无 build/dev 帧（防相邻帧泄漏）。
- **区域定义：** `dynamic_subject = cat mask OR hand mask`；`static_background = 补集`；`full_frame = 全部像素`；每帧遮罩 SHA-256 已登记。
- **相机与色彩：** 固定相机假设 `FIXED_CAMERA_ASSUMED_NOT_CALIBRATED`；**焦距 `NOT_DETERMINED`**，候选水平 FOV 35°–75°；主点假设图像中心 (640, 360)；roll 0.12°；1280×720 无裁剪；bt709 解码 / sRGB。
- **尺度：** `NOT_AVAILABLE_ARBITRARY_SCENE_UNITS_ACCEPTED_CURRENT_LIMITATION`，无米制几何声明。
- **Pilot 基线阈值（背景板 only，8 个 dev 帧）：** full_frame PSNR 23.23 / SSIM 0.895 / LPIPS 0.1429；static_background PSNR 29.05 / SSIM 0.922 / LPIPS 0.0834；dynamic_subject PSNR 11.05 / SSIM 0.409 / LPIPS 0.4331。冻结阈值：full PSNR ≥ 23、static PSNR ≥ 30、full SSIM ≥ 0.895、static SSIM ≥ 0.932、**full LPIPS ≤ 0.143、static LPIPS ≤ 0.073**（越低越好）；dynamic 的 PSNR/SSIM/LPIPS 阈值仍待 M2/M3 真实动态基线。LPIPS 使用 `lpips 0.1.4`（AlexNet）+ `torchvision 0.20.1`，三区域协议：full=整帧、static=动态像素在两张图中涂黑、dynamic=猫/手掩码包围盒裁剪。

### 4.2 关键帧遮罩与相机证据直达链接

- 采样帧遮罩预览（30 帧）： [f_001_masks.jpg](04-experiments/G-001-VIDEO-GAME-SCENE/artifacts/m1/previews/f_001_masks.jpg)、[f_006_masks.jpg](04-experiments/G-001-VIDEO-GAME-SCENE/artifacts/m1/previews/f_006_masks.jpg)、[f_010_masks.jpg](04-experiments/G-001-VIDEO-GAME-SCENE/artifacts/m1/previews/f_010_masks.jpg)、[f_014_masks.jpg](04-experiments/G-001-VIDEO-GAME-SCENE/artifacts/m1/previews/f_014_masks.jpg)、[f_018_masks.jpg](04-experiments/G-001-VIDEO-GAME-SCENE/artifacts/m1/previews/f_018_masks.jpg)、[f_022_masks.jpg](04-experiments/G-001-VIDEO-GAME-SCENE/artifacts/m1/previews/f_022_masks.jpg)、[f_024_masks.jpg](04-experiments/G-001-VIDEO-GAME-SCENE/artifacts/m1/previews/f_024_masks.jpg)、[f_028_masks.jpg](04-experiments/G-001-VIDEO-GAME-SCENE/artifacts/m1/previews/f_028_masks.jpg)（其余同目录 `f_001..f_030`）。
- 改进后的躺猫掩码 v8： [f_021_masks.jpg](04-experiments/G-001-VIDEO-GAME-SCENE/artifacts/m1/masks_v8/f_021_masks.jpg)；限制记录 [lying_cat_low_contrast.json](04-experiments/G-001-VIDEO-GAME-SCENE/artifacts/m1/masks_v8/lying_cat_low_contrast.json)（f_020 无候选通过 → 归入 excluded；f_021 已改进；f_026 仍受限）。
- 背景板对照： [bg_2k_compare.jpg](04-experiments/G-001-VIDEO-GAME-SCENE/artifacts/m1/bg_2k_compare.jpg)、[frame_f001_compare.jpg](04-experiments/G-001-VIDEO-GAME-SCENE/artifacts/m1/frame_f001_compare.jpg)。
- 相机与焦距证据： [planes_and_focal.json](04-experiments/G-001-VIDEO-GAME-SCENE/artifacts/m1/planes_and_focal.json)、[camera_estimate_v2.json](04-experiments/G-001-VIDEO-GAME-SCENE/artifacts/m1/camera/camera_estimate_v2.json)、[focal_coupling.json](04-experiments/G-001-VIDEO-GAME-SCENE/artifacts/m1/camera/focal_coupling.json)、[rug_corners_and_horizon.jpg](04-experiments/G-001-VIDEO-GAME-SCENE/artifacts/m1/camera/rug_corners_and_horizon.jpg)。
- Pilot 记录： [testset_pilot.json](04-experiments/G-001-VIDEO-GAME-SCENE/artifacts/m1/testset_pilot.json)。

### 4.3 M1 当前限制（如实）

1. **焦距未确定**：仅有候选 FOV 范围 35°–75°，不是相机标定；M2 前只能在 build/dev 帧上给出 `ESTIMATED/ASSUMED` 规划假设并带不确定度，不得在 held-out 帧反复拟合。
2. **无绝对尺度锚点**：接受 Arbitrary Scene Units，不作米制几何精度声明。
3. **未做多帧深度融合**：逐帧深度尺度漂移约 33%，对齐前禁止直接融合。
4. **遮罩限制**：f_020 无候选通过（excluded）；f_026 仍受限；f_021 已用 v8 改进。
5. **LPIPS 已运行（2026-12-17 安装工具后）**：`lpips 0.1.4` + `torchvision 0.20.1`（AlexNet）在本机 WSL GPU 上跑完 8 个 dev 帧基线；full 0.1429 / static 0.0834 / dynamic 0.4331；冻结阈值 full ≤ 0.143、static ≤ 0.073，dynamic 阈值待定。
6. **M1 COMPLETE（2026-12-18）；M2 IN_PROGRESS**：M2-A 静态背景层已按冻结协议评价（dev 6/6 通过；held-out 单次评价静态 3/3 通过、full_frame PSNR 22.963 dB 差 0.037 dB，held-out 已消耗）；M2-B 静态分件对象 manifest 已交付（10 个对象、代理几何/材质/provenance，dev 无损复现 M2-A，held-out 未重评）；M3–M5 未开始，最终 M5 视觉验收仍 PENDING。
7. **内容权利**：用户授权公开上传供专家讨论 ≠ 上游内容许可或商业使用许可（`G-001-CONTENT-RIGHTS` 仍 BLOCKED_LICENSE）。

### 4.4 请你确认的事项（`G-001-RUBRIC`）

1. 是否接受冻结测试集的划分（11 build / 8 dev / 8 held-out / 3 excluded）与 guard band 规则？
2. 是否接受“M2 规划焦距只在 build/dev 帧上拟合、标注 ESTIMATED/ASSUMED、带候选范围与不确定度”的方案？
3. 是否接受继续以 Arbitrary Scene Units 作为 M1/M2 限制（不作米制声明）？
4. 是否接受 f_020 保持 excluded、f_026 列为已知受限帧，并在 M2 前不追求三帧全修？
5. 是否同意 M1 收口后按“静态场景 → 动态主体 → 可编辑运行时 → 视觉一致性验收”顺序进入 M2–M5（详见 [G-001-M1-CLOSEOUT-PLAN.md](04-experiments/G-001-VIDEO-GAME-SCENE/G-001-M1-CLOSEOUT-PLAN.md)）？

### 4.5 M2 进展（2026-12-18，非新增决定项）

- **M2-A 静态背景层**：仅由 11 个 build 帧构造的规范静态纹理（image-based / view-dependent）。dev 8 帧 6/6 阈值通过；held-out 8 帧单次评价（已消耗）静态背景 3/3 通过（PSNR 31.194 / SSIM 0.9689 / LPIPS 0.0555），full_frame PSNR 22.963 dB 低于 23 dB 阈值 0.037 dB（不含猫/手动态主体与阴影）。记录：[m2a_scene_summary.json](04-experiments/G-001-VIDEO-GAME-SCENE/artifacts/m2/m2a_scene_summary.json)、叠加/误差预览：[dev f_002](04-experiments/G-001-VIDEO-GAME-SCENE/artifacts/m2/previews/dev_f_002_source_render_overlay_diff.jpg)、[dev f_006](04-experiments/G-001-VIDEO-GAME-SCENE/artifacts/m2/previews/dev_f_006_source_render_overlay_diff.jpg)、[held-out f_004](04-experiments/G-001-VIDEO-GAME-SCENE/artifacts/m2/previews/held_out_f_004_source_render_overlay_diff.jpg)。
- **M2-B 静态分件对象**：10 个独立对象（墙 / 踢脚线 / 地板 / 地毯 / 木柜 / 花篮 / 绿植 / 沙发 / 抱枕 / 针织毯），`scene_static.json` 含每个对象的 object_id、transform、代理几何（plane_quad/box/cylinder，Arbitrary Scene Units 相机高度=1.0，规划相机 FOV_x 55° 非标定）、view-dependent 纹理材质（仅 build 帧规范纹理）和 provenance（未观测部位标 inferred）；对象掩码 1280×720 全覆盖。合成 10 个对象纹理与 M2-A 规范纹理逐像素一致，dev 8 帧冻结协议复评与 M2-A dev 完全一致；held-out 未重评。预览：[规范视角代理几何叠加](04-experiments/G-001-VIDEO-GAME-SCENE/artifacts/m2/objects/previews/m2b_source_view_proxy_overlay.jpg)、[移动相机代理几何平涂预览（仅布局 sanity check）](04-experiments/G-001-VIDEO-GAME-SCENE/artifacts/m2/objects/previews/m2b_novel_view_proxy.jpg)。**限制**：代理几何不是度量 3D 扫描；绿植/针织毯为 alpha 抠图 billboard 代理。
- **M3-A 动态主体（2026-12-18，非新增决定项）**：三视图猫角色 2D 抠图（`artifacts/m3/cat_character/`，SAM ViT-Base，front/side/back；2D cut-out，非 rigged 3D）+ 17 个 build 帧猫/手抠图（`artifacts/m3/dynamic/build_sprites/`）+ 启发式状态轨（idle 0.21–1.71 s → walk 2.21–3.21 s → pet 3.71–10.21 s → roll 10.71–11.71 s → walk 12.21 s → idle 12.71–14.71 s；启发式非真值，核对图 `artifacts/m3/previews/m3a_state_track_sheet.jpg`）+ dev 动态基线（8 dev 帧，冻结协议；held-out 未重评）：主变体 dynamic_subject PSNR 13.499 / SSIM 0.4000 / LPIPS 0.3042（较背景板基线 PSNR +2.47 dB、LPIPS −0.107、SSIM −0.013）；预览 [dev f_006](04-experiments/G-001-VIDEO-GAME-SCENE/artifacts/m3/dynamic_baseline/previews/dev_f_006_source_composite_diff.jpg)。**M3-B 首增量（2026-12-18）**：2D 骨架 cut-out 绑定（`artifacts/m3b/rig/character_rig.json`：front_sitting=f_001、side_standing=f_016，真实 build 帧像素纹理；设定图仅作未见视角 fallback）+ 可触发 idle/walk/pet/roll 状态机与关键帧 clip（`animation_clips.json` / `animation_state_machine.json`，与 M3-A 状态轨 6 个区间对齐；roll 姿态为推断）+ 11 个 build 帧观测阴影 sprite；dev 绑定渲染（8 dev 帧，冻结协议，held-out 未重评）：full 25.321/0.9348/0.1021（3/3 过）、static 29.491/0.9648/0.0629（PSNR 未过）、dynamic 14.184/0.3930/0.2906（SSIM 未过）→ **7/9 阈值通过、2 项未过**；姿态预览 [m3b_rig_poses.jpg](04-experiments/G-001-VIDEO-GAME-SCENE/artifacts/m3b/rig/previews/m3b_rig_poses.jpg)、dev 预览 [f_014](04-experiments/G-001-VIDEO-GAME-SCENE/artifacts/m3b/dynamic_render/previews/dev_f_014_source_rig_composite_diff.jpg)。像素级状态检测/定位、3D rig、手绑定、3D 阴影（M3-B 后续）与 M5 未开始。**M4-A 运行时首增量（2026-12-18，非新增决定项）**：`runtime/scene.json` + 零构建浏览器运行时（10 静态对象 + cat 可编辑、4 状态 flipbook、NON_REAL 材质覆盖 + 恢复真实纹理、导出/导入身份校验、localStorage、FPS HUD）；浏览器断言 [check-result.json](04-experiments/G-001-VIDEO-GAME-SCENE/runtime/evidence/check-result.json) **18/18 PASS、0 错误**，截图 [运行时加载](04-experiments/G-001-VIDEO-GAME-SCENE/runtime/evidence/01-runtime-loaded.png)、[ADR 覆盖](04-experiments/G-001-VIDEO-GAME-SCENE/runtime/evidence/02-cabinet-edited-adr-override.png)、[roll 状态](04-experiments/G-001-VIDEO-GAME-SCENE/runtime/evidence/05-cat-roll-state.png)。M4-A 是 2D canvas compositor，非 Three.js/WebGL2 3D runtime；真 3D 漫游/角色替换/运行内存记录与 M5 验收未开始。
- **DEC-018（2026-12-18 RESOLVED，用户采纳建议）**：M2-A 以静态背景阈值（dev 3/3、held-out 单次评价 static 3/3）+ 视觉检查验收（`G-001-M2A-GATE` = ACCEPTED）；full_frame PSNR 阈值判定移到 M3（加入猫/手动态主体与阴影后）；held-out 已消耗、阈值不变、不重评。
- **DEC-019（2026-12-18 RESOLVED，用户采纳建议）**：`dynamic_subject` 阈值冻结为 PSNR ≥ 13.0 dB、SSIM ≥ 0.399、LPIPS ≤ 0.305，写入 `RENDER-FIDELITY-TESTSET.json#metrics.thresholds.dynamic_subject`（`G-001-DYNAMIC-THRESHOLDS` = ACCEPTED）；M3-A dev 基线三项均通过。
- **ADR-0014（2026-12-18 ACCEPTED，用户硬性要求“模型的纹路一定要跟真实一致”）**：观测表面材质纹路必须来自真实参考像素（G-001：build 帧规范静态纹理 / 源帧像素），禁止程序化/风格化/生成式替换木纹、地毯绒面、针织纹路、猫毛花纹等；未观测区域只能标 inferred；必须提供纹理保真审计；M5 人工验收含纹路一致性检查项。首轮审计（`kynorbit-lab/scripts/g001_texture_fidelity_audit.py`）：M2-B 10/10 对象观测纹理与真实规范纹理逐像素精确（max abs diff 0）；M3-A 17/17 抠图与源帧逐像素精确；猫三视图设定图 vs 视频真猫平均色差 ΔE76 = 15.76（front）/ 7.19（side）/ 7.26（back），RGB 直方图交集 0.514 / 0.700 / 0.646（仅颜色级，不是纹路级）→ 观测视角猫纹路必须以 build 帧真实视频像素为准，设定图仅用于未见视角/形状参考并标 `reference_sheet_derived`。对比图：[preview_sheet_vs_video_cat.jpg](04-experiments/G-001-VIDEO-GAME-SCENE/artifacts/m3/cat_character/preview_sheet_vs_video_cat.jpg)。

---

## 5. 验收后如何落库

用户给出决定后（由维护者执行，不在本文件直接改状态）：

1. 更新 [09-dashboard/HUMAN-ACCEPTANCE.json](09-dashboard/HUMAN-ACCEPTANCE.json) 对应条目的 `status` 与 `decision`/`decided_at` 字段；
2. 运行 `python scripts/generate_dashboard.py` 同步 [PROJECT-OVERVIEW.md](09-dashboard/PROJECT-OVERVIEW.md)；
3. 如涉及任务状态（TR-001 / TR-008 / PD-001 / TR-007），用 `python scripts/update_progress.py --task <ID> --status <STATUS> ...` 更新并提交；
4. 运行 `python scripts/validate_program.py` 与测试后推送。
