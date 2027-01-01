# Kynorbit 行业标杆与技术标杆基线 v1.0

- **状态：** ADOPTED RESEARCH BASELINE（用于 G01–G12 目标定义、方案选择与验收设计；不是实现完成或人工验收声明）
- **生效日期：** 2027-01-01
- **权威关系：** 本文件保存逐页与逐技术标杆的完整证据；总体目标、状态、依赖和第一阶段 Backlog 以 [GOAL-BASELINE-v1.0.md](GOAL-BASELINE-v1.0.md) 与 [goal-baseline.json](goal-baseline.json) 为准。门户八页的原始实访记录仍以 [benchmark-matrix-v4.json](../docs/data/benchmark-matrix-v4.json) 和 [portal-v4-audit.json](../docs/data/portal-v4-audit.json) 为证据。
- **机器可读摘要：** [technical-benchmark-baseline-v1.json](../docs/data/technical-benchmark-baseline-v1.json)

- **查询日期：** 2027-01-01（Asia/Shanghai）
- **性质：** 本轮为只读研究与证据整理；没有下载模型权重、安装新环境或运行 GPU 实验。报告与配套治理文件作为本轮受跟踪变更提交，不改写历史指标、人工验收、Stage Gate 或 Issue 状态。
- **复用基础：**
  - `docs/data/benchmark-matrix-v4.json`：2026-12-31 的 9 个门户/3D 产品标杆与 59 张 WebP 截图归档。
  - `docs/data/portal-v4-audit.json`：8 页 × 8 维 before/after 审计。
  - `docs/data/audit-sources/da3-vggt-licenses-versions.json`：DA3、VGGT、COLMAP 版本、许可、坐标与资源预检。
  - `04-experiments/STAGE-3-MINIMUM-START-PLAN.md` 与 `stage3-preflight.json`：Stage 3 当前预检边界。
- **证据边界：** 本文把产品体验标杆、成熟技术项目能力、Kynorbit 已有真实证据、后续建议分开。门户评分为内部 0–5 审计量表，不是外部认证，也不等于负责人人工验收。

## 1. 本轮新增核验

### 1.1 链接与可访问性

2027-01-01 对官方来源做了 HTTP 复核。除 Observable 首页返回 HTTP 429（速率限制）外，下列主要官方页面均返回 HTTP 200：

- Linear Projects / Initiatives / Timeline
- Apple Human Interface Guidelines
- Three.js Examples
- Cesium Stories
- Sketchfab 3D Viewer
- Polycam 3D Model Viewer
- COLMAP、Depth Anything 3、VGGT、VGGT-Omega 官方仓库或项目页
- DA3、VGGT、VGGT-Omega 对应论文页
- Nerfstudio、gsplat、Open3D、CloudCompare、MeshLab 官方文档/站点

Observable 的 2026-12-31 真实 Chrome 访问、交互记录与截图仍保存在 `docs/data/audit-sources/benchmark-viz-hig.json` 和 `docs/data/benchmark-matrix-v4.json`。本轮不把 429 解释为页面失效，也不把旧截图冒充 2027-01-01 的新访问。

### 1.2 官方仓库快照

