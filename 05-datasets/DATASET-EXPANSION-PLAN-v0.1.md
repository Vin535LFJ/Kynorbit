# Kynorbit 数据集扩展与许可计划 v0.1

- **状态：PROPOSED；不授权下载、不改变现有许可状态。**
- **日期：2026-12-21**
- **权威数据记录：** [DATASET-REGISTRY.json](DATASET-REGISTRY.json) 与 [DATASET-POLICY.md](DATASET-POLICY.md)。
- **关系：** 补充 Benchmark Suite，不替代现有 Registry/ADR-0010。

## 1. 数据路线

保持两条独立轨道：

1. **Research Benchmark Track：** 可用于用户明确授权的非商业研究实验；不得默认进入商业训练、商业产品或再分发。
2. **Commercial-ready Track：** 自采、合法委托、明确商用许可或权利清晰的合成数据；需逐项验证输入、派生物、输出、训练和再分发条款。

每个数据集分别审查：原始数据许可、标注许可、代码、模型权重、输出限制、商业使用、再分发、署名、隐私/肖像权及第三方素材。

## 2. 候选数据集与用途

| 数据集 | 主要能力 | 建议规模/用途 | 当前许可与执行边界 |
|---|---|---|---|
| ETH3D | B 静态重建 | 已有 delivery_area；office/courtyard/facade 按既有 Benchmark 角色使用 | 仓库登记 CC BY-NC-SA 4.0；仅用户确认的非商业研究范围；不用于商业产品 |
| TUM RGB-D | B / SLAM | 小规模 RGB-D/位姿 sanity benchmark | 使用前核实具体下载包和条款；不可仅凭论文引用认定许可 |
| Tanks and Temples | B / Mesh 与点云几何 | Intermediate/Advanced 的单场景对照 | 官方隐藏 GT/提交规则；具体数据许可需逐项核查 |
| ScanNet | B / 场景语义与 RGB-D | 选择一个授权场景验证 RGB-D/语义流程 | 下载需遵守 Terms of Use；不默认可商用或再分发 |
| CO3D | B / 多视图对象重建 | 单类别/单序列小子集 | CC BY-NC 4.0 相关限制；非商业研究，不作为商业路线依赖 |
| uCO3D | B / 对象重建 | 仅作为后续候选 | 先核实官方当前 License 和具体版本 |
| DAVIS | 视频分割/动态 | 短序列分割/跟踪评估 | 官方挑战页面与数据使用条款需确认；不假设可商用 |
| AIST++ | C 动态人物 | 单段同步多视角动作 | 现有 Registry 标记 LEGAL_REVIEW_REQUIRED；不得下载直到许可 Gate 完成 |
| KITTI-360 | B/C/E 道路场景 | 单个短序列、多传感器对齐 | 现有 Registry 标记 LEGAL_REVIEW_REQUIRED；不得下载直到许可 Gate 完成 |
| G-001 用户提供视频 | A/B/D/E 场景重建 | 仅限用户授权讨论与实验范围 | RIGHTS_NOT_INDEPENDENTLY_VERIFIED；不扩大传播/商业使用 |
| 自采/委托数据 | 全能力 | 商业路线主候选 | 需保存授权书、拍摄范围、肖像/场地/素材权利和原始文件 hash |

本表是候选规划，不改变 Registry 现有状态。Registry 是实际数据状态唯一记录入口。

## 3. 数据准入 Gate

任何下载/运行前依次完成：

1. **Identity：** 官方数据集名称、版本、子集、URL、文件清单。
2. **Rights：** 数据、标注、模型、输出、商业和再分发条款。
3. **Purpose：** 具体任务与用户授权范围。
4. **Budget：** 下载大小、解压大小、GPU/RAM/磁盘/耗时。
5. **Integrity：** 文件数、字节数、SHA-256、归档成员、安全解压。
6. **Semantics：** 图像/视频/相机/位姿/标注/GT 预检。
7. **Split：** dev/validation/held-out 角色和泄漏审计。
8. **Registration：** 更新 Dataset Registry 和 split manifest。
9. **Approval：** 许可未核验或授权不足时保持 BLOCKED_LICENSE。

禁止因数据公开可下载就将 license_status 改为 APPROVED。

## 4. 推荐扩展顺序

- 第一优先：继续用已有 ETH3D 数据和证据完成既定 R-001/TR 任务，不再下载重复数据。
- 第二优先：对 TUM RGB-D 做条款核查和候选评估，只有确实补足 RGB-D/SLAM 维度才启动。
- 第三优先：Tanks and Temples 或 ScanNet 选一个开展许可与任务适配研究，不同时引入多个大数据集。
- 动态人物和道路序列：AIST++、KITTI-360 继续 BLOCKED，等待逐包许可核验。
- 商业轨道：优先规划自采/委托小规模数据，先建立权利清晰的 Smoke/Small 测试集。

## 5. 数据集交付记录

每个登记条目应记录：官方 URL、访问日期、数据版本、文件列表、bytes、SHA-256、许可链接和摘要、用户授权、用途范围、数据 split、下载工具版本、解压工具版本、预检报告、存储位置、删除/保留策略和已知限制。
