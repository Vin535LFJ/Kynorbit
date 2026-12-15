# R-001 验收标准

## 输入数据门槛

- [ ] 两个官方归档来源、下载时间、字节数与 SHA-256 已记录。
- [ ] 44 张 undistorted DSLR 图像均可读取。
- [ ] cameras.txt / images.txt 相机/位姿及图像关联验证通过。
- [ ] scan_alignment.mlp 可解析，scan1 / scan2 变换矩阵均为 16 个有限数值。
- [ ] scan1 / scan2 PLY 文件均存在且非空。

## 重建与几何门槛

- [ ] 至少一个独立重建管线真实运行并产出可读取几何结果。
- [ ] 保存 COLMAP sparse/dense 命令、配置、日志、退出码及运行环境。
- [ ] 应用 scan_alignment.mlp 的坐标变换。
- [ ] 使用 ETH3D 官方 evaluator 报告 accuracy、completeness、F-score 和容差阈值。
- [ ] Chamfer / 点到面距离作为补充指标，不作为唯一依据。

## 外观、性能和复现

- [ ] 至少一个实际新视角/点云/mesh 预览通过人工检查。
- [ ] 保存截图、场景加载时间、FPS、峰值 RAM/VRAM。
- [ ] 输出由固定 Commit、数据 SHA-256 和配置复现。

## 状态定义

DATA_PREFLIGHT_VERIFIED 不等于 RUNTIME_VERIFIED；几何、视觉、运行性能分别验收。没有真实输出及评估证据不得标为 ACCEPTED。