| 项目 | 2027-01-01 官方 HEAD 或版本 | 官方许可 | 说明 |
|---|---|---|---|
| COLMAP | tag `4.2.1`；HEAD `670179e812c5a76a20d44aa4ab9388e219e2972d`（2026-12-30） | New BSD；依赖单独许可 | 仓库明确说明依赖可能影响最终分发许可；Kynorbit 当前实测基线仍是 3.13.0 |
| Depth Anything 3 | HEAD `3d835ec1a5802d64a8b8b15f817a1ab54809bfe4`；无数值 tag | 代码 Apache-2.0 | DA3-SMALL/BASE 权重 Apache-2.0；LARGE 系列和权重许可存在非商业/冲突边界 |
| VGGT | HEAD `a288dd0f14786c93483e45524328726ab7b1b4ce`；无数值 tag | VGGT License v1 + AUP；原 checkpoint CC BY-NC 4.0 | 商业 checkpoint 另为 gated，完整条款仍未取得 |
| VGGT-Omega | HEAD `48b23c8ce72c9a8fcf987f0d7f43d8e4870759f6`（2026-09-22）；无数值 tag | FAIR Noncommercial Research License v1 | HF `facebook/VGGT-Omega` 为 manual gate，revision `1041e80fc0e911235d3426b0a3d9a81075111a53` |
| Nerfstudio | tag `v1.1.5`；HEAD `50e0e3c70c775e89333256213363badbf074f29d` | Apache-2.0 | 完整 NeRF/3DGS 训练、查看、导出与评估工作流参考 |
| gsplat | tag `v1.5.3`；HEAD `399be6ee57e31cfe25320638e9830f4507b600da`（2026-12-31） | Apache-2.0 | CUDA Gaussian 光栅化与 densification/pruning strategy 库 |
| Open3D | tag `v0.20.0`；HEAD `d40a92d1f0631093bb624a79da2f56242b1be72b` | MIT | Kynorbit 本机预览环境已用 0.20.0 生成派生 GLB |
| CloudCompare | tag `v2.14.beta4`；HEAD `2106664694c3156a89018ad31a5435e1c47931aa`（2026-12-30） | GPL-2.0-or-later | 适合作为交互式点云/网格 QA 参考；不应无审查嵌入产品分发 |
| MeshLab | HEAD `71e7b0b53cd98f520f84cb17b31bac6f1ef947cc` | GPL-3.0 | 适合作为人工清理、检查与滤波器参考；copyleft 边界需单独审查 |

## 2. 八页门户标杆对照矩阵

### 2.1 逐页矩阵

