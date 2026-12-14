# Kynorbit Recon

- Project ID: `KYN-RECON`
- Proposed repository: `kynorbit-recon`
- Lifecycle: `P1 after R-001`
- Role: 静态实景重建

## 职责

负责多视角照片、相机标定、SfM/MVS、LiDAR、点云配准/融合、Mesh/纹理重建、NeRF/3DGS 等静态场景重建方法。保留原生表示。

## 不负责

- 不负责总控计划与跨项目进度（由 `kynorbit-program` 负责）。
- 不在未经许可核验的情况下分发数据集、模型权重或第三方资产。
- 不因其他项目使用某种技术，就强制本项目采用相同表示或工具链。

## 启动门槛

创建独立仓库前，先在 `kynorbit-program` 登记项目负责人/维护方式、目标实验、技术假设、数据许可、最小运行入口、验收标准和依赖。

## 交付

每个版本应提供：代码 Commit、环境锁定、运行命令、输入/输出 manifest、验证记录、已知限制和下一阶段建议。
