# 统一质量门槛与研发状态

阶段执行时的统一表示与指标协议见 [evaluation-protocol-v1.0.json](evaluation-protocol-v1.0.json)。该协议约束未来 R-001/R-002/R-003 与 Stage 3 比较，但不追溯修改既有实验指标、人工结论或 Stage Gate；G01–G12 总体阶段 Gate 与现有 Stage 0–4 Gate 分开记录。

## 原则

静态检查、真实运行、质量合格、视觉验收、人工接受和技术采纳是不同判断。不能用一个线性状态字段替代所有质量维度。

## 多维状态

| 维度 | 状态 |
|---|---|
| Lifecycle | PLANNED / IN_PROGRESS / BLOCKED / DEFERRED / CLOSED |
| Static Verification | PASS / FAIL / NOT_RUN |
| Runtime Verification | PASS / FAIL / NOT_RUN |
| Quality Verification | PASS / PARTIAL / FAIL / NOT_RUN |
| Performance Verification | PASS / PARTIAL / FAIL / NOT_RUN |
| Reproducibility | PASS / PARTIAL / FAIL / NOT_RUN |
| Automated Visual Review | PASS / PARTIAL / FAIL / NOT_RUN |
| Human Acceptance | ACCEPTED / REJECTED / PENDING |
| Technical Decision | ADOPT / DEFER / REJECT / NOT_DECIDED |

## Gate 0 — 输入与来源

- 数据/资产来源、版本、许可和处理权限已登记。
- 输入完整性、坐标系、单位、时间戳和相机参数已经验证。
- 模型权重、模型卡、代码和第三方依赖许可分别登记。

## Gate 1 — 静态正确性

- 依赖、语法、类型、配置和基础单元测试通过。
- 输入/输出契约和错误处理明确。
- 相机、坐标、矩阵、四元数和单位转换有自动化测试。

## Gate 2 — 真实运行

- 在记录的软硬件环境执行实际命令。
- 保存退出码、日志、环境、资源使用和产物路径。
- 区分 CI 运行、用户本机运行、云 GPU 运行。

## Gate 3 — 任务质量

按任务类型选择并预先固定指标：
- 视觉：未见视角、材质/光照、伪影、人工盲评；PSNR/SSIM/LPIPS 是适用时的辅助指标。
- 几何：真值对齐后报告 Chamfer、点到面距离、precision/recall/F-score、Completeness。
- 动作：MPJPE/P-MPJPE（适用时）、关节连续性、脚滑、身份一致性。
- 动态场景：时间抖动、对象身份、遮挡、轨迹和外观稳定性。
- 实时：FPS、延迟、显存/内存、加载时间和数据规模。
- 编辑性：对象选中、移动、旋转、缩放、替换、删除、保存和重新加载。
- G-001：源视角渲染一致性是硬门槛；必须同相机/同时间/同分辨率对照，并人工验收。

## Gate 4 — 可复现与交付

- Commit、配置哈希、数据版本、模型权重、依赖和随机种子已记录。
- 能按文档重跑，或明确标注非确定性和不可控因素。
- 结果、失败案例、限制、许可和技术决策归档。

## 验收规则

- 实验开始前明确阈值和测试划分，不得事后降低标准。
- 没有真实 GPU/渲染输出的任务，不得标记 VISUAL_VERIFIED。
- 没有独立几何参考，不得宣称测量级几何精度。
- AI 自动检查不能替代人工视觉验收。
- Runtime PASS 不等于 Quality PASS；Quality PASS 不等于 Human Acceptance。
- 只有实际达到预设标准，才允许给出 ADOPT。
- 点云、Mesh、Gaussian、相机位姿与资源指标必须绑定各自 representation family；点云 F1 不得用于 Mesh 或 Gaussian 质量结论。
- Held-out 必须一次性隔离；修复后的新实验使用新 `run_id`，不得复用已消耗 held-out 形成新结论。
