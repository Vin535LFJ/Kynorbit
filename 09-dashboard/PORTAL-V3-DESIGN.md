# Kynorbit Portal V3 — 视觉体验与动态表达系统设计文档

- 日期：2026-12-25
- 基线：`master` @ `0932463`（Portal V2 已合并；PR #32/#33/#34 已合并）
- 工作分支：`feat/portal-v3-visual-experience`（独立 PR，不直接改 master）
- 范围：只升级门户的视觉系统、动态技术图解、交互与可观测性；**不改变**项目战略、实验 ID、数据 split、ADR、人工验收结论（R-001 PARTIAL、C-001 REJECTED、Stage 2 Gate NOT PASSED、VS2-04 WAITING_USER）、Issue 状态或 ETH3D 许可范围。

## 1. 现状审查（Phase 0）

审查对象：`docs/index.html` 等 8 个页面、`docs/assets/portal.css`（230 行）、`docs/assets/portal.js`（181 行）、`docs/data/portal-content.json`、`docs/data/command-center.json`、`scripts/generate_dashboard.py`、`scripts/validate_portal.py`、`scripts/test_portal_browser.mjs`、`.github/workflows/pages.yml`、`.github/workflows/validate.yml`。

已确认的基线事实（未修改）：

- 8 个页面：首页、战略、路线、架构、实验地图、项目组合、当前交付、术语与 FAQ；数据由生成器从 Registry / Status / HUMAN-ACCEPTANCE / Backlog 离线生成。
- `Stage 1 Gate = PASS`；`Stage 2 Gate = NOT_PASSED`；`VS2-01/02/03 = DONE`、`VS2-04 = WAITING_USER`、`VS2-05/06 = DEFERRED`；`R-001 = PARTIAL`、`R-003 = BASELINE_ONLY`、`C-001 = REJECTED`、`G-001 = IN_PROGRESS`、`R-002 = PLANNED`、`H-001/D-001 = BLOCKED_LICENSE`。
- Pages 部署流程：生成 → 校验 → JS 语法检查 → 注入 `site-build.json` → 上传 → 部署 → 部署后 HTTP 200 / 内容 / 构建身份校验。
- 项目验证流程：生成物一致性检查（`git diff`）、门户校验（结构/状态边界/50 个仓库链接）、Lab/Viewer/合成 E2E、门户浏览器检查（8 页 × 桌面/移动，16 张截图）。

### 现有问题清单

| # | 问题 | 影响 |
|---|---|---|
| 1 | 视觉层级偏平：大量相同样式的圆角 panel，缺少版面节奏与工程出版式细节 | 首页与专题页辨识度不足，信息主次不够清晰 |
| 2 | 架构页只是 6 行静态列表 + 静态流程条，没有真正的模块图、连接关系、交互探索 | 无法直观理解“六层如何协作、模块状态如何” |
| 3 | 当前交付页的 VS001 流程是静态步骤卡，不能播放/暂停/单步，节点无详情面板与证据跳转 | 无法展示真实执行过程与未完成/待验收状态 |
| 4 | 路线图 Stage 卡片与详情面板分离，无依赖关系可视化与交互式时间轴 | 读者难以理解阶段依赖与 Gate |
| 5 | 实验页缺少重建原理图（Images → Camera Poses → Point Cloud → Mesh → Evaluation）与阶段切换 | 无法区分点云与 Mesh 指标、无法关联真实中间结果 |
| 6 | 图标体系缺失（仅有品牌字母与箭头符号），按钮/状态反馈不统一 | 交互反馈与视觉语言不统一 |
| 7 | 动效几乎为零，缺少统一的时长/缓动/降级规范 | 页面缺少“技术系统”的动态表达，也没有 reduced-motion 处理 |
| 8 | JS 失败或无脚本时只能看到 loading shell | 不满足“JavaScript 失败时仍能阅读关键项目信息” |
| 9 | 首页缺少“真实场景 → 可审查流程”的一屏式技术叙事 | 新访客需要滚动较久才能理解当前交付 |

## 2. 视觉设计方向

**高级科技感 + 专业工程出版式 + 交互式技术可视化**：

- 深色“观测台”基调（obsidian / deep navy），细发丝线分隔、编号索引、等宽标签，类似高质量工程期刊与技术平台官网。
- 版面采用 12 栏网格 + 非对称 Hero；混合使用“大标题 + 细分隔线 + 编号章节 + 图示面板”，避免等宽白卡堆叠。
- 用色彩表达状态语义（DONE / IN_PROGRESS / PARTIAL / WAITING_USER / PLANNED / BLOCKED / REJECTED），且**始终同时显示中文标签与机器状态码**，不依赖颜色。
- 动效只服务于信息：连接线绘制、阶段点亮、数据流方向、节点聚焦；不制造虚假进度或性能数字。
- 图标：内联 SVG 线性图标（Lucide 风格路径），不引入远程字体/图标 CDN。

