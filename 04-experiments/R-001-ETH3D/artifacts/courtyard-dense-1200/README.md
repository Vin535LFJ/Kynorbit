# courtyard · 1200 px 稠密重建与官方评价（B1.1 / BM-003）

- **场景：** ETH3D `courtyard`（B1.1 Dev 场景，38 张 DSLR 图、4 个 PINHOLE 相机模型；CC BY-NC-SA 4.0，非商业研究）
- **数据状态：** 两个官方归档完整（undistorted 500,990,569 B / scan_eval 182,151,847 B），本地 SHA-256 固定、7z test PASSED、安全解压、Tree Manifest、语义 preflight `PASSED`（38 图 / 4 相机 / 38 位姿 / 3 扫描文件）。
- **冻结 Dev split：** `05-datasets/splits/eth3d-courtyard-dev-v1.json`（38 图 dev-only；content_sha256 `03eeb63b...`）。
- **路线（如实）：** 先尝试 Independent SfM，`run_colmap_sparse.py` 因 courtyard 有 4 个相机模型而拒绝（脚本只接受单一共享相机）。为避免静默改变内参，本轮改用 **ETH3D 官方相机位姿**的 Known-Pose Dense：1200 px、geometric consistency、Poisson Mesh；多相机 Independent SfM 支持列为 TR-005 后续项。
- **视觉验收：** PENDING；本页只记录数值结果。

## 结果（官方 evaluator commit `0daa4f4`）

| 容差 | 1 cm | 2 cm | 5 cm | 10 cm | 20 cm | 50 cm |
|---|---:|---:|---:|---:|---:|---:|
| Accuracy | 0.693 | 0.846 | 0.945 | 0.978 | 0.993 | 0.996 |
| Completeness | 0.056 | 0.221 | 0.603 | 0.741 | 0.833 | 0.912 |
| **F1** | **0.104** | **0.350** | **0.736** | **0.843** | **0.906** | **0.952** |

- fused.ply 18,996,975 B；Poisson Mesh 与输入/输出 SHA-256 见 [evaluation-results.json](evaluation-results.json)。
- 资源：undistorter 22.9 s、patch_match 214.4 s、fusion 15.1 s、Poisson 46.6 s，总墙钟约 299 s；RTX 4060 Laptop 8GB。
- 与 delivery_area（F1@5cm ≈ 0.75）接近；与 office（0.292，仅 19/26 图注册）差异主要来自相机覆盖与稀疏 SfM 注册率，不可直接横向判优劣。

## 限制与下一步

- 官方 evaluator 只评价 fused 点云；Poisson Mesh 无官方分数。
- 多相机 Independent SfM 需要脚本支持 4 个 PINHOLE 内参（TR-005 后续）；在配置冻结前不得据此声称 courtyard 的独立 SfM 路线已验证。（2026-12-19 更新：多相机支持已由 TR-005-A 实现，courtyard 独立 SfM-Dense 1200 结果单独记录在 `../courtyard-independent-dense-1200/`；本页 Known-Pose 结果保持不变，不与之混用。）
- facade held-out 仍未下载、未调参。
- 人工视觉验收待用户给出。
