# office · Independent SfM-Dense 1200 px（B1.1 / BM-003）

- **场景：** ETH3D `office`（B1.1 Dev 场景，26 张 DSLR 图；CC BY-NC-SA 4.0，非商业研究）
- **数据状态：** 官方 undistorted + scan_eval 归档已下载、SHA-256 固定、7z test 通过、安全解压、Tree Manifest 与语义 preflight `PREFLIGHT_PASSED`（26 图 / 1 相机 / 26 位姿 / 3 扫描文件）。
- **冻结 Dev split：** `05-datasets/splits/eth3d-office-dev-v1.json`（26 图全为 dev-only；content_sha256 `32bee48f...`）。
- **路线：** Independent COLMAP SfM → 对齐到官方相机中心（max_error 0.5 m）→ 1200 px 稠密 MVS（geometric consistency）→ Poisson Mesh；仅 fused 点云送官方 evaluator。
- **视觉验收：** PENDING；本页只记录数值结果，不声称视觉通过。

## 结果（官方 evaluator commit `0daa4f4`）

| 容差 | 1 cm | 2 cm | 5 cm | 10 cm | 20 cm | 50 cm |
|---|---:|---:|---:|---:|---:|---:|
| Accuracy | 0.789 | 0.878 | 0.958 | 0.981 | 0.985 | 0.989 |
| Completeness | 0.069 | 0.109 | 0.172 | 0.236 | 0.311 | 0.420 |
| **F1** | **0.126** | **0.194** | **0.292** | **0.380** | **0.473** | **0.589** |

- **注册图像：19 / 26**（稀疏 SfM 两个模型中较好的一个；另一个仅 7 张）。这是真实但较弱的结果，不能当作高质量 office 基准。
- 与 delivery_area 的 F1@5cm ≈ 0.75 相比明显偏低；两场景相机覆盖与难度不同，不可直接横向判优劣。
- 资源：patch_match 138.9 s、fusion 6.6 s、Poisson 12.2 s、undistorter 12.6 s，总墙钟约 173 s；GPU RTX 4060 Laptop 8GB。
- 输入/输出哈希、运行命令与 evaluator 日志索引见 [evaluation-results.json](evaluation-results.json)。运行目录在 Git 外：`D:/KynorbitRuns/BM003/office-independent-dense-1200/R-001_20261217T110953Z/`。

## 限制与下一步

- 官方 evaluator 只评价 fused 点云；Poisson Mesh 没有官方分数。
- 19/26 注册率偏低，后续可在 dev 帧上尝试更高特征数/不同匹配策略（不改变 held-out 纪律）后重新冻结配置再评。
- facade 仍保持未下载、未调参；office/courtyard 是 Dev 场景。
- 用户视觉验收与 Mesh 门槛待确认（见 `HUMAN-ACCEPTANCE-PACKET.html` R-001 板块的机制，可扩展到 office）。
