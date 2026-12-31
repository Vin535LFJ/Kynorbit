---
name: kynorbit-diagram-engineering
description: Kynorbit Portal 图解工程规范：数据驱动 SVG 图解、Diagram & Motion Engine 接口、节点/证据/真实状态绑定与响应式布局。新增或修改架构图、流程图、时间轴、实验原理图时使用。
---

# Kynorbit Diagram Engineering

## 何时使用
- 修改 `docs/assets/portal-diagrams.js`、`docs/data/portal-content.json` 中的 `architecture_diagram` / `delivery_flow` / `experiment_principle`，或 `scripts/generate_dashboard.py` 的图解状态解析逻辑。

## 数据流（强制）
1. 展示文案与结构（节点、层、边、指标、证据路径、`status_source` / `status_rule`）放在 `docs/data/portal-content.json`。
2. **动态状态不得硬编码在文案里**：由 `scripts/generate_dashboard.py` 解析：
   - `status_source`：`experiment:<ID>`（EXPERIMENT-REGISTRY 解析后的 display_status）、`task:<VS2-xx>`（ACTIVE-BACKLOG）、`human:<ITEM_ID>`（HUMAN-ACCEPTANCE.json）、`literal:<STATUS>`（平台活动模块显式标注）。
   - `status_rule`：`dataset_acquired`、`r001_baseline`、`r001_quality_partial`、`vs2_builder`、`vs2_viewer`、`human_gate`。
   - 引用缺失或证据路径不存在时生成器必须 **fail loudly**（`RuntimeError`）。
3. 生成器输出到 `docs/data/command-center.json`：`architecture_diagram`、`delivery.flow`、`experiment_principle`。
4. `scripts/validate_portal.py` 校验：6 层架构、≥18 模块、关键真实状态存在；流程 7 节点且不得全 DONE（Stage 2 Gate 于 2026-12-31 通过后：`quality=PARTIAL`（因 R-001 仍 PARTIAL）、`human_acceptance=DONE`（VS2-04 = ACCEPTED，第 4、5 项限制保留 PARTIAL）、Stage 2 Gate=PASSED，状态机中的 `WAITING_USER` 当前为空、`PARTIAL` 仅含 R-001）；实验原理图 5 阶段且 F1 只归属 fused point cloud、Mesh 不含 F1 指标；证据路径存在。

## Engine 接口（`window.KynorbitDiagrams`）
```js
KynorbitDiagrams.mountArchitecture(el, data)        // 6 层 + 模块 + 反馈边；播放/单步/重播/聚焦/复位
KynorbitDiagrams.mountFlow(el, data)                // 7 节点端到端流程；播放/暂停/单步/重播
KynorbitDiagrams.mountRoadmap(el, { stages })       // Stage 0–4 依赖时间轴
KynorbitDiagrams.mountExperimentPrinciple(el, data) // Images→Poses→Point Cloud→Mesh→Evaluation
KynorbitDiagrams.destroyAll()
```
统一输出：`.dg[data-diagram]` 包含 `.dg-toolbar`（`[data-action=play|pause|step|replay]`，architecture 另有 `focus`/`reset`）、`.dg-stage > .dg-svg-wrap > svg.dg-svg`、`.dg-detail`、`.dg-a11y-list`、`.dg-progress`。

## V4 证据联动

- `KynorbitSpatial.mountArchitecture()` 返回控制器，并提供 `selectNode(id)` / `clearSelection()`；`window.KynorbitSpatial.selectArchitectureModule(id)` 供证据表、全站搜索和 hash 深链调用。
- 架构页的 25 行证据表必须保持 `data-module-id`、`data-layer`、`data-maturity` 与搜索索引；筛选只改变行的 `hidden`，不得删除行或依赖关系。Reset 后必须恢复 25/25。
- “在拓扑中聚焦”应同时选中真实拓扑节点、更新详情面板并滚动到图解；`#module-<id>` 深链在窄屏要打开包含目标行的 `details`。
- 全站搜索只索引已存在的页面、模块、实验、术语、阶段和任务；实验/术语/阶段深链必须命中生成的真实 ID，失效目标由浏览器测试发现。

## 图形与布局规则
- 节点：`<g class="dg-node tone-<tone>" data-id tabindex="0" role="button" aria-label>` + `<title>` + `.dg-node-box` + `.dg-node-title` + `.dg-node-status`（显示机器状态码）。tone 映射与 `badge` 一致：done/active/wait/blocked/planned。
- 事件使用**事件委托**绑定在 `.dg-svg-wrap`（因为每次 `render()` 会重建 SVG）；不要给单次 SVG 节点直接绑定后又被 innerHTML 覆盖。
- 连线：`pathLength="1"`；默认虚线，`.is-active` 流动；架构反馈边 `.is-feedback`；`marker-end` 箭头。
- 响应式：`isVertical(root)` 以 720px 为界；窄屏切换纵向布局（flow/roadmap/experiment 节点纵向堆叠；architecture 层带纵向排列 2 列模块），ResizeObserver 在方向变化时重绘。
- 详情面板：展示标题、状态徽章、职责/summary、输入、输出、依赖、状态说明、真实指标、证据链接（`https://github.com/Vin535LFJ/Kynorbit/blob/master/<path>`）。链接路径必须真实存在（validator 检查）。
- 状态语义固定：`DONE`（green）、`IN_PROGRESS/BASELINE_ONLY`（blue）、`WAITING_USER/PARTIAL`（amber）、`PLANNED`（slate）、`BLOCKED/BLOCKED_LICENSE/REJECTED`（red）。
- 禁止在流程图中把全部节点显示为 DONE；质量评价节点 `quality` 因 R-001 人工验收为 PARTIAL 必须保持 PARTIAL 可见（即使人工审查节点 `human_acceptance` 已为 DONE、Stage 2 Gate 已为 PASSED，也不得抹掉 R-001 与第 4、5 项质量限制的 PARTIAL 边界）。

## 新增图解检查清单
- [ ] 内容在 `portal-content.json`，状态由生成器解析，证据路径存在。
- [ ] `validate_portal.py` 增加覆盖断言。
- [ ] `test_portal_browser.mjs` 增加节点数量、播放/暂停/单步/重播、节点点击/键盘、移动端纵向布局断言。
- [ ] V4 变更同时断言搜索/筛选/Reset/深链/目标聚焦与移动端 disclosure 的打开行为，并检查 34 条依赖仍在 DOM。
- [ ] `docs/README.md` 与 `DESIGN.md` 同步说明。
