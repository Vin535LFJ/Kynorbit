# Portal V3 — 设计 Skill 安装与协作记录

- 日期：2026-12-25
- 适用仓库：`Vin535LFJ/Kynorbit`，分支 `feat/portal-v3-visual-experience`（PR #35）
- 目标：记录 Impeccable 与 Hallmark 两个开源设计 Skill 的官方来源、版本、许可证、安装方式、兼容性检查、职责划分、冲突处理与使用证据；确保它们的原则进入 Portal V3 的长期开发流程，同时不改变 Kynorbit 的设计方向与工程事实。

## 1. 本地 AI 工具支持的 Skill 格式

WorkBuddy 支持两级 Agent Skills（`SKILL.md` + YAML frontmatter `name` / `description`，可选 `version` 与附加 `references/`、`scripts/`）：

- 用户级：`~/.workbuddy-ai/skills/<name>/SKILL.md`
- 项目级：`<workspace>/.workbuddy-ai/skills/<name>/SKILL.md`

本项目使用**项目级 Skill**（`.workbuddy-ai/skills/`），并在 `.gitignore` 中通过 `.workbuddy-ai/*` + `!.workbuddy-ai/skills/` 只跟踪 skills，本地 `memory/` 仍保持忽略。安装不覆盖任何现有项目配置、不修改 `AGENTS.md`、不改动 `viewer/` 或 `kynorbit-lab/`。

## 2. 安装与版本记录（仅官方仓库）

| 项目 | Impeccable | Hallmark |
|---|---|---|
| 官方仓库 | https://github.com/pbakaus/impeccable | https://github.com/Nutlope/hallmark |
| 仓库内 Skill 路径 | `.agent/skills/impeccable` | `skills/hallmark` |
| 安装提交（commit） | `dfc1d237aa85aace4f0a0b5d3dfd14a41626803a`（2026-12-25） | `04977e15f3dfd6ee4b74c887dac3eb52665d6c92`（2026-11-11） |
| Skill 版本 | `4.13.20`（`SKILL.md` / `package.json`）；engine bundle `0.1.55`（`scripts/VERSION`） | `2.0.0`（`SKILL.md`） |
| 许可证 | Apache-2.0 | MIT（`skills/hallmark/LICENSE` 已随目录复制） |
| 官方安装方式 | `npx impeccable install`（自动检测 Claude Code / Codex / Cursor 等）；也支持手动复制 `skills/impeccable` 到工具目录；`npx impeccable update` 更新 | `npx skills add nutlope/hallmark -g`；或 `node skills/hallmark/scripts/install.mjs`；或复制 `skills/hallmark` |
| 运行依赖 | Node ≥ 18.19.0（脚本/`npx`）；skill 引擎为自包含二进制（首次运行按 `engine-checksums.txt` 下载到 `~/.impeccable/bin`）；无账号要求 | Node ≥ 18（脚本）；静态 `sloplint` 仅需 Node；`sloplint --render` / 截图需 `puppeteer-core` + Chrome |
| 本项目安装方式 | 官方仓库 sparse checkout 复制 `.agent/skills/impeccable` → `.workbuddy-ai/skills/impeccable`，并写 `SOURCE.json` | 官方仓库 sparse checkout 复制 `skills/hallmark`（含 LICENSE）→ `.workbuddy-ai/skills/hallmark`，并写 `SOURCE.json` |
| 安装体积 | 约 2.3 MB（SKILL.md、reference/、scripts/） | 约 7.1 MB（SKILL.md、references/、scripts/、agents/、主题图） |
| 本地可读/可调用验证 | `SKILL.md` frontmatter 合法；`npx --yes impeccable@4.13.20 detect --json docs/` 可运行并输出 JSON；本地 `scripts/impeccable` 在离线/下载受限时会提示需要网络获取 engine（记录为环境限制） | `node .workbuddy-ai/skills/hallmark/scripts/sloplint.mjs <file> --genre modern-minimal --json` 可运行并输出 findings JSON |

> 未使用任何来源不明的第三方改版；所有文件来自上述两个官方仓库的 `main` 分支指定 commit。`SOURCE.json` 记录来源与版本，便于审计与更新。

## 3. 兼容性与冲突检查

