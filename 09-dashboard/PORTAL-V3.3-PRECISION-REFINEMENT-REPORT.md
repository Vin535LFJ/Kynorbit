# Kynorbit Portal V3.3 — Precision Refinement & Interaction Optimization 报告（2026-12-27）

> 基线：已合并 Portal V3.2 的 `master` `dcb6e83`。
> 分支：`feat/portal-v3-3-precision-refinement`（单一独立分支与单一 PR 交付；未新建多余分支，未合并、未关闭 Issue、未删除分支）。
> 合并与部署最终状态（2026-12-27 更新）：**PR #38 已合并到 `master`**（Squash 提交 `cc6a4764792928ac5a388732781164cce155a429`）。合并前实现提交 `eb9c9bb` 与 PR head `7588cbe` 的 CI 均 success（Run `51982917212`、`51983291334`）；合并后 master CI（Run [`51989456474`](https://github.com/Vin535LFJ/Kynorbit/actions/runs/51989456474)）与 Pages Deploy（Run [`51989456486`](https://github.com/Vin535LFJ/Kynorbit/actions/runs/51989456486)）均 **success**，线上 Pages 已验证更新到 `cc6a476`。远端分支由仓库 `delete_branch_on_merge` 自动删除。
> 改造前后对照：[portal-preview/v3.3-precision/compare.html](portal-preview/v3.3-precision/compare.html)（20 张图，全部可加载）
> 跨引擎证据：[portal-preview/v3.3-precision/engines/engine-test-results.json](portal-preview/v3.3-precision/engines/engine-test-results.json)
> 指标快照：[portal-preview/v3.3-precision/metrics-summary.json](portal-preview/v3.3-precision/metrics-summary.json)

## 0. Gate A / B / C 判定

| Gate | 范围 | 判定 | 依据与未完成项 |
|---|---|---|---|
| **Gate A** | WP-01 架构图精修 | **满足（自动与多引擎验证通过）** | 25 模块、34 依赖全部保留；23 条跨层依赖 Lane Routing，浏览器采样 34 路径 × 101 点与非端点模块盒交叉 **0**；默认突出代码/Schema（计算透明度验证）；搜索、层级/状态过滤、证据等级筛选、点击线关系证据（真实鼠标点击）、34 行清单、移动端紧凑手风琴全部实测通过。人工视觉审美确认仍待负责人。 |
| **Gate B** | WP-02 首页真实表达 + WP-03 实验信息组织 | **满足（自动与多引擎验证通过）** | `LIVE SCENE` 移除并实测为 0；STATIC CAPTURE + 静态徽章 + 真实机位元数据 + 本地 Viewer 命令（与 `viewer/README.md` 一致）+ 5 步链路；实验目录 7 锚点、7 卡默认展开关键结果 / 闭合技术细节、14 个指标全部带适用范围、机位一致性数据锁定（4/4 预设 `camera_locked=true`）、放大镜 2.6× 与缩放。 |
| **Gate C** | WP-04 状态追溯 + WP-05 全站一致性 | **条件满足（差 macOS Safari 应用本体补测）** | 单一权威源追溯矩阵 17 行与注册表/Backlog/HUMAN-ACCEPTANCE 完全一致，7 组已知状态全部锁定；Chrome 159、Firefox 162、WebKit 27.2 真实引擎测试全部 PASS，CI Ubuntu Chromium 测试随 PR 执行；reduced-motion、无障碍焦点、移动端触控与布局全部通过。**macOS Safari 应用本体无法在 Windows 本机运行，仅测了同源 WebKit 内核移植版，因此不宣称 Safari 本体 100% 通过。** |

## 1. 变更文件清单

