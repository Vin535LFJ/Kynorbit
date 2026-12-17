# ADR-0008：Benchmark Suite 分层、ETH3D B1 场景角色与最小数据包

- 状态：ACCEPTED
- 日期：2026-12-17

## 决策

### 首批 ETH3D high-res DSLR 场景与角色

- `delivery_area`（44 张，室内）：历史开发基准，已参与多轮开发与调参，**不是**未接触的 Hold-out；R-001 历史结果保持不变。
- `office`（26 张，室内）：**Dev**。
- `courtyard`（38 张，户外）：**Dev**。
- `facade`（76 张，户外）：**Held-out final validation**，不参与调参或模型选择，配置冻结后只评一次并报告全部结果（含失败案例）。
- 四个场景组成第一批 4 场景 high-res DSLR 组合；`electro`（45 张，户外）放第二批候选。
- 一旦 `facade` 的 held-out 结果被查看并用于调参，它就不再是未接触的 Hold-out，必须重新选择新的独立验证场景。

### B1 分阶段执行

- B1 数据准备可与 R-001 人工视觉验收并行，但保留计算资源纪律：同一时间只运行一个高负载 GPU 任务；不得把旧磁盘空间记录当作当前可用容量。
- **B1.1**：先检查磁盘空间 → 下载 `office` + `courtyard` 最小必要归档 → SHA-256、字节数、`7z` 文件清单与数据预检 → 优先 1200 px，两个场景分别执行、分别记录；2400 px 仅在 1200 px 结果和资源检查通过后决定。
- **B1.2**：等 Runner、配置、指标与评价流程冻结后，再获取 `facade` 最小归档，只作最终 held-out 验证，不用于反复调参。
- 不得跳过数据下载前的许可、存储和预检保护措施。

### 最小必要数据包

- 初期每个场景仅获取 `*_dslr_undistorted.7z` 与 `*_dslr_scan_eval.7z`。
- 暂不获取 raw、distorted、scan_raw、occlusion、depth 等归档。
- 适用范围：COLMAP SfM / MVS、fused 点云几何评价及当前基础对照。**不是所有未来算法的通用最小数据包**；若未来算法明确需要遮挡掩码、深度监督等，再单独获取和登记。

## 原因

用室内外多个场景检验泛化，同时把最终验证场景留到配置冻结后，避免过早污染 held-out。最小数据包减少下载与存储成本，且满足当前 COLMAP + 官方 fused 评价需要。

## 后果

- B1 启动前须冻结场景 split 文件与配置；执行前需核实下载/预检/Runner 脚本对多场景的支持情况。
- 详细分层、归档字节数与准备清单保留在 [BENCHMARK-SUITE-PLAN-v0.1.md](../../04-experiments/BENCHMARK-SUITE-PLAN-v0.1.md) §2.1 E、§5.1、§6，未确认实施细节仍属 Proposal。
- 本轮只固化决策并做 B1.1 准备，不下载归档、不启动实验。