### 3.1 命令/文件冲突
- Impeccable 的 `init` 写 `PRODUCT.md`、`document` 写 `DESIGN.md`，运行期使用 `.impeccable/`（本项目仅提交 `PRODUCT.md` 与 `DESIGN.md`，未安装其 Claude/Codex hook，不修改任何现有配置）。
- Hallmark 的 `theme`/`log` 会写 `.hallmark/`，`redesign` 会写 `.hallmark/before.json`；本项目只使用其方向/审查规则与 `sloplint` 静态检查，不运行 `redesign` 覆盖现有页面，不产生 `.hallmark/` 冲突。
- 现有 4 个项目 Skill（`kynorbit-visual-design`、`kynorbit-motion-design`、`kynorbit-diagram-engineering`、`kynorbit-visual-qa`）继续保留；新增 `README.md` 明确优先级。

### 3.2 规则冲突与裁决（重要）
| 冲突点 | Hallmark 默认规则 | Kynorbit 项目事实/规则 | 裁决 |
|---|---|---|---|
| 设计系统优先级 | 主题 deal 决定材质/布局 | `DESIGN.md` 是锁定系统（Hallmark 预检规则：DESIGN.md overrides theme deal） | 保留 Kynorbit "Engineering Observatory" 方向；不套用 Hallmark 主题，不改变品牌/信息架构/事实 |
| 状态码大写 | 不允许 tracked capitals / 全大写标签 | 项目强制"中文标签 + 机器状态码"（`DONE`、`WAITING_USER`、`PARTIAL` 等），且状态码为大写机器值 | 项目规则优先；在 `DESIGN.md` 中记录 Hallmark gate 67 豁免（仅限机器码、专有名词 ETH3D、文档标题、品牌名） |
| 颜色字面量 | 所有颜色必须来自 `:root` token（gate 48） | 现有 V2 样式有大量一次性表面 tint；核心色板已 token 化 | 核心语义色/表面/文本全部 token 化；一次性 tint 记录为 gate 48 豁免（后续可继续收敛），不为了过 lint 生成上百个无语义 token |
| 阴影/发光 | 禁止彩色 glow、玻璃拟态、侧边条 | 深色技术风容易被做成霓虹/玻璃 | 全部采纳：移除彩色 box-shadow glow、`drop-shadow`、`backdrop-filter`、callout/task 侧边条、装饰网格背景、装饰状态点 |
| 标题强调词 | 禁止罗马标题中单个斜体/彩色词（38iii） | Hero 可用强调色 | 采纳：Hero 标题改为单色整体排版 |
| 标签字体 | 标签默认正文字体，mono 仅代码/数字（64） | 工程出版式需要等宽数字与机器码 | 标签改用正文字体、去掉 uppercase/tracking；mono 仅保留给数字指标、状态码、ID、代码路径（记录 64 豁免） |
| 间距刻度 | 4px 刻度（24b） | 图表工具栏/节点等紧凑技术控件使用 2px 级微调 | 主布局遵循 4px 刻度；图表紧凑控件记录 24b 豁免 |
| 动效 | 动画必须有 reduced-motion；不使用 width 动画 | 工程门户需要可播放/单步图解 | 完全采纳：`prefers-reduced-motion` 降级、`transform:scaleX()` 进度条、无 rAF 循环；未引入 GSAP/Motion（零依赖自研引擎，见 `PORTAL-V3-DESIGN.md` §3） |

### 3.3 职责划分（协作规则）
| 角色 | 负责 | 不负责 |
|---|---|---|
| **Hallmark** | 视觉方向探索、反模板化审查（Hero/Cards/CTA 同质化、eyebrow、tracked labels、glow、grid background、侧边条、玻璃拟态）、`sloplint` 静态审计 | 不直接覆盖已有设计系统；不改变品牌/内容/信息架构/工程事实；不替代项目规则 |
| **Impeccable** | 设计工程主流程：`init`（PRODUCT.md）→ `document`（DESIGN.md）→ `shape`（页面方案）→ `critique`（UX 评分）→ `extract`（Token/组件）→ `animate`（动效规范）→ `adapt`（桌面/移动）→ `optimize`（性能）→ `audit`（a11y/响应式/性能）→ `polish`（收尾）；`npx impeccable detect` 检测 | 不改变项目真实状态、不发明指标、不替代人工验收 |
| **kynorbit-\* 项目 Skill** | 项目专属硬约束：状态词表与边界、真实数据解析、Diagram Engine 接口、生成器/校验器/浏览器测试流程 | 不提供通用视觉风格 |
| **项目负责人** | 视觉与交互验收、合并授权、人工验收（VS2-04 / R-001） | — |