| 文件 | 变更说明 |
|---|---|
| `docs/assets/portal-spatial.js` | 重写 `mountArchitecture`：右侧走廊 Lane Routing + 圆角折线 + 同层上方弧线、默认证据权重、`.sp-dep-hit` 命中层、搜索/层级/状态/证据模式过滤栏、局部关系、关系证据详情面板、移动端多开紧凑手风琴（去每行职责长文） |
| `docs/assets/portal-principles.js` | 几何对照增加缩放读数、机位锁定位置与目标显示、局部放大镜标注 2.6×、详情补充同机位 1:1 像素对齐说明 |
| `docs/assets/portal-spatial.css` | 新增 Lane Routing 默认权重、过滤栏、关系清单、静态标本、场景链路、实验目录、渐进 details、指标适用范围、追溯矩阵移动端横向滚动；关闭架构节点 opacity CSS 过渡并保证选中/相关节点立即可见；Impeccable 修正（去指标嵌套卡、68ch 行长） |
| `docs/assets/portal.js` | `homeSpecimen` 静态截图元数据与本地 Viewer 说明、`sceneChain` 5 步链路；架构 34 行依赖清单 `#dep-ledger`；`expCard` 渐进展开与 `metric.scope`；`experiments` 目录；`projects` 17 行追溯矩阵；标本元数据联动 |
| `docs/assets/evidence/viewer-overview-iso.png` | 从审查包 `01-overview-both-iso.png` 原样复制的真实截图（与机位元数据精确对应的首页默认标签） |
| `docs/data/portal-content.json` | 为 R-001/R-003/C-001/G-001 的 14 个指标增加 `scope`；新增 `traceability_map`（17 个模块的任务、人工项、测试文件、产物路径映射，不写死状态） |
| `scripts/generate_dashboard.py` | `dep_relations` 输出 `pattern`；强制校验指标 `scope`；`geometry_compare` 校验三图层同一相机位置/目标并输出 `camera`；新增 `viewer_runtime`、`home_views`；新增 `build_traceability_map` 实时解析状态 |
| `scripts/validate_portal.py` | 新增 34 依赖保留、pattern、规划模块数 4、7 组已知状态精确值、指标 scope、追溯矩阵一致性、机位锁定、home_views 资源与坐标、无 LIVE 声明等校验 |
| `scripts/test_portal_browser.mjs` | 新增 Lane Routing 几何采样、默认透明度权重、搜索/过滤（34 依赖仍在 DOM）、证据模式、真实鼠标点击关系线、复位后选中可见性、依赖清单、静态标本、目录与渐进展开、机位一致、矩阵一致性与移动端断言 |
| `scripts/test_portal_engines.mjs`（新增） | Chrome / Firefox / WebKit 三引擎可复现测试脚本，输出 JSON 与 JPG 截图；区分启动失败（NOT_RUN）与测试失败（FAIL） |
| `.github/workflows/validate.yml` | JS 语法检查加入 `scripts/test_portal_engines.mjs`（CI 继续运行完整 Chromium 套件） |
| `09-dashboard/PORTAL-V3.2-INFORMATION-REFACTOR-REPORT.md` | **修正过时 PR 状态**：PR #37 已于 2026-12-26 合并（`dcb6e83`），CI Run `51919002702` 与 Pages Run `51919002663` success，远端分支由 `delete_branch_on_merge` 自动删除 |
| `DESIGN.md`、`docs/README.md`、`09-dashboard/PORTAL-V3-DESIGN.md`、`09-dashboard/portal-preview/README.md` | 同步 V3.3 交互、数据契约与测试说明 |
| `09-dashboard/portal-preview/v3.3-precision/` | 前后截图、跨引擎截图与 JSON、`compare.html`、`metrics-summary.json` |

## 2. 每个工作包完成情况

### WP-01 架构图精修（P0）— 完成
1. **Lane Routing**：23 条跨层 `depends_on`（`data-lane="right-corridor"`）走 `源节点底部 → 源层下方通道 → 右侧独立纵向 Lane（x=1282 起，band 右缘为 1264） → 目标层上方通道 → 目标节点顶部` 的正交圆角路径；层带内移除易与竖线相交的说明文字；同层 11 条依赖走模块上方弧线。通道内横向段用区间着色分配互不重叠的子通道 y。
2. **降低交叉与重叠**：浏览器对 34 条路径各采 101 个点与全部 25 个非端点模块盒做内点相交检测，**违规数 = 0**（已固化自动测试）。纵向走廊 Lane 顺序按源/目标端点平均 x 排序减少水平交叉。
3. **区分四类关系**：代码实线蓝（8）、Schema 点划线青（5 2 1.5 2，3）、文档约定虚线灰（3 4，18）、规划点线紫（1.5 4.5，5），配文字图例与高亮模式下拉。
4. **默认突出直接证据**：初始计算透明度代码 0.48 / Schema 0.44，高于文档约定 0.09 与规划 0.14（自动断言验证 `code > contract × 2`）。所有模式下 **34 条依赖均在 DOM 保留**（测试断言恒为 34）。
5. **模块搜索**：按 ID、名称、简称、职责、状态、成熟度、代码文件匹配，仅弱化非匹配项；搜索 `viewer` 实测匹配 5 模块、弱化 20 模块。
6. **层级和状态过滤**：层级含 L0–L5 与 FB（L2 匹配 7 模块）；状态列出真实存在的机器码；可组合；「清除过滤」一键还原。过滤不删除节点或依赖。
7. **点击模块突出上下游**：上游边冰青、下游边蓝色强调；修复了「复位后 GSAP 内联 `opacity:0.15` 与 CSS transition 导致上下游偏暗」问题（关闭节点 opacity transition，选中/相关节点 `0.98 !important` 立即生效，测试断言 >0.9）。
8. **查看关系证据与来源**：10px 透明命中线（置于模块层下方避免抢节点点击）支持鼠标点击打开关系详情；模块详情提供「关系证据」按钮；详情展示两端状态、类型解释、关系说明、声明等级与当前等级差异、源码匹配 `pattern`、来源文件链接；页面下方 `#dep-ledger` 列出全部 34 条关系。移动端紧凑手风琴 + 全部展开/收起 + 搜索自动展开匹配层。

