# Kynorbit 统一执行分阶段计划 v0.3

- **状态：** 执行计划（基于 master `6b77bb8` + PR #14 整合后的执行分支 `execution/unified-kf-bm-tr-pd-v0.3`）
- **日期：** 2026-12-17
- **任务基线：** [IMPLEMENTATION-BACKLOG-v0.2.md](IMPLEMENTATION-BACKLOG-v0.2.md)（合并 PR #14 后的 Task ID 体系）
- **实时进度：** [EXECUTION-TRACKER-v0.3.md](EXECUTION-TRACKER-v0.3.md) / [EXECUTION-PROGRESS.json](../09-dashboard/EXECUTION-PROGRESS.json)，由 `python scripts/update_progress.py` 自动生成
- **基线不变：** `REFERENCE-BASELINE-v1.2.md` 不升级；不创建 C++ Core / Studio / 新专业仓库；不重写成熟工具；不绕过许可与 held-out 纪律

## 执行原则

1. 三条主线并行：**技术路线验证（TR）**、**五档 Benchmark 数据建设（BM）**、**产品纵切片（PD）**，公共基础（KF）先行支撑三条主线。
2. 每个任务以证据收口：代码、测试、真实数据、运行日志、Manifest、哈希、截图；文档或 CI 通过不能单独证明任务 DONE。
3. 外部阻塞（许可、用户视觉验收、held-out 冻结）记录为 `WAITING_USER` / `BLOCKED` / `BLOCKED_LICENSE`，继续推进不依赖该阻塞的任务。
4. 大型数据只保存在项目本地 `data/datasets/`（Git 忽略）或既有 `D:\KynorbitData`（通过 `KYNORBIT_DATA_ROOT` 复用）；小型自制 fixture 随仓库提交。
5. GPU 重型任务串行；数据下载、CPU 预检、契约与前端开发可并行。
6. 每完成一个任务立即调用 `python scripts/update_progress.py --task <ID> --status <STATUS> ...` 更新总体与分阶段进度，并提交独立 commit。

## 阶段划分与任务映射

| 阶段 | 目标 | 包含任务 | 出口条件 |
|---|---|---|---|
| **P0 基线与整合** | 保护分支、实查环境、无损整合 PR #14 | KF-001, INT-001 | 执行分支建立；PR #14 合并无丢失；环境快照与数据根实查记录 |
| **P1 契约与完整性基础** | Dataset/Subset/Split/Benchmark/Integrity 契约、安全解压与语义预检、Resolver CLI、许可门禁、Coverage 自动生成 | KF-002, KF-003, KF-004, KF-005, KF-006, KF-007, PD-001 | 5 个新 Schema + fixtures + 测试；下载/校验/解压/预检/解析全链路可运行；Coverage 从注册表生成 |
| **P2 Smoke 与 Small 数据** | 固定 4–6 图 Smoke 子集；delivery_area 44 图完整包与预检；R-001 通过 Resolver 复用 | BM-001, BM-002, TR-001, TR-002 | Smoke 子集真实哈希与离线包；delivery_area tree manifest + preflight 通过；Resolver 返回真实目录 |
| **P3 产品纵切片** | 通用 Scene Package Builder、Resolver 集成、Viewer v0.1、Runner v0 与端到端 | PD-002, PD-003, PD-004, PD-005, PD-006 | 一条命令生成新 Run/Package 并在浏览器加载；关闭重开一致；质量报告分离 |
| **P4 Medium 数据** | 多场景工具参数化；office/courtyard 下载、预检、1200px 独立运行；facade 冻结后最终验证 | TR-005, BM-003, BM-004, PD-007 | 两 Dev 场景分别有 Manifest/哈希/运行/报告；facade 保持未下载直到冻结 |
| **P5 长序列与程序化** | G-001 测试集冻结与 M1 收口；C-001 五任务规格与 T01/T04/T05 Pilot | TR-007, BM-005, TR-008, BM-010 | 测试集 Manifest/哈希/划分冻结；任务规格、自动断言与 rubric 可执行 |
| **P6 其他路线与规模化** | R-003/R-002、AIST++/KITTI-360 许可门禁与最小实验、Large-scale、Dashboard、最终覆盖率验收 | TR-003, TR-004, TR-009, TR-010, BM-006, BM-007, BM-008, BM-009, PD-008, BM-011 | 每条路线有运行证据或证据化 BLOCKED/DEFER；Coverage 反映真实状态 |

## 依赖关系

- KF-002/KF-003/KF-004 是 BM-001、BM-002、BM-003、PD-002、PD-005 的前置。
- BM-001/BM-002 与 PD-002/PD-004/PD-005 可并行。
- TR-005（脚本参数化）必须先于 BM-003 下载与运行。
- BM-004 facade 必须在 Runner/split/config/evaluator 冻结后才可获取；BM-003 期间不得触碰。
- TR-007/BM-005 的测试集冻结先于 G-001 M2；TR-008 的 Task Suite 先于 C-001 正式实验。
- GPU 高负载任务（COLMAP 1200px、3DGS 训练等）串行执行。

## 状态定义

`DONE` / `PARTIAL` / `READY` / `IN_PROGRESS` / `WAITING_USER` / `BLOCKED` / `BLOCKED_LICENSE` / `NOT_STARTED` / `DEFERRED`
