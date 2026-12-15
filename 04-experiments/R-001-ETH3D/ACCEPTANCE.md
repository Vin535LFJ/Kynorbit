# R-001 验收标准

## 数据输入与预检
- [x] 用户确认本轮仅用于非商业实验和研究。
- [x] 两个官方归档已在临时 GitHub runner 下载并记录 SHA-256。
- [x] 44 张真实图像签名有效。
- [x] 1 个 PINHOLE 相机、44 条位姿、44/44 图像名匹配。
- [x] scan1.ply、scan2.ply、原始 scan_alignment.mlp 通过预检。
- [ ] 用户本机下载数据并完成 SHA-256 复验。

数据证据：[Actions #49511152511](https://github.com/Vin535LFJ/Kynorbit/actions/runs/49511152511)。

## 稀疏重建
- [ ] 独立 CPU COLMAP sparse SfM 完整运行。
- [ ] 记录真实注册图像数、点数、重投影误差和阶段耗时。
- [ ] 相机中心对齐成功，并记录 Sim(3) 变换与误差。
- [ ] 官方 evaluator 对 provided 与 independent sparse cloud 输出 Accuracy / Completeness / F1。

## 稠密重建
- [ ] PatchMatch Stereo 成功，保存深度/法线和日志。
- [ ] Stereo Fusion 输出非空 fused point cloud。
- [ ] 必要时输出 Poisson mesh / 纹理预览。
- [ ] 官方 scan_eval 指标达到预先记录的质量阈值。
- [ ] 记录点数、面数、文件大小、耗时、RAM / VRAM 峰值。

## 视觉与拆分
- [ ] 导出固定视角 PNG，检查孔洞、漂浮点、墙地完整性、畸变和新视角稳定性。
- [ ] 用户查看预览并明确接受后，才可标记 VISUAL_VERIFIED / ACCEPTED。
- [ ] 只有实验可复现、质量达标且职责边界清晰后，才考虑独立 `kynorbit-recon`。

没有实际重建模型、官方几何指标和真实预览时，不得标记 R-001 ACCEPTED，也不得将 P3 标记完成。
