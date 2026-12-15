# R-001 — CPU Sparse SfM 与官方几何评价记录

## 当前核实状态

**独立 CPU COLMAP 稀疏重建已经成功注册 44/44 张图像；但当前证据中的参考坐标对齐失败，独立 SfM 模型尚未获得 ETH3D 官方 Accuracy / Completeness / F1。**

- 成功执行主流程：[GitHub Actions #49520210034](https://github.com/Vin535LFJ/Kynorbit/actions/runs/49520210034)
- 证据包：[r001-cpu-sparse-execution-evidence，artifact 16867564334](https://github.com/Vin535LFJ/Kynorbit/actions/runs/49520210034/artifacts/16867564334)
- 稀疏结果 manifest：artifact 内 `reports/colmap_manifest.json`
- 独立 sparse PLY：`sparse-output/independent_sfm_sparse.ply`，238,049 bytes
- 独立模型注册：44 / 44
- 特征提取：26.68 s
- Exhaustive matching：120.95 s
- Mapper：17.50 s
- CPU Runner：COLMAP 3.7（CPU-only），未使用 GPU

这份成功运行证明 CPU sparse SfM 的核心重建阶段已真实完成，不再是“代码已写、未运行”。但不能把 workflow overall green 等同于几何验收通过：manifest 明确记录 `SPARSE_SFM_PASS_ALIGNMENT_FAILED`。

## 对齐失败原因与修复

COLMAP 3.7 的 `model_aligner -h` 列出的参数为 `--robust_alignment_max_error`，而不是 `--alignment_max_error`。原脚本检测短参数时未注意它是长参数的子串，错误优先匹配了不存在的短选项。

下一次修复将：
1. 优先检测 `--robust_alignment_max_error`，再检测旧版本 `--alignment_max_error`；
2. 增加针对两种 COLMAP help 输出的单元测试；
3. 将 workflow 验收改为必须对齐成功且至少 20 张图注册，否则不允许将结果发布为正式几何评价；
4. 只对 `independent_sfm_aligned.ply` 运行正式的独立 SfM 几何评价。提供的 ETH3D 校准模型可单独保留为参考基线。

## 官方指标边界

这次 artifact 中确实有一次 ETH3D official evaluator 输出，但对象是 ETH3D 随包提供的 `provided_calibrated_sparse.ply`，不是独立 SfM 生成的 PLY。

参考模型分数（仅参考，不代表本次 Kynorbit 重建质量）：

| 容差 | Completeness | Accuracy | F1 |
|---:|---:|---:|---:|
| 1 cm | 0.0044031 | 0.674444 | 0.00874908 |
| 2 cm | 0.0205966 | 0.787264 | 0.040143 |
| 5 cm | 0.100698 | 0.887375 | 0.180870 |
| 10 cm | 0.237038 | 0.928753 | 0.377683 |
| 20 cm | 0.439787 | 0.950630 | 0.601366 |
| 50 cm | 0.761394 | 0.964788 | 0.851108 |

这些是 benchmark 自带参考 sparse model 的点云评分，只能作为同场景 reference baseline。独立 SfM 对齐成功并重跑官方 evaluator 后，才会得到可用于比较的 Kynorbit sparse 分数。

## 已验证的真实数据

ETH3D 本轮仅用于用户确认的非商业研究（CC BY-NC-SA 4.0）。两个归档 SHA-256：

- `delivery_area_dslr_undistorted.7z`: `9acf5efec4b99a69b89ebb87b403259730756c1a510307c92e5f2ce2d22658f3`
- `delivery_area_dslr_scan_eval.7z`: `8e07f7a7956a41c1ecc18ca8a61d3fff274c080050301a1b7dff12a3ca5ed5d2`

真实数据预检：44 图像、一个 PINHOLE 相机、44 条位姿、44/44 图像名匹配；scan1 / scan2 PLY 以及原始 `scan_alignment.mlp` 均存在。原始数据未提交 Git，artifact 仅含重建 evidence，不含原始图像和参考扫描。

## 尚未完成

- 独立 SfM 参考坐标对齐；
- 对齐后的独立 SfM 官方几何评价；
- Dense MVS / PatchMatch Stereo；
- Dense fused point cloud / mesh；
- 固定视角预览和人工视觉验收。

P3 `kynorbit-recon` 仍然延后，直到 sparse 对齐和评价、dense MVS、实际预览以及可复现性证据形成闭环。
