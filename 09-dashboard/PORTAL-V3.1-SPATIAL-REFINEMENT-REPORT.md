# Kynorbit Portal V3.1 — Modern Spatial Technology Visual Refinement 报告（2026-12-26）

> 分支：`feat/portal-v3-1-spatial-refinement`（基于已合并 V3 纠偏的 `master` `23e3269`）。**本 PR 未合并**，等待项目负责人审查与授权。
> 改造前后截图对照：[portal-preview/v3.1-spatial/compare.html](portal-preview/v3.1-spatial/compare.html)
> 锁定设计系统：[DESIGN.md](../DESIGN.md) · 产品事实：[PRODUCT.md](../PRODUCT.md)

## 0. 结论速览

- **图形表达彻底换掉**：六个巨大等距菱形平面、伪 3D 厚度与菱形内挤模块的排布**全部删除**（浏览器测试断言 `.sp-slab` / `.sp-slabs` 计数为 `0`），替换为 **Layered Topology Map**：六条按 L0–L5 逻辑顺序水平排列的层带、左侧编号/名称/职责标签、25 个紧凑模块节点、31 条真实 `depends_on` 曲线、7 条跨层连接（主数据流实线、L5→L1 反馈橙色虚线、L0→L5 约束紫色虚线）。
- **主题从工程图纸升级为现代 Spatial Computing + Digital Twin**：深石墨 `#070b10` + 海军蓝 `#0e1c31` 表面 + 冰青 `#7fe6f5` / 电光蓝 `#3d8bff` 信号色，紫蓝 `#8b7cf6` 仅用于约束线；绿色/琥珀/红只表达真实状态；无满屏霓虹、无粒子背景、无旋转装饰、无 KPI 卡片墙。
- **字体升级**：自托管 **IBM Plex Sans + IBM Plex Mono**（latin woff2，SIL OFL 1.1 许可文件同目录，无远程 CDN）；Inter 与 Geist 评估后拒绝（Inter 在实际检测中触发 Impeccable `overused-font`）。中文回退系统 CJK 字体。
- **GSAP 引擎与真实数据保留**：复用 GSAP 3.13.0（本地 vendored，Webflow Standard License）与整数步时间轴引擎，文件更名为 `portal-spatial.js` / `portal-spatial.css`，导出 `window.KynorbitSpatial`；所有状态仍由生成器从注册表解析。
- **Impeccable 与 Hallmark 真实参与并产生整改**：Impeccable 的 `overused-font`、`tiny-text`、`nested-cards`、`cramped-padding`、静态 `low-contrast`（skip-link 1.7:1）、`measure align` 直接驱动了本轮 polish；Hallmark 参与方向与布局选型，`sloplint` 从初稿 136 FAIL 降到 **0 FAIL / 0 REFLEX / 0 WARN**。
- **验收通过（自动）**：`test_portal_browser.mjs` **PASS**（8 路由 × 1440/390，0 console error）；改造前后对照、播放/选中/聚焦截图、reduced-motion、字体加载、触控与对比度实测见 §8。**未合并 PR**；未改任何真实状态、Gate、许可或人工验收。

## 1. 方案评估与布局对比（先对比，后实现）

### 1.1 架构图形方案对比（任务书 §三）

| 方案 | 结构特点 | 对本项目的适配性 | 结论 |
|---|---|---|---|
| **1. Layered Topology Map** | 六层水平拓扑带，层号/名称/职责在左，模块在带内成排，曲线连接跨层主干与依赖 | 严格保留 L0→L5 层级顺序；模块文本与状态成为主角；连接线比节点轻；跨层依赖曲线可直接叠加，选择模块时高亮相关子图 | **采用** |
| 2. Spatial Architecture Map | 在分层基础上叠加轻微空间深度（斜投影/厚度/前后面） | 任何厚度与斜投影都会让后排模块偏移、增加视觉噪声；正是本轮要求淘汰的"几何强于信息" | 拒绝 |
| 3. Central System Hub | 中心枢纽 + 放射模块关联 | 适合能力域/生态关联图，但无法清晰表达 L0→L1→…→L5 的严格层级与主数据流方向；放射线交叉度高 | 拒绝用于六层架构（可在未来"能力关联"页另用） |

