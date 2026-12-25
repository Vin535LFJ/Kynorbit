# Kynorbit Portal V3 — 视觉重构纠偏报告（2026-12-26）

> 分支：`feat/portal-v3-visual-correction`（基于 `master` `2d6ed23`）。**本 PR 未合并**，等待项目负责人审查与授权。
> 旧/新截图对照：[portal-preview/v3-correction/compare.html](portal-preview/v3-correction/compare.html)
> 设计系统：[DESIGN.md](../DESIGN.md) · 产品事实：[PRODUCT.md](../PRODUCT.md) · 上一轮记录：[PORTAL-V3-DESIGN.md](PORTAL-V3-DESIGN.md) / [PORTAL-V3-SKILLS.md](PORTAL-V3-SKILLS.md)

## 0. 结论速览

- **真正换了构图，不是换 CSS**：首页、技术架构、当前交付三页改用全新的「技术蓝图与标本（Technical Blueprint & Specimen）」版式——冷灰蓝图纸底 `#edf2f7` + 深墨 `#102334` + 钴蓝 `#0b4ea2` + 信号橙 `#d9481f`，工程图签式 Masthead、等距投影 6 层板架构图、可播放 7 站重建流水线 + 真实材料胶片条、真实证据标本展台；旧的深色卡片墙 / 横向色带信息图 / CSS 网格流程全部移除（浏览器测试断言旧选择器计数为 0）。其余 5 页（目标与战略、总体路线、实验地图、项目组合、术语与 FAQ）保持 V3 深色主题不变。
- **真正的 GSAP 时间轴图解引擎**：本地内置 GSAP 3.13.0（`docs/assets/vendor/gsap/gsap.min.js`，72,435 字节，SHA-256 `96c01b81f44a3290e2b4532f55e2c9534b2adc43273a19f3756b2cb41f0fd0b6`；**Webflow GSAP Standard License，不是 MIT**，许可全文与摘要见 [LICENSE.txt](../docs/assets/vendor/gsap/LICENSE.txt)）。任务书 7 项能力（节点依次出现、连接线动态绘制、数据流沿连接线运动、流程节点依次点亮、播放/暂停/重播/单步、点击节点看输入/输出/职责/状态/证据、Stage 路线图展开与依赖）逐条实现并有浏览器断言。
- **Impeccable v4.13.20 与 Hallmark v2.0.0 均真实调用**：`detect`（静态 + 真实浏览器 URL × 2 视口）、`measure align`、`impeccable context`、`sloplint`（CSS 单独 + 3 页渲染快照）均有命令与结果；结果与误报判定见 §3、§9。
- **浏览器验收通过**：`node scripts/test_portal_browser.mjs` → **PASS**（8 路由 × 1440/390 共 16 项版式检查、21 张截图、0 console error，Chrome 159.0.8154.58 headless）。`python scripts/generate_dashboard.py --check`、`validate_portal.py`、`validate_program.py` 全部 PASS。
- **没有改任何项目事实**：Stage 2 Gate 仍为 `NOT_PASSED`、VS2-04 仍为 `WAITING_USER`、R-001 人工视觉验收仍为 `PARTIAL`、C-001 `REJECTED`、ETH3D 仍为 `CC BY-NC-SA 4.0` 非商业研究；未改注册表状态、战略、路线图、实验结论、人工验收记录、数据许可。

### 0.1 哪些真的变了 / 哪些动画真的在动 / 哪些只是静态

| 类别 | 内容 |
|---|---|
| 真实改变的页面构图 | 首页：图签 Masthead + 全宽「核心工作闭环」图解 + 真实标本展台（4 个真实视图切换）+ 输入/处理/输出制图栏 + Stage 0–4 依赖时间轴（可展开）+ 实验状态台账表格（7 行）+ 当前交付/下一 Gate 两栏；**旧版的能力卡片网格、阶段卡片、Hero 指标条全部删除**。技术架构：等距 6 层板 + 25 模块 + 31 条 `depends_on` 曲线 + 7 条跨层数据流边（主干 5 + 反馈 1 + 约束 1），点击模块看详情、点击层标签聚焦缩放并显示该层模块，**旧的 6 条横向色带信息图删除**。当前交付：7 站流水线（每站自绘符号 + 状态环 + 连接线绘制 + 数据粒子）+ 7 格真实材料胶片条 + 两栏阶段详情（真实图片/指标/输入/输出/证据）+ 预处理对齐误差 SVG + 质量评价点云/Mesh 报告切换，**旧的 CSS 网格流程与静态箭头删除**。 |
| 真实在动的动画（GSAP timeline） | 节点/层板/站点依次出现（`opacity` stagger）；连接线 `strokeDashoffset 1→0` 动态绘制；`.bp-particle` 圆点沿 `path.getPointAtLength()` 持续运动；播放中自动跟随并切换阶段详情与胶片条高亮；层聚焦 `viewBox` 缓动缩放；Stage 刻度与依赖弧依次点亮并自动展开当前阶段。 |
| 真实可用的交互 | 播放 / 暂停 / 单步 / 重播 / 复位（`data-state` ∈ idle / playing / paused / stepping / complete / reduced-static，`data-step`、`data-total`、`.bp-progress` 同步）；节点/站点/刻度 点击与键盘 Enter/Space；依赖芯片跳转；标本 4 视图切换；胶片条点击；点云/Mesh 报告切换；双击空白恢复跟随；`prefers-reduced-motion` 直接落到完整静态态并隐藏粒子。 |
| 只是静态的（有意为之） | 图签（titleblock）中的状态读数、实验台账表格、跨层接口/数据对象/五类状态/人工验收/测量日志表格、对齐误差 SVG（静态真实数值图）、Stage 展开后的文字详情、页脚构建身份——这些是"记录型"内容，不做动画，避免动画暗示未经证实的进度。 |
| 真实调用但受环境限制的 | Impeccable `critique` 未使用隔离 sub-agent（单上下文顺序执行），按规范在每页 critique 开头标注 `⚠️ DEGRADED: single-context (...)`，未写入 `.impeccable/critique` 快照；Impeccable 引擎下载（`scripts/impeccable context`）在本机失败，改用 npm 包内置二进制（`@impeccable/cli-windows-x64`）执行 `context` / `measure align`；Hallmark `sloplint --render` 未用（需 puppeteer），改用 Playwright 渲染快照 + 静态 `sloplint`。 |

## 1. 任务书要求 → 交付对照

| 任务书要求 | 实际状态 | 证据 |
|---|---|---|
| 必须真正使用 Impeccable 和 Hallmark，有真实调用记录与结果 | 已执行，见 §3 | 命令、退出码、JSON 摘要、误报核对 |
| Hallmark 重新设计首页 / 技术架构 / 当前交付；至少两个明显不同方向；消除模板化卡片 | 3 个方向（A 采用 / B、C 拒绝），见 §4；三页卡片网格计数 0 | §4、§9 |
| Impeccable 建立设计系统、统一 Token；检查字体、留白、层级、构图；三页分别 critique / polish / audit；定义动效规则 | 新增 blueprint sheet Token（写入 [DESIGN.md](../DESIGN.md)）；三页分别 critique / polish / audit 见 §9；动效规则见 §9.6 | §5、§9 |
| 改页面构成，不只是 CSS 变量 | 三页模板函数重写；旧选择器计数为 0 的测试断言 | [portal.js](../docs/assets/portal.js)、[test_portal_browser.mjs](../scripts/test_portal_browser.mjs) |
| 首页：新 Hero、真实标本/场景展示、核心工作闭环图形化、更少重复卡片、突出当前真实交付与下一目标 | 图签 Masthead；全宽闭环图解（7 站，状态绑定）；真实标本展台（4 真实视图）；台账表格替代卡片；当前交付 + 下一 Gate 两栏 | §7.1、compare.html |
| 技术架构：真正图形化六层图，层级关系 / 依赖 / 数据流；模块点击 / 聚焦 / 详情；非六个横向信息卡 | 等距 6 层板 + 25 模块 + 31 依赖曲线 + 7 跨层边；模块点击/键盘、层聚焦缩放 + 层详情 | §7.2、`architecture-focus-L3.jpg` |
| 当前交付：真实重建流水线，展示真实实验材料与中间结果；状态连真实证据；可播放与单步切换 | 7 站 GSAP 流水线 + 7 格真实材料胶片条（输入照片、重建截图、质量报告、Scene/Runtime 面板、点云+GLB、Mesh 诊断）+ 对齐误差 SVG + 证据路径 | §7.3、`delivery-playing.jpg`、`delivery-quality-mesh.jpg` |
| 真正动态的 Diagram Engine（SVG + GSAP；7 项清单） | 全部实现，逐条见 §6 | `portal-blueprint.js`、测试断言 |
| 只优先完成首页 / 技术架构 / 当前交付 | 只改这 3 页为 blueprint sheet；其余 5 页仍为 V3 深色（`data-sheet="v3"`） | `docs/*.html` 的 `body[data-sheet]` |
| 每个样本页：设计目标、页面结构、核心视觉、动效交互、真实浏览器截图、实现文件、技术说明 | §7 逐页给出；截图在 `portal-preview/v3-correction/after/` | §7 |
| 严格浏览器验收（1440 / 390、首屏、整页、架构动画、流程播放/单步、节点点击详情、reduced-motion、性能、console） | 全部执行，见 §10 | `test_portal_browser.mjs` 输出 |
| 提供旧版与新版截图对照；若构图/层级/图形高度相似不能算完成 | 首屏 1440×1000、整页、390 三组前后对照 + 5 个新交互状态 | [compare.html](portal-preview/v3-correction/compare.html) |
| 先查远端分支/PR/CI/部署，复用现有工作，不重复建分支/PR | 已核查：远端仅 `master`（`2d6ed23`），0 开放 PR，Program Validation 与 Pages Deploy 在 `2d6ed23` 均 success；本任务仅新建 1 个分支、将开 1 个 PR | §11 |
| 不改变战略、实验结论、Gate、许可、验收状态；未授权不合并 | 全部未改；PR 不合并 | §11 |

