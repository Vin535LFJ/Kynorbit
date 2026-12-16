# R-003 验收标准 — 3D Gaussian Splatting

## 1. 输入、坐标与许可

- [ ] 固定 Nerfstudio / Splatfacto / gsplat 版本和 Commit。
- [ ] 分别核验代码、依赖、数据和输出用途限制。
- [ ] 相机、图像、稀疏点云来自同一模型和同一坐标系；记录所有转换。
- [ ] ETH3D 继续限定本轮用户确认的 CC BY-NC-SA 4.0 非商业实验/研究用途。
- [ ] 输入图像、相机模型、Sparse PLY、配置及权重 SHA-256 已记录。

## 2. Train / Validation / Held-out Test

- [ ] 在开始优化前冻结 train / validation / held-out test 图像。
- [ ] 记录每张图像的文件名、哈希和 split。
- [ ] Held-out test 图像不得参与训练、checkpoint 选择或调参。
- [ ] 保存 split manifest；修改 split 必须创建新 Run。

## 3. Gaussian 训练和产物

- [ ] 保存可复现配置、随机种子、训练日志和完整环境。
- [ ] 记录训练时长、迭代数、Gaussian 数量、剪枝策略、分辨率和显存/内存。
- [ ] 输出 Gaussian 原生表示、场景配置和预览图。
- [ ] 记录加载时间、文件体积和依赖。

## 4. 视觉 / 新视角质量

- [ ] 在 held-out views 评价，不以训练帧指标代表泛化质量。
- [ ] 在同分辨率、同裁切、同色彩处理条件下计算 PSNR / SSIM / LPIPS。
- [ ] 保存源图和渲染图的并排/叠加比较。
- [ ] 人工视觉意见独立记录。
- [ ] 评价阈值先通过 pilot baseline 确定，再冻结；禁止训练后挑有利帧或降低门槛。

## 5. 性能和表示边界

- [ ] 记录目标分辨率 FPS、延迟、VRAM/RAM、加载时间和资产大小。
- [ ] 明确 Gaussian 是照片级场景表示，不自动等于可编辑 Mesh 或测量级表面。
- [ ] 不把 Gaussian 渲染分数用于宣称 Mesh 几何精度。
- [ ] 形成 ADOPT / DEFER / REJECT 决策，记录适用场景与限制。