### 设计 Token（集中在 `:root`）

| 类别 | Token | 值 |
|---|---|---|
| 背景 | `--bg` / `--bg-2` / `--panel` / `--panel-2` | `#050a11` / `#08111c` / `#0c1826` / `#112234` |
| 线条 | `--line` / `--line-2` / `--line-strong` | `#1b3146` / `#27455f` / `#3a6182` |
| 文本 | `--text` / `--muted` / `--soft` | `#eef5fc` / `#9fb3c7` / `#6f8aa3` |
| 语义色 | `--cyan` / `--blue` / `--green` / `--amber` / `--red` / `--violet` | `#5fd4e8` / `#6fa8ff` / `#6fd6a8` / `#f0b866` / `#f08f8f` / `#b9a6ff` |
| 排版 | 正文/等宽 | `"Segoe UI","Noto Sans SC","PingFang SC","Microsoft YaHei",system-ui,sans-serif` / `"Cascadia Mono","SFMono-Regular",Consolas,monospace` |
| 字号 | `--fs-xs`…`--fs-3xl` | 11 / 12 / 13 / 15 / 18 / 24 / 34 / clamp(40,6vw,76) px |
| 间距 | `--sp-1`…`--sp-9` | 4 / 8 / 12 / 16 / 24 / 32 / 48 / 72 / 104 px |
| 圆角 | `--r-sm` / `--r-md` / `--r-lg` | 4px / 8px / 14px |
| 版心 | `--max` | 1240px |
| 动效 | `--dur-fast` / `--dur-base` / `--dur-slow` / `--ease-out` / `--ease-in-out` | 160ms / 300ms / 620ms / `cubic-bezier(.22,.61,.36,1)` / `cubic-bezier(.65,.05,.36,1)` |

### 色彩策略

- 默认仅暗色主题（`color-scheme: dark`）；亮色模式列为后续可选项，V3 不实现双主题以避免状态色对比度与截图验收复杂度；已在文档中记录切换策略（未来通过 `data-theme="light"` 覆盖同一组 token 即可）。
- 状态语义固定映射：`DONE→green`、`IN_PROGRESS/BASELINE_ONLY→amber/blue`、`WAITING_USER/PARTIAL→amber`、`PLANNED→slate`、`BLOCKED/BLOCKED_LICENSE/REJECTED→red`。

## 3. 技术栈选型

| 方案 | 评估 | 结论 |
|---|---|---|
| CSS Design Tokens + Modern CSS | 已使用；可零依赖实现网格、组件、动效降级 | **采用** |
| GSAP | 时间轴与 SVG 动画成熟，但需引入外部库（体积、许可文件、离线/Pages 依赖管理） | **不采用**：本门户动效为有限状态机 + 顺序点亮 + 描边绘制，自研轻量引擎足够，避免新增第三方依赖与许可审查 |
| Motion (motion.dev) | 同样需新增依赖；功能与自研引擎重叠 | **不采用** |
| Cytoscape.js / React Flow | 面向复杂网络编辑/节点拖拽；本项目为固定 6 层架构、7 节点流程、5 阶段路线 | **不采用**：避免为图解引入大依赖或迁移 React |
| Three.js | 门户已展示真实 Viewer 截图；为全站引入 3D 运行时成本高、移动端风险大 | **不采用**：真实 3D 预览仍由 `viewer/` 独立提供；门户按需展示真实截图 |
| Lucide Icons | 图标集合适配；但远程 CDN 违背离线原则 | **采用内联 SVG 子集**（Lucide 风格路径，无外部请求） |

**最终选型**：零新增第三方依赖。`docs/assets/portal.js`（页面渲染） + 新增 `docs/assets/portal-diagrams.js`（Diagram & Motion Engine） + `portal.css`（设计系统）。完全兼容 GitHub Pages 静态托管、离线本地预览与 CI 无网环境。

## 4. 动画与 Diagram Engine 设计

### 4.1 动效规范

- 时长：交互反馈 120–180ms；面板/节点切换 240–320ms；连线绘制/阶段推进 420–680ms。
- 缓动：进入 `--ease-out`，状态切换 `--ease-in-out`；不使用弹跳/闪烁/无限循环装饰动画。
- 播放节奏：流程/架构默认每步 900ms（可通过 `data-speed` 调整），节点点亮 + 连线流动；结束时停留在最后一步并显示完成状态。
- 降级：`prefers-reduced-motion: reduce` 或引擎不支持 WAAPI 时，禁用自动播放与描边动画，所有节点/连线直接完整显示；播放控件仍可单步切换选中态（无动画）。
- 页面加载动画只在首屏 Hero 出现一次（描边/渐显），不阻塞内容。

### 4.2 可复用 Diagram & Motion Engine（`docs/assets/portal-diagrams.js`）

统一接口（挂载到 `window.KynorbitDiagrams`）：