| 页面 | 标杆与具体参考页 | 解决的问题 | 可借鉴 | 不能照搬 | 当前证据与差距 | 推荐方向 | 改造验收 |
|---|---|---|---|---|---|---|---|
| Home | Cesium Stories、Sketchfab 3D Viewer、Polycam 3D Model Viewer、Three.js Examples | 60 秒内说明产品价值、真实成果和下一步 | 三维主体优先；首屏直接给真实证据；每个动作有明确结果 | 大浮层遮住窄屏；把宣传文案当可操作功能；静态图伪装实时 Viewer | V4 before 4.00 → after 4.62；已有 STATIC CAPTURE 标识、本地 Viewer 命令、全站搜索；残余为公网不嵌入 305.9 MiB 包、390px 页高增加 2.63% | 保留现有真实标本与边界说明；下一轮只在证据或真实 Viewer 承载条件变化时升级 | 首屏能在无交互下回答“是什么/已交付/下一阶段”；本地 Viewer 命令可从真实浏览器执行；静态/实时标识不混淆 |
| Strategy | Linear Projects/Initiatives、Apple HIG Layout | 区分长期愿景、A–E 能力版图、当前垂直切片与不做事项 | 明确层级；把长期目标和当前项目分开；边界用可扫读结构表达 | 把战略做成无数据的卡片墙；混用状态/健康/优先级而无语义 | before 3.75 → after 4.38；残余为缺少可交互的“能力成熟度 × 阶段”矩阵 | 用 G01–G12 单一机器可读数据补成熟度/阶段视图，不从页面手工复制状态 | 每个目标显示状态、成熟度、证据和下一任务；数据与权威 JSON 一致；移动端无溢出 |
| Roadmap | Linear Timeline / Projects / Milestones / Dependencies | 解释阶段、任务链、依赖和 Gate | 阶段高度看时间线/依赖；任务留在紧凑台账；里程碑和依赖直接编码在图上 | 把 issue 级任务全塞进总路线图；用装饰时间线替代 Gate | before 4.12 → after 4.62；已有 Stage 0–4 图、任务链、Gate 详情；残余为 Gate 缺口分散、移动页高增加 4.35% | 增加“当前 Gate 缺口汇总”并从权威状态生成；保留 Stage 与 G 目标两层映射 | Gate 未满足项可一屏查全；每个依赖有类型与证据；状态不与 Backlog 冲突 |
| Architecture | Three.js Examples、Observable、Cesium Stories | 展示真实模块职责、依赖方向、代码与成熟度 | 目录/预设与主视图分离；控制变化立即可见；图形与数据、证据同上下文 | 纯开发演示壳；控件遮挡数据；无单位/图例/Reset；装饰性拓扑 | before 4.00 → after 4.75；六层、25 模块、34 依赖可筛选回焦；残余为依赖明细尚无逐列筛选、手机用垂直手风琴 | 保持桌面拓扑与移动结构等价；只在 G01–G12 需要时补充依赖过滤，不做图库重写 | 每个可见模块有源码/规划证据；筛选计数与空结果正确；键盘可选中节点；reduced-motion 生效 |
| Experiments | Nerfstudio Docs、Observable、gsplat 文档 | 按研究问题、配置、结果、指标边界与限制解释实验 | 方法—配置—资源—命令—限制相邻；连续控制配当前值和 Reset；关键值直接标注 | 把点云 F1 写成 Mesh 指标；把 PSNR-only 写成通用质量；虚构未运行的实验 | before 4.12 → after 4.75；7 项实验、指标 scope、许可与筛选完整；残余为部分第三方素材仅链接、无新视角指标对照 | 保持实验单源；未来接入 VGGT-Omega/DA3 时只增加预检与计划状态，真实结果出现后再展示指标 | 每个指标标明对象、数据集、split、硬件、配置和证据路径；PLANNED/NOT_RUN 不显示为成果 |
| Projects | Linear Projects / Initiatives / Dependencies | 从项目、能力、模块、任务、测试、产物到人工验收建立追溯链 | 同一数据驱动列表/时间线；稳定 ID；进度用分数与状态；证据可从行内进入 | 过暗高密度 UI；多个 tracker；过度使用标签导致口径冲突 | before 3.88 → after 4.62；17 行追溯矩阵与状态机来自权威数据；残余为矩阵尚无行内状态筛选、移动端需一次展开 | 把 Project → Dataset → Task → Experiment/Run → Artifact → Review → Delivery 建成机器可读关系模型，门户由它生成 | 任一交付物可反查数据集、run、任务、代码版本、许可与验收；孤儿引用为零 |
| Delivery | Cesium Stories、Sketchfab、Polycam Virtual Walkthrough | 展示输入到成果与人工验收的完整链路，区分 CI、真实运行、质量、人工接受和 Gate | 分步叙事与相机/图层同步；编号注释；当前步骤与暂停反馈；来源靠近产物 | 慢加载画布替代静态证据；自动播放假装已验收；隐藏 PARTIAL 限制 | before 4.12 → after 4.75；7 节点流水线、8 消息时序、真实素材/测量和人工记录；残余为公网不能嵌入 305.9 MiB 包，第 4/5 项仍 PARTIAL | 保持“自动 PASS / 真实运行 / 质量 PARTIAL / 人工接受 / Gate”分栏；未来只接入新真实 run 的证据 | 每阶段同时有产物、校验、质量、性能、许可与人工结论；任何 PARTIAL 都不能被总 Gate PASS 覆盖 |
| Glossary | Observable、Apple HIG、Three.js Examples | 准确使用术语并沿关系跳到模块、实验和证据 | 术语、关系图、来源与上下游同上下文；搜索有计数；稳定深链 | 把知识库做成孤立词典；用全连接图制造视觉噪声 | before 3.50 → after 4.62；21/21 术语有模块/实验/证据关系；残余为移动页高增加 77.55%、关系图不是全连接图 | 保持五阶段链与卡片关系；移动端优先按阶段/关系密度折叠 | 每个术语有稳定锚点、权威解释和至少一个可追溯关系；搜索/深链/键盘均可达 |

### 2.2 八维评分现状

内部审计维度为：

1. 信息架构
2. 内容准确性/目的清晰度
3. 视觉表达
4. 交互体验
5. 证据可追溯性
6. 响应式
7. 可访问性
8. 性能/动效