### 1.2 视觉方向对比（Hallmark `direction.md`）

| 方向 | 描述 | 结论 |
|---|---|---|
| **A. Precision Digital Twin Workbench（采用）** | 深石墨画布 + 海军蓝层带 + 冰青/电光蓝信号线；大标题 + 真实三维场景视口（数字孪生视窗 + HUD 指标标注）；IBM Plex Sans/Mono 工业字排；细发丝线与 4px 栅格；光只出现在"激活节点与正在流动的数据"上 | 既有空间计算/数字孪生的现代产品气质，又避免廉价霓虹；真实三维成果作为主角 |
| B. Neon HUD Cockpit | 强发光描边、渐变网格、科幻 HUD 环形装饰、青紫霓虹满屏 | 命中任务书"满屏霓虹发光 / 过度渐变 / 为了科技感牺牲可读性"禁区；与 V3 早期深色观测台区别不足 |
| C. Engineering Blueprint 蓝图（现行旧版） | 冷蓝浅纸面 + 工程图签 + 等距菱形 | 被本轮否定：偏传统工程文档，缺少空间感与科技产品辨识度；其严谨性（真实状态、标尺、线型图例）在新版以图例、状态条与细发丝线保留 |

**Hallmark Spent 清单自检**：深石墨背景非"近黑霓虹"；Hero 是"大标题 + 真实场景视口"并配横向状态条，不是营销左文右图卡片；无 3 步卡片、无 eyebrow、无指标 KPI 网格；主按钮在 Hero 只有一个填充实心。

## 2. 设计系统升级

### 2.1 色彩 Token（集中在 `portal-spatial.css :root` 与 `DESIGN.md` frontmatter）

| Token | 值 | 用途 |
|---|---|---|
| `--sp-bg` | `#070b10` | 页面深石墨底 |
| `--sp-navy` / `--sp-surface` / `--sp-surface-2` | `#0e1c31` / `#0c1522` / `#101d30` | 辅助海军蓝 / 层带与详情表面 |
| `--sp-ink` / `--sp-muted` / `--sp-soft` | `#e8f1fb` / `#93a8bf` / `#6e859d` | 主文字 / 次级文字 / 辅助线注 |
| `--sp-ice` / `--sp-blue` | `#7fe6f5` / `#3d8bff` | 冰青（选中、强调依赖、标签码）/ 电光蓝（当前步、主数据流） |
| `--sp-violet` | `#8b7cf6` | 仅用于 L0→L5 验收目标约束虚线 |
| `--sp-green` / `--sp-amber` / `--sp-red` | `#3ddc97` / `#f2b65a` / `#f87171` | 真实 DONE / PARTIAL·WAITING / REJECTED·BLOCKED 状态语义 |

状态色绝不单独承载状态：节点同时有颜色点与机器状态码文字；按钮/徽章在 `data-status` 中保留机器码。未使用彩色 glow box-shadow；高光仅用于 2.4px 激活边框与细线。

### 2.2 字体（评估与落地）

| 候选 | 评估 |
|---|---|
| Inter | 通用但已被大量 AI 模板使用；实际在本页触发 Impeccable `overused-font`（"Primary font: inter 80% of text"）→ **拒绝** |
| Geist | 现代但偏 Vercel 消费品牌、需额外字重文件，且缺乏工程仪表感 → **拒绝** |
| **IBM Plex Sans + IBM Plex Mono（采用）** | IBM 工程遗产字体，字形克制、技术仪表气质强，与 Mono 同源配对；自托管 latin woff2（Plex Sans 400/500/600/700、Plex Mono 400/600 共约 124 KB），中文回退 `PingFang SC / Microsoft YaHei / Noto Sans SC`；许可 SIL OFL 1.1 文件随包提交 |
| 层级 | Hero h1 `clamp(34px,4.4vw,60px)` 800 weight、紧凑页 h1 `clamp(30px,3.4vw,46px)`；正文 14px/1.7，详情 13px；图签标签 12px、数值 12px mono；模块标题 13px、状态码 11px mono |

### 2.3 视觉结构

