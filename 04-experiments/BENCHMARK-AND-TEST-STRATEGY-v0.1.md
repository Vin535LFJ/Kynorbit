# Kynorbit Benchmark 与测试策略 v0.1

- **状态：PROPOSED；不冻结新阈值，不启动新实验。**
- **日期：2026-12-21**
- **与既有规划关系：** 增补 [BENCHMARK-SUITE-PLAN-v0.1.md](BENCHMARK-SUITE-PLAN-v0.1.md)，遵守 ADR-0008～ADR-0011；不覆盖既有数据划分和验收协议。

## 1. 测试金字塔

| 层级 | 测试对象 | 典型测试 | 运行位置 |
|---|---|---|---|
| T0 Contract | JSON/Schema/坐标/单位/URI/Provenance | valid/invalid fixtures、golden tests | 每次 PR |
| T1 Unit | 几何工具、Resolver、Manifest、指标计算 | 单元测试、边界/异常输入 | 每次 PR |
| T2 Integration | Runner + CLI + 资产登记 + Quality Report | 离线 fixture、mock 工具、少量真实资产 | PR / nightly |
| T3 Browser | Viewer/Console/Runtime | 加载、相机、选择、编辑、保存/重载、错误控制台 | PR |
| T4 Benchmark | 几何/视觉/动态/性能 | 固定 split、固定参数、指标与资源报告 | 手动/定期 |
| T5 Human Acceptance | 真实感、语义合理性、交互体验 | 盲评、对照、验收包 | 用户/专家人工 |

CI 负责快速、确定、低成本测试；COLMAP/MVS、GPU 3DGS、完整视频处理和人工视觉验收不应伪装成普通 CI 已覆盖。

## 2. 测试任务目录（建议编号 T-001 至 T-014）

| ID | 测试任务 | 主要断言 | 对应需求 |
|---|---|---|---|
| T-001 | Manifest 契约回归 | schema version、必需字段、未知字段、URI/hash 校验 | SCENE-001 |
| T-002 | 坐标/相机/单位 Golden | T_cw/T_wc、handedness、up-axis、像素中心往返 | COORD-001 |
| T-003 | Provenance 与派生关系 | source asset、工具/版本、估计/生成标记完整 | SCENE-002 |
| T-004 | Dataset Integrity Gate | 缺文件、哈希错、归档路径穿越、manifest 缺失必须失败 | INPUT-001 / RUN-002 |
| T-005 | Split Leakage Audit | scene/sequence/camera/frame 泄漏检测；held-out 状态不可被训练流程读取 | INPUT-002 |
| T-006 | Runner Failure & Resume | 子进程非零退出、超时、断点恢复、部分输出隔离 | RUN-001/002 |
| T-007 | Quality Report Binding | 指标表示、方法、reference、split 一致；point-cloud F1 不得挂到 mesh | QUALITY-001/002 |
| T-008 | Scene Package End-to-End | manifest→resolver→asset→viewer，坏引用 fail-closed | SCENE-001 / VIEW-001 |
| T-009 | Viewer Multi-representation | GLB/PLY/其他适配器加载、坐标、相机和错误反馈 | VIEW-001 |
| T-010 | Object Editability | 单对象选择/变换/材质编辑不污染其他对象，保存重载稳定 | EDIT-001 |
| T-011 | Runtime & Motion | 状态切换、时间戳、动画连续性、轨迹与暂停/恢复 | DYN-001/002 |
| T-012 | Geometry Benchmark | Accuracy/Completeness/F1 分开报告；逐场景结果和统计 | R3D-001 |
| T-013 | Visual Fidelity Benchmark | 固定相机/帧/mask/色彩管理，PSNR/SSIM/LPIPS + 人工评审 | QUALITY-001 |
| T-014 | Resource & Reproducibility | wall time、peak VRAM/RAM、asset size、hash、重跑差异 | PERF-001 / RUN-001 |

测试任务是测试目录，不要求立即创建 14 个重复的 Backlog 项；应映射到已有测试和任务。

## 3. 数据集与测试集原则

- Smoke 用于验证工具链，不用于宣称泛化。
- Dev 用于开发和调参。
- Validation 用于有限模型/参数选择，使用次数和访问记录可追溯。
- Held-out 用于配置冻结后的最终评价；评价后标记 consumed。
- 官方隐藏 Test 仅按官方提交规则使用。
- 场景/序列是主要划分单位；连续帧、同场景近邻视角和同一对象的派生帧不可随机拆分到训练和 held-out。
- 每个 split 保存清单、来源、seed、生成脚本版本和 SHA-256。
- G-001 原有 361 帧测试集已存在 guard-band/连续段限制；未用帧不自动等于独立 held-out，需按既有报告执行，不得重标。

## 4. 指标组

| 能力/表示 | 指标 | 不可混淆事项 |
|---|---|---|
| Point Cloud | Accuracy、Completeness、F1、Chamfer、密度/覆盖 | 明确对齐方法、阈值、单位和 GT |
| Mesh | Hausdorff/Chamfer、法线、流形性、孔洞、连通性、UV/纹理 | 不引用 fused point cloud 的分数 |
| Gaussian/NeRF | PSNR、SSIM、LPIPS、FPS、显存、加载时间、文件大小 | 视觉指标不等于几何真值 |
| 视觉图像/视频 | PSNR、SSIM、LPIPS、mask 区域指标、人工盲评 | 相机/色彩/裁切/帧时间必须固定 |
| Human/Motion | MPJPE、PCK、轨迹误差、抖动、脚滑、接触 | 单视角/多视角和坐标对齐分别报告 |
| Procedural/Editable | 指令遵循、对象独立性、编辑成功率、保存重载、复现率 | 自动断言不能代替视觉质量 |
| Runtime | FPS、帧时间分位数、输入延迟、加载/内存 | 记录设备、浏览器、GPU/软件渲染路径 |

任何新数值阈值必须由 Pilot 建立，正式执行前冻结，并有明确的场景、表示和适用范围。

## 5. Benchmark Portal（最小可行版）

第一版只做静态报告站点，不建设数据库或远端服务集群：

1. **Overview：** 基准覆盖、最近验证、阻塞和许可状态。
2. **Datasets：** 数据集版本、split、hash、license、下载/预检状态。
3. **Experiments：** 实验路线、方法、版本、配置、运行历史。
4. **Quality：** 按表示展示指标、参考真值、限制和证据。
5. **Compare：** 同一任务、相同 split、相同视角/分辨率的对照。
6. **Evidence：** 报告、截图、日志、manifest 和可打开 Viewer 的链接。
7. **Acceptance：** 自动化状态与 Human Acceptance 分开显示。

数据源优先复用仓库 JSON/Manifest 和当前只读 Console；不复制一套状态数据库。Quality Report Schema v1 是兼容基线，若要扩展字段先提出 v2 迁移方案，不直接破坏现有 fixtures。

## 6. 退出条件

每个 Benchmark 至少交付：定义、数据版本和许可、split manifest、运行配置、环境/资源、输出哈希、逐场景结果、known limitations、自动化状态、人工验收状态和技术决策（ADOPT/DEFER/REJECT）。