### WP-02 首页真实场景展示（P0）— 完成
- **审查结论**：原 `homeSpecimen()` 静态 `<img>` 配 `LIVE SCENE / VS001` 易被误读为实时三维，已改正。
- **嵌入真实 Viewer 可行性（结论：不在公网 Pages 内嵌）**：真实 Scene Package 大小为 **320,724,618 B（约 305.9 MiB）**（`package-validation.json` 为 `ok=true`，3 个资产对象），位于仓库外本地目录；GitHub Pages 只发布 `docs/`，嵌入 iframe 在公网必然找不到包路径。派生预览 GLB 约 2.42 MiB（`2,540,492` B），把派生二进制或大包放进 Git 涉及未经批准的大型二进制与许可传播范围，本轮不擅自复制。
- **替代方案（真实截图 + 场景素材 + 模型对照预览）**：`STATIC CAPTURE` + 「静态采集 · 非实时三维交互」徽章 + `STATIC SCREENSHOT` HUD（测试断言无 `LIVE SCENE`）；4 个标签对应审查包原图并显示真实相机 position/target 与 GitHub 来源及许可；提供与 README 一致的本地交互命令（`node server/serve.mjs --package-root <scene-package-dir> --dist-dir dist --port 4173`，在 `viewer/` 执行）和 URL `http://127.0.0.1:4173/?package=/package/`；新增 5 步链路，状态直接取 `delivery.flow.nodes`（前 4 步 DONE，人工审查 WAITING_USER）。

### WP-03 实验页面信息组织（P1）— 完成
1. 目录与锚点：3 个原理锚点 + 7 个实验锚点，目标 `scroll-margin-top: 88px`；测试断言目标存在且点击 R-003 后 hash 正确。
2. 渐进展开：关键结果、全部指标、下一 Gate 默认可见；技术细节与数据许可放进默认闭合的 `<details class="exp-more">`。桌面页高由 **10,540px → 7926px**。第三方原始视频帧因权利未独立核实不在公网新增复制。
3. 素材局部放大：1×–4× 缩放、同步平移、2.6× 放大镜（默认主体区域）与实时读数，测试覆盖。
4. 机位与尺度一致：生成器强制校验 4 预设的 `pointcloud`、`glb`、`both` `camera` 相等（否则构建失败）；前端两图注显示相同 position/target 并由浏览器比对相等；尺度为同一米制 Scene Package。
5. 指标适用范围：14 个指标全部带 `scope`（生成器校验非空）。无指标实验明确写「当前无已确认的量化结果指标（PLANNED / BLOCKED_LICENSE），不虚构数值」。
6. 移动端密度：细节默认折叠、指标去框、触控控件 ≥44×44px、横向溢出 0。

### WP-04 项目状态与证据追溯（P1）— 完成
- `traceability_map` 仅配置 ID 与真实路径，由生成器实时解析模块 `status_source`、Backlog 与 `HUMAN-ACCEPTANCE.json` 状态，校验测试/产物路径存在。
- 矩阵模块状态、任务状态、人工状态分别在生成器校验、门户校验器与浏览器测试中核对与权威源一致。
- 已知 7 组状态精确断言全部通过；V3.2 报告过时 PR 状态已修正为合并后事实。

### WP-05 全站一致性（P2）— 条件完成（Safari 本体待补）
- 图形语言、导航与锚点、无障碍 label/焦点环/键盘操作、reduced-motion（8 个时间轴图解全部终态且粒子隐藏）实测通过。跨引擎见第 5 节。

## 3. 架构图修改前后对比