```js
KynorbitDiagrams.mountArchitecture(rootEl, data)
KynorbitDiagrams.mountFlow(rootEl, data)
KynorbitDiagrams.mountRoadmap(rootEl, data)
KynorbitDiagrams.mountExperimentPrinciple(rootEl, data)
```

每个组件输出统一结构：

```
<div class="dg" data-diagram="architecture|flow|roadmap|experiment">
  <div class="dg-toolbar"> 播放 / 暂停 / 单步 / 重播 + 步骤指示 + 状态图例 </div>
  <div class="dg-stage"> <svg class="dg-svg" viewBox=...> 节点 + 连线 + 反馈弧 </svg> </div>
  <div class="dg-detail" aria-live="polite"> 选中节点/阶段详情 + 证据链接 </div>
  <noscript / 无障碍列表：所有节点文本与状态（供读屏与无脚本阅读） </div>
</div>
```

核心能力：

- **数据驱动**：节点/连线/详情全部来自 `command-center.json`（`delivery.flow`、`stages`、`architecture_diagram`、`experiment_principle`），页面代码不硬编码状态。
- **状态一致**：节点状态使用与页面徽章相同的 `status` 词汇与配色；流程必须展示未完成项（`PARTIAL` / `WAITING_USER` / `DEFERRED`），不允许“全部成功”。
- **播放控制**：`play()` / `pause()` / `step()` / `replay()`；键盘可操作（按钮 + 节点 `tabindex=0` + Enter/Space 选择）；当前步骤通过 `aria-current="step"` 与文本指示。
- **交互探索**：点击/回车节点 → 详情面板显示职责、输入、输出、依赖、状态说明、真实指标与证据链接；架构图支持“聚焦某层”（高亮该层与相连层/边）与“全部视图”复位；SVG 节点带 `<title>`/`aria-label`。
- **响应式布局**：容器宽度 ≥ 760px 使用横向/分层布局；窄屏自动切换为纵向堆叠布局（重新计算 viewBox），避免 SVG 缩小到不可读。
- **生命周期**：`destroyAll()` 清理定时器与监听，`matchMedia` 变化时重绘；不依赖全局状态。
- **SVG 动画**：连线使用 `stroke-dasharray/stroke-dashoffset` + CSS transition（或 class 切换）；节点激活使用 CSS class（`is-active`/`is-done`/`is-dim`），由引擎按步骤切换，便于测试与 reduced-motion 降级。

### 4.3 四类图解

1. **总体技术架构图（architecture.html）**：6 层逻辑架构（Intent & Product / Orchestration / Specialist Capabilities / Asset & Scene Data / Representation & Runtime / Evaluation & Feedback），每层 2–4 个模块节点（共 18 个模块）；层间向下连接 + Evaluation → Orchestration 反馈修复弧；模块状态由生成器从真实来源解析（实验状态 / Backlog 任务状态 / 明确的平台活动状态），点击模块显示职责/输入/输出/依赖/状态/证据。
2. **端到端垂直切片流程图（delivery.html）**：7 个节点 `Input Assets → Preprocessing → Reconstruction → Quality Evaluation → Scene Package → Runtime Viewer → Human Acceptance / Stage 2 Gate`；节点状态由生成器从 `DATASET-REGISTRY`、`EXPERIMENT-REGISTRY`（R-001）、`HUMAN-ACCEPTANCE`、`ACTIVE-BACKLOG` 计算：Input/Preprocessing/Reconstruction/Scene Package/Runtime Viewer = DONE（其中 Runtime Viewer 附注 VS2-04 WAITING_USER），Quality Evaluation = PARTIAL（自动指标完成、R-001 人工视觉验收 PARTIAL），Human Acceptance = WAITING_USER（Stage 2 Gate NOT_PASSED）。节点详情含真实输入/输出/组件/指标/证据链接（master 路径）与状态解释。
3. **Stage 0–4 交互时间轴（roadmap.html）**：5 个阶段节点 + 依赖连线（Stage 0→1→2→3→4），点击节点展开完整详情（为什么做、依赖、输入、模块、测试、证据、许可、风险、Gate、不做事项、来源）；保留静态详情列表作为无脚本/读屏后备；Stage 3/4 明确标记 PLANNED（非开工授权）。
4. **重建实验原理图（experiments.html）**：`Images → Camera Poses → Point Cloud → Mesh → Evaluation` 五阶段切换，展示 R-001 真实数据（44 张 6208×4135 图像；44/44 注册、15,773 稀疏点、对齐 mean 3.877mm/median 3.522mm；3,368,012 fused points、F1@5cm 0.824972 仅 fused point cloud；Poisson 4,820,312 顶点/9,554,102 三角形、非水密/87 边界环/171 连通分量、Mesh 无官方 F1；人工验收 PARTIAL）；明确区分 Point Cloud 与 Mesh，附证据链接。

