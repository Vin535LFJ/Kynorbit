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