| 维度 | V3.2（改造前） | V3.3（改造后） |
|---|---|---|
| 跨层走线 | 中心到底部贝塞尔曲线穿中间层 | 右侧独立走廊 Lane Routing（23 条跨层）+ 层间通道圆角折线 |
| 线穿模块盒 | 曲线穿中间层模块区域 | 采样检测 **0 条路径**穿非端点模块盒 |
| 默认权重 | 各等级接近 | 代码/Schema 突出，文档/规划弱化（全部保留） |
| 查询 | 无搜索/过滤 | 搜索 + 层级 + 状态 + 证据高亮模式 + 清除（34 条不删） |
| 关系来源 | 模块详情文字 | 点击线 / 关系证据按钮看源码匹配串与文件 + 34 行清单 |
| 复位后选中 | GSAP 0 步内联透明度使上下游偏暗 | 选中/相关节点立即 0.98 可见 |
| 移动端 | 每模块带长职责段 | 紧凑模块行 + 搜索自动展开 + 全部展开/收起 |

## 4. 真实浏览器截图

- **前后并排对照**：`09-dashboard/portal-preview/v3.3-precision/compare.html`（20 张图全部 `naturalWidth > 0`）。
- **关键状态**：`after/architecture-selected.jpg`、`architecture-filtered.jpg`、`architecture-relation-evidence.jpg`、`architecture-local-relation.jpg`、`architecture-playing.jpg`、`index-hero-viewport.jpg`、`experiments-geometry-active.jpg`、`projects-matrix.jpg`。
- **跨引擎**：`engines/chrome-*.jpg`、`engines/firefox-*.jpg`、`engines/webkit-*.jpg`（每引擎 3 张）。

## 5. 自动化与跨浏览器测试结果

- **Chrome 全量套件**：**PASS** — Chrome `159.0.8154.58`，16 项版式检查，31 张截图，console error **0**；链接、键盘焦点环、失败回退、无 JS 回退、reduced-motion 全部 PASS。
- **跨引擎脚本**（每引擎 5 组断言）：

| 引擎 | 版本 | 结果 | 覆盖 |
|---|---|---|---|
| Chrome（系统本体） | 159.0.8154.58 | **PASS** | 8 路由 HTTP/对比度/溢出、架构 25/34/Lane/搜索/详情、标本静态切换/实验筛选、390 手风琴与搜索展开、reduced-motion |
| Firefox（Playwright 构建） | 162.0 | **PASS** | 同上（Firefox 移动项以 390 视口测试） |
| WebKit（Playwright 构建） | 27.2 | **PASS** | 同上（WebKit 内核移植版实测） |

- **Safari 说明**：macOS Safari 应用本体只能在 macOS 运行；本轮在 Windows 上实测 **WebKit 27.2** 作为同源内核代理验证，不等同于 Safari 应用本体通过。
- **Chromium Linux**：由 PR CI 的 Ubuntu 环境安装 Chromium 后运行 `test_portal_browser.mjs`。

## 6. CI 和部署状态