## 5. 页面改造计划

| 阶段 | 页面 | 改造 |
|---|---|---|
| Phase 1 | 首页 `index.html` | 新 Hero（品牌排版 + 动态架构线稿 SVG + 状态摘要）、输入→处理→输出闭环、VS001 真实例子 + 截图、A–E 能力版图、阶段进度条、当前交付卡、阅读路径；信息更紧凑、视觉冲击更强 |
| Phase 1 | 架构 `architecture.html` | 交互式 6 层架构图（播放/单步/聚焦/节点详情）+ 数据流说明 + 核心数据对象 + 自研 vs 外部工具 |
| Phase 1 | 当前交付 `delivery.html` | 交互式端到端流程图（播放/暂停/单步/重播/节点详情/真实证据）+ 五类状态区分 + 任务表 + 真实截图 + 人工验收记录 + 限制 |
| Phase 2 | 路线 `roadmap.html` | 交互式 Stage 0–4 时间轴 + 详情面板（保留完整字段） |
| Phase 2 | 实验 `experiments.html` | 重建原理图（阶段切换）+ 7 个实验卡片（保留搜索/筛选/优先级） |
| Phase 2 | 战略 `strategy.html` | 新视觉层级：使命/原则/双主线/A–E/自研 vs 外部/不做什么 |
| Phase 2 | 项目 `projects.html` | 组合矩阵与依赖关系可视化（简化关系图 + 卡片） |
| Phase 2 | 术语 `glossary.html` | 术语索引（分类/搜索）+ FAQ 折叠 |
| 全站 | 公共 | 顶部导航（滚动进度条/当前页指示）、页脚（构建身份）、按钮/链接/焦点样式、移动端布局、`noscript` 后备内容、错误回退 |

## 6. 数据与生成器改造

- `docs/data/portal-content.json` 新增仅含展示文案与结构的 `architecture_diagram`（6 层模块、职责、输入输出、依赖、`status_source`）、`delivery_flow`（节点文案、输入输出、组件、指标、证据、`status_rule`）、`experiment_principle`（5 阶段文案与真实 R-001 指标说明）。**动态状态不写死在文案里**，由生成器解析。
- `scripts/generate_dashboard.py`：
  - 解析 `status_source`（`experiment:R-001` / `task:VS2-03` / `literal:ACTIVE` 等）与 `status_rule`（`dataset_acquired` / `r001_dense_done` / `r001_quality_partial` / `vs203_done` / `vs204_waiting` / `stage2_gate`）为真实状态；缺失数据或引用失效直接报错（fail loudly）。
  - 在 `command-center.json` 中输出 `architecture_diagram`、`delivery.flow`、`experiment_principle`。
  - `html_shell` 引入 `portal-diagrams.js`，并生成每页的 `<noscript>` 静态后备（含真实 Stage 2 状态、Gate、R-001 PARTIAL、许可边界与仓库文档链接）。
- `scripts/validate_portal.py` 增加：架构图 6 层与模块完整性；流程图至少包含 6 个核心节点 + 人工验收节点、状态集合包含 `PARTIAL` 与 `WAITING_USER`（防止“全部成功”）、证据链接存在；原理图 5 阶段且点云/Mesh 指标归属正确；`noscript` 存在。
- `scripts/test_portal_browser.mjs` 增加：图解存在与节点数量；播放/暂停/单步/重播改变当前步骤；节点点击/键盘选择更新详情；架构聚焦与复位；路线图阶段点击；实验阶段切换与点云/Mesh 文案；`prefers-reduced-motion` 降级下节点完整可见且无动画类；无横向溢出（桌面/移动）；截图包含首页桌面/移动、架构、交付流程播放中、节点选中态、实验原理图等。
- `.github/workflows/pages.yml` 路径无需改动（仍覆盖 `docs/**` 等）；部署后验证自动检查 8 页 + JSON + 构建身份。

## 7. 性能、兼容性与可访问性

- 零新增运行时依赖；JS 文件总量保持轻量（目标 `portal.js` + `portal-diagrams.js` 合计 gzip < 40KB 量级），无远程字体/图标/CDN 请求。
- 所有数据为静态 JSON，浏览器不调用 GitHub API。
- 动画只改 transform/opacity/class 与 SVG stroke-dashoffset；不使用持续 rAF 循环；播放使用定时器并在暂停/离开/重绘时清理。
- `prefers-reduced-motion: reduce` 全局禁用过渡/动画，引擎跳过自动播放与描边过渡；图解仍可通过按钮/节点交互查看详情。
- 键盘：所有控件为原生 `button`/可聚焦 SVG 节点（`tabindex=0`、`role=button`、Enter/Space）；`:focus-visible` 2px 高亮环。
- 无障碍：语义标题层级、`aria-live` 详情面板、`aria-current` 当前步骤、SVG `role="img"`/`aria-label`、节点文本后备列表。
- 无脚本：每页 `<noscript>` 提供关键项目状态与文档链接；数据加载失败保留错误回退框（链接到仓库文档）。
- 移动端：图解在窄屏切换纵向布局；网格 `minmax(0,1fr)` 防溢出；已在 390px 宽实测。

