---
name: kynorbit-visual-qa
description: Kynorbit Portal 视觉与交互 QA 规范：生成器/校验器/浏览器测试、桌面与移动截图、动效/降级/无障碍/链接检查与证据更新。提交门户改动前使用。
---

# Kynorbit Visual QA

## 何时使用
- 任何修改 `docs/`、`scripts/generate_dashboard.py`、`scripts/validate_portal.py`、`scripts/test_portal_browser.mjs` 的提交前。

## 必跑命令（按顺序）
```bash
python scripts/generate_dashboard.py            # 重新生成并提交生成物（HTML shells、command-center.json、project-dashboard.json、PROJECT-OVERVIEW.md）
python scripts/generate_dashboard.py --check    # 必须 PASS（site-build.json 被忽略，不参与检查）
python scripts/validate_program.py              # 必须 PASS
python scripts/validate_portal.py               # 必须 PASS（结构/状态边界/图解/50+ 仓库链接/noscript）
node --check docs/assets/portal.js
node --check docs/assets/portal-diagrams.js
node --check scripts/test_portal_browser.mjs
node --check scripts/capture_portal_audit.mjs
CHROME_PATH=<chrome-or-edge> PORTAL_EVIDENCE_DIR=<screenshot-dir> node scripts/test_portal_browser.mjs
```
CI（`.github/workflows/validate.yml`）还会运行 `git diff --exit-code -- docs 09-dashboard/PROJECT-OVERVIEW.md`，生成物未提交会直接失败。

## 浏览器测试必须覆盖
1. 8 个页面 × 桌面 1440px + 移动 390px：CSS 变量存在、浅色文字对比度、无横向溢出、导航/页脚/构建身份、状态徽章含机器码。
2. 首页：5 个 A–E 卡、5 个 Stage 卡、VS001 真实截图加载成功。
3. 架构图：6 层、25 模块、真实状态（PARTIAL/REJECTED/PLANNED/DEFERRED/BLOCKED_LICENSE/DONE）、step/play/pause/replay、模块点击与键盘 Enter、层聚焦与 reset。
4. 交付流程图：7 节点、非全 DONE（`quality` 节点为 PARTIAL）、质量节点 F1 仅 fused point cloud、人工验收节点当前为 DONE（含 VS2-04 ACCEPTED、Stage 2 Gate PASSED 与第 4、5 项/R-001 PARTIAL 边界说明）、step/play/pause/replay、播放中与选中态截图。
5. 路线图：5 阶段节点点击详情、5 个静态详情后备、关键字段齐全。
6. 实验原理图：5 阶段、点云 F1 0.824972 标注仅 fused point cloud、Mesh 无 F1 且 PARTIAL；7 个实验卡 + 搜索/状态/优先级/能力域筛选。
7. 键盘 focus ring（`outlineStyle !== none`）、内部 `.html` 链接 200、数据加载失败回退框。
8. `prefers-reduced-motion: reduce`：play 跳到最终步骤、edge `animationName === none`、节点仍可交互。
9. `javaScriptEnabled: false`：`<noscript>` 后备显示“无脚本模式”、Stage 2 Gate、PARTIAL、CC BY-NC-SA 4.0 与仓库链接。
10. 移动端图解读取：delivery 流程 SVG 纵向（height > width）、点击节点打开详情。
11. V4 页面指南：8 页各有目的/阅读目标/主操作/≥3 个有效页内锚点；全站搜索支持 `Ctrl/⌘K`、ArrowUp/Down、Enter、Esc 和焦点恢复。
12. V4 证据控件：架构搜索/分组/成熟度/计数/Reset/拓扑聚焦；实验筛选计数与 Reset；术语 21 条关系、五阶段关系图与搜索计数。
13. V4 移动渐进披露：密集表格/任务/测量/实验卡初始折叠、可点击展开；追溯矩阵展开后在容器内横向滚动且页面不溢出。
14. 三视口审计：1440/1024/390 均无横向溢出、console/page error 为 0；运行 `capture_portal_audit.mjs` 更新 24 张截图与 DOM 测量。

## 截图与证据
- 测试输出目录包含 8 桌面 + 8 移动 + 状态截图（`architecture-focus-desktop.png`、`delivery-flow-playing-desktop.png`、`delivery-node-selected-desktop.png`、`experiments-mesh-desktop.png`、`delivery-mobile-diagram.png`）。
- 提交 PR 前运行门户浏览器测试并把截图输出到 `.scratch/`、临时目录或 CI artifact（`kynorbit-project-portal-preview`）；默认本地输出已进入 `.scratch/kynorbit-portal-preview/`，不再提交 `09-dashboard/portal-preview/` 预览图目录；不得把自动截图描述为人工验收。
- 设计审计的 48 张页面前后截图与 59 张标杆实访截图按 `docs/assets/evidence/portal-v4/` 入库，路径、评分、观察与残余问题由 `docs/data/portal-v4-audit.json` 与 `docs/data/benchmark-matrix-v4.json` 统一索引。
- CI 上传完整 PNG 集为 `kynorbit-project-portal-preview` artifact。

## 视觉人工检查要点
- 无空白/黑字黑底/不可读文字；无重复单调卡片墙；图示文字在 1440px 与 390px 均可读；无 console error。
- 任何状态文案不得升级人工验收结论（R-001 仍 PARTIAL、VS2-04 第 4、5 项质量限制仍 PARTIAL；VS2-04 审查任务与 Stage 2 Gate 已于 2026-12-31 经负责人合并后复验记录为 ACCEPTED / PASSED，仅限 VS001 只读审查切片范围；自动化测试本身从不替代人工验收）。
- V4 设计评分只评价门户体验；`portal-v4-audit.json` 的 after 核心维度必须全部 ≥4，任何残余项写入 `residual_issues`，不得用设计分替代科学质量、Mesh 指标或人工验收。