- 本地：第 9 节复现命令（含 Lab 单测与 Viewer 测试/构建）在提交前全部通过。
- **CI / Pages / PR 最终状态（2026-12-27 核实）**：
  - PR **#38**：`closed` / `merged: true`（Squash 提交 `cc6a476`）。合并前 PR CI：Run `51982917212`（`eb9c9bb`）与 `51983291334`（`7588cbe`）均 **success**。
  - 合并后 master CI Run [`51989456474`](https://github.com/Vin535LFJ/Kynorbit/actions/runs/51989456474) → **success**；Pages Deploy Run [`51989456486`](https://github.com/Vin535LFJ/Kynorbit/actions/runs/51989456486) → **success**。
  - 线上 `data/site-build.json` 已核实为 `cc6a476`（Run `51989456486`）；线上 Pages 为当前最新门户。

## 7. 未解决问题及风险

1. **macOS Safari 本体未实测**：Windows 环境限制，Gate C 标为「条件满足」。建议在 macOS 上用 `python -m http.server 8000 --directory docs` 后重点测架构 Lane 折线、点击连线与对照放大镜。
2. **人工视觉验收未完成**：门户改版的主观确认与 VS2-04 人工审查仍需项目负责人完成。
3. **长页面保留**：projects 桌面约 9224px（17 行矩阵，移动端容器内横向滚动）；delivery 约 7957px。为保留可追溯信息而保留。
4. **首页不内嵌 3D 的代价**：公网访客不能直接在门户内拖拽三维模型，需本地运行 Viewer；页面已明确指引，未把静态图冒充实时 3D。
5. **Firefox/WebKit 不在默认 CI**：GitHub Actions Ubuntu 默认只装 Chromium；跨引擎脚本已提交可复跑。
6. **Impeccable 数据驱动例外**：时序 `"已执行（有运行证据） · DONE"` 与原理图 `"已完成 · DONE"` 属真实状态重复，作为数据驱动例外保留；Hallmark `sloplint` 为 **0 FAIL / 0 REFLEX / 0 WARN**。

## 8. 下一步建议

1. 负责人审阅 PR 与 `compare.html` 后决定是否授权合并；合并后确认 master CI、Pages 与版本身份。
2. 在 macOS Safari 本体补测一次（补齐 Gate C 最后一项）。
3. VS2-04 仍须负责人独立审查后记录结论；不以自动测试替代。
4. 若未来要在公网直接预览轻量三维模型，需先审批派生预览 GLB 的分发许可与入仓策略，并复用 `viewer` 构建产物而非重写渲染器。

## 9. 复现命令

```bash
python scripts/generate_dashboard.py
python scripts/generate_dashboard.py --check
python scripts/validate_program.py
python scripts/validate_portal.py
python -m unittest discover -s kynorbit-lab/tests
node --check docs/assets/portal.js && node --check docs/assets/portal-spatial.js && node --check docs/assets/portal-principles.js
node --check scripts/test_portal_browser.mjs && node --check scripts/test_portal_engines.mjs
CHROME_PATH="<chrome>" PORTAL_EVIDENCE_DIR="<dir>" node scripts/test_portal_browser.mjs
CHROME_PATH="<chrome>" node scripts/test_portal_engines.mjs
```


## 10. 合并后收尾核对与项目重心转回（2026-12-27）

### 10.1 V3.3 线上功能与技术核对结果（非人工审美验收）

- **线上身份**：`https://vin535lfj.github.io/Kynorbit/data/site-build.json` 的 `commit` 为 `cc6a4764792928ac5a388732781164cce155a429`。
- **架构图线上实测**：渲染 25 个模块节点、34 条依赖（其中 23 条为 `data-lane="right-corridor"` 跨层 Lane Routing）；模块搜索输入 `colmap` 时非匹配项被弱化，点击「清除过滤」后非匹配弱化数回到 0、25 个节点全部恢复。连线是否清晰、交互是否自然的主观判断交由项目负责人目视确认。
- **首页线上实测**：显示 `STATIC CAPTURE` 与「静态采集」标识，页面中无 `LIVE SCENE`；5 步输入→重建→Package→Viewer→审查链路展示正常。
- **实验页线上实测**：`#geometry-compare` 等锚点目标存在，7 个实验目录链接与默认闭合技术详情正常；17 行追溯矩阵正常渲染。
- **前后对照页**：`09-dashboard/portal-preview/v3.3-precision/compare.html` 共 20 张图全部加载成功（`broken = []`）。线上页面检查均为 0 console error。
- **Safari 待办处理**：按负责人决定，macOS Safari 应用本体补测**单独保留为待办**，不再作为本次收尾阻塞项；报告中 Gate C 维持「条件满足（WebKit 内核已测、Safari 本体待补）」的诚实标注。
- **门户开发暂停**：V3.3 作为当前门户收尾版本。后续不追 V3.4 等版本号，不扩充编辑器、Studio 或额外平台模块；下一批开发只在 VS001 人工验收暴露真实能力缺口后确定。

### 10.2 VS2-04 / R-001 人工视觉审查统一入口

- **统一交互审查入口**：`viewer/evidence/vs001-runtime-scene/review-packet/REVIEW-ENTRY.html`（离线可用、零外部请求；按三大判断维度组织证据，判定项 1–7 与 `HUMAN-ACCEPTANCE-FORM.md` 一致，全部结论默认留空；已用真实浏览器测试：默认 0 个选中项、空表提交被拦截、填满后仅生成可复制文本摘要、清空按钮有效，全程未修改任何状态 JSON）。
- 审查包 `README.md` 与 `HUMAN-ACCEPTANCE-FORM.md` 中过时的未合并分支/提交描述已同步修正（PR #32 已合并）；`START_HERE.md` 的 VS2-04 条目已指向该统一入口。
- 本次收尾**未改动** `09-dashboard/HUMAN-ACCEPTANCE.json`、`00-program/ACTIVE-BACKLOG.md` 或任何 Stage Gate；VS2-04 仍为 `WAITING_USER`、R-001 仍为 `PARTIAL`、Stage 2 Gate 仍为 `NOT_PASSED`，Issue #27 与 #4 保持 OPEN。