`portal-v4-audit.json` 记录：8 页 × 8 维的 after 评分全部 ≥4/5，最低为 4；V4 改动前存在 1 个 2 分项（Glossary 的视觉关系表达）和多个 3 分项，均已整改或复验。三档视口 before/after 均无横向溢出，控制台页面错误均为 0。

建议在权威总体目标文档中把 G01 写为 **PARTIAL**，不能写 ACHIEVED：八页内部评分达到阶段目标，但仍有逐页 residual issues，且内部审计不等于真实用户研究、无障碍专业审计或长期可用性验证。

### 2.3 全局体验标杆结论

- **导航与搜索：** Linear 的层级 + Observable 的数据上下文 + Apple HIG 的键盘/焦点原则，支持 Kynorbit 当前的单源导航与 Ctrl/⌘K 命令面板。下一步应验证真实任务完成率与屏幕阅读器路径，不继续堆叠导航入口。
- **渐进披露：** Apple HIG 与 Three.js 目录都说明“先主任务、再深度”；Kynorbit 用原生 `details` 压缩移动长页方向正确。需要继续以真实任务时长、滚动高度和可发现性权衡，不能以删证据换短页。
- **三维表达：** Cesium/Sketchfab 的最强借鉴是“对象、解释、来源、控制同屏”，不是品牌视觉。Kynorbit 在公网继续使用真实静态采集 + 本地 Viewer 命令是合理边界，除非后续部署能承载完整 Scene Package 与性能预算。
- **状态诚实：** Polycam 的文案与控件落差、Sketchfab 的许可字段位置都是反例。Kynorbit 应继续把静态/实时、计划/运行、自动/人工、点云/Mesh 指标分开。

## 3. 3D 技术标杆矩阵

### 3.1 多路线重建

| 路线 | 官方来源与范围 | 许可与权重 | 能力/优势 | 限制 | Kynorbit 当前证据 | 建议 |
|---|---|---|---|---|---|---|
| COLMAP | <https://colmap.github.io/>、<https://github.com/colmap/colmap>；官方最新 tag 4.2.1 | New BSD；第三方依赖单独许可 | SfM、MVS、融合、Poisson 等可检查的传统全流程；适合作为可复现经典基线 | 多阶段参数敏感；稀疏/稠密和 Mesh 质量必须分开；没有模型权重 | 3.13.0 真实 44/44 注册、15,773 稀疏点；Independent Dense 2400 px fused cloud 3,368,012 点；F1@5cm 0.824972；Poisson 非水密 | 保持 3.13.0 为已测基线；4.2.1 作为待评估升级，不静默替换 |
| Depth Anything 3 | <https://github.com/ByteDance-Seed/Depth-Anything-3>、<https://arxiv.org/abs/2511.10647>；HEAD `3d835ec` | 代码 Apache-2.0；DA3-SMALL/BASE 权重 Apache-2.0；LARGE 系列非商业或冲突 | 多视图深度与相机联合推断；SMALL 137,248,940 bytes，候选轻量；输出可转 COLMAP/PLY/GLB/3DGS | 主系列相对尺度；分辨率/参考视角策略影响可比性；A100 80GB 数字不能外推 8GB；部分权重许可不清 | 仅完成版本、许可、输入输出和资源预检；未下载权重、未运行 | 在 DA3 路线内先运行 DA3-SMALL，固定输入顺序、参考视角、Sim(3) 对齐与评价协议；DA3-BASE 单列 |
| VGGT-1B | <https://github.com/facebookresearch/vggt>、<https://arxiv.org/abs/2503.11651>；HEAD `a288dd0` | 代码自定义许可 + AUP；原 checkpoint CC BY-NC 4.0；商业 checkpoint 另 gated | 前馈推断相机、深度、point map、tracks；OpenCV world-to-camera；首帧参考系 | 4.68 GiB 权重；归一化尺度；8GB 目标机高 OOM 风险；商业 checkpoint 条款未取全 | 仅预检；未下载、未运行；R-002 仍 PLANNED/NOT_RUN | 保留为已审查的非商业 fallback；不得把商业路线写成已许可 |
| VGGT-Omega | <https://github.com/facebookresearch/vggt-omega>、<https://arxiv.org/abs/2605.15195>、<https://huggingface.co/facebook/VGGT-Omega>；HEAD `48b23c8` | 仓库与权重为 FAIR Noncommercial Research License v1；HF manual gated | 官方后续模型；README 明确 `VGGT-Omega-1B-416-Reproduction` 是后续基准比较参考 checkpoint；输出相机与深度 | 4,576,703,488 bytes（4.262 GiB）参考权重；A100 官方表 1 帧 6.02 GB、10 帧 6.67 GB、25 帧 7.80 GB；manual gate；非商业 | 2027-01-01 完成公开仓库、许可、HF 元数据和资源表预检；未申请、未下载、未运行 | **当前计划已同步：** 经负责人批准并完成 gate 后，把 416-Reproduction 作为条件式首要研究 benchmark 候选；先做 1–2 帧目标机显存 smoke，再决定 6 帧窗口；VGGT-1B 保留 fallback。R-002 仍保持 PLANNED/NOT_RUN |