## 2. 变更总览（文件与行为）

| 文件 | 行为 |
|---|---|
| [docs/assets/portal-blueprint.css](https://github.com/Vin535LFJ/Kynorbit/blob/23e32694ed659d3ef7ff9980be6599dd20d44ad7/docs/assets/portal-blueprint.css)（新，31.2 KB） | 新增 `blueprint` sheet：Token（`:root`）、`body[data-sheet="blueprint"]` 覆盖、Masthead/图签、`.bp-diagram` 图解外壳、SVG 节点/板/边/粒子、标本展台、胶片条、Stage 展开、台账表格、移动端与 reduced-motion 规则。文件头含 Hallmark stamp 注释。 |
| [docs/assets/portal-blueprint.js](https://github.com/Vin535LFJ/Kynorbit/blob/23e32694ed659d3ef7ff9980be6599dd20d44ad7/docs/assets/portal-blueprint.js)（新，76.9 KB） | GSAP 图解引擎：`window.KynorbitBlueprint = { mountLoop, mountArchitecture, mountPipeline, mountStages }`；共享 `createTimelineEngine`（播放/暂停/单步/重播/复位/进度/状态机）、`bindShellEvents`（事件委托）、`observeLayout`（断点重排）。 |
| [docs/assets/vendor/gsap/gsap.min.js](../docs/assets/vendor/gsap/gsap.min.js) + [LICENSE.txt](../docs/assets/vendor/gsap/LICENSE.txt)（新） | 本地内置 GSAP 3.13.0（官方 jsDelivr 分发文件，未修改）与其 Webflow GSAP Standard License 文本；无远程 CDN 请求。 |
| [docs/assets/evidence/](../docs/assets/evidence/SOURCES.md)（新，7 张真实证据图 + SOURCES.md） | 从仓库真实产物复制：`source-photos.jpg`、`fused-pointcloud.png`、`glb-preview.png`、`both-overlay.png`、`quality-pointcloud.png`、`quality-mesh.png`、`runtime-panels.png`；来源路径、许可（CC BY-NC-SA 4.0 非商业研究）与"未使用 Known-Pose 预览图"说明见 SOURCES.md。 |
| [docs/assets/portal.js](../docs/assets/portal.js)（改） | 仅重写 `home()`、`architecture()`、`delivery()` 三个渲染函数与 `wire()` 中的挂载；新增 `bpMasthead / bpTitleblock / homeSpecimen / experimentLedger`；其余 5 页渲染函数未动。 |
| [docs/data/portal-content.json](../docs/data/portal-content.json)（改） | 25 个架构模块增加 `short` 标签；`delivery_flow.nodes` 增加 `media / media_caption / media_alt / media_label / media_alt_label`；新增 `work_loop`（7 节点，各自 `status_source`）。 |
| [scripts/generate_dashboard.py](../scripts/generate_dashboard.py)（改） | 新增 `build_work_loop()`（解析 `status_source`、校验证据文件存在、注入 `command-center.json`）；`html_shell` 加载 `portal-blueprint.css`、本地 GSAP、`portal-diagrams.js`、`portal-blueprint.js`、`portal.js`，并按页面写 `data-sheet="blueprint"`（3 页）或 `"v3"`（5 页）与 `theme-color`。 |
| [scripts/validate_portal.py](../scripts/validate_portal.py)（改） | 校验 `work_loop` 7 节点与状态来源、`delivery.flow.nodes[].media` 文件存在、页面 shell 含 GSAP 与 `portal-blueprint.js`。 |
| [scripts/test_portal_browser.mjs](../scripts/test_portal_browser.mjs)（改） | 对比度改为计算 WCAG 对比度（不再要求深底浅字）；新增 GSAP 引擎断言（引擎标识、时间轴推进、暂停冻结、单步 +1、重播、粒子运动/静止、`strokeDashoffset` 归零、节点点击/键盘、层聚焦 viewBox 与层详情、真实媒体加载与切换、对齐 SVG、胶片条、Stage 展开/折叠）；其余 5 页断言保持。 |
| [.github/workflows/validate.yml](../.github/workflows/validate.yml)（改） | JS 语法检查增加 `portal-diagrams.js`、`portal-blueprint.js`。 |
| [DESIGN.md](../DESIGN.md)（改） | frontmatter 增加 `bp-*` 颜色 Token；正文增补 "Blueprint Sheet (sample pages)" 小节、更新动效与 Diagram 规范（GSAP 引擎）、更新 Hallmark / Impeccable 本轮记录。 |
| [docs/README.md](../docs/README.md)（改） | 更新资源与栈说明（本地 GSAP、blueprint 资源、证据图）、三页信息架构描述、浏览器测试描述。 |
| [09-dashboard/PORTAL-V3-SKILLS.md](PORTAL-V3-SKILLS.md)、[PORTAL-V3-DESIGN.md](PORTAL-V3-DESIGN.md)（改） | 追加第二轮（视觉重构纠偏）调用记录与指针。 |
| [09-dashboard/portal-preview/README.md](portal-preview/README.md)、`portal-preview/v3-correction/`（新） | 追加纠偏对照说明；`before/`（9 张旧版截图，取自 `2d6ed23`）、`after/`（14 张新版截图）、`compare.html`。 |
| 生成的 `docs/*.html`、`docs/data/command-center.json` | 由 `generate_dashboard.py` 重新生成（含 `work_loop` 与新脚本引用）。 |

## 3. 技能真实调用记录

### 3.1 Impeccable v4.13.20（Apache-2.0，官方 commit `dfc1d237aa85aace4f0a0b5d3dfd14a41626803a`）

安装位置 `.workbuddy-ai/skills/impeccable/`（上一轮已安装，本轮未改版本）。调用方式与结果：

| 调用 | 对象 | 结果 |
|---|---|---|
| `scripts/impeccable context`（skill 自带启动器） | 本机 | 下载引擎二进制失败（`schannel: server closed abruptly`，exit 127）→ 按 skill 文档的启动器不可用回退：直接读取 `PRODUCT.md`、`DESIGN.md` 与 `reference/*.md` |
| npm 包内置二进制 `impeccable context`（`npx` 缓存 `@impeccable/cli-windows-x64`） | 仓库 | 成功返回 `PRODUCT.md` 结构化上下文（平台、用户、品牌承诺等） |
| `impeccable measure align <url> --viewport 1440x900` | index / architecture / delivery | 每页 1 条：建议将 38px 圆角 `brand-mark` 再左移 13.7px（光学对齐）；DOM 实测 `brand-mark` 与 `h1` 左边缘同为 `x=100`，判定为圆角图标光学建议，记录为 P3 未改 |
| `npx --yes impeccable@4.13.20 detect --json docs/`（静态） | `docs/` | exit 0；**0 warnings**，182 条非阻塞 `design-system-*` advisory（color 93 / font-size 69 / radius 20） |
| `npx --yes impeccable@4.13.20 detect --json docs/index.html docs/architecture.html docs/delivery.html`（静态） | 3 个样本页 | exit 0；**0 warnings**，3 条 advisory（radius） |
| `npx --yes impeccable@4.13.20 detect --json <url> --viewport 1440x900 / 390x844`（真实浏览器渲染） | index | 1440：**0 warnings**，1 advisory（straggler）；390：**0 warnings**，3 advisories |
| 同上 | architecture | 1440：**0 findings**；390：**0 findings** |
| 同上 | delivery | 1440：**1 warning**（`repeated-container-text`："DONE" 在 `.bp-diagram` 内出现 6 次）+ 3 advisories；390：**0 warnings**，1 advisory |

- **唯一剩余 warning 的裁决**：delivery 流水线 7 站中有 5 站（输入素材、预处理与对齐、重建、场景包、Runtime 与 Viewer）在权威注册表中确实是 `DONE`，第 6 处是详情面板的状态徽章。重复是真实状态本身，删改会隐藏或伪造状态；记录为**已接受例外**（与上一轮 gate 67 豁免同类）。
- **critique 的降级说明**：`reference/critique.md` 要求 Assessment A（设计评审）与 B（检测器/浏览器证据）由两个隔离 sub-agent 执行；本会话在单上下文中顺序执行（先 A 后 B，检测器结果不参与 A 的评分），按规范在每页 critique 首行标注 `⚠️ DEGRADED: single-context (no isolated sub-agent; sequential inline run)`，并按 delegated 规则跳过 `.impeccable/critique` 快照持久化。
- 其它工作流（上一轮已完成 `init` / `document` / `shape` / `extract`；本轮执行）：`animate`（§6、§9.6）、`adapt`（390 纵向布局、触控 44px、无横向溢出）、`optimize`（本地 vendored GSAP、无远程请求、JS 传输 252,742 B）、`critique` / `polish` / `audit`（§9）。

### 3.2 Hallmark v2.0.0（MIT，官方 commit `04977e15f3dfd6ee4b74c887dac3eb52665d6c92`）

| 调用 | 对象 | 结果 |
|---|---|---|
| `node .workbuddy-ai/skills/hallmark/scripts/sloplint.mjs docs/assets/portal-blueprint.css --genre modern-minimal --json` | 新 blueprint 样式表 | exit 0；**0 FAIL / 0 REFLEX / 0 WARN**（Token 化颜色、4px 间距、`:active` / `:disabled`、stamp 注释、无卡片网格 / eyebrow / 侧边条 / 彩色 glow） |
| `sloplint.mjs <3 个渲染快照>.html --genre modern-minimal --json`（Playwright 渲染完成态 + 内联 `portal.css` + `portal-blueprint.css`） | 3 个样本页 | 468 FAIL / 348 REFLEX / 20 WARN。其中**新 blueprint 选择器仅 10 条**：4× gate 67（`ACTIVE / 活动中` 图例与状态文案中的机器码，属必需的状态码）+ 6× gate 40 对比度告警（sloplint 无法解析 `var()`，浏览器实测 `.bp-legend-item` 9.71:1、`.bp-status-note` 9.07:1、`.evidence-figure figcaption` 7.56:1，全部 ≥ AA → 误报）。其余 826 条来自被内联的**既有 V3 `portal.css`**（gate 48 颜色字面量 432、24b 间距 345、67 大写 31、41 深底未设文字色 6、64 等宽 3、40 对比度 3、F24 3、58 字数 2、19 破折号 1），属于上一轮已记录的豁免类别，本轮未改 `portal.css` |
| 方向探索（`references/direction.md`、`references/redesign.md`） | 3 页 | 见 §4；采用方向 A，避开 "Spent" 清单 |
| 反模板 / 内容保留 | 3 页 | 保留全部原有内容（7 个实验、5 个 Stage、全部状态区分与限制条目）；卡片网格 0；eyebrow 0；每个 Masthead 只保留 1 个填充按钮（次按钮改 `btn ghost`）；新文案不再使用 `·` 元串（改 `：` 或 `/`）；破折号仅剩 1 条来自注册表数据的 `plain_explanation`（未改数据） |

> 冲突裁决沿用上一轮：`PRODUCT.md` 与权威注册表事实 > `DESIGN.md` 锁定系统 > Impeccable 工作流建议 > Hallmark 方向/反模板规则；机器状态码大写（gate 67）与中文按字计词的字数预算（gate 58）按上一轮豁免记录处理。

## 4. Hallmark 方向探索（≥2 个明显不同方向）

| 方向 | 描述 | 裁决 |
|---|---|---|
| **A. 技术蓝图与标本（Technical Blueprint & Specimen）** | 冷灰蓝图纸底 + 深墨文字 + 钴蓝主色 + 信号橙只用于反馈/风险；工程图签式 Masthead（标题 + 5 行真实状态读数）；等距投影 6 层板；真实实验产出作为"标本"陈列在深色视窗中；数据用制图栏与台账表格表达；4px 栅格、无卡片墙、无圆角堆叠。 | **采用** |
| B. 空间工作台（Spatial Workbench） | 全屏深色 Viewer 画布 + 悬浮 Inspector；图解浮在 3D 画布上，状态以 HUD 形式叠加。 | 拒绝：与上一轮 V3 深色观测台过于接近（正是负责人批评的"原来的网站换 CSS"风险）；"深色 + 发光"命中 Hallmark Spent 清单；真实 Viewer 截图本身是深色，会与画布混为一体削弱"标本"辨识；移动端悬浮面板成本高 |
| C. 图纸档案（Archive Sheet） | 纯黑白线稿、无色彩语义、衬线印刷体。 | 拒绝：丢失状态语义色（DONE / PARTIAL / WAITING_USER）与品牌辨识度；中文衬线在 390 宽下可读性下降 |

**方向 A 对照 Hallmark "Spent" 清单的自检**：纸面是冷钢蓝 `#edf2f7`，不是米色/奶油；强调色是钴蓝 `#0b4ea2`，不是陶土/赤陶；Hero 不是"左标题右图片"分栏，而是"标题 + 图签 + 下方全宽图解"；没有 3 步卡片；没有把 hairline 标签/值行当首页主体（仅图签内 5 行，且每行是真实状态）；没有近黑底霓虹强调。

## 5. 设计系统与 Token

- **双 sheet 结构**：`body[data-sheet="blueprint"]`（首页 / 架构 / 交付）加载 `portal-blueprint.css`；`body[data-sheet="v3"]`（其余 5 页）保持 `portal.css` 的 V3 深色系统。两个 sheet 共享 `portal.css` 的字体变量、图标与基础组件；blueprint 覆盖 header、按钮、徽章、callout、任务行、页脚、错误/无脚本回退的配色，保证浅底可读。
- **颜色 Token**（`portal-blueprint.css :root`，已同步到 [DESIGN.md](../DESIGN.md) frontmatter）：`--bp-bg #edf2f7`、`--bp-surface #ffffff`、`--bp-ink #102334`、`--bp-muted #3d5366`、`--bp-line #c3d0dc`、`--bp-cobalt #0b4ea2`、`--bp-orange #d9481f`、`--bp-teal #0d6e6e`，以及由它们派生的一次性 tint Token（`--bp-tint-*`）。
- **语义色**：状态色仍按语义固定（DONE 绿 / ACTIVE 蓝 / PARTIAL·WAITING 琥珀 / REJECTED·BLOCKED 红 / PLANNED 灰蓝），颜色从不单独承载状态——节点同时有状态文字与 `data-status`。
- **排版**：`--font-sans`（系统 UI + CJK）用于标题正文，`--font-mono` 用于编号、数值、机器状态码与路径；正文 13–15px，界面标签 12px，SVG 机器码 11px 等宽，详情编号 12px；`h1/h2/h3` 使用 `text-wrap: balance`，段落 `text-wrap: pretty`。
- **间距**：4px 栅格（`sloplint` 0 条 24b）。
- **对比度（浏览器实测）**：blueprint 页正文 14.21:1、h1 14.21:1；次级文本 7.56–9.71:1（`.bp-legend-item` 9.71、`.bp-status-note` 9.07、`.bp-media-cap` 7.55、`.bp-mm small` 5.53、`.bp-kv-list dt` 7.10、`.evidence-figure figcaption` 7.56）——全部 ≥ WCAG AA 4.5:1。V3 深色页保持 19.1:1（对深色画布）。
- **触控**：390 宽下 blueprint 图解按钮最小 44px 高 × 50px 宽（浏览器实测）。

## 6. 图解引擎：SVG + GSAP 3.13.0

**选型**：任务书偏好 SVG + GSAP；三张图的拓扑规模（7 站闭环 / 6 层 25 模块 + 31 依赖 / 7 站流水线 / 5 阶段路线）用纯 SVG 布局即可表达，未引入 Cytoscape.js；没有真实 3D 数据价值需求，未引入 Three.js。Motion（framer-motion）不需要：状态切换由 `data-state` 属性 + CSS 完成，时间轴统一由 GSAP 控制。

**许可**：GSAP 3.13.0 使用 Webflow GSAP Standard License（**非 MIT**）：允许在网站、Web 应用、数字界面中使用、复制与展示；禁止用于与 Webflow 竞争的可视化无代码动画构建器。Kynorbit 属于允许用途；许可文本保存在 [docs/assets/vendor/gsap/LICENSE.txt](../docs/assets/vendor/gsap/LICENSE.txt)。

**共享控制器 `createTimelineEngine`**：

- 时间轴：`gsap.timeline({ paused: true, onUpdate, onComplete })`，每个逻辑步骤落在整数时间点 `i`；`Math.floor(tl.time())` = 已完成步数；末尾零时长回调把 `duration` 钉在 `total`。
- 状态机：`data-state` ∈ `idle`（复位） / `playing` / `paused` / `stepping`（单步补间 0.32s） / `complete`（自然播完） / `reduced-static`（降低动效直接终态） / `static-fallback`（无 GSAP 静态终态）。`data-step` / `data-total` / `.bp-progress` 文本同步。
- 单步：`gsap.to(proxy, { t: next, duration: 0.32, ease: "power2.out", onUpdate: tl.time(proxy.t) })`，落到下一步并进入 `paused`；播放速度 `timeScale(1.2)`。
- 粒子：每条连接线一个 `.bp-particle` 圆点，`gsap.to(state, { p: start+1, repeat: -1, ease: "none", paused: true, onUpdate: 用 getPointAtLength 定位 })`；`play()` 时 `play()` 所有粒子 tween，`pause()` / 完成 / 降低动效时 `pause()`；`prefers-reduced-motion` 下 `.bp-particle-layer{display:none}`。
- 事件：点击/键盘委托在 `.bp-stage`（SVG 重绘后监听不丢）；工具按钮、媒体切换、依赖芯片委托在 `.bp-diagram`；`<g role="button" tabindex="0" aria-label>` 支持 Enter / Space。
- 断点：`ResizeObserver` 在 760px 上下切换桌面/纵向布局，重绘 SVG 后按当前状态恢复（播放中继续播放，否则停在当前步）。
- 无 GSAP 时：`jumpTo(total, "static-fallback")`，图形完整可读；无 JS 时 `<noscript>` 回退。

**任务书 7 项逐条**：

| # | 要求 | 实现 | 断言 |
|---|---|---|---|
| 1 | 架构节点依次出现 | 按层 `tl.fromTo(slab, {opacity:.34},{opacity:1}, at)` + 该层节点 `stagger 0.055`；层标签同步；`data-step` 0→6 | 测试：step 1 后 `.bp-slab.is-lit` ≥ 1；播放推进 step ≥ 2 |
| 2 | 连接线动态绘制 | `pathLength="1"` + `strokeDasharray:1` + `strokeDashoffset 1→0`（0.85s `power1.inOut`），跨层主干边按源层时间点点亮 | 测试：已点亮边 `stroke-dashoffset` 绝对值 < 0.05 |
| 3 | 数据流沿连接线运动 | 每边一个 `.bp-particle`，`getPointAtLength` 定位，GSAP 循环 tween | 测试：播放中 650ms 内坐标变化；暂停后 650ms 坐标不变 |
| 4 | 端到端流程节点依次点亮 | 7 站 `.bp-station` 依次 `is-lit` / `is-current`；自动跟随时详情与胶片条高亮同步 | 测试：进度文本 `步骤 X / 7` 推进；未完成状态仍为 PARTIAL / WAITING_USER |
| 5 | 播放、暂停、重播、单步 | `[data-action=play|pause|step|replay|reset]`；单步 `data-step` +1；重播从 0 开始 | 测试：reset → 0；step → 1 → 2；play 推进；pause 后 900–1100ms 进度不变；replay 进入 playing |
| 6 | 点击节点看输入、输出、职责、状态、证据 | 详情面板：编号 + 状态徽章 + 状态解释 + 职责 + 输入 + 输出 + 组件/指标 + 证据路径（生成器校验存在） | 测试：点击 `execute` / 键盘 Enter `organize` / 点击 `colmap` / 键盘 Enter `viewer`；依赖芯片跳转 `preflight` |
| 7 | Stage 路线图阶段展开与依赖 | `mountStages`：Stage 0–4 刻度 + 依赖弧 + 5 个 `<details>`（出口 Gate / 前置依赖原文 / 关键模块 / 主要交付）；默认展开 IN_PROGRESS 的 Stage 2；点击刻度折叠/展开 | 测试：5 个刻度；点击 Stage 2 折叠再展开；详情含"出口 Gate"、"前置依赖"、"Stage 1" |

## 7. 三个样本页设计说明

### 7.1 首页（`docs/index.html`，`data-sheet="blueprint"`）

- **设计目标**：让访客在首屏 3 分钟内看懂"Kynorbit 做什么、现在在哪、证据是什么、下一步是什么"，并且一眼看出这是为 3D 工程平台设计的页面，而不是通用 SaaS 首页。
- **页面结构**（自上而下）：
  1. **图签 Masthead**：标题「三维世界的创造、重建与审查系统」+ 一句定位 + 3 个操作（1 个主按钮 + 2 个 ghost）；右侧工程图签 5 行：当前阶段 `Stage 2 / IN_PROGRESS`、Stage 2 Gate `NOT_PASSED`、人工审查 `VS2-04 WAITING_USER / R-001 PARTIAL`、当前切片 `VS001 / ETH3D delivery_area`、数据许可 `CC BY-NC-SA 4.0（仅非商业研究）`。
  2. **核心工作闭环（`#work-loop-diagram`，`mountLoop`）**：7 站椭圆闭环（目标与约束 → 权利与预检 → 专业工具执行 → 场景组织 → Runtime 与体验 → 评价与人工验收 → 交付与迭代），中心为当前阶段徽标（Stage 2 / IN_PROGRESS / Gate NOT_PASSED），橙色反馈弧回到目标；每站状态由生成器解析（ACTIVE / PARTIAL / DONE / WAITING_USER）。
  3. **真实标本展台**：左侧深色视窗展示真实产物，4 个视图切换（点云 + GLB 同框、融合点云、派生 GLB 预览、Viewer 全界面）；右侧说明"证明了什么、没证明什么"（44/44 注册、F1@5cm 0.824972 仅 fused point cloud、Mesh 非水密无官方 F1、R-001 PARTIAL / VS2-04 WAITING_USER）+ Stage 2 Gate 警示 + 进入流水线按钮。
  4. **输入 / 处理 / 输出**：三栏制图栏（2px 顶线），列真实输入形态、处理环节与输出形态。
  5. **Stage 0 至 Stage 4 阶段路线（`#home-stages-diagram`，`mountStages`）**：标尺刻度 + 阶段点 + 依赖弧 + 5 个可展开阶段条目 + A 至 E 能力域 chips。
  6. **实验状态台账**：7 个实验的表格（编号 / 实验与问题 / 当前真实状态 / 下一 Gate），替代旧版卡片网格。
  7. **当前交付与下一 Gate**：两栏——左列 Stage 2 任务（VS2-01…VS2-06 真实状态），右列下一 Gate 必须条件 + 不误读状态警示 + 继续阅读。
- **核心视觉**：工程图签、刻度标尺、等距/闭环图解、深色标本视窗与浅色图纸的强对比、等宽状态码、橙色只用于反馈闭环与警示。
- **动效与交互**：闭环图解自动播放（7 步，约 5.8s），完成后停在 `complete`；播放/暂停/单步/重播/复位；点击节点看职责/输入/输出/状态解释/证据；Stage 时间轴播放时自动展开当前阶段，点击刻度折叠/展开；标本视图切换。
- **实现文件**：[docs/index.html](../docs/index.html)、[portal.js](../docs/assets/portal.js)（`home / bpMasthead / bpTitleblock / homeSpecimen / experimentLedger`）、[portal-blueprint.js](https://github.com/Vin535LFJ/Kynorbit/blob/23e32694ed659d3ef7ff9980be6599dd20d44ad7/docs/assets/portal-blueprint.js)（`mountLoop / mountStages`）、[portal-blueprint.css](https://github.com/Vin535LFJ/Kynorbit/blob/23e32694ed659d3ef7ff9980be6599dd20d44ad7/docs/assets/portal-blueprint.css)、[portal-content.json](../docs/data/portal-content.json)（`work_loop`）。
- **技术说明**：`work_loop` 7 个节点逐一绑定 `status_source`（`literal:ACTIVE` ×2、`experiment:R-001`、`task:VS2-01`、`task:VS2-03`、`human:R-001-VISUAL`、`task:VS2-04`），生成器解析后写入 `command-center.json`；证据路径不存在时生成失败（`ensure_repo_path`）。
- **与旧版差异**：旧版为深色背景上的 Hero + 4 个大数字指标 + 能力卡片网格 + 阶段卡片 + 实验卡片；新版删除全部卡片网格，用图签、闭环图解、标本展台、标尺时间轴、台账表格五种不同图形结构承载信息。整页高度 5,537 → 7,929 px（内容更完整、图形更大），首屏信息密度从"指标条"变为"图签读数 + 图解"。

### 7.2 技术架构页（`docs/architecture.html`）

- **设计目标**：把"六层逻辑架构 + 25 个模块 + 依赖 + 数据流"画成一张可读、可操作、可追溯的工程图，而不是六条文字列表。
- **页面结构**：图签 Masthead（L0 至 L5 / 25 模块 / 真实状态集合 / 模块化单体优先）→ 全宽等距架构图（`#architecture-diagram`，`mountArchitecture`）→ 跨层接口与数据流契约表（7 条边）→ 重要数据对象契约表（6 个对象）→ 自建职责 vs 外部专业工具两栏 → 技术边界警示 → 源链接。
- **核心视觉**：6 块等距投影层板（L0–L5，每块带厚度面与网格刻度），每层左侧层标签（名称 + 模块数），层板上 25 个模块节点（短标签 + 状态码，状态色点），左侧主干跨层数据流（L0→L1→…→L5），右侧内环橙色虚线（L5→L1 修复反馈）与外环蓝色虚线（L0→L5 验收目标约束），模块级 `depends_on` 细曲线（31 条，跨层走右侧通道）。
- **动效与交互**：按层 6 步播放（层板 + 层标签 + 节点 + 进入该层的边依次出现）；播放/暂停/单步/重播/复位；点击模块（或 Tab + Enter）→ 右侧详情（职责、状态徽章与解释、输入、输出、上游依赖/下游依赖芯片、证据与契约文件）并高亮相关依赖、弱化无关节点；点击层标签 → `viewBox` 缓动缩放到该层（`w=880,h=480,x=0`），其余层 `is-dim`，相关跨层边 `is-emphasis`，右侧显示该层职责与本层模块芯片；再次点击层标签、双击空白或复位回到总览。
- **实现文件**：[docs/architecture.html](../docs/architecture.html)、[portal.js](../docs/assets/portal.js)（`architecture`）、[portal-blueprint.js](https://github.com/Vin535LFJ/Kynorbit/blob/23e32694ed659d3ef7ff9980be6599dd20d44ad7/docs/assets/portal-blueprint.js)（`mountArchitecture`）。
- **技术说明**：模块状态来自 `status_source`（真实 `PARTIAL / REJECTED / PLANNED / DEFERRED / BLOCKED_LICENSE / DONE / ACTIVE / IN_PROGRESS / BASELINE_ONLY`）；层详情用 `layers[].role` 与 `modules`；`is-dim` 用 `!important` 覆盖 GSAP 内联 `opacity`，避免动画结束后弱化失效；移动端切换为纵向分层卡片（每层标题 + 模块列表）。
- **与旧版差异**：旧版是 6 条横向色带 + 节点列表的静态信息图（`.dg` 深色主题，`data-diagram="architecture"`），没有真实依赖曲线、没有层聚焦缩放、没有层详情；新版为等距立体分层图，旧 `.dg[data-diagram="architecture"]` 计数为 0（测试断言）。

### 7.3 当前交付页（`docs/delivery.html`）

- **设计目标**：让"VS001 从 44 张照片到人工验收"的每一步都可播放、可核对、连到真实材料与真实状态，同时明确"自动证据 ≠ 人工验收"。
- **页面结构**：图签 Masthead（VS001 / Stage 2 Gate NOT_PASSED / VS2-04 WAITING_USER / R-001 PARTIAL / 许可范围）→ 可播放重建流水线（`#delivery-flow`，`mountPipeline`）→ 权利边界警示 → Stage 2 任务列表（VS2-01…VS2-06）→ 五类状态区分表 → 真实场景运行全景（Viewer 截图 + 点云/GLB/坐标三栏说明 + 源链接）→ 人工验收记录（来自 `HUMAN-ACCEPTANCE.json`）→ 真实运行测量（headless 环境与数值）→ 已知限制。
- **核心视觉**：7 个站点（输入素材、预处理与对齐、重建、质量评价、场景包、Runtime 与 Viewer、人工验收与阶段 Gate），每站自绘 SVG 符号（相机、对齐框、立方体、量角器/仪表、包裹、显示器、对勾圆环）+ 虚线外环 + 状态色环；站点间 6 条带箭头的连接线 + 流动粒子；站点下方 7 格真实材料胶片条（真实输入照片联系表、对齐误差条、重建截图、质量报告、Scene/Runtime 面板、点云+GLB 同框、Mesh 诊断）；两栏详情（左：真实图片/对齐 SVG + 指标；右：状态徽章、阶段说明、输入、输出、组件、证据链接）。
- **真实材料与中间结果**（全部来自仓库真实产物，见 [SOURCES.md](../docs/assets/evidence/SOURCES.md)）：
  - 输入素材：ETH3D `delivery_area` DSLR 原始照片联系表（`source-photos.jpg`）。
  - 预处理与对齐：内联 SVG 条形图，真实残差中位 3.522 mm / 均值 3.877 mm / 最大 8.999 mm，44/44 注册。
  - 重建：Independent SfM-Dense 2400px 融合点云截图（`fused-pointcloud.png`）；指标 15,773 稀疏点 / 3,368,012 融合点 / Poisson 4,820,312 顶点。
  - 质量评价：默认点云官方报告（`quality-pointcloud.png`，F1@5cm 0.824972 仅 fused point cloud），可切换 Mesh 诊断（`quality-mesh.png`，非水密 / 87 边界环 / 无官方 F1）。
  - 场景包：`runtime-panels.png`（Scene / Runtime Scene / 坐标与尺度面板）。
  - Runtime 与 Viewer：`both-overlay.png`（点云 + 派生 GLB 同框）。
  - 人工验收：`quality-mesh.png` + WAITING_USER / Stage 2 Gate NOT_PASSED 说明。
- **动效与交互**：7 步时间轴自动播放；播放时自动跟随当前站点（详情 + 胶片条高亮 + 已点亮站点）；点击站点或胶片卡固定选择（出现"恢复跟随播放进度"按钮；双击空白恢复跟随）；播放/暂停/单步/重播/复位；质量评价节点内点云/Mesh 报告切换；预处理节点显示对齐误差 SVG；移动端纵向流水线 + 2 列胶片条。
- **实现文件**：[docs/delivery.html](../docs/delivery.html)、[portal.js](../docs/assets/portal.js)（`delivery`）、[portal-blueprint.js](https://github.com/Vin535LFJ/Kynorbit/blob/23e32694ed659d3ef7ff9980be6599dd20d44ad7/docs/assets/portal-blueprint.js)（`mountPipeline`、`glyphSvg`、`alignChartSvg`、`filmstripHtml`）、[portal-content.json](../docs/data/portal-content.json)（`delivery_flow.nodes[].media*`）。
- **技术说明**：站点状态由 `status_rule` 解析（DONE ×5、PARTIAL ×1、WAITING_USER ×1，非全 DONE）；质量节点指标区分点云与 Mesh；对齐 SVG 使用真实对齐统计；媒体路径由生成器校验存在。
- **与旧版差异**：旧版是 CSS Grid 卡片 + 静态箭头 + 右侧证据卡（`.dg[data-diagram="flow"]`），没有播放时间轴、没有连接线绘制/粒子、没有真实材料胶片条、没有点云/Mesh 切换；新版旧选择器计数为 0（测试断言）。

### 7.4 旧 / 新对照

- 对照页面：[portal-preview/v3-correction/compare.html](portal-preview/v3-correction/compare.html)（每页 3 组：首屏 1440×1000、整页 1440、移动端 390；另附 5 个新版交互状态）。
- 截图规格：旧版（`2d6ed23`）与新版同机同浏览器（Chrome 159.0.8154.58 headless）同视口抓取，未做后期处理。

| 页面 | 旧版整页（1440） | 新版整页（1440） | 旧版 390 | 新版 390 |
|---|---|---|---|---|
| 首页 | 5,537 px | 7,929 px | 11,019 px | 11,403 px |
| 技术架构 | 2,688 px | 2,933 px | 4,808 px | 5,601 px |
| 当前交付 | 6,304 px | 6,501 px | 9,476 px | 10,513 px |

- 新增交互状态截图（`after/`）：`architecture-focus-L3.jpg`（层聚焦 + 层详情 + 弱化）、`architecture-node-selected.jpg`（选中 COLMAP，高亮依赖）、`delivery-playing.jpg`（播放中，粒子与跟随）、`delivery-quality-mesh.jpg`（Mesh 报告切换）、`delivery-reduced-motion.jpg`（降低动效静态完整态）。
- **判断**：三页的构图骨架（图纸底 + 图签 + 全宽图解 + 制图栏/台账）、信息层级（真实状态读数前置、图解为主角、表格替代卡片）与图形表达（等距层板、闭环、流水线 + 胶片条、标尺时间轴）与旧版均不相似，属于重构而非换皮。

## 8. 真实性与边界声明

- 未修改：`PROJECT-STATUS.json`、`PROJECT-REGISTRY.json`、`EXPERIMENT-REGISTRY.json`、`DATASET-REGISTRY.json`、`HUMAN-ACCEPTANCE.json`、`DELIVERY-ROADMAP-v1.0.md`、`ACTIVE-BACKLOG.md`、`PRODUCT.md`、任何实验报告/产物/权重/数据。
- 页面显示的真实状态保持：Stage 1 Gate `PASS`；Stage 2 Gate `NOT_PASSED`；VS2-01/02/03 `DONE`；VS2-04 `WAITING_USER`；VS2-05/06 `DEFERRED`；R-001 `PARTIAL`；C-001 `REJECTED`；R-003 `BASELINE_ONLY`；R-002 `PLANNED`；G-001 `IN_PROGRESS`；H-001/D-001 `BLOCKED_LICENSE`。
- 指标归属保持：官方 F1@5cm `0.824972` 仅适用于 fused point cloud，Mesh 无官方 F1（非水密、87 边界环、171 连通分量）；没有把 Known-Pose 预览（3,327,898 点 / F1 0.820659）当作 Independent 结果使用——`evidence/` 7 张图全部来自 VS001 Independent 运行与真实输入。
- ETH3D 素材（照片联系表与重建截图）仅限非商业研究（CC BY-NC-SA 4.0），页面与图注均显式标注；`SOURCES.md` 记录来源路径与限制。
- 自动测试与截图是技术证据，不替代项目负责人对 VS2-04 的独立视觉验收。

## 9. Impeccable 逐页 critique / polish / audit

> 三页 critique 均为单上下文顺序执行（先 A 后 B），按 `reference/critique.md` 规范标注降级；评分是评审判断，不是检测器输出。检测器原始结果（Assessment B）见 §3.1 与 §9.4。

### 9.1 首页 critique

`⚠️ DEGRADED: single-context (no isolated sub-agent; sequential inline run)`

- **目标**：`docs/index.html`（1440×1000、390×844，Chrome 159 headless）
- **设计特异性判定**：**为 Kynorbit 而作**。图签中的五行读数、闭环 7 站（权利预检、人工验收、反馈修正）、真实标本视窗的"证明了什么/没证明什么"都是本产品独有的结构；换成任何 SaaS 都无法复用。检测器：URL 扫描 0 warnings（1 / 3 advisories：straggler 孤字换行）。
- **总体印象**：首屏从"营销式指标条"变成"工程图签 + 可播放闭环"，辨识度成立；最大机会是页面偏长（7,929 px），台账表格信息密度高但节奏单一。
- **做得好的**：① 图签把 Gate / 人工审查 / 许可三件最容易被误读的事放在首屏右侧固定读数；② 闭环图解的 7 站状态与注册表一致，中心徽标直接写 `Gate NOT_PASSED`；③ 标本展台用"证明了什么、没证明什么"两栏阻止把 F1 误读为 Mesh 质量。
- **Heuristic 评分**：

| # | Heuristic | 分数 | 关键问题与下一分 |
|---|---|---|---|
| 1 | Visibility of System Status | 4 | 图签、图例、进度、当前步、节点状态一致 |
| 2 | Match System / Real World | 4 | 图纸/图签/标尺隐喻与工程平台一致，术语真实 |
| 3 | User Control and Freedom | 4 | 播放/暂停/单步/重播/复位 + 视图切换 + 阶段折叠 |
| 4 | Consistency and Standards | 3 | 同页两个图解外壳不一致：闭环有右侧详情，Stage 时间轴没有详情面板（用 `<details>` 代替）→ 统一详情约定可到 4 |
| 5 | Error Prevention | 3 | 无破坏性操作；数据加载失败有回退；但自动播放时点击节点不会提示"已固定/如何恢复"（交付页有，首页没有）→ 加固定提示到 4 |
| 6 | Recognition Rather Than Recall | 4 | 图例 + 站名 + 提示文字 + 证据路径 |
| 7 | Flexibility and Efficiency | 3 | 键盘可达但无节点直达链接、无速度控制 → 支持 `#node-id` 深链到 4 |
| 8 | Aesthetic and Minimalist Design | 3 | 页面长、台账表格密（内容按规则保留）→ 表格分组/折叠可到 4 |
| 9 | Error Recovery | 3 | 错误回退与无脚本回退存在，但无重试按钮 |
| 10 | Help and Documentation | 4 | 页内读图约定、术语链接、证据路径完整 |
| **合计** | | **35/40** | **Good（接近 Excellent）** |

- **优先问题**：**[F1 · P2]** 闭环图解与 Stage 时间轴的外壳/详情模式不一致（一致性 3）。**修复建议**：给 `mountStages` 增加与闭环相同的右侧详情或统一为"图解 + 下方详情"。**[F2 · P2]** 首页自动播放时用户点击节点后没有"已固定"提示（错误预防 3）。**[F3 · P3]** 无节点/阶段深链（灵活性 3）。**[F4 · P3]** 台账表格在 1440 下 7 行较长（美学 3）。
- **Persona red flags**：*首次访问的技术评审*——能快速读到 Gate 与许可，但需滚动约 2 屏才看到实验台账；*项目负责人*——图签读数一眼可得，但"下一 Gate 必须条件"在第 7 段，建议在闭环图下方已有"进入流水线"按钮可部分缓解。
- **All findings（本轮）**：F1（P2，open）、F2（P2，open）、F3（P3，open）、F4（P3，open）；已在本轮修复：旧版能力/阶段卡片模板（P1，fixed）、Hero 指标条模板（P1，fixed）、机器状态文案重复（P2，fixed）、次按钮双填充（P3，fixed）、11px 图例与状态注记过小（P3，fixed）。
- **Assessment B**：静态 detect 0 warnings；URL detect 1440：0 warnings / 1 advisory（straggler："acceptance." 孤字）；390：0 warnings / 3 advisories（孤字换行）。
- **Run notes**：`impeccable context` 启动器二进制下载失败，改用 npm 内置二进制读取上下文；未写 `.impeccable/critique` 快照；live overlay 未用（delegated read-only 规则）；`Questions skipped: delegated run`。

### 9.2 技术架构页 critique

`⚠️ DEGRADED: single-context (no isolated sub-agent; sequential inline run)`

- **目标**：`docs/architecture.html`（1440×1000、390×844）
- **设计特异性判定**：**为 Kynorbit 而作**。等距 6 层板、31 条真实 `depends_on` 曲线、L5→L1 修复反馈闭环与 L0→L5 验收目标约束，都是本项目架构文档的独有内容。检测器：URL 扫描 1440 与 390 均 0 findings。
- **总体印象**：从"六条横向列表"变成真正的架构图；最大机会是 25 个模块在 1440 宽下图内文字偏小，需要依赖点击/聚焦阅读详情。
- **做得好的**：① 层聚焦时右侧同步给出该层职责与模块芯片，闭合了"聚焦后看什么"的缺口；② 选中模块后高亮上下游依赖并给出可跳转芯片；③ 移动端纵向分层可读。
- **Heuristic 评分**：

| # | Heuristic | 分数 | 关键问题与下一分 |
|---|---|---|---|
| 1 | Visibility of System Status | 4 | 进度、当前层、选中态、图例 |
| 2 | Match System / Real World | 4 | 层/模块/接口命名与架构文档一致 |
| 3 | User Control and Freedom | 4 | 播放/暂停/单步/重播/复位 + 层聚焦/复位 + 依赖跳转 |
| 4 | Consistency and Standards | 4 | 与交付页共用同一外壳与详情约定 |
| 5 | Error Prevention | 3 | 层聚焦状态与模块选中互斥但无文字提示；双击空白恢复不显式 |
| 6 | Recognition Rather Than Recall | 4 | 图例 + 读图约定 + 依赖芯片 |
| 7 | Flexibility and Efficiency | 3 | 无 25 模块搜索/筛选；无 Arrow 键在模块间移动；无模块深链 |
| 8 | Aesthetic and Minimalist Design | 4 | 等距层次清晰、信息不堆叠 |
| 9 | Error Recovery | 3 | 回退存在，无重试 |
| 10 | Help and Documentation | 4 | 读图约定、层详情说明、证据路径 |
| **合计** | **37/40** | **Excellent** |

- **优先问题**：**[F1 · P2]** 25 个模块无搜索/键盘方向键导航（灵活性 3）→ 加模块筛选或方向键遍历。**[F2 · P2]** 层聚焦与模块选中的互斥切换无提示（错误预防 3）→ 在层详情与模块详情互相加一行提示。**[F3 · P3]** 1440 宽下模块状态码 8.5px 偏小（仅靠详情可读）。**[F4 · P3]** 31 条依赖曲线在 1440 下较细，需点击后高亮才易读。
- **已在本轮修复**：层聚焦不更新详情（P2，fixed：新增层详情面板）；聚焦时其余层不弱化（P1，fixed：`is-dim` `!important`）；聚焦裁切层标签（P2，fixed：`x=0,w=880,h=480`）；模块状态文本重复（P3，fixed）。
- **Assessment B**：静态 detect 3 advisories（radius）；URL detect 1440/390 均 0 findings。
- **Run notes**：同 §9.1；`Questions skipped: delegated run`。

### 9.3 当前交付页 critique

`⚠️ DEGRADED: single-context (no isolated sub-agent; sequential inline run)`

- **目标**：`docs/delivery.html`（1440×1000、390×844）
- **设计特异性判定**：**为 Kynorbit 而作**。7 站中"预处理与对齐"用真实对齐残差 SVG、"质量评价"区分点云 F1 与 Mesh 拓扑、"人工验收"明确 WAITING_USER / Gate NOT_PASSED，这是本切片独有的证据结构。检测器：URL 扫描 1440：1 warning（`repeated-container-text` "DONE" 6×，已裁决为数据驱动例外）+ 3 advisories；390：0 warnings + 1 advisory。
- **总体印象**：可播放流水线 + 真实材料胶片条让"从照片到验收"有了叙事；最大机会是详情面板与站点状态在小屏下的信息密度。
- **做得好的**：① 胶片条一眼看到 7 个阶段的真实中间产物；② 质量节点区分点云/Mesh 两种表示，指标不混用；③ 自动跟随 + 点击固定 + "恢复跟随播放进度"的状态清楚。
- **Heuristic 评分**：

| # | Heuristic | 分数 | 关键问题与下一分 |
|---|---|---|---|
| 1 | Visibility of System Status | 4 | 进度、当前站、固定态、状态徽章、图例 |
| 2 | Match System / Real World | 4 | 阶段命名、指标、证据路径与报告一致 |
| 3 | User Control and Freedom | 4 | 播放/暂停/单步/重播/复位 + 固定/恢复跟随 + 报告切换 |
| 4 | Consistency and Standards | 4 | 与首页/架构同一外壳、图例、详情 |
| 5 | Error Prevention | 4 | 状态徽章带机器码；未完成状态无法被误显示为全 DONE |
| 6 | Recognition Rather Than Recall | 4 | 图例 + 站点名 + 胶片条 + 证据路径 |
| 7 | Flexibility and Efficiency | 3 | 无阶段深链、无速度控制 |
| 8 | Aesthetic and Minimalist Design | 3 | 质量节点详情中真实截图在深色框中占位高；移动端纵向站点较长 |
| 9 | Error Recovery | 3 | 回退存在，无重试 |
| 10 | Help and Documentation | 4 | 五类状态区分、测量环境说明、限制条目完整 |
| **合计** | **37/40** | **Excellent** |

- **优先问题**：**[F1 · P2]** 无阶段深链（灵活性 3）→ 支持 `#stage-quality` 之类锚点。**[F2 · P3]** 质量节点 Mesh 截图在深色框内两侧留白大（美学 3）→ 收紧媒体框比例。**[F3 · P3]** 390 宽下 7 站纵向排列 + 2 列胶片条需要约 10 屏（可接受，但可加"跳到阶段"锚点导航）。**[F4 · P3]** 真实 DONE 文案在 5 站重复触发检测器 repeated-container-text（数据事实，不改）。
- **已在本轮修复**：旧版 CSS Grid 流程与静态箭头（P1，fixed）；胶片条 390 宽下被压成 7 列（P1，fixed：媒体查询恢复 4/2 列，触控最小 44×50）；质量节点媒体切换（P2，fixed）；状态文本重复（P3，fixed：移除胶片卡可见状态文本、aria-label 保留状态）。
- **Assessment B**：静态 detect 3 advisories（radius）；URL detect 1440：1 warning（`repeated-container-text` "DONE" 6×，已接受例外）+ 3 advisories（straggler：证据路径孤字换行）；390：0 warnings + 1 advisory。
- **Run notes**：同 §9.1；`Questions skipped: delegated run`。

### 9.4 polish 汇总（本轮实际改动）

- 移除机器状态文案重复：闭环详情徽章改为单文本"标签：CODE"；Stage 摘要徽章只显示中文标签；胶片卡移除可见状态文本（`aria-label` 与 `data-status` 保留状态）。
- 去除新文案中的 `·` 元串与 `—` 破折号（改 `：` 或 `/`）；`L0–L5` / `Stage 0–4` / `A–E` 改为"至"。
- 次按钮改 `btn ghost`（每个 Masthead 只保留 1 个填充按钮）。
- 字号：`.bp-detail-id` 12px、`.bp-film-bars small` 11px、`.bp-film-status` 11px、SVG 轴标签 12–14px、`.bp-node-sub` 12px。
- 架构层聚焦：修复弱化被 GSAP 内联 opacity 覆盖；聚焦框改为 `x=0,w=880,h=480` 保留层标签；新增层详情面板（职责 + 本层模块芯片）。
- 表格：`colgroup` 固定列宽 + `table-layout:fixed` + `overflow-wrap:anywhere`，避免长路径撑破移动端。
- 移动端：胶片条 4/2 列；按钮/标签最小高度 44px；`min-width` 实测 ≥50px。
- 交互：自然播完进入 `complete`（播放按钮不再卡在"播放中"、粒子停止）；新增 `data-total` 便于确定性等待。
- 颜色/间距：blueprint CSS 全部 Token 化并落在 4px 栅格；`sloplint` CSS 0 findings。

### 9.5 audit

| 维度 | 结果 |
|---|---|
| 响应式 | 8 路由 × 1440/390 无横向溢出（`scrollWidth - innerWidth = 0`）；三页移动端图解切换纵向（`data-orientation="mobile"`，SVG 高于宽） |
| 对比度 | blueprint 页正文 14.21:1、h1 14.21:1、次级文本 5.53–9.71:1；全部 ≥ AA；V3 页 19.1:1 |
| 焦点可见 | 键盘 Tab 到 `.bp-node` 有 2px 实线轮廓；Enter 激活；`keyboardFocus` / `keyboardNodeActivation` 测试 PASS |
| 触控 | 390 宽图解按钮最小 44px 高、50px 宽 |
| 可访问性 | 每个 SVG `role="group"` + `aria-label`；节点 `role="button"` + `aria-label` + `<title>`；进度 `aria-live="polite"`；`aria-pressed` 同步；`<details>` 折叠条目可读；文字版节点清单（`.bp-a11y`） |
| 性能（本机 headless，1440×1000，仅记录） | DCL：首页 128 ms、架构 92 ms、交付 70 ms；JS 传输 252,742 B（含 GSAP 72,435 B）；总传输：首页 746,695 B、架构 490,680 B、交付 2,477,871 B（15 个资源，含 7 张真实证据图）；0 console error |
| 降级 | `prefers-reduced-motion: reduce`：4 个图解全部 `reduced-static`（step = total），粒子层 `display:none`，交互保留；无 GSAP：`static-fallback`；无 JS：`<noscript>` 回退；数据加载失败：错误回退（测试 PASS） |

### 9.6 动效规则（animate）

1. **用途**：动效只表达"流程顺序、连接关系、当前步、聚焦对象"，不做装饰性循环、不做视差、不做滚动触发动画。
2. **时长与缓动**：步骤间隔 1.0s（`timeScale 1.2` → 实际 0.83s/步）；节点出现 0.45s `power2.out`；连线绘制 0.85s `power1.inOut`；单步补间 0.32s `power2.out`；层聚焦 `viewBox` 0.5s `power2.inOut`；粒子周期 2.4–3.2s 线性循环。
3. **状态**：`idle → playing → complete/paused`；任何用户操作（单步/复位/层聚焦）都先暂停时间轴；`complete` 后播放按钮复位、粒子停止。
4. **降级**：`prefers-reduced-motion: reduce` 时不创建补间播放，直接 `jumpTo(total, "reduced-static")`，隐藏粒子层；CSS 中所有过渡在 reduced-motion 下禁用。
5. **性能**：只对 `opacity`、`strokeDashoffset`、`viewBox` 与 SVG 圆点坐标做补间；粒子数量 = 连接线数量（≤7）；无持续 rAF 循环之外的定时器；`destroy()` 清理 timeline 与粒子 tween。
6. **无 GSAP 时**：引擎检测不到 `window.gsap` 直接进入静态终态，不抛错。

## 10. 浏览器验收

**环境**：Windows，Chrome 159.0.8154.58（headless，Playwright `playwright-core` 来自 `viewer/node_modules`），本地静态服务 `python -m http.server --directory docs`。

**自动测试**（`CHROME_PATH=... PORTAL_EVIDENCE_DIR=... node scripts/test_portal_browser.mjs`）→ `result: PASS`：

| 项目 | 结果 |
|---|---|
| 路由 | 8（index / strategy / roadmap / architecture / experiments / projects / delivery / glossary） |
| 视口 | 1440×1000 桌面、390×844 移动；16 项版式检查（CSS Token、WCAG 对比度 ≥ 4.5、无横向溢出、徽章含机器码） |
| 截图 | 8 桌面整页 + 8 移动整页 + 5 交互状态（架构聚焦、交付选中、交付播放中、实验 Mesh、移动端纵向流程） |
| 首页 | blueprint sheet；GSAP 引擎标识；闭环 7 节点；旧 `.capability-card` / `.stage-card` / `.hero-specimen` 计数 0；图签含 `NOT_PASSED` / `WAITING_USER` / `PARTIAL`；reset→0、step→1→2、play 推进、粒子运动中、pause 后粒子静止；点击 `execute` 与键盘 Enter `organize` 详情；标本 4 视图切换并真实加载（`naturalWidth > 0`）；台账 7 行；旧静态标尺计数 0、新 Stage 时间轴 5 刻度 + Stage 2 折叠/展开 + 依赖文本 |
| 架构 | 旧 `.dg[data-diagram="architecture"]` 计数 0；6 块层板；25 模块；状态集合含 `PARTIAL / REJECTED / PLANNED / DEFERRED / BLOCKED_LICENSE / DONE`；reset→`步骤 0 / 6`；step→1 且层板点亮；play 推进 step ≥ 2；pause 后进度冻结；replay 进入 playing；点击 `colmap` 详情含 COLMAP / PARTIAL / 输入 / 输出 / 上游依赖模块 / 证据与契约文件；依赖高亮 ≥ 2 条；芯片跳转 `preflight`；层聚焦 `data-focus-layer="L2"`、弱化 > 0、viewBox 改变、层详情含"聚焦单层 / 本层模块 / Specialist Capabilities"；reset 清除弱化并恢复总览；键盘 Enter 选 `viewer`；已点亮边 `stroke-dashoffset < 0.05` |
| 交付 | 旧 `.dg[data-diagram="flow"]` 计数 0；7 站；状态含 `DONE / PARTIAL / WAITING_USER`；`.tone-wait` 恰好 2（质量 + 人工验收）；reset→`步骤 0 / 7`、step→`步骤 1 / 7`；点击 `quality` 详情含 `F1 @ 5 cm`、`0.824972`、"仅 fused point cloud"、`PARTIAL`；点云图加载后切 Mesh 图（`quality-mesh.png`）加载成功；点击 `preprocessing` 渲染对齐 SVG 且含 `3.522`；点击 `human_acceptance` 详情含 `WAITING_USER`、`NOT_PASSED`、`PARTIAL`；胶片条 7 张真实图全部解码成功（`naturalWidth > 0`）；点击胶片卡选中 `input`；replay 推进且 `data-state=playing`、粒子运动；pause 后进度冻结且粒子静止；页面文本含 `VS2-01…VS2-06`、五类状态、Stage 2 Gate、WAITING_USER、HUMAN-ACCEPTANCE.json、真实运行测量 `951.0 ms`、`0 / 0`、`99.251%`；Viewer 真实截图加载成功 |
| 其余 5 页 | 原有断言全部保持：路线图 5 阶段 + 详情面板 + 静态后备；实验原理图 5 阶段（点云 F1 0.824972 仅 fused、Mesh 无官方 F1、PARTIAL）；7 张实验卡与搜索/状态/优先级/能力筛选；术语搜索；内部链接 8 条；键盘焦点环 2px 实线；错误回退；无 JS 回退；移动端导航 |
| reduced-motion | 交付页初始 `data-step=7`、`data-state=reduced-static`、粒子层 `display:none`；reset→0 后 play 直接跳 `步骤 7 / 7` 且不进入 playing；质量节点详情仍可点击；首页闭环 step 7、架构 step 6 |
| console | 0 error / 0 pageerror |

**独立指标脚本**（`final-metrics`，仅记录）：8 页 1440 对比度与溢出、三页图解统计（闭环 7 节点/7 边/7 粒子；架构 6 板/25 节点/31 依赖边/7 流边/7 粒子；流水线 7 站/6 边/6 粒子/7 胶片卡）、移动端触控、reduced-motion 四图状态。

**未执行 / 不构成验收的项**：未做真实移动设备（iOS/Android 真机）测试，仅 Chromium 390×844 视口模拟；未做 Safari / Firefox 兼容测试；性能数字来自本机 headless 集显环境，不代表真实交互窗口或 GPU 机器；所有截图与断言均为自动证据，**不替代项目负责人对 VS2-04 的人工视觉验收**。

## 11. 远端状态与 Git 交付

- 任务开始时核查：`git ls-remote` 仅 `master`；`master` = `2d6ed23`（PR #35 已合并）；开放 PR 0；GitHub Actions 在 `2d6ed23` 的 Program Validation 与 Pages Deploy 均 success；Pages 的 `site-build.json` 指向 `2d6ed23`。本地工作树干净后新建分支 `feat/portal-v3-visual-correction`，复用现有 Portal 生成器/校验器/浏览器测试，不新建重复分支或 PR。
- 交付方式：推送该分支并开 **1 个 PR** 到 `master`，**不合并**；等待 PR CI（Program Validation：生成器 `--check`、`validate_portal.py`、`validate_program.py`、JS 语法检查、浏览器测试、Pages 预览构建）并核对结果。

## 12. 未完成 / 已知限制 / 风险

| 项 | 说明 |
|---|---|
| 其余 5 页仍是 V3 深色主题 | 本轮按任务书只改 3 个样本页；全站视觉统一（把 blueprint sheet 推广到路线图/实验/战略/项目/术语）尚未开始，需要负责人确认方向后再做。两套 sheet 并存期间，从 blueprint 页导航到深色页会有主题切换感。 |
| 首页 F1 / 架构 F1 / 交付 F1（§9） | 图解外壳一致性（Stage 时间轴无右侧详情）、固定选择提示、节点深链、模块搜索/方向键导航、阶段深链等仍开放；不影响验收通过，但属于下一轮 polish 候选。 |
| delivery 的 1 条 Impeccable warning | `repeated-container-text`（"DONE" 6×）为真实状态重复，已裁决为已接受例外；若负责人要求 0 warning，只能通过隐藏站点状态或改中文标签规避，不建议。 |
| 架构图 1440 下模块状态码 8.5px | 为在 25 个模块 + 31 条依赖下保持整图可读做的折中；详情面板提供 11–12px 完整状态。 |
| Hallmark 渲染快照扫描噪音 | 468 FAIL / 348 REFLEX 中 826 条来自既有 V3 `portal.css`（上一轮已豁免的 gate 48 / 24b / 67 等）；新选择器仅 10 条（4× 机器码大写 + 6× 对比度误报）。若要清零需要重构 V3 深色样式表，超出本轮范围。 |
| Impeccable critique 为单上下文降级运行 | 未使用隔离 sub-agent，未写 `.impeccable/critique` 快照；如需严格双代理 critique，需在支持子代理的环境重跑。 |
| 证据图片体积 | `delivery.html` 总传输约 2.48 MB（7 张真实证据图，其中输入照片联系表 672 KB）；胶片缩略图使用 `loading="lazy"`，但详情图与标本图为首屏/点击即用；如需进一步减重可转 WebP（会改变证据文件哈希与来源记录，需负责人确认）。 |
| 未做跨浏览器 / 真机测试 | 仅 Chromium 159 headless。 |

## 13. 复现命令

```bash
python scripts/generate_dashboard.py            # 重新生成 docs/*.html 与 command-center.json
python scripts/generate_dashboard.py --check    # 确认生成物已提交（CI 同款）
python scripts/validate_portal.py
python scripts/validate_program.py
node --check docs/assets/portal.js && node --check docs/assets/portal-diagrams.js && node --check docs/assets/portal-blueprint.js && node --check scripts/test_portal_browser.mjs
CHROME_PATH="<chrome>" PORTAL_EVIDENCE_DIR="<screenshot-dir>" node scripts/test_portal_browser.mjs
python -m http.server 8000 --directory docs     # 本地预览 http://127.0.0.1:8000/
npx --yes impeccable@4.13.20 detect --json docs/
node .workbuddy-ai/skills/hallmark/scripts/sloplint.mjs docs/assets/portal-blueprint.css --genre modern-minimal --json
```

## 14. 回滚

- 回滚整个 PR：`git revert <merge-commit>`（或关闭 PR 不合并）。
- 局部回滚：恢复 `scripts/generate_dashboard.py` 的 `html_shell`（去掉 GSAP / `portal-blueprint.css` / `portal-blueprint.js` 引用与 `data-sheet`）并删除 4 个新资源（`portal-blueprint.css`、`portal-blueprint.js`、`vendor/gsap/`、`evidence/`），再运行生成器即可回到 V3 深色单主题；`work_loop` 与 `media` 字段可保留在内容 JSON 中（不引用即无副作用）。
- 不涉及数据、实验历史或状态文件，无数据回滚风险。
