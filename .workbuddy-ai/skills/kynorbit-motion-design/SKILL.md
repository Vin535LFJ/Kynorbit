---
name: kynorbit-motion-design
description: Kynorbit Portal 动效规范：时长/缓动、Diagram Engine 播放控制、SVG 描边/流动动画、性能与 prefers-reduced-motion 降级。修改 portal-diagrams.js、portal.css 动画或新增动效时使用。
---

# Kynorbit Motion Design

## 何时使用
- 修改 `docs/assets/portal-diagrams.js`、`docs/assets/portal.css` 的动画/过渡或页面动效时。

## 原则
1. 动效只服务于信息：连线绘制、节点点亮、阶段推进、数据流方向、交互反馈。**禁止**制造虚假进度、假指标或无限循环装饰。
2. 不引入远程动画库或 CDN。当前 Spatial 图解使用仓库内 vendored GSAP 3.13.0（Webflow GSAP Standard License，见 `docs/assets/vendor/gsap/LICENSE.txt`），基础图解仍使用 CSS + `requestAnimationFrame`/`setTimeout` 状态机；新增依赖须先审查许可、体积和离线行为。
3. 所有自动播放必须有 `play / pause / step / replay` 控件与文本进度（`.dg-progress`，`aria-live="polite"`）。
4. 定时器必须可清理：`controller.clearTimer()` 在 pause/step/replay/destroy 时调用；播放结束自动停止。
5. 动画只改 `opacity` / `transform` / `stroke-dashoffset` / class；禁止对布局属性做持续动画。

## 时长与缓动
- 交互反馈：`var(--dur-fast)`（160ms）；面板/节点切换：`var(--dur-base)`（300ms）；连线绘制/阶段推进：`var(--dur-slow)`（620ms）。
- 自动播放步进：flow/experiment/roadmap 约 950–1000ms，architecture 约 1050ms（首步延迟 320ms）。
- V4 搜索/证据跳转只使用短暂目标高亮（`.is-command-target`，约 2.2 秒后移除）；不得用持续脉冲、弹跳或滚动劫持表示“已定位”。
- 缓动：进入 `var(--ease-out)`，状态切换 `var(--ease-in-out)`；不使用弹跳/闪烁。

## SVG 动画约定
- 连线：`pathLength="1"`，默认 `stroke-dasharray` 虚线低透明度；`.is-active` 使用 `stroke-dasharray:.028 .022` + `@keyframes dg-dash` 流动；反馈边 `.is-feedback` 用紫色。
- 节点：`.dg-node.is-active` 高亮边框 + `drop-shadow`；`.is-visited` 已访问；`.is-selected` 白色边框；`.is-dim` 聚焦时降透明。
- 首屏 Hero 装饰线：`.flowline` 使用 `dg-flow` 虚线移动，不阻塞内容。

## prefers-reduced-motion（强制）
`@media (prefers-reduced-motion: reduce)` 下：
- 全局 `animation:none!important; transition:none!important; scroll-behavior:auto`。
- 引擎 `reducedMotion()` 为真时：`play()` 直接跳到最终步骤（不启动定时器）；`replay()` 只设置到第一步；连线 `stroke-dasharray:none`、`animation:none`；节点详情仍可点击/键盘操作。
- 修改后必须运行 `scripts/test_portal_browser.mjs` 的 reduced-motion 用例（jump to step N/N、edge animationName=none、节点仍可交互）。
- 全站搜索打开/关闭、滚动到目标与移动端 `<details>` 展开在 reduced-motion 下必须保持即时、可读、可操作；目标高亮改为静态背景，不播放动画。

## 可访问性
- 控件为原生 `<button>`；SVG 节点 `tabindex="0" role="button"` + `aria-label` + `<title>`；Enter/Space 选择，ArrowLeft/Right 在节点间移动；`.dg-progress` 为 `aria-live="polite"`；详情面板 `.dg-detail` 为 `aria-live="polite"`。