### 3.2 点云与 Mesh 工具链

| 工具/路线 | 官方来源 | 许可 | 可借鉴能力 | 边界与风险 | Kynorbit 已有使用 | 建议 |
|---|---|---|---|---|---|---|
| Open3D 0.20.0 | <https://www.open3d.org/docs/release/>、<https://github.com/isl-org/Open3D> | MIT | Python/C++ 点云、网格、注册、法线、滤波、可视化、格式 I/O | 通用库，不自动提供实验治理、尺度来源、质量门槛或可复现 run；不同算法参数仍需记录 | 0.20.0 用于从原始 Poisson PLY 生成 2,540,492 bytes 派生 GLB；只作浏览器预览 | 作为程序化工具和测试 helper；不得用简化 GLB 代表原始 Mesh 质量；后续清理/检查应输出参数和资产派生关系 |
| CloudCompare | <https://www.cloudcompare.org/doc/wiki/index.php/Main_Page>、<https://github.com/CloudCompare/CloudCompare> | GPL-2.0-or-later | 交互式点云/网格比较、标量场、配准与目视检查；适合人工 QA 参考 | copyleft；手工操作易漏参数；当前官方 tag 仍为 2.14 beta 系列，不能把 beta 当稳定生产依赖 | 未纳入运行链 | 作为人工审查与诊断参照；如使用，必须记录版本、操作参数、输入哈希与输出；不直接嵌入闭源产品 |
| MeshLab | <https://www.meshlab.net/>、<https://github.com/cnr-isti-vclab/meshlab> | GPL-3.0 | Mesh 清理、拓扑/边界检查、滤波、可视化与人工修复 | copyleft；交互式修复不可自动成为可复现实验；清理后 Mesh 是派生成果 | 当前 Kynorbit 使用 COLMAP Poisson 和自建拓扑诊断；未纳入 MeshLab | 作为人工 QA/算法对照，不替代当前诊断脚本；任何清理必须保留原 Mesh、派生链与质量前后对比 |
| COLMAP Poisson | COLMAP 官方文档与本地 3.13.0 真实运行 | New BSD（依赖另审） | 已集成到真实基线；可复现命令与日志完整 | 当前 R-001 原始 Mesh 非水密：87 边界环、86,200 边界边、171 连通分量；点云 F1 不适用于 Mesh | 1200/2400 px Poisson 已真实运行，派生 GLB 只作预览 | 保留为已测基线；质量仍按 Mesh 专属拓扑与人工证据评价；不得因 Viewer 改进把 PARTIAL 改 PASS |

### 3.3 3D Gaussian Splatting

