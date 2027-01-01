# 指标目录（按任务选择，不要求全部使用）

机器可读的适用范围、评估器、数据划分与人工验收边界见 [evaluation-protocol-v1.0.json](evaluation-protocol-v1.0.json)。本目录是通用指标词表，不能替代协议中的 representation family 绑定。

| 维度 | 候选指标 | 注意事项 |
|---|---|---|
| 图像/新视角质量 | PSNR、SSIM、LPIPS | 对齐、曝光、色彩处理要一致；指标不完全代表人的真实感判断 |
| 几何 | Chamfer Distance、point-to-plane、precision/recall、F-score | 坐标对齐、采样策略、阈值和单位必须报告 |
| 相机/轨迹 | ATE、RPE | 适用于有参考位姿的情况；说明 Sim(3)/SE(3) 对齐方式 |
| 人体姿态 | MPJPE、P-MPJPE、PA-MPJPE | 说明关节集、单位和对齐方法 |
| 动作质量 | foot skating、接触稳定、temporal jitter | 需要清楚定义检测算法和采样率 |
| 分割/检测 | IoU、mAP、precision/recall | 需有标注真值并说明类别定义 |
| 性能 | FPS、端到端延迟、峰值显存/内存、吞吐量 | 记录分辨率、硬件和场景规模 |
| 可复现 | 相同配置产物哈希、指标方差 | GPU/并行/模型采样可能有非确定性 |
| 可编辑性 | 对象级修改测试、保存重载、组件隔离 | 不应仅以文件可打开作为编辑性证明 |