- 以 **1px 细发丝线 + 分区留白** 组织信息，减少圆角卡片（Hero 只有一个主视窗框 + 一条状态读数条；其余为无卡片的分栏/表格/图解外壳）。
- 三页统一采用 `body[data-sheet="spatial"]`；其余五页保持 `body[data-sheet="v3"]`（任务书边界：只做三页，不推广到八页）。
- Token 集中在 `:root`（约 120 个 `--sp-*` 自定义属性，含由一次性表面色提取的 `--sp-extra-*`），`sloplint` 门 48 颜色字面量检查 0 FAIL；间距统一 4px 栅格。

## 3. 六层架构图重做（最高优先级）

**删除**：`.sp-slab` / 等距投影 polygon / 伪 3D 侧面厚度 / 菱形内模块排布全部移除；文件与 DOM 更名 `portal-blueprint.*` → `portal-spatial.*`、`data-sheet="spatial"`、`KynorbitSpatial`。

**Layered Topology Map 结构**（桌面 viewBox `1220 × ~890`，全宽置于图上方、详情置于图下方）：
- 左侧层标签列（宽 170）：`L0` 编号（冰青 mono）+ 模块数 + 层英文名 + 职责（2 行）；
- 六条水平层带：圆角 10 的深海军蓝细线带，内嵌模块节点；带高 112（折叠态 34），模块节点高 56、宽度自适应（≤150），水平成排居中、间距 14；
- 连接线（比节点轻）：
  - 跨层主数据流：5 条蓝色 U 形总线（左通道 x=204，箭头进入下一层带），连接线宽 1.6–1.8px ≤ 节点描边，带标签如"目标 / 约束 / 权利"；
  - L5→L1 反馈：右侧外环**橙色虚线**（`stroke-dasharray:7 5`）；
  - L0→L5 验收目标约束：最左外环**紫色虚线**；
  - 模块 `depends_on`（31 条）：细灰曲线（宽 1px），同层走上方弧线、跨层贝塞尔曲线；默认低透明度（跨多层依赖 0.06 避免压过节点），工具栏新增「依赖连线」按钮整体开关；选中模块后相关曲线变为冰青粗线（1.8px）并弱化无关曲线。

**交互**：播放（6 步，按层点亮层带与模块、`strokeDashoffset` 绘制主干、粒子沿主数据流线运动）、暂停、单步、重播、复位；点击模块（或 Tab + Enter）高亮上下游依赖、弱化无关模块、下方双列详情显示职责/状态解释/输入/输出/上下游依赖跳转芯片/证据路径；点击左侧层标签折叠其余五层、展开本层并在详情显示该层职责与模块芯片；再次点击、双击空白或复位恢复全部六层。

**移动端**：不使用缩微 SVG，改为真正的**纵向可展开分层结构**（`.sp-m-acc` 六层手风琴：层头含编号、名称、职责、模块数与 `aria-expanded`，展开层显示模块按钮与职责摘要；点击模块在下方详情面板查看完整输入/输出/依赖/证据）。

## 4. 首页精修

- **Hero**：左侧大标题「三维世界的 / 创造、重建与审查」（桌面两行、移动在分号处自然断行避免拆词）+ 平台一句话 + `Create → Reconstruct → Organize → Experience` 相位条 + 操作按钮（仅 1 个实心主按钮）；右侧**大幅真实 Viewer 三维场景视口**（4 个真实视图切换：点云+GLB、融合点云、GLB 预览、Viewer 全界面）+ 深色 HUD 指标标注（`3,368,012 pts`、`F1@5cm 0.824972*`、`GLB 79,999 tris`），图注直接写明 *F1 仅适用于 fused point cloud。
- **状态条**：5 列细发丝线分隔的状态读数（Stage 2 IN_PROGRESS / Gate NOT_PASSED / VS2-04 WAITING_USER & R-001 PARTIAL / VS001 / CC BY-NC-SA 4.0），非 KPI 卡片。
- **真实证据链**：三张真实图组成 `输入观测 → 融合点云 → 派生 GLB` 叙事链（输入照片联系表、融合点云、派生 GLB），下方"证明了什么/没证明什么" KV 与警示说明。
- 保留核心工作闭环 GSAP 图解（7 站真实状态绑定）、输入/处理/输出分栏、可展开 Stage 0–4 依赖时间轴、7 行实验台账与当前交付/下一 Gate 两栏。