| 项目 | 官方来源与版本 | 许可 | 可借鉴 | 不能混淆 | 对 Kynorbit 的建议 |
|---|---|---|---|---|---|
| Nerfstudio | <https://docs.nerf.studio/>、`v1.1.5` | Apache-2.0 | 模块化方法、配置、训练日志、web viewer、`ns-eval`/导出工作流 | NeRF/3DGS 的渲染指标不能证明 Mesh/点云几何；NeRF 导出点云不是几何真值 | 作为协议与工程组织参考；当前不引入整套依赖，避免与现有轻量 Runner 重复 |
| gsplat | <https://docs.gsplat.studio/>、`v1.5.3` | Apache-2.0 | CUDA rasterization；`DefaultStrategy` 提供 duplicate/split/low-opacity prune/opacity reset；`MCMCStrategy` 提供 relocate/sample/perturb 与 `cap_max`；可复现 PSNR/SSIM/LPIPS 评价 | 固定 Gaussian 训练演示不等于完成标准 densification/pruning；rasterizer 或策略存在不等于 Kynorbit 已跑有效新实验 | 本机 WSL 已有 1.5.3；建议作为未来 R-003 自适应训练实现的优先参考/候选依赖，先补 CPU 状态机单测、事件日志、Gaussian 上限与显存门禁 |

Stage 3 已预登记的 `densification` 区间、梯度阈值 `0.0002`、剪枝阈值 `0.005`、reset 步 `3000/6000` 与 gsplat `DefaultStrategy` 的核心语义一致；Kynorbit 预检使用每 200 步 refine、200,000 上限，而 gsplat 默认 refine 每 100 步且 `MCMCStrategy` 默认 cap 为 1,000,000。后续实现必须保留 Kynorbit 预登记值或形成新的冻结配置，不能把库默认值静默带入。

## 4. 对 G01–G12 的直接启示

### G01 行业标杆级门户体验

- 已有 V4 的内部八页八维评分与 9 产品实访证据；下一步是补总体目标可视化与真实可用性验证，不应再次全面换肤。
- 状态/依赖/证据必须来自单一机器可读源。G01 可在总体目标矩阵、Gate 缺口汇总和可访问性复验上继续推进。

### G02 专业 3D Viewer

- 专业标杆的共同点是“视口—对象元数据—图层/检查—来源许可”相邻，且控制状态可见可复位。
- 当前 Viewer 已满足 VS001 只读审查；剖切、测量、拾取、标注和多成果对比只进入研究/分阶段计划，不应从标杆展示直接推导为开发授权。

### G03 完整项目工作空间

- Linear 的借鉴点是 Initiative/Goal → Project/Stage → Milestone/Gate → Task 的清晰层级，以及同一权威数据驱动多种视图。
- Kynorbit 需要把 Project → Dataset → Task → Experiment/Run → Artifact → Review → Delivery 关系落成机器可读 Schema/校验器；不能以卡片墙或第二套手工 tracker 代替。

### G04 统一空间数据规范

- VGGT/VGGT-Omega 的 OpenCV world-to-camera、首帧参考和相对尺度，与 DA3 的参考视角/对齐策略、COLMAP 的独立尺度共同说明：世界系、相机系、尺度来源、对齐变换和残差必须是显式数据。
- 已有 Stage 3 相机/尺度协议可作为最小机器可读规范起点；下一步应把 Python、TypeScript、Schema 和 Viewer 的同一字段契约加测试。

### G05 多路线 AI 重建

- COLMAP 是已实测经典基线；DA3-SMALL 是 DA3 路线内许可清晰、体积最小的先运行候选；VGGT-Omega 416-Reproduction 是 R-002/VGGT 路线内经授权与 manual gate 后的条件式首要研究候选，当前仍为 gated/非商业/8GB 高风险；VGGT-1B 是已审阅 fallback。
- 正式运行前仍须用户授权、权重下载、隔离环境和目标机 smoke；研究结论不能替代实验。

### G06 高质量点云处理

- 可借鉴 Open3D 的程序化处理与 CloudCompare 的交互 QA；指标必须分别报告 Accuracy、Completeness、Precision/Recall/F1、噪声/密度/离群点与资源成本。
- 当前真实基线有离群点与孔洞限制，已被人工接受为 PARTIAL；接受限制不等于解决质量缺口。

### G07 高质量 Mesh

