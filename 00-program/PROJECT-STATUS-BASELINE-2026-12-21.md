# Kynorbit 仓库状态与证据基线（2026-12-21）

- 状态：EVIDENCE SNAPSHOT / 只记录事实
- 核验分支：master
- 核验 HEAD：083b30a9ba771541936c8f8bae92f1b56fead3cc
- 本文为时间点快照，不是实时 Dashboard；后续变化应生成新快照。

## 1. 仓库与 PR

| 项目 | 核验结果 | 证据/限制 |
|---|---|---|
| master HEAD | 083b30a9ba771541936c8f8bae92f1b56fead3cc | Git ref |
| PR #16 | MERGED | merge commit 2a153167789d29bdba093de57bc31d9fb471399d |
| PR #18 | MERGED | docs proposal v0.1；合并不等于接受提案 |
| PR #17 | CLOSED, NOT MERGED | 重复内容 |
| PR #19 | OPEN, NOT MERGED | C-001 v0.1.1 regeneration |
| master validation | SUCCESS | Actions run 50782292030 |
| PR #19 checks | SUCCESS / SUCCESS | validate 与 regenerate-and-audit；head 1c1c8b0cc97c71aee5f5584fafcf5c542dcbe661 |
| branch protection | NOT VERIFIED | branches 曾返回 protected=false；rulesets 列表为空；详细保护 API 因权限返回 403 |

PR #19 artifact 是技术重生成证据，不自动改变 C-001 人工视觉验收或 DEC-024。早期自动审查评论与当前 head CI 状态分开记录；review thread 是否最终 resolved 需单独核验。

## 2. 已有公共工程能力

Scene/Asset/Run/Quality Schema v1；Dataset/Subset/Split/Benchmark/Integrity contracts；Resolver/Manager、Integrity、License Gate、Benchmark Coverage；Scene Package Builder；Task Runner v0；Three.js/WebGL2 Viewer（GLB/PLY、相机、图层、加载状态、来源/哈希/坐标/许可/质量、错误和性能信息）；Console 只读聚合；CI 与浏览器测试。

Viewer 仍是技术验证/资产查看器，不是完整可编辑 Scene Runtime。缺口主要是 Scene Graph、Object Instance、独立选择/变换、Save/Load Round-trip。

## 3. 实验状态（来自 Registry/README）

| 实验 | 记录状态 | 下一步/限制 |
|---|---|---|
| R-001 | TR-005 A–D 完成；Visual PARTIAL；Mesh Gate PARTIAL | TR-006 facade BLOCKED；官方 fused.ply F1 只评点云 |
| R-002 | PLANNED | 核确切仓库、代码许可、model card、权重许可和资源后 Smoke |
| R-003 | controlled baseline 完成；held-out 评价一次；Dev scene 未运行 | train/validation 调参，新 Dev run；held-out 已消耗 |
| C-001 | PILOT_REJECTED_REWORK_REQUIRED | v0.1.0 仍 REJECTED；PR #19 v0.1.1 技术证据通过 CI；待人工复评 |
| G-001 | M3_IN_PROGRESS；M4-A increment delivered | M4-A 是 2D Canvas，不是 3D Runtime；held-out 已消耗 |
| H-001 | PLANNED | AIST++/权重许可门禁 |
| D-001 | PLANNED | KITTI-360 许可和子集审查 |

## 4. 人工验收

唯一权威入口：09-dashboard/HUMAN-ACCEPTANCE.json。
- R-001 Visual = PARTIAL。
- R-001 Mesh Gate = PARTIAL。
- C-001 Pilot = REJECTED。
- ADR-0012 = ACCEPTED（2026-12-18）。
- ADR-0014 = ACCEPTED，观测表面纹理保真为硬要求。
- G-001 按 Dashboard 的历史人工决定记录，不得将 2D M4-A 标为 3D Runtime 接受。

## 5. 看板时间语义

EXECUTION-PROGRESS.json 的 updated_at 为 2026-12-20T20:47:40+08:00，37 项任务分布：23 DONE、5 PARTIAL、3 BLOCKED、4 BLOCKED_LICENSE、2 NOT_STARTED。此为 12 月 20 日快照，不代表 12 月 21 日实时完成率。

## 6. 未核实事项与边界

未独立确认 branch protection/rulesets；PR #19 未合并；本轮未运行 GPU 实验、未下载数据、未执行真实场景渲染或新人工视觉验收。REFERENCE-BASELINE-v1.2 和已接受 ADR 未修改。本快照不授权采购、商业使用或再分发。