## 5. 端到端流程精修

保留 GSAP Diagram Engine、7 节点顺序（Input → Preprocessing → Reconstruction → Quality → Scene Package → Runtime Viewer → Human Acceptance）、播放/暂停/单步/重播/复位与自动跟随、`userPinned`（点击固定证据，显示"恢复跟随播放进度"按钮，双击画布恢复）、7 张真实材料胶片条、点云↔Mesh 报告切换与预处理对齐 SVG。视觉升级：深石墨舞台、站点光环采用细双环 + 冰青选中环（非霓虹光晕），自绘线性图标（`stroke: #8fd8ff`），粒子缩小为 2.4–3.2px 冰青点，详情改为左图右信息双栏，配色全部 Token 化；质量节点仍为 `PARTIAL`、人工验收节点仍为 `WAITING_USER`。

## 6. 技术实现与复用

- **复用**：`portal-spatial.js` 保留上一轮 `createTimelineEngine`（GSAP 整数步时间轴、`data-state` / `data-step` / `data-total`、单步 0.32s 补间、`complete` 自然终态、粒子 tween 随暂停/完成停止、`prefers-reduced-motion` 跳终态隐藏粒子、无 GSAP `static-fallback`）。架构部分为全新函数（层带布局、`buildMobileMarkup` 手风琴、依赖曲线生成、层折叠）。
- 未迁移 React、未引入新框架；未用静态插图替代数据驱动架构图。
- 字体：`@font-face` 本地文件（`docs/assets/fonts/`），`font-display: swap`，无远程请求；`validate_portal.py` 新增字体与许可文件存在性校验。
- 校验与测试：`validate_portal.py` 校验 `data-sheet="spatial"`、`portal-spatial.css/js`、字体与 `work_loop`；`test_portal_browser.mjs` 更新为 Topology Map 断言（0 slab、6 层带、25 模块、31 依赖边、7 跨层边、反馈线型为虚线且与主线型不同、线宽 ≤ 节点线宽 +0.6、依赖开关、层折叠 5 层且仅渲染 7 个模块、移动端 6 层手风琴展开与模块点击），其余页面原有断言保留。CI JS 语法检查已指向 `portal-spatial.js`。

## 7. Impeccable / Hallmark 实际参与记录与逐页 critique / polish / audit

### 7.1 工具与命令执行记录

- **Hallmark v2.0.0**：`node .workbuddy-ai/skills/hallmark/scripts/sloplint.mjs docs/assets/portal-spatial.css --genre modern-minimal --json`
  - 初稿：136 FAIL（gate 48 颜色字面量未 Token 化为主）/ 29 REFLEX（24b 间距、64 mono 标签）/ 4 WARN（25 行长、41 深底文字色、F24 细线配大阴影）。
  - 修复过程：全部颜色提取为 `:root` Token；4px 间距取整；mono 标签改 sans；`max-width` 改 68ch；移除 `.sp-diagram` 大软阴影、`.sp-specimen-main` 细线配大阴影（改为无边框阴影冲突处理）；发现并修复了一处未闭合 CSS 注释（`/* removed-...` 曾导致浏览器只解析前 79 条规则，修复后实测 294 条规则全部生效）。
  - 最终：**0 FAIL / 0 REFLEX / 0 WARN**。
- **Impeccable v4.13.20**（npm 二进制 + `npx impeccable@4.13.20 detect`；`scripts/impeccable context` 启动器下载仍受本机 schannel 限制，使用 npm 内置二进制）：
  - `detect` 静态三页：初稿 21 findings（`low-contrast` 3：skip-link `#9cc9ff` 在白色底上仅 1.7:1；`cramped-padding` 3；`design-system-font` 6：字体未写入 `DESIGN.md` typography）→ polish 后 **0 warnings，6 advisories**（design-system-color）。`docs/` 静态 **0 warnings**，160 advisories。
  - `detect --json <url> --viewport 1440x900 / 390x844` 渲染扫描（polish 前 → polish 后）：
    - index：1–2 warnings（`overused-font: inter 80%`、`cramped-padding`）→ **0 warnings**（2 straggler advisories）；
    - architecture：1–2 warnings（`overused-font`、移动端 `nested-cards`）→ **0 findings**（两个视口）；
    - delivery：28–30 findings（`tiny-text` 18、`undersized-ui-text` 6、`cramped-padding`、`overused-font`、`nested-cards`、`repeated-container-text`）→ **1 warning**（`repeated-container-text` "DONE" 6×，数据驱动例外）+ 2–3 advisories（390：0 warnings + 2 advisories）。
  - `measure align`：修复了图签首行 4px 偏移与首页证据栏 12px 错位；三页仅剩同一条 `brand-mark` 光学对齐建议 13.6px（DOM 实测左缘同为 x=100，圆角方块光学差，记录 P3）。