- 需区分源 Poisson Mesh、清理后 Mesh、派生简化 GLB 和最终交付资产；Open3D/CloudCompare/MeshLab 都不能把简化预览变成原始质量证据。
- 当前 Mesh 拓扑限制仍是 PARTIAL。只有真实用户任务要求时才启动原生 Poisson 渲染或清理/重建增强。

### G08 3D Gaussian Splatting

- gsplat 的 `DefaultStrategy`/`MCMCStrategy` 为自适应 clone/split/prune/reset 提供成熟参考；R-003 当前固定 Gaussian Runner 不具备标准优化流程，不能称为完成。
- 新 run 必须使用新 `run_id`、正确的 30/4/4 Dev 拆分、冻结配置、validation-only 选模、evaluation-only 单次评价，并记录 PSNR/SSIM/LPIPS、Gaussian 数量、训练时间、显存与资产大小。

### G09 统一实验评估体系

- Nerfstudio/gsplat 的 CLI 与指标实现说明：配置、运行命令、指标和 viewer 应相邻，但不同表示的指标不可互借。
- 应把评估协议做成可执行 Schema/校验：split 哈希、泄漏检查、数据版本、代码/权重 revision、硬件、参数、原始结果、失败记录和指标适用对象。

### G10 真实端到端应用

- VS001 已提供真实数据→重建→评估→Scene Package→Viewer→人工接受的完整证据链，是当前最强垂直切片。
- 下一轮重点是把相同证据纪律用于新重建路线与项目工作空间，而非扩大功能面。

### G11 性能与规模化

- 官方 A100/H100 显存与吞吐数字只用于风险参考；Kynorbit 必须报告目标机 RTX 4060 Laptop 8GB、分辨率、帧数、batch、峰值 allocated/reserved VRAM、墙钟、输出体积与 OOM。
- 当前真实 Viewer 的 26.5 FPS / 1,408.7 ms cold load 等数字仅绑定对应 305.9 MiB 包、硬件和配置，不能外推为平台性能承诺。

### G12 资产、许可与可复现性

- 代码许可、模型权重许可、数据许可、输出再分发权必须分列。COLMAP 的第三方依赖、CloudCompare/MeshLab 的 copyleft、VGGT/VGGT-Omega 的非商业许可、DA3 不同权重系列均已显示不能只看仓库顶层 LICENSE。
- 每项外部工具至少固定：URL、访问日期、commit/tag、许可文件、权重 revision/哈希、是否下载、硬件与配置；gated 资产在未获批准前保持 NOT_CLEARED。

## 5. 关键建议与 Gate

1. **G01 建议状态：PARTIAL。** 八页内部评分全部 ≥4 是真实进展，但真实用户研究、专业无障碍审计、长期内容维护与残余问题仍在。
2. **G02 建议状态：PARTIAL。** 已具备 VS001 只读场景审查能力；专业测量、剖切、标注、多成果对比与大型场景性能尚未形成经过验收的完整能力。
3. **G03 建议状态：PARTIAL（成熟度 3）。** 本轮新增八类实体关系模型、VS001 实例、门户视图与引用校验；Artifact/Run 统一索引和反向查询仍待 G03-02。
4. **G04 建议状态：PARTIAL（成熟度 4）。** Runtime 坐标、相机、单位、尺度与 TRS 已有生产 Schema、跨语言 parity 与真实场景验证；地理坐标和通用 Adapter 仍待 G04-02。
5. **G05 建议状态：PARTIAL。** COLMAP 真实运行成立，DA3/VGGT 仍为预检/PLANNED；多路线可比证据未完成。
6. **G06 建议状态：PARTIAL（成熟度 3）。** 已有真实点云、几何评价和 Viewer；通用处理工具链、噪声/密度/完整度治理与大规模性能尚未完成。
7. **G07 建议状态：PARTIAL。** 已有真实 Poisson Mesh、拓扑诊断、派生 GLB；非水密/连通分量与清理/优化能力仍未满足完整目标。
8. **G08 建议状态：PARTIAL（若以已有固定 Gaussian 原型计）或 IN_PROGRESS（若把新 Dev 方案列为当前工作）。** 不应写 ACHIEVED；标准 densification/pruning 的新有效 run 尚无证据。建议用 `IN_PROGRESS` 仅当总体基线明确把 R-003 新 Dev 作为已启动工作；在未获授权前用 `PARTIAL` 更稳妥。
9. **G09 建议状态：PARTIAL（成熟度 3）。** 本轮已把 ETH3D 指标、split、防泄漏、Stage 3 预检和表示边界收敛为统一机器协议；统一 Evaluator Runner 与有效新 Dev 结果仍待 G09-02。
10. **G10 建议状态：ACHIEVED（成熟度 4，限定 VS001 范围）。** 目标定义为“至少一个真实完整场景”；VS001 已完成真实输入→重建→质量→Viewer→人工接受→Stage 2 Gate。它不证明跨场景、商业用途、编辑或后续阶段，因此其他目标不得由该有限 ACHIEVED 自动升级。
11. **G11 建议状态：PARTIAL。** 已有若干真实运行和 Viewer 性能记录；尚未形成跨负载、硬件与规模边界的性能基线。
12. **G12 建议状态：PARTIAL。** 已有 Registry/Manifest/许可与哈希纪律；权重/依赖许可和资产全链路追溯仍需系统化。