## 8. 测试与验收标准

- 生成器：`python scripts/generate_dashboard.py --check` PASS；`validate_program.py` PASS；`validate_portal.py` PASS（含新图解/状态/链接/后备检查）。
- 浏览器：`node scripts/test_portal_browser.mjs` PASS（8 页 × 桌面 1440/移动 390；交互与动效状态断言；reduced-motion；无 console errors；截图落盘）。
- CI：Program Validation（含 Lab/Viewer/合成 E2E/门户浏览器检查）成功；Pages 部署后验证步骤成功（合并后）。
- 人工验收：视觉品质、信息清晰度、动画表达与工程真实性由项目负责人审核 PR 截图与预览；自动截图不替代人工验收。

## 9. 风险与回滚

| 风险 | 缓解 |
|---|---|
| 动效过多影响阅读/性能 | 仅信息性动效；reduced-motion 完整降级；无持续循环动画 |
| 图解状态与真实状态不一致 | 状态由生成器从权威 Registry/Status/Backlog 解析；validator 断言关键边界（Stage 2 未通过、VS2-04 WAITING_USER、R-001 PARTIAL、C-001 REJECTED 等） |
| SVG 在移动端不可读 | 窄屏切换纵向布局 + 文本后备列表 |
| 生成物过期 | CI `git diff --exit-code` + `--check` |
| 破坏 V2 数据/链接 | 复用 `command-center.json` 与现有生成链路；保留全部既有页面、状态边界与 50 个仓库链接校验 |
| 回滚 | 关闭 PR 即可，master 不受影响；若合并后回滚，revert 该 PR 单个 squash 提交即可（全部改动在 `docs/`、生成器/校验/测试、设计文档与技能文件内，不影响 Viewer/Lab 数据与真实 package） |

## 10. Hallmark 与 Impeccable 集成记录（2026-12-25 补充）

### 10.1 Skill 安装与格式
- 本地工具 WorkBuddy 支持项目级 Skill（`.workbuddy-ai/skills/<name>/SKILL.md`）；已从官方仓库安装：
  - **Impeccable** v4.13.20（Apache-2.0，commit `dfc1d237aa85aace4f0a0b5d3dfd14a41626803a`，engine bundle 0.1.55）→ `.workbuddy-ai/skills/impeccable/`（2.3 MB）
  - **Hallmark** v2.0.0（MIT，commit `04977e15f3dfd6ee4b74c887dac3eb52665d6c92`）→ `.workbuddy-ai/skills/hallmark/`（7.1 MB，含 LICENSE）
- 详细版本、依赖、冲突/重复能力检查、职责划分与豁免见 `09-dashboard/PORTAL-V3-SKILLS.md` 与 `DESIGN.md`；`SOURCE.json` 随每个 Skill 目录记录来源。
- 根目录新增 `PRODUCT.md`（Impeccable init）与 `DESIGN.md`（Impeccable document，锁定设计系统）。

### 10.2 Hallmark 方向探索（保留 Kynorbit 定位）
| 方向 | 结论 | 原因 |
|---|---|---|
| 通用 dark SaaS（渐变 + 玻璃卡 + 居中 Hero） | 拒绝 | 模板化，缺少工程出版式与技术可信度 |
| Blueprint grid / terminal 主题 | 拒绝 | 装饰网格/终端化会压过真实内容，偏离专业工程出版式 |
| **Engineering Observatory（custom，采用）** | 采用 | 深色观测台 + 发丝线 + 编号章节 + 等宽数字/状态码 + 仪器式可操作 SVG 图解；每页结构按内容差异化 |

反模板化落地：首页编辑式 Hero（标题 + 一句说明 + 操作，1280×800 内完整可见）+ 真实证据图 + 能力账本；架构页以全宽 6 层交互图为中心；交付页以可播放 7 节点流程为中心；实验页以 R-001 原理图 + 筛选卡为中心；路线图交互时间轴 + 静态详情后备。移除 eyebrow/kicker、Hero 强调词、箭头粘连、装饰状态点、装饰网格背景、彩色 glow、玻璃拟态、侧边条、tracked uppercase 标签。

### 10.3 Impeccable 工作流结果
`init` → `PRODUCT.md`；`document` → `DESIGN.md`；`shape` → 本文件页面方案；`extract` → Token/组件；`animate` → 播放/降级规范；`adapt` → 1440/390 与纵向图解；`optimize` → 零依赖与 gzip 体积（CSS 7.4 KB、portal.js 17.7 KB、portal-diagrams.js 10.7 KB）；`critique`/`audit`/`polish` → 以下修复。