**优先级（冲突时）**：`PRODUCT.md` 与权威 Registry/Status 的工程事实 > `DESIGN.md` 锁定系统 > Impeccable 工作流建议 > Hallmark 方向/反模板规则。两个 Skill 不同时修改同一页面：Hallmark 先给方向与审查，Impeccable 建立/执行设计系统，最后 Hallmark 复核反模板项。

## 4. 实际使用记录

### 4.1 Impeccable 工作流（Portal V3）
| 命令 | 执行结果 |
|---|---|
| `init` | 生成根目录 `PRODUCT.md`（平台、用户、产品目的、定位、运行上下文、能力与约束、品牌承诺、证据、原则、无障碍） |
| `document` | 生成根目录 `DESIGN.md`（YAML frontmatter tokens + Overview/Colors/Typography/Layout/Elevation/Shapes/Components/Motion/Do's & Don'ts/Diagram 规范） |
| `shape` | 页面方案写入 `09-dashboard/PORTAL-V3-DESIGN.md`：首页（编辑式 Hero + 证据图 + 能力账本）、架构（全宽交互 6 层图）、交付（可播放 7 节点流程）差异化结构 |
| `extract` | 设计 Token 集中于 `portal.css :root`；组件规范写入 `DESIGN.md` |
| `animate` | 播放/暂停/单步/重播、SVG 描边流动、`prefers-reduced-motion` 降级、定时器清理 |
| `adapt` | 8 页 1440/390 无横向溢出；图解读取宽度 <720px 自动纵向布局 |
| `optimize` | 零新增依赖；`portal.css` 30.2 KB（gzip 7.4 KB）、`portal.js` 51.0 KB（gzip 17.7 KB）、`portal-diagrams.js` 51.7 KB（gzip 10.7 KB）；无远程字体/CDN |
| `critique` / `audit` / `polish` | 依据 Hallmark + Impeccable 发现完成修复：移除 eyebrow/kicker、accent 标题词、箭头粘连、装饰点/网格/glow/玻璃/侧边条、宽度动画、大写追踪标签；加入 `overflow-x:clip`、`text-wrap:balance`、`tabular-nums`、`:focus-visible`、`noscript` 回退、错误回退 |
| `npx impeccable detect docs/` | **修复前 37 warnings/slop findings（16 low-contrast、9 codex-grid-background、8 dark-glow、4 side-tab）→ 修复后 0 warnings / 0 slop findings（exit 0）**；另有 152 条非阻塞 `design-system-*` advisory（核心色板/字号/圆角已在 `DESIGN.md`，CSS 中一次性表面 tint 与紧凑图表尺寸未全部列入 frontmatter，按 gate 48 同类豁免记录） |

### 4.2 Hallmark 使用（方向探索 + 反模板审查）
- **现状审查（V2 问题）**：单一 Hero + 重复圆角卡片墙；静态列表代替架构图/流程图；eyebrow/kicker + tracked uppercase 标签泛滥；技术元数据用 `·` 拼接；彩色 glow、侧边条、装饰网格等 AI 常见套路；路线图/实验页缺少可交互原理图。
- **方向探索（保留 Kynorbit 定位）**：
  1. 通用 dark SaaS（渐变 + 玻璃卡片 + 居中 Hero）— 拒绝：模板化、与工程出版式不符。
  2. Blueprint grid / terminal 主题 — 拒绝：装饰网格和全等宽/终端风格会压过真实内容，且与专业工程出版式偏离。
  3. **Engineering Observatory（采用，custom）**：深色观测台 + 细发丝线 + 编号章节 + 等宽数字/状态码 + 可操作 SVG 仪器式图解；每页结构按内容差异化（不做统一 Hero+Cards+CTA）。
- **反模板化改造**：首页去掉 eyebrow/强调词、压缩 Hero 为"标题 + 一句说明 + 操作"（1280×800 内完整可见）；架构页以 6 层可交互图为中心；交付页以可播放 7 节点流程为中心；实验页以 R-001 原理图 + 筛选卡为中心；路线图用可交互时间轴 + 静态文字后备；移除箭头粘连、装饰状态点、侧边条、glow、玻璃、装饰网格、tracked uppercase 标签。
- **`sloplint` 结果（渲染快照静态扫描）**：首页 200 FAIL → 148 FAIL（gate 48 颜色字面量 141 项豁免 + gate 67 大写机器码/专有名词 6 项豁免 + gate 19 A–E 连字符 1 项豁免）；架构 182 → 148；交付 184 → 150。所有非豁免类 FAIL（10a/20/29/34/54/63 等）已消除或按规则裁决，剩余项已记录于 `DESIGN.md`。