- **critique 方式声明**：三页均为单上下文顺序执行（Assessment A 先、Assessment B 后），未使用隔离子代理，因此按 `reference/critique.md` 在每页首行标注 `⚠️ DEGRADED: single-context (...)`，未写 `.impeccable/critique` 快照（delegated run 规则）。

### 7.2 首页 critique

`⚠️ DEGRADED: single-context (no isolated sub-agent; sequential inline run)`

- 目标：`docs/index.html`（1440×1000 / 390×844）。设计特异性：**为 Kynorbit 而作**（真实 Viewer 标本视口、Gate/许可状态条、7 站带真实状态的闭环）。Assessment B：URL 扫描 0 warnings（各 2 条 straggler 孤字 advisory）；静态 0 warnings。
- Heuristic 评分：1 状态可见 4；2 现实匹配 4；3 用户控制 4；4 一致性 3（Stage 时间轴用 `<details>` 而非右侧详情面板，与闭环详情不同构）；5 错误预防 3（无破坏性操作，但自动播放中点选无固定提示）；6 识别优于回忆 4；7 灵活性 3（无阶段/节点深链）；8 美学简洁 4；9 错误恢复 3（有回退无重试）；10 帮助文档 4 → **36/40（Excellent）**。
- Findings：`F1 · P2` Stage 时间轴与闭环详情模式不一致（open）；`F2 · P3` 无节点/阶段深链（open）；`F3 · P3` 移动端 Hero 按钮换行后第三按钮独占一行（minor，open）。本轮已修复（fixed）：浅纸面蓝图风格不符合 Spatial 方向（P1）；Inter 通用字体告警（P2）；`sp-titleblock` 首行贴边（P3）；移动端标题断词"创/造"（P2，加分号后 `<br>` 明确断行）。

### 7.3 六层架构页 critique

`⚠️ DEGRADED: single-context (no isolated sub-agent; sequential inline run)`

- 目标：`docs/architecture.html`。设计特异性：**为 Kynorbit 而作**（真实 25 模块、31 条 `depends_on`、L5→L1 修复反馈与 L0→L5 验收约束）。Assessment B：URL 扫描 1440 与 390 均 **0 findings**；静态 0 warnings。
- Heuristic 评分：1 4；2 4；3 4；4 4；5 3（层折叠时若有已选模块会保留其高亮关系，需重新点击才完全重置依赖说明——可通过再次点击标签或复位恢复）；6 4；7 3（无 25 模块搜索/方向键遍历）；8 4；9 3；10 4 → **37/40（Excellent）**。
- Findings：`F1 · P2` 跨多层 `depends_on` 曲线默认仍会穿过中间层带（已压至 0.06 透明度，并提供"依赖连线"开关与选中高亮；open，后续可做 lane 路由）；`F2 · P2` 无模块搜索与方向键移动（open）；`F3 · P3` 品牌标光学左对齐 13.6px 建议（open，optical 判定）。本轮已修复（fixed）：六个巨大菱形与伪 3D 厚度（P1）；模块挤在菱形内（P1）；侧栏压缩导致 SVG 文本过小（P1 → 改为全宽 SVG + 图下双列详情，节点字 12–13px、状态 11px）；层聚焦弱化被 GSAP 内联 opacity 覆盖（P1）；移动端卡片嵌套 `nested-cards`（P2）；层标签无名称/职责可读性（P2）；移动手风琴未用 HTML 而是缩微 SVG（P2，按任务书改为可展开纵向结构）。