**Impeccable detector (`npx impeccable detect docs/`)**：修复前 37 warnings/slop findings（16 low-contrast、9 codex-grid-background、8 dark-glow、4 side-tab）→ **修复后 0 warnings / 0 slop findings（exit 0）**；另有 152 条非阻塞 `design-system-*` advisory（`DESIGN.md` frontmatter 声明核心色板，CSS 中一次性表面 tint/紧凑字号/圆角未全部列入，按 gate 48 同类豁免）。修复项：移除彩色 glow/渐变阴影、玻璃拟态、侧边条、装饰网格、链接 hover 对比度问题；为 body 增加实色 `background-color`；主色/表面/状态色 token 化。

**Hallmark sloplint（渲染快照静态扫描）**：
- 首页 200 FAIL / 126 REFLEX / 5 WARN → 148 FAIL / 112 REFLEX / 1 WARN
- 架构页 182 FAIL → 148 FAIL；交付页 184 FAIL → 150 FAIL
- 已消除：gate 10a（width 动画）、gate 20（CSS stamp）、gate 29（玻璃）、gate 3（侧边条）、gate 34（overflow-x clip）、gate 54（eyebrow）、gate 63（chrome 中点/箭头）、gate F3/F6/F24（balance/tabular/阴影）。
- 记录豁免（见 `DESIGN.md`）：gate 48（一次性表面 tint 待后续 token 收敛，141 项）、gate 67（大写机器状态码/ETH3D/文档标题/品牌名，项目规则要求，6–9 项）、gate 19（A–E 范围连字符，1 项）、Reflex 24b（紧凑图表间距）、Reflex 64（mono 保留给数字/状态码/ID）。

### 10.4 浏览器验收证据
- 更新后的截图保存在 `09-dashboard/portal-preview/`（桌面 8 页 + 移动 4 页 + 5 个交互状态），并已用 Playwright 实测：
  - 8 路由 × 1440/390：CSS 变量存在、文字对比度、无横向溢出、状态徽章含机器码；
  - 架构图 6 层/25 模块、真实状态集合（PARTIAL/REJECTED/PLANNED/DEFERRED/BLOCKED_LICENSE/DONE）、step/play/pause/replay、模块点击/键盘、层聚焦/reset；
  - 交付流程 7 节点、非全 DONE（PARTIAL + WAITING_USER）、质量节点 F1 仅 fused point cloud、人工验收 WAITING_USER/NOT_PASSED/PARTIAL；
  - 路线图 5 阶段、实验原理图 5 阶段（Mesh 无 F1、PARTIAL）；
  - reduced-motion（跳到最终步、无 edge 动画、详情可交互）、无 JS 后备、错误回退、移动端纵向图解。
- 自动截图仅作为技术证据，不替代项目负责人对 VS2-04 的人工视觉验收；Stage 2 Gate 仍为 NOT_PASSED，R-001 仍为 PARTIAL。

## 11. 视觉方向校准（2026-12-25 项目负责人意见）

**方向要求：** 不走普通 SaaS 仪表盘路线，不追求满屏霓虹、粒子和炫酷动画；目标是"成熟的 3D 技术平台"——有品牌气质、专业工程信息、动态原理展示、真实可验证的实验成果。

**对照检查与整改：**
| 风险 | 原 V3 状态 | 本轮整改 |
|---|---|---|
| 普通 SaaS 仪表盘感 | 首页 Hero 右侧为抽象线稿，下方为 4 个大数字统计条 | 改为 **真实 Viewer 运行画面 specimen**（带 `VS001 / ETH3D delivery_area`、`Runtime Scene v0001 / METRIC_VERIFIED` 标头与真实指标条）+ **工程状态读数条**（Stage 2 / IN_PROGRESS、VS2-01/02/03、VS2-04 WAITING_USER、Stage 2 Gate NOT_PASSED、R-001 PARTIAL），去掉营销式大数字统计 |
| 缺少真实成果 | 真实截图只在首页中部与交付页出现 | 首页首屏直接展示真实点云 + GLB 预览截图与 3,368,012 点 / F1@5cm 0.824972（仅 fused point cloud）/ Runtime Scene 元数据；首页"真实例子"改为证据链面板（自动 CI / VS2-03 真实运行 / VS2-04 WAITING_USER），不重复同一张图 |
| 缺少可验证数据 | 交付页只有 6 个事实格 | 新增"真实运行测量（本机 headless，仅记录）"：Chrome 159 headless/ANGLE Intel UHD、0/0 errors、cold load 951.0 ms、FPS 21.64、JS heap 185,865,545 B、package 320,724,618 B、5/5 负向错误包、PLY/GLB 审计 99.251% / 0.749% / ≤2.25 cm，并标注环境限制 |
| 霓虹/粒子/炫酷动画 | V3 已移除彩色 glow、装饰网格、玻璃拟态；动画仅用于图解播放与描边 | 保持：无粒子、无循环装饰动画、无霓虹渐变；动效仅服务信息（播放/单步/连线流动/焦点），并完整 reduced-motion 降级 |
| 品牌辨识度 | 观测台风格已建立 | 通过真实标本框、工程读数、等宽数字、编号章节与证据链建立"工程观测台"辨识度；不套用通用 SaaS 模板 |

