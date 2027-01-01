---
name: kynorbit-visual-design
description: Kynorbit Portal 视觉设计规范：设计 Token、排版、布局、组件与状态展示规则。修改 docs/ 页面、portal.css、portal.js 或新增门户页面时使用。
---

# Kynorbit Visual Design

## 何时使用
- 修改 `docs/assets/portal.css`、`docs/assets/portal.js`、`docs/data/portal-content.json` 或门户页面结构。
- 新增页面/组件/状态徽章/表格/图示容器时。

## 不可违反的原则
1. **状态必须同时显示中文标签 + 机器状态码**（如 `已完成 · DONE`、`等待项目负责人 · WAITING_USER`、`部分通过 / 带保留 · PARTIAL`）。禁止只靠颜色。
2. 不得改变真实状态边界：`Stage 1 Gate = PASS`、`Stage 2 Gate = PASSED`（2026-12-31 通过，仅 VS001 非商业只读审查切片范围）、`VS2-04 = ACCEPTED`（任务 `DONE`；第 1、2、3、6、7 项 PASS，第 4、5 项已知质量限制正式接受并保留 `PARTIAL`）、`R-001 = PARTIAL`（`R-001-VISUAL` 与 `R-001-MESH-GATE` 均 PARTIAL）、`VS2-05 = DEFERRED`、`Stage 3 = PLANNED`（未授权开工）、`C-001 = REJECTED`、`R-003 = BASELINE_ONLY`、`R-002 = PLANNED`、`H-001/D-001 = BLOCKED_LICENSE`，Issue #27/#4 为 OPEN。状态来自生成器解析的权威数据，不得在页面硬编码。
3. 点云与 Mesh 指标严格分开：ETH3D 官方 F1 仅属于 fused point cloud，不得标给 Mesh。
4. ETH3D `delivery_area` 仅限 CC BY-NC-SA 4.0 非商业研究；不得描述为商业可用。
5. 不引入远程字体、图标 CDN 或大型前端框架；图标使用 `portal.js` 内联 SVG 子集（Lucide 风格路径）。
6. V4 的每个设计改动必须能回到 `docs/data/benchmark-matrix-v4.json` 的真实观察，并用 `docs/data/portal-v4-audit.json` 记录 before/after 评分与证据；设计评分不得替代科学质量或人工验收。

## 设计 Token（唯一来源：`docs/assets/portal.css` `:root`）
- 背景 `--bg #050a11` / `--bg-2 #08111c` / `--panel #0c1826` / `--panel-2 #112234`；线条 `--line #1b3146` / `--line-2 #27455f`；文本 `--text #eef5fc` / `--muted #9fb3c7` / `--soft #6f8aa3`。
- 语义色：`--cyan #5fd4e8`、`--blue #6fa8ff`、`--green #6fd6a8`、`--amber #f0b866`、`--red #f08f8f`、`--violet #b9a6ff`。
- 字体：`--font-sans`（Segoe UI / Noto Sans SC / PingFang SC / Microsoft YaHei）、`--font-mono`（Cascadia Mono / Consolas）。
- 间距 `--sp-1..9`（4..104px）；圆角 `--r-sm/md/lg`（4/8/14px）；版心 `--max:1240px`。
- 动效：`--dur-fast 160ms`、`--dur-base 300ms`、`--dur-slow 620ms`、`--ease-out`、`--ease-in-out`。

## 组件规范
- 页面结构：`hero`（`.hero` 首页 / `.page-hero` 专题）→ `.section`（`border-top` 分隔）→ `.section-head`（标题 + 说明）。
- 卡片避免单一圆角白卡堆叠：使用 `.panel` + `.panel.pad` + `.rule-top`，混排 `.data-facts`、`.task-list`、`.stage-detail`、`.reading-path`。
- 按钮：`.btn` / `.btn.primary` / `.btn.ghost`；链接 `.inline-link`；状态 `.badge.{done,active,wait,planned,blocked}`。
- 徽章必须由 `badge(status, label)` 生成，包含 `.badge-code`。
- 表格/列表需 `overflow-wrap:anywhere`，网格使用 `minmax(0,1fr)`，确保 390px 无横向溢出。
- 不新增第二个颜色主题；亮色模式如需实现，必须通过同一组 token 覆盖并重新跑视觉验收。
- **V4 页面指南**：每页在首屏/主 Masthead 后给出一句目的、一句阅读目标、一个主操作、≥3 个可用页内锚点与参考标杆；不得覆盖已有元素 ID。
- **V4 全站搜索**：`Ctrl/⌘K` 打开本地索引，含页面/模块/实验/术语/阶段/任务；键盘、焦点圈定与关闭后焦点恢复必须可用。
- **V4 证据控件**：架构表提供搜索/分组/成熟度/实时计数/Reset/拓扑聚焦；实验筛选显示结果计数与 Reset；术语卡给出真实模块、实验与证据链接，并用五阶段关系图解释生产链。
- **V4 移动渐进披露**：780px 以下用带标签的原生 `<details>` 收起密集表格与实验卡，桌面保持展开；完整内容仍留在 DOM，不靠删内容缩短页面。

## 验证
```bash
python scripts/generate_dashboard.py --check
python scripts/validate_portal.py
CHROME_PATH=<chrome> PORTAL_EVIDENCE_DIR=<dir> node scripts/test_portal_browser.mjs
CHROME_PATH=<chrome> node scripts/capture_portal_audit.mjs <dir>
```
任何视觉改动需运行浏览器测试（临时截图输出到 `.scratch/`、临时目录或 CI artifact；只有设计审计证据按 `docs/assets/evidence/portal-v4/` 明确入库）并保持测试通过。