## 5. 验证与证据
- `python scripts/generate_dashboard.py --check` PASS；`python scripts/validate_program.py` PASS；`python scripts/validate_portal.py` PASS。
- `node scripts/test_portal_browser.mjs` PASS：8 页 × 桌面/移动、21 张截图、图解交互（play/pause/step/replay/节点点击/键盘/层聚焦/reset）、reduced-motion、无 JS 后备、错误回退、0 console errors。
- 预览截图：`09-dashboard/portal-preview/`（含 8 桌面页、4 移动页、5 交互状态；压缩 JPEG）。
- 审计证据：Impeccable detect 修复前/后 JSON 摘要见 `09-dashboard/PORTAL-V3-DESIGN.md` §10；Hallmark 审查结论见本节 §4.2 与 `DESIGN.md`。
- 未执行：Impeccable 的 `live` 模式（需运行 dev server + 浏览器扩展/交互会话）、Claude/Codex hooks 安装（WorkBuddy 不适用，且不修改现有配置）；Hallmark `sloplint --render`（需 puppeteer-core；已用 Playwright 渲染快照 + 静态 sloplint 替代，并保留浏览器测试作为渲染验证）。

## 6. 边界声明
- 本次仅安装 Skill、建立设计上下文与完成 Portal V3 视觉/交互/工程修正；**未合并 PR #35**、未关闭 Issue、未改 `PROJECT-STATUS.json`、`HUMAN-ACCEPTANCE.json`、Stage 2 Gate、R-001 PARTIAL、C-001 REJECTED、ETH3D 许可范围或任何实验/数据事实。

## 7. 第二轮调用记录（视觉重构纠偏，2026-12-26）

**触发**：项目负责人判定上一轮 V3 仍是"深色背景 + 重复卡片、静态信息图、CSS 网格 + 静态箭头、没有真正的时间轴与播放/暂停/单步/重播"，要求真正调用 Impeccable 与 Hallmark 重构首页、技术架构、当前交付三个样本页。完整报告：[PORTAL-V3-CORRECTION-REPORT.md](PORTAL-V3-CORRECTION-REPORT.md)。

### 7.1 Impeccable v4.13.20（同一安装，未改版本）
- `scripts/impeccable context` 启动器在本机下载引擎失败（`schannel: server closed abruptly`，exit 127）；改用 npm 包内置二进制 `@impeccable/cli-windows-x64` 执行 `context` 与 `measure align`（每页 1 条 `align.left` 光学对齐建议：圆角 `brand-mark` 距 `h1` 左缘 13.7px；DOM 实测两者左缘同为 x=100，记录为 P3 未改）。
- `npx --yes impeccable@4.13.20 detect --json docs/`：**0 warnings**，182 条非阻塞 `design-system-*` advisory；三页静态扫描：0 warnings，3 advisories。
- 渲染 URL 扫描（`detect --json <url> --viewport 1440x900 / 390x844`）：index 0 warnings（1 / 3 straggler advisories）；architecture 0 findings（两个视口）；delivery 1440 1 warning（`repeated-container-text` "DONE" 6×，5 站真实 DONE + 详情徽章，裁决为数据驱动例外）+ 3 advisories，390 0 warnings + 1 advisory。
- `critique` / `polish` / `audit`：单上下文顺序执行（未使用隔离 sub-agent），按 `reference/critique.md` 在每页 critique 首行标注 `⚠️ DEGRADED: single-context (...)`，未写 `.impeccable/critique` 快照；逐页结果见纠偏报告 §9。

### 7.2 Hallmark v2.0.0（同一安装，未改版本）
- 方向探索 3 个：A「技术蓝图与标本」采用；B「空间工作台」拒绝（与上一轮深色 V3 过近、命中 Spent 清单）；C「图纸档案」拒绝（丢失状态语义色）。
- `sloplint.mjs docs/assets/portal-blueprint.css --genre modern-minimal --json`：**0 FAIL / 0 REFLEX / 0 WARN**。
- 渲染快照（3 页 hydrated，内联既有 `portal.css` + 新 `portal-blueprint.css`）：468 FAIL / 348 REFLEX / 20 WARN；新 blueprint 选择器仅 10 条（4× gate 67 机器状态码 + 6× gate 40 对比度误报，浏览器实测 7.56–9.71:1）；其余 826 条来自未改动的 V3 `portal.css`（沿用上一轮豁免类别）。
- `sloplint --render` 仍未使用（需 puppeteer），以 Playwright 渲染快照 + 静态扫描替代。

