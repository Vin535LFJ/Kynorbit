# R-001 Independent SfM-Dense 1200 px 同机位对照预览

渲染对象：`../independent-dense-1200/` 的 `fused.ply`（SOR 清理后）与 `meshed-poisson.ply`。
相机参数：与 `../previews-1200/`、`../previews-2400/` 完全相同的 6 视角定义（`mesh_preview_meta.json`），本目录使用其中 `perspective_overview`、`top`、`front`、`detail` 四个视角。
渲染方式：Open3D 0.20.0 离屏渲染，1600×1000；点云 `defaultUnlit`、`point_size=1.6`、SOR `nb_neighbors=20, std_ratio=2.0`（仅预览，不改原始点云）；网格 `defaultLit`、顶点色。与 Known-Pose 预览同一脚本 `render_single.py`。

| 文件 | 内容 |
|---|---|
| `compare_indep_1200_perspective_overview.jpg` | GT 激光真值 ｜ Known-Pose 1200 fused ｜ Independent 1200 fused（SOR）｜ Independent 1200 Poisson mesh |
| `compare_indep_1200_top.jpg` | 同上，俯视 |
| `compare_indep_1200_detail.jpg` | Known-Pose 1200 mesh ｜ Independent 1200 fused（SOR）｜ Independent 1200 mesh，细节视角 |
| `compare_indep_1200_front.jpg` | 同上，正面视角 |
| `indep_fused_clean_{view}.png`、`indep_mesh_{view}.png` | 1600×1000 单张渲染（view = perspective_overview / top / front / detail） |

判读要点（AI 观察，不替代用户 Human Acceptance）：

- 四个视角下 Independent 1200 与 Known-Pose 1200 的主体轮廓、地板/卷帘门/黄黑警示柱/绿色料箱位置基本一致，说明独立 SfM 对齐模型进入 Dense 后仍落在同一 ETH3D 参考坐标系。
- 点云与网格均存在未拍摄区域造成的大孔洞（地面中段、远端与边缘），以及少量漂浮碎片；Poisson mesh 在边界处有翼状/鼓包外扩。
- 该目录不构成 PASS / PARTIAL / FAIL 结论；人工视觉验收仍由用户作出。