**结论：** Portal V3 的视觉语言保持"高级科技感 + 专业工程出版式 + 交互式技术可视化"，以真实实验成果和工程可验证性为核心，不使用与项目事实无关的装饰性视觉。

## 12. 视觉重构纠偏（2026-12-26）

负责人复核认为第 11 节的校准仍未解决根本问题：首页仍是深色背景 + 重复卡片，六层架构仍被感知为静态信息列表/六条横卡，端到端流程仍是 CSS 网格 + 静态箭头，没有 GSAP/Motion 时间轴与真正的播放/暂停/单步/重播，缺少独立品牌视觉语言。本轮据此把 **首页、技术架构、当前交付** 三个样本页改为「技术蓝图与标本（Technical Blueprint & Specimen）」构图，并用本地内置 GSAP 3.13.0 重写图解引擎；其余五页保持第 2–11 节的 V3 深色系统。

| 诊断 | 本轮处置 |
|---|---|
| 首页仍是深色背景 + 重复卡片 | 换成冷灰蓝图纸底（`#edf2f7`）+ 工程图签 Masthead + 全宽「核心工作闭环」闭环图解 + 真实标本展台（4 真实视图）+ 输入/处理/输出制图栏 + 可展开 Stage 0–4 依赖时间轴 + 实验台账表格；旧能力卡/阶段卡/实验卡全部删除 |
| 六层架构被感知为静态列表或六条横卡 | 等距投影 6 层板（L0–L5）+ 25 个模块节点 + 31 条真实 `depends_on` 曲线 + 7 条跨层数据流边（主干/反馈/约束）；模块点击与键盘详情、层标签聚焦缩放 + 层详情面板 |
| 流程仍是 CSS 网格 + 静态箭头 | 7 站流水线（自绘站点符号 + 状态环）+ 连接线 `strokeDashoffset` 绘制 + 粒子沿连接线运动 + 7 格真实材料胶片条 + 两栏阶段详情（真实图片/对齐 SVG/指标）+ 点云/Mesh 报告切换 |
| 没有 GSAP/Motion 时间轴，缺真实播放控制 | 新增 `docs/assets/portal-blueprint.js`（`window.KynorbitBlueprint`）：整数时间步时间轴、`data-state` 状态机（idle/playing/paused/stepping/complete/reduced-static/static-fallback）、播放/暂停/单步/重播/复位、自动跟随、`prefers-reduced-motion` 直接终态 |
| 缺少独立品牌视觉语言 | 双 sheet：`blueprint`（3 页）+ `v3`（5 页）；Token 写入 `DESIGN.md`；图签、标尺、等距板、胶片条、台账表格成为可复用组件 |
| 设计 Skill 是否真正参与 | Impeccable v4.13.20（detect 静态 + URL、measure align、context、逐页 critique/polish/audit）与 Hallmark v2.0.0（3 方向探索、sloplint CSS 0 findings、渲染快照扫描）均有记录 |

详细报告（含逐页设计说明、critique/polish/audit、浏览器验收、未完成项与回滚）：[PORTAL-V3-CORRECTION-REPORT.md](PORTAL-V3-CORRECTION-REPORT.md)；旧/新截图对照：[portal-preview/v3-correction/compare.html](portal-preview/v3-correction/compare.html)。

## 13. Portal V3.1 — Modern Spatial Technology 精修（2026-12-26）

第 12 节的「Technical Blueprint & Specimen」样本页在负责人评审后仍被认为偏工程文档、六个巨大等距菱形比例失衡且几何强于模块信息。本轮保留 GSAP 3.13.0 图解引擎、真实数据绑定与证据素材，但将三页升级为「Premium Spatial Computing + Digital Twin + Precision Engineering UI」：

- 主题由浅冷蓝图纸改为深石墨 `#070b10` + 海军蓝 `#0e1c31` 表面 + 冰青 `#7fe6f5` / 电光蓝 `#3d8bff` 信号色（紫蓝 `#8b7cf6` 仅用于验收约束线）；字体改为本地内置 IBM Plex Sans + IBM Plex Mono（Inter/Geist 评估后拒绝）。
- 架构图删除全部等距菱形，改为 **Layered Topology Map**：六条水平层带（左侧编号/名称/职责标签）、紧凑模块节点、更轻的连接线、31 条可开关 `depends_on` 曲线、主数据流 / 反馈 / 约束三种线型；图下方全宽双列详情；层标签点击折叠其余五层展开本层；移动端改为可展开纵向分层手风琴。
- 首页 Hero 改为左大标题 + 相位条、右侧大幅真实 Viewer 三维场景视口（HUD 指标标注 + 四视图切换），下方真实状态条与三阶段真实证据链。
- 端到端流程保留 7 站 GSAP 时间轴与真实材料胶片条，升级为深色光环站点与精细连接线。

