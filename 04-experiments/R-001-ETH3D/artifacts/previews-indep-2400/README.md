# R-001 Independent SfM-Dense 2400 px 同机位对照预览

渲染对象：`../independent-dense-2400/` 运行的 `fused.ply`（SOR 清理后）与 `meshed-poisson.ply`（大文件在本机 handoff，不在 Git）。
相机参数：与 `../previews-1200/`、`../previews-2400/`、`../previews-indep-1200/` 完全相同的视角定义（`mesh_preview_meta.json`），使用 `perspective_overview`、`top`、`front`、`detail` 四个视角。
渲染方式：Open3D 0.20.0 离屏渲染，1600×1000；点云 `defaultUnlit`、`point_size=1.6`、SOR `nb_neighbors=20, std_ratio=2.0`（仅预览，不改原始点云）；网格 `defaultLit`、顶点色；与 Known-Pose 预览同一脚本 `render_single.py`。

| 文件 | 内容 |
|---|---|
| `compare_indep_2400_perspective_overview.jpg` | GT 激光真值 ｜ Known-Pose 2400 fused（SOR）｜ Independent 2400 fused（SOR）｜ Independent 2400 Poisson mesh |
| `compare_indep_2400_top.jpg` | 同上，俯视 |
| `compare_indep_2400_detail.jpg` | Known-Pose 2400 fused（SOR）｜ Known-Pose 2400 mesh ｜ Independent 2400 fused（SOR）｜ Independent 2400 mesh，细节视角 |
| `compare_indep_2400_front.jpg` | Known-Pose 2400 mesh ｜ Independent 2400 fused（SOR）｜ Independent 2400 mesh，正面视角 |
| `indep_hi_fused_clean_{view}.png`、`indep_hi_mesh_{view}.png` | 1600×1000 单张渲染（view = perspective_overview / top / front / detail） |

判读要点（AI 观察，不替代用户 Human Acceptance）：

- Independent 2400 与 Known-Pose 2400 在 overview/top/front/detail 四个视角下主体轮廓、地面、卷帘门、黄黑警示柱、绿色料箱与走廊位置基本一致，说明独立 SfM 对齐模型在 2400 px Dense 中仍落在同一参考坐标系。
- 两者均存在未拍摄区域造成的大孔洞（地面中段、远端、边缘）与边缘翼状外扩/鼓包；2400 px 的锐度与完整度明显高于 1200 px，但孔洞与鼓包并未消失。
- 该目录不构成 PASS / PARTIAL / FAIL 结论；人工视觉验收仍由用户作出。