### 7.4 端到端流程页 critique

`⚠️ DEGRADED: single-context (no isolated sub-agent; sequential inline run)`

- 目标：`docs/delivery.html`。设计特异性：**为 Kynorbit 而作**（VS001 七站真实证据、F1 只归点云、Mesh 非水密无官方 F1、验收 WAITING_USER）。Assessment B：URL 1440 1 warning（数据驱动 `repeated-container-text` "DONE"）+ 2 advisories；390 0 warnings + 2 advisories；静态 0 warnings。
- Heuristic 评分：1 4；2 4；3 4；4 4；5 4；6 4；7 3（无阶段深链）；8 4；9 3；10 4 → **37/40（Excellent）**。
- Findings：`F1 · P3` 真实 5 个 DONE 站点导致检测器重复文本告警（不改数据，open 记录为已接受例外）；`F2 · P3` 无阶段深链（open）；`F3 · P3` 少数图注存在孤字换行 straggler advisory（open）。本轮已修复（fixed）：任务行 11px 正文与 10px 依赖说明（P2，改为 13px / 12px）；图注 `figcaption span` 11px（P2，改 13px）；`.sp-status-note` 带背景边框造成的 `nested-cards`（P2，改为纯文本说明）；图签贴边 `cramped-padding`（P3，加容器内边距）。

### 7.5 polish 与 audit 汇总

- **polish 实际落地**：`overused-font` → IBM Plex Sans；skip-link 白底浅蓝字 1.7:1 → `--sp-ink` 深字（静态 `low-contrast` 清零）；`task-row p` 13px、`task-evidence` 12px、`figcaption span` 13px、`.small` 12px；移动端手风琴去卡片化（细线分隔行）、状态注记去边框底色（消除 `nested-cards`）；图签容器内边距 + 行内栅格对齐（`cramped-padding` 与 `measure align` 4px 错位清零）；`DESIGN.md` 补充 `spatial-sans` / `spatial-mono` 字体声明（消除 `design-system-font`）。
- **audit**：1440 与 390 八页全部无横向溢出（`overflow = 0`）；spatial 页正文对比度 **17.29:1**、h1 **18.64:1**，抽样次级文字 7.50–13.20:1；IBM Plex Sans 与 IBM Plex Mono 均通过 `document.fonts.check` 加载成功；移动触控按钮最小 44px 高 × 60px 宽；键盘 `:focus-visible` 2px 冰青轮廓、Enter/Space 激活节点；reduced-motion 下 4 个图解全部 `reduced-static`（step = total）且粒子层 `display:none`；0 console error。性能（本机 headless 仅记录）：DCL 17–114 ms，JS 传输约 257.5 KB，首页总传输约 1.97 MB、架构 0.61 MB、交付 2.60 MB（含真实证据图与字体）。

## 8. 浏览器验收与截图清单

**自动测试**：`node scripts/test_portal_browser.mjs` → **PASS**（Chrome 159.0.8154.58 headless）：8 路由、16 项版式检查（含 WCAG 对比度比值 ≥ 4.5、CSS 变量、无横向溢出）、25 张截图、0 console error；覆盖新旧架构选择器断言、播放/暂停/单步/重播/粒子运动、依赖开关与高亮、层折叠与复位、节点点击与键盘、交付流程真实媒体与点云/Mesh 切换、Stage 展开/依赖、实验与术语筛选、reduced-motion、无 JS 与错误回退、移动端纵向图与架构手风琴。

**对照截图与状态截图**（`09-dashboard/portal-preview/v3.1-spatial/`，对照页 [compare.html](portal-preview/v3.1-spatial/compare.html)）：

| 截图 | 尺寸 / 内容 |
|---|---|
| `{index,architecture,delivery}-hero-viewport.jpg`（before/after） | 1440×1000 桌面首屏前后对照 |
| `{index,architecture,delivery}-desktop.jpg`（before/after） | 1440 宽整页：首页 7,929→8,727 px、架构 2,933→3,710 px（全宽图 + 图下详情）、交付 6,501→6,631 px |
| `{index,architecture,delivery}-mobile.jpg`（before/after） | 390 宽整页移动端前后对照 |
| `architecture-{playing,selected,focus}.jpg`（before/after） | 架构播放中（GSAP 推进中）、模块选中（COLMAP + 依赖高亮）、层聚焦（展开 L2、折叠其余五层） |
| `delivery-{playing,selected}.jpg`（before/after） | 流程播放中、质量节点选中 |

