# R-001 验收标准

## 数据输入与预检
- [x] 用户确认本轮 ETH3D 使用仅限 CC BY-NC-SA 4.0 非商业实验/研究。
- [x] 两个官方归档在临时 GitHub Runner 下载、解压并记录 SHA-256。
- [x] 44 张图像有效，1 个 PINHOLE 相机，44 条位姿，44/44 图像名匹配。
- [x] scan1.ply、scan2.ply 和原始 scan_alignment.mlp 通过预检。
- [ ] 本机下载数据并完成 SHA-256 复验（由本机 AI 执行）。

数据证据：[Actions #49511152511](https://github.com/Vin535LFJ/Kynorbit/actions/runs/49511152511)。

## CPU Sparse SfM 与对齐
- [x] 独立 CPU COLMAP 真实运行。
- [x] 44/44 张图像注册，产生 15,820 个稀疏点。
- [x] 保存特征提取、匹配、Mapper 日志和二进制/文本模型。
- [x] 参考相机中心对齐通过，mean error 3.798 mm，median 3.559 mm。
- [x] 导出 independent aligned sparse PLY，记录文件大小与 SHA-256。

端到端运行：[Actions #49524130651](https://github.com/Vin535LFJ/Kynorbit/actions/runs/49524130651)。证据：[artifact 16869314846](https://github.com/Vin535LFJ/Kynorbit/actions/runs/49524130651/artifacts/16869314846)。

## 官方几何评价
- [x] 固定版本 ETH3D evaluator 构建成功。
- [x] 使用原始 scan_alignment.mlp 对 aligned independent sparse PLY 运行官方 evaluator。
- [x] 保存 1 / 2 / 5 / 10 / 20 / 50 cm 的 Accuracy / Completeness / F1 和原始输出。
- [ ] 用户定义 sparse baseline 的质量门槛并决定是否接受（运行测量完成不自动代表达到项目质量要求）。

## 稠密重建
- [ ] 在有 CUDA 的本机运行 PatchMatch Stereo。
- [ ] Stereo Fusion 输出非空 fused point cloud。
- [ ] 按质量决定是否运行 Poisson mesher / texture pipeline。
- [ ] 对 dense 输出运行 ETH3D 官方几何评价。
- [ ] 记录点数、面数、文件大小、耗时、峰值 RAM / VRAM。

## 视觉与拆分
- [ ] 导出固定视角 PNG（全景、正面、左右、顶部、细节）。
- [ ] 检查孔洞、漂浮点、墙地连续性、结构扭曲、纹理质量及新视角伪影。
- [ ] 用户查看预览并明确接受后才标记 VISUAL_VERIFIED / ACCEPTED。
- [ ] sparse + dense 结果可复现、质量达标且职责边界清晰后，才考虑独立 `kynorbit-recon`。

R-001 当前状态：**CPU sparse baseline 和官方 sparse 几何评价已完成；Dense MVS、视觉验收和最终 ACCEPTED 仍未完成。**