详见 [PORTAL-V3.1-SPATIAL-REFINEMENT-REPORT.md](PORTAL-V3.1-SPATIAL-REFINEMENT-REPORT.md)；改造前后截图对照见 [portal-preview/v3.1-spatial/compare.html](portal-preview/v3.1-spatial/compare.html)。

## 14. Portal V3.2 — Information Design & Visual Language Refactoring（2026-12-26）

本轮不再更换配色或字体，而是重构信息表达与图形语言：

- **六层架构修正为权威蓝图口径**：`ARCHITECTURE-BLUEPRINT-v0.2 §3.1` 的 L0–L5（L4 表示加载/转换、L5 Viewer Runtime）恢复；评价/CI/人工验收/修复重跑改为非编号跨层带 **FB**。25 个模块逐一列出真实实现代码（规划/延后模块为空并显式标注），34 条依赖按证据分为代码实证 8 / Schema 契约 3 / 文档约定 18 / 规划未实现 5；生成器校验路径并在源码中匹配代码/Schema 证据字符串。
- **交互升级**：点击层改为突出本层、弱化他层（保留全部 25 模块上下文）；新增「局部关系」视图与「规划依赖」开关；8 步播放覆盖 6 层 + FB + 反馈闭环；新增 25 行模块—代码—证据追溯表。
- **多模板技术原理图**：`docs/assets/portal-principles.js` 提供几何对照（4 个真实机位 × 点云/GLB/同框、同步平移缩放、放大镜）、表示分支流程、系统协作时序（7 条已发生 + 1 条尚未发生）、状态机（8 状态 / 9 迁移，实时注册表项目）、空间包围盒实测示意、阶段 + Gate 路线图。不同问题不再共用一种图形模板。
- **首页与页面重排**：首页围绕「是什么 / 解决什么问题 / 能做什么 / 真实成果 / 愿景-已交付-下一目标」组织，高度 8,727 → 4,137px；`experiments`、`roadmap`、`projects` 重构为原理 + 证据 + 状态表达；全站 8 页统一 spatial 主题。
- **验收**：`test_portal_browser.mjs` PASS（8 路由 × 双视口、31 张截图、0 错误）；`validate_program.py` / `validate_portal.py` / `generate --check` PASS；`sloplint` 0/0/0；Impeccable 渲染扫描除 delivery 数据驱动 `DONE` 重复 1 条例外均为 0 warnings；移动端触控全部 ≥44px。

详见 [PORTAL-V3.2-INFORMATION-REFACTOR-REPORT.md](PORTAL-V3.2-INFORMATION-REFACTOR-REPORT.md)；改造前后对照见 [portal-preview/v3.2-information/compare.html](portal-preview/v3.2-information/compare.html)。

## 15. Portal V3.3 精修与交互优化（2026-12-27）

非视觉重做，在 V3.2 基础上完成五个工作包：

- **WP-01 架构**：跨层依赖采用右侧走廊 Lane Routing（23 条跨层），默认突出代码/Schema 证据关系；新增模块搜索、层级/状态过滤、关系证据详情（点击线或关系证据按钮）与 34 行清单，34 条依赖全部保留；修复复位后上下游偏暗（关闭节点 opacity transition）。浏览器采样验证 0 条路径穿过非端点模块盒。
- **WP-02 首页**：移除 LIVE SCENE，改为 STATIC CAPTURE 与真实机位元数据，说明公网 Pages 无法内嵌 305.9 MiB 本地包的原因并提供与 README 一致的本地 Viewer 命令；补 5 步「输入→重建→Package→Viewer→审查」链路。
- **WP-03 实验**：7 实验锚点目录 + 3 原理锚点，关键结果/指标适用范围/下一 Gate 默认可见，细节进默认闭合 details（桌面高度 10,540 → 7,926px）；4 预设强制机位一致；2.6× 放大镜与缩放读数。
- **WP-04 状态追溯**：17 行单一权威源追溯矩阵；V3.2 报告 PR #37 未合并描述修正为已合并（`dcb6e83`）。
- **WP-05 一致性**：Chrome 159、Firefox 162、WebKit 27.2 实测全过；Gate C 因 macOS Safari 应用本体不能在 Windows 运行标为「条件满足（待 Safari 真机补测）」。

报告：[PORTAL-V3.3-PRECISION-REFINEMENT-REPORT.md](PORTAL-V3.3-PRECISION-REFINEMENT-REPORT.md)；对照：[portal-preview/v3.3-precision/compare.html](portal-preview/v3.3-precision/compare.html)。