## 9. 真实性与边界

未改动任何 `PROJECT-STATUS.json`、注册表、`HUMAN-ACCEPTANCE.json`、路线图、Backlog、实验产物或 `PRODUCT.md`。页面真实状态保持：Stage 2 Gate `NOT_PASSED`、VS2-04 `WAITING_USER`、R-001 `PARTIAL`、C-001 `REJECTED`、ETH3D `CC BY-NC-SA 4.0` 非商业研究、官方 F1@5cm `0.824972` 仅适用于 fused point cloud、Mesh 无官方 F1。本轮只改 3 个样本页，其余 5 页保留 V3 深色主题。

## 10. 未完成 / 待人工验收 / 风险

| 类别 | 内容 |
|---|---|
| **待人工验收** | 项目负责人对三页视觉效果的主观验收（Spatial 方向是否认可）与对 VS2-04 的独立视觉验收；自动测试与截图不替代人工验收。 |
| 全站未统一 | 其余 5 页仍为 V3 深色（`portal.css`）主题，跨页存在视觉风格差异；推广需负责人确认本轮方向后再做。 |
| 开放的设计发现 | 跨多层依赖曲线在默认态仍穿带（已低透明度 + 可开关 + 选中高亮）；无模块搜索/方向键遍历与阶段深链；品牌标 13.6px 光学对齐建议未改。 |
| delivery 1 条 warning | `repeated-container-text` "DONE" 6× 为真实数据重复，已记录为已接受例外。 |
| 字体覆盖 | 自托管 latin 子集只覆盖拉丁字母与数字，中文使用系统 CJK 字体；在缺少苹方/微软雅黑的极简 Linux 环境会回退到其他无衬线字体（不影响可读性）。 |
| 未做真机/跨浏览器 | 仅 Chromium 159 headless（1440 与 390 视口），未测 Safari / Firefox / 真机 GPU 性能。 |

## 11. 文件变更与回滚

- 新增/重命名：`docs/assets/portal-spatial.css`、`portal-spatial.js`（由 `portal-blueprint.*` 重命名并改写）；`docs/assets/fonts/`（IBM Plex Sans/Mono woff2 与 3 个许可文本）。
- 修改：`docs/assets/portal.js`（首页 Hero/证据链、紧凑图签 Masthead、挂载名 `KynorbitSpatial`）、`scripts/generate_dashboard.py`（`data-sheet="spatial"`、`theme-color`、加载新 CSS/JS）、`scripts/validate_portal.py`（新资源/字体校验）、`scripts/test_portal_browser.mjs`、`.github/workflows/validate.yml`、`docs/data/portal-content.json`（架构标题与说明）、`DESIGN.md`、`docs/README.md`、`09-dashboard/PORTAL-V3-DESIGN.md`、`PORTAL-V3-SKILLS.md`、`09-dashboard/PORTAL-V3-CORRECTION-REPORT.md`（旧文件链接固定到提交 `23e3269`）、`09-dashboard/portal-preview/README.md`，以及重新生成的 `docs/*.html` 与 `09-dashboard/PORTAL-V3.1-SPATIAL-REFINEMENT-REPORT.md`、`09-dashboard/portal-preview/v3.1-spatial/`。
- 回滚：关闭或不合并本 PR 即可保持线上 V3.0 蓝图样板不变；若合并后需回滚，执行 `git revert -m 1 <merge-commit>`（squash 合并则 `git revert <squash-commit>`）并等待 Pages 部署。

## 12. 复现命令

```bash
python scripts/generate_dashboard.py --check
python scripts/validate_portal.py
python scripts/validate_program.py
node --check docs/assets/portal.js && node --check docs/assets/portal-spatial.js && node --check scripts/test_portal_browser.mjs
CHROME_PATH="<chrome>" PORTAL_EVIDENCE_DIR="<dir>" node scripts/test_portal_browser.mjs
python -m http.server 8000 --directory docs
```