### 7.3 边界
- 本轮未合并任何 PR；未改 `PROJECT-STATUS.json`、`HUMAN-ACCEPTANCE.json`、Stage 2 Gate、R-001 PARTIAL、C-001 REJECTED、ETH3D 许可或任何实验/数据事实。
- 新增第三方运行时文件仅 1 个：本地内置 GSAP 3.13.0（Webflow GSAP Standard License，非 MIT；许可文本在 `docs/assets/vendor/gsap/LICENSE.txt`），无远程 CDN 请求。

## 8. 第三轮调用记录（Portal V3.1 Spatial 精修，2026-12-26）

- **Hallmark v2.0.0**：参与重新确定方向与图形方案——视觉方向 A「Precision Digital Twin Workbench」采用，B「Neon HUD Cockpit」拒绝；架构图形方案 1「Layered Topology Map」采用，2「Spatial Architecture Map」与 3「Central System Hub」拒绝（分别因保留伪 3D 几何干扰与层级语义不匹配）。`sloplint docs/assets/portal-spatial.css --genre modern-minimal --json`：**0 FAIL / 0 REFLEX / 0 WARN**（初稿 136 FAIL → Token 化与 4px 栅格整改后清零；mono 标签与 78ch 行长亦按规则修正）。
- **Impeccable v4.13.20**：执行 `detect`（静态 + 渲染 URL 双视口）、`measure align`、`impeccable context`（npm 内置二进制），并按 critique → polish → audit 逐页执行。
  - polish 前渲染 URL 警告：index 1（overused-font）+ 390 另有 cramped-padding；architecture 1–2；delivery 24–30（tiny-text 18、undersized-ui-text 6、nested-cards、overused-font、cramped-padding、repeated-container-text）。静态三页另有 `low-contrast`（skip-link 1.7:1）、`cramped-padding`、`design-system-font`。
  - polish 后：静态三页 **0 warnings**（6 advisories），`docs/` 静态 0 warnings（160 advisories）；渲染 URL index 0 warnings、architecture 0 findings、delivery 1440 仅保留数据驱动的 `repeated-container-text` "DONE" 1 条（已接受例外），390 0 warnings。`sloplint` CSS 0 findings。
  - `critique` 仍为单上下文降级运行（每页标注 `⚠️ DEGRADED: single-context (...)`），逐页结果见 [PORTAL-V3.1-SPATIAL-REFINEMENT-REPORT.md](PORTAL-V3.1-SPATIAL-REFINEMENT-REPORT.md) §7。

## 9. 第四轮调用记录（Portal V3.2 信息设计重构，2026-12-26）

- **Hallmark v2.0.0**：沿用 Precision Digital Twin Workbench 方向，对新扩展的 `portal-spatial.css` 执行 `sloplint --genre modern-minimal`。初稿 4 FAIL（3 处颜色字面量 + uppercase eyebrow）/ 28 REFLEX（间距不在 4px 栅格）/ 6 REFLEX（等宽标签）；全部整改后 **0 FAIL / 0 REFLEX / 0 WARN**。
- **Impeccable v4.13.20**：静态 `detect` 六页 **0 warnings**（6 advisories）；渲染 URL `detect` 双视口实际驱动修复：`tiny-text`（cap-now / exp-id / project-id / legend 等 11–11.5px → 12px+）、`undersized-ui-text`（10.5px → 11px）、`low-contrast` 搜索占位符 4.0:1 → ≥4.5:1、`nested-cards`（追溯表与移动端指标芯片）、`hover-layout-shift`（追溯表链接 15px 位移）、`skipped-heading`（几何对照详情补 h3）、`line-length`（68ch）。最终渲染扫描：index / architecture / experiments / roadmap / projects 双视口 **0 warnings**；delivery 仅保留数据驱动 `repeated-container-text` "DONE" 6× 例外。
- **实测**：8 页正文对比度 17.29:1、h1 18.64:1、次级文本 7.50–16.06:1；1440/390 横向溢出 0；移动端所有按钮 ≥44×44px；9 个时间轴图解 reduced-motion 全部终态且粒子隐藏；IBM Plex Sans/Mono 加载成功；0 console error。