## 6. 官方来源清单

### 6.1 门户与产品体验

- Linear Projects: <https://linear.app/docs/projects>
- Linear Initiatives: <https://linear.app/docs/initiatives>
- Linear Timeline: <https://linear.app/docs/timeline>
- Apple Human Interface Guidelines: <https://developer.apple.com/design/human-interface-guidelines/>
- Observable: <https://observablehq.com/>
- Three.js Examples: <https://threejs.org/examples/>
- Cesium Stories: <https://cesium.com/platform/cesium-ion/cesium-stories/>
- Sketchfab 3D Viewer: <https://sketchfab.com/3d-viewer>
- Polycam 3D Model Viewer: <https://poly.cam/tools/3d-model-viewer>
- Polycam Virtual Walkthrough: <https://poly.cam/virtual-walkthrough>

### 6.2 重建、点云、Mesh 与 3DGS

- COLMAP: <https://colmap.github.io/> 与 <https://github.com/colmap/colmap>
- Depth Anything 3: <https://github.com/ByteDance-Seed/Depth-Anything-3>、<https://arxiv.org/abs/2511.10647>
- DA3-SMALL: <https://huggingface.co/depth-anything/DA3-SMALL>
- VGGT: <https://github.com/facebookresearch/vggt>、<https://arxiv.org/abs/2503.11651>
- VGGT-Omega: <https://github.com/facebookresearch/vggt-omega>、<https://arxiv.org/abs/2605.15195>、<https://huggingface.co/facebook/VGGT-Omega>
- Nerfstudio: <https://docs.nerf.studio/>
- gsplat: <https://docs.gsplat.studio/>
- Open3D: <https://www.open3d.org/docs/release/>
- CloudCompare: <https://www.cloudcompare.org/doc/wiki/index.php/Main_Page>
- MeshLab: <https://www.meshlab.net/>

## 7. 未执行与残留风险

- 没有下载或申请 VGGT-Omega、DA3、VGGT、gsplat、Nerfstudio 或任何其他模型权重。
- 没有运行 GPU 推理、训练、渲染或性能测试。
- 没有把 CloudCompare/MeshLab 引入运行链；GPL 与人工操作可复现性需要独立评估。
- 没有把门户内部 0–5 评分写成用户验收、WCAG 认证或外部基准成绩。
- 没有修改 R-001/R-002/R-003 的历史运行结果、指标或人工验收，也没有改变 Stage 2/3 Gate、Issues 或 VS2-05 状态；本分支只同步当前计划、预检与治理文档。
- VGGT-Omega 的 8GB 可用性只有 A100 官方显存表与 4.262 GiB 权重大小作为风险证据，目标机结果必须在授权后实测。
- Observable 在本轮自动化 HTTP 探测中返回 429；其体验结论依赖 2026-12-31 的真实 Chrome 实访与仓库截图证据，并在后续访问时需重新核验。
