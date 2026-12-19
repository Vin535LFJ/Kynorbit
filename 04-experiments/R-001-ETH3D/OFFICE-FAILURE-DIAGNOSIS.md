# office 独立 SfM 注册失败诊断（TR-005-B）

- **任务：** TR-005-B（`00-program/EXECUTION-STRATEGY-v0.4.md` §3，P1-A）
- **对象：** ETH3D `office`（26 张 DSLR undistorted 图；dev-only），现有运行 `D:/KynorbitRuns/BM003/office-independent-sfm/` 与 dense 运行 `D:/KynorbitRuns/BM003/office-independent-dense-1200/R-001_20261217T110953Z/`。
- **现有结果：** 19/26 注册、第二稀疏模型仅 7 张、F1@5cm 0.292（见 [README.md](artifacts/office-independent-dense-1200/README.md) 与 [evaluation-results.json](artifacts/office-independent-dense-1200/evaluation-results.json)）。
- **纪律：** 仅诊断。未调参、未重跑 COLMAP、未启动 GPU、未改阈值或验收状态、未触碰 facade。
- **机器可读证据：** [diagnosis-evidence.json](artifacts/office-independent-dense-1200/diagnosis-evidence.json)（由 [diagnose_eth3d_registration.py](../../kynorbit-lab/scripts/diagnose_eth3d_registration.py) 生成；stdlib-only、CPU-only、无时间戳、可重复）。
- **测试：** [test_diagnose_eth3d_registration.py](../../kynorbit-lab/tests/test_diagnose_eth3d_registration.py)（11 项，纯 stdlib，合成 sqlite/日志/JPEG fixture，不依赖真实数据集或 numpy/cv2/torch）。

## 1. 复现命令

```bash
python kynorbit-lab/scripts/diagnose_eth3d_registration.py \
  --run-dir D:/KynorbitRuns/BM003/office-independent-sfm \
  --dataset-root D:/KynorbitData/ETH3D/extracted/office \
  --output 04-experiments/R-001-ETH3D/artifacts/office-independent-dense-1200/diagnosis-evidence.json
```

证据 JSON 的 `inputs_sha256` 记录了 `database.db`、`logs/mapper.log`、`colmap_manifest.json`、`model_text/0/images.txt`、`model_text/1/images.txt` 与官方 `dslr_calibration_undistorted/images.txt` 的 SHA-256（例如 `database.db` = `c1751a648cfd513caf5ee6ef45b80e19234c5a8d00065682d0156449fb86c687`）。本诊断只读取既有运行与数据集，未写入运行目录。

## 2. 量化事实

以下所有数字均来自 [diagnosis-evidence.json](artifacts/office-independent-dense-1200/diagnosis-evidence.json)（字段名在括号中注明）或原始 `database.db` / `logs/mapper.log` / `colmap_manifest.json`。

### 2.1 两个稀疏模型与注册列表

| 模型 | 注册数 | 注册图像 | 未注册（相对 26 张） |
|---|---:|---|---|
| `model_text/0`（`sparse/0`） | 7 | DSC_0230, DSC_0236, DSC_0237, DSC_0238, DSC_0239, DSC_0240, DSC_0241 | 其余 19 张 |
| `model_text/1`（`sparse/1`，best） | 19 | DSC_0219, 0220, 0221, 0222, 0223, 0229, 0230, 0231, 0235, 0242, 0243, 0248, 0249, 0250, 0251, 0252, 0253, 0254, 0255 | DSC_0228, DSC_0236, DSC_0237, DSC_0238, DSC_0239, DSC_0240, DSC_0241 |

- 两个模型**重叠 1 张**：`DSC_0230.JPG`（image id 8）同时出现在 `model_text/0/images.txt` 与 `model_text/1/images.txt`，但位姿不同（`mapper_vs_models` / `sparse_models[*].registered_images`）。
- 两个模型并集覆盖 25/26 张；**唯一在两个模型都未注册的是 `DSC_0228.JPG`（id 6）**（`never_registered`）。
- best model（19 张）未注册 7 张 = `DSC_0228` + `DSC_0236`–`DSC_0241`（`best_model_unregistered`）。
- 官方校准 `dslr_calibration_undistorted/images.txt` 有 26 个位姿，与 `database.db` 的 26 个 image name 完全一致，无缺失（`official_image_count=26`、`missing_from_database=[]`、`missing_from_official=[]`）。

### 2.2 特征提取配置与每图特征数

`colmap_manifest.json`（`run_manifest.stages.feature_extractor.command_flags`）记录的配置：

- `SiftExtraction.max_image_size = 1600`，源图尺寸 `6221 x 4146`（26 张全部相同，`image_properties.images.*.width/height`），即 SIFT 实际在约 0.257 倍缩放图上运行。
- `SiftExtraction.max_num_features = 8192`，但 `keypoints` 表实际特征数仅 **135–2672**（总计 39065，中位数 1739.5，均值 1502.5），上限从未触顶。
- `FeatureExtraction.use_gpu = 0`、`FeatureMatching.use_gpu = 0`；feature_extractor 37.88 s、exhaustive_matcher 4.95 s、mapper 22.18 s（`run_manifest.stages.*.seconds`，CPU-only）。

每图特征数（`per_image[*].keypoints`，来自 `database.db` 的 `keypoints.rows`）：

| image id | 图像 | 特征数 | 是否注册（best model） |
|---:|---|---:|---|
| 5 | DSC_0223 | 135 | 是 |
| 6 | DSC_0228 | 152 | **否（两个模型都未注册）** |
| 4 | DSC_0222 | 191 | 是 |
| 10 | DSC_0235 | 239 | 是 |
| 9 | DSC_0231 | 341 | 是 |
| 8 | DSC_0230 | 876 | 是（两个模型都有） |
| 11–16 | DSC_0236–0241 | 1153–2672 | **否（仅在 model 0）** |

结论：低特征数不是未注册的充分条件——4/5/9/10 号图特征数低于 500 仍进入 best model；而未注册的 6 张高特征图（1153–2672）反而是全数据集特征最多的图像。

### 2.3 匹配、几何验证与重叠率

`database.db` 聚合（`database_summary`）：

- 总配对 325（`matches` 与 `two_view_geometries` 各 325 行）；有原始匹配的配对 169 个、原始匹配 16572 条；有几何验证内点的配对 **150 个**（与 `mapper.log` 加载的 `150` 个 matches 一致，`mapper_log.loaded_matches_pairs=150`）、验证内点 **13696** 条。
- `two_view_geometries.config` 分布：`2`（CALIBRATED）111 对、`3`（UNCALIBRATED）20 对、`6`（PLANAR_OR_PANORAMIC）19 对。
- 相对 best model 19 张注册集合的配对分类（`graph`）：

| 配对类别 | 原始配对 / 原始匹配 | 验证配对 / 验证内点 | config 分布 |
|---|---:|---:|---|
| registered–registered | 137 / 13141 | 119 / 10477 | 2:101, 3:15, 6:3 |
| registered–unregistered | 17 / 574 | 16 / 480 | 2:8, 3:5, 6:3 |
| unregistered–unregistered | 15 / 2857 | 15 / 2739 | 2:2, 6:13 |

未注册图像逐张重叠（`per_image[*].verified_neighbors_*`、`verified_inlier_matches_to_registered`、`neighbors`）：

| 图像 | 特征 | 原始匹配 | 验证内点 | 与已注册图的验证邻居数 | 与已注册图的验证内点（最大单对） | 与未注册图的验证邻居数 / 内点 |
|---|---:|---:|---:|---:|---:|---:|
| DSC_0238 (#13) | 2466 | 951 | 905 | **0** | 0（0） | 5 / 905 |
| DSC_0239 (#14) | 2230 | 535 | 490 | **0** | 0（0） | 5 / 490 |
| DSC_0240 (#15) | 1728 | 778 | 755 | **0** | 0（0） | 5 / 755 |
| DSC_0237 (#12) | 2672 | 1306 | 1256 | 2 | 46（23） | 5 / 1256 |
| DSC_0236 (#11) | 1153 | 1185 | 1125 | 5 | 126（60） | 5 / 1125 |
| DSC_0241 (#16) | 2389 | 1314 | 1215 | 4 | 96（41） | 5 / 1215 |
| DSC_0228 (#6) | 152 | 219 | 212 | 5 | 212（64） | 0 / 0 |

关键结构：

- **DSC_0236–0241（#11–16）构成一个几乎封闭的团**：6 张图两两之间共 15 对全部通过几何验证（15/15），验证内点合计 2739；但它们与 19 张已注册集合之间只有 11 对验证连接、合计 268 个内点（平均 24.4/对，最大 60：`DSC_0236–DSC_0230`）。其中 `DSC_0238/0239/0240` 与已注册集合**零**验证邻居。
- 已注册集合内部：119 对 / 10477 内点（平均 88.0/对）；未注册团内部：15 对 / 2739 内点（平均 182.6/对）——团内连接强于已注册集合内部平均，但跨集合桥接很弱。
- `DSC_0228`（#6）恰好相反：5 个验证邻居全部是已注册图像（`DSC_0235` 64、`DSC_0248` 51、`DSC_0229` 48、`DSC_0219` 29、`DSC_0249` 20，共 212 内点），却没有任何未注册邻居，且最终两个模型都没有它。

### 2.4 Mapper 日志摘要

`logs/mapper.log`（解析结果见 `mapper_log`）：

- 加载 26 张图（`connected 26`）、150 个验证配对；`kept_reconstructions = 2`，`discarded_no_initial_pair = 4`（第 41、130、134、138 行），`linear_solver_failures = 19`（第 61–79 行，`Linear solver failure ... Eigen failure ... dense Cholesky`，集中在 19:07:03）。
- 重建 #0：初始对 `#16 and #13`（`mapper.log:21`，即 `DSC_0241` 与 `DSC_0238`），随后注册 12, 11, 15, 14, 8，无失败尝试，最终 7 张（`mapper.log:38` Keeping successful）。
- 重建 #1：初始对 `#19 and #6`（`mapper.log:44`，即 `DSC_0248` 与 `DSC_0228`），随后 `#21/#22/#3` 在 `num_reg_frames=7` 时各失败一次（`mapper.log:82/85/89`），后来在 17–19 帧阶段成功；日志共记录 20 张注册（初始对 + 18 次成功尝试），但最终 `model_text/1/images.txt` 只有 19 张，**差集恰好是 `#6`（`mapper_vs_models[1].log_only_ids = [6]`，`initial_pair_in_model = false`）**。
- 两个初始对在 `two_view_geometries` 中都对应 `config=6`（PLANAR_OR_PANORAMIC）配对：`DSC_0238–DSC_0241` 148 内点、`DSC_0248–DSC_0228` 51 内点（`verified_pairs`）。

### 2.5 纹理/画质代理

- 26 张图均为 `6221 x 4146`、单 PINHOLE 相机；JPEG 文件大小 10.28–13.22 MB（`image_properties.images.*.bytes`）。
- `bytes_per_pixel`（粗粒度 JPEG 压缩密度代理，不是像素梯度/熵）：全体 0.3986–0.5126。未注册的 6 张高特征图（DSC_0236–0241）为 0.4494–0.5126（其中 DSC_0237 0.5126 为全数据集最高），而低特征图 DSC_0222/0223/0228/0231 为 0.3986–0.4056。
- 未计算像素级梯度/熵：在纯 stdlib 下解码 26 张 25.8 MP JPEG 过重（`limitations[0]`）。该代理只能说明“高特征未注册团并非低文件信息量”，不能替代真正的模糊/过曝/纹理测量。

### 2.6 与 dense 结果的关系

- dense 运行只使用 best model 的 19 张图（`evaluation-results.json` 的 `split.images = 19`）；官方指标在 5 cm 为 Accuracy 0.958、Completeness 0.172、F1 0.292（[README.md](artifacts/office-independent-dense-1200/README.md) 表格；`evaluation-results.json` 的 `metrics`）。
- 高 Accuracy（5 cm 0.958，50 cm 0.989）与低 Completeness（5 cm 0.172，50 cm 0.420）并存，与“26 张源视图中 7 张（27%）未进入 MVS”在方向上一致；但本诊断没有重跑 dense，**不能证明**缺失 7 张是 F1 偏低的唯一原因。

## 3. 候选原因分类与判定

### A. 跨集合匹配/重叠桥接过弱（matching / overlap）

- **证据：** 未注册团 `DSC_0236–0241` 内部 15 对验证全部成功（2739 内点），但对 19 张已注册集合只有 11 对 / 268 内点（`graph.registered_unregistered` 共 16 对 / 480 内点，其中 5 对 / 212 内点属于 `DSC_0228`）；`DSC_0238/0239/0240` 对已注册集合验证邻居数为 0（`per_image`）。唯一桥接图 `DSC_0230` 同时进入两个模型，它与团内最大连接只有 `DSC_0236` 60 内点（`verified_pairs`）。
- **判定：** **可修复（配置，候选）**——现有匹配在跨集合边界明显偏弱，提高特征分辨率/匹配召回有可检验空间；但“物理重叠确实很低”的数据限制尚未排除，需实验 E1/E2/E7 区分。不是单纯“未注册图没有匹配”。

### B. 平面/全景几何退化（planar/panoramic geometry）

- **证据：** 全库 150 个验证配对中 19 对为 `config=6`（PLANAR_OR_PANORAMIC），其中 **13 对**落在未注册团 `DSC_0236–0241` 内部（团内 15 对里 13 对 config 6，仅 2 对 config 2：`DSC_0237–DSC_0238` 299、`DSC_0238–DSC_0239` 246）；已注册集合内部 119 对中只有 3 对 config 6。两个 mapper 初始对（`#16–#13`、`#19–#6`）也都是 config 6（`verified_pairs`、`mapper_log.reconstructions`）。`DSC_0228` 的 5 对中 3 对为 config 6。
- **判定：** **数据限制（场景/视角几何）为主**——这组视角很可能由主导平面（如墙面/白板）或近似全景旋转构成，两视图几何被 COLMAP 归类为平面/全景退化；它同时可被配置侧的初始化选择/匹配策略部分缓解，但不能靠“更多特征”消除。需实验 E3 验证初始化对选择的影响。

### C. 纹理/细节与特征提取分辨率（texture / feature extraction）

- **证据：** SIFT 在 1600 px 缩放图上提取（`run_manifest.stages.feature_extractor.command_flags`），源图 6221x4146；实际特征 135–2672，`max_num_features=8192` 未触顶。`DSC_0228` 仅 152 特征、219 原始匹配、212 验证内点，是所有“5 邻居全部注册”图像中特征最少者；5 张图特征 <500（`per_image`）。但未注册团 `DSC_0236–0241` 特征 1153–2672、JPEG 密度代理 0.4494–0.5126 均高于中位水平（`image_properties`）。
- **判定：** **可修复（配置）但为次要因素**——降低缩放限制/提高特征上限可能改善 `DSC_0228` 及低特征图的匹配；对 `DSC_0236–0241` 团则解释力弱，低纹理/模糊/过曝与否需像素级测量（实验 E6）确认，可能包含**数据限制**成分。

### D. Mapper 初始化、求解稳定性与图像丢失（mapper behavior）

- **证据：** `mapper.log:44` 把 `#6` 选入重建 #1 的初始对，但最终 `model_text/1/images.txt` 无 `#6`（`mapper_vs_models[1].log_only_ids=[6]`）；19 条 `Linear solver failure`（`mapper.log:61–79`）发生在注册 `#2` 之后、团内图像大量注册之前；`#21/#22/#3` 各失败一次（`mapper.log:82/85/89`）；4 次 `Discarding reconstruction due to no initial pair`（`mapper.log:41/130/134/138`）；模型 0 与模型 1 重叠于 `DSC_0230`。两次 kept reconstruction 的初始对均为 config 6（见 B）。
- **判定：** **可修复（配置/流程，候选）**——初始化对选择、多模型拆分与求解失败可能通过 mapper 参数/受控初始对/分阶段重建改变；但需要重跑才能证明，不能仅凭日志断言具体内部原因（例如 `#6` 是在 BA 中被剔除还是初始化退化）。

### E. 遮挡/视角覆盖缺口（occlusion / viewpoint gap）

- **证据：** 没有 ground-truth 遮挡或可见性标签；只能从匹配间接观察：`DSC_0238/0239/0240` 对已注册集合零验证连接，且 `DSC_0236–0241` 与已注册集合之间仅 11 对弱连接（`per_image`、`graph`）。官方 `dslr_calibration_undistorted/images.txt` 有 26 个参考位姿可用于后续几何重叠分析，但本次未执行。
- **判定：** **数据限制 / 当前证据不可判定**——缺少可见性真值，无法区分“视角/遮挡导致物理重叠低”与“匹配失败”；需实验 E7 用参考位姿与 E1/E2 重匹配共同区分。

## 4. 下一步实验（本任务未执行）

| 编号 | 实验 | 预期信号 | 成本 |
|---|---|---|---|
| E1 | 提高特征提取分辨率/上限重跑 `feature_extractor` + `exhaustive_matcher`（例如 `max_image_size` 3200 或原生 6221，`max_num_features` 8192；CPU） | 低特征图（`DSC_0228` 152、`DSC_0222/0223/0231/0235` 135–341）特征数上升；`registered_unregistered` 验证配对/内点从 16/480 上升；观察 `DSC_0236–0241` 是否获得更强桥接 | CPU，小到中（当前 1600 px 提取 37.88 s + 匹配 4.95 s；高分辨率更慢、database 更大；无 GPU） |
| E2 | 改变匹配/几何验证策略（如更高召回匹配或受控图像对先验），仅分析 sparse 输出 | 跨集合验证配对增加、config 分布变化；记录 `DSC_0238/0239/0240` 是否出现已注册邻居 | CPU 数分钟（或小 GPU 作业，需串行） |
| E3 | Mapper 初始化/参数对照实验（例如以桥接图 `DSC_0230` 与团内图作为初始对、或调整多模型/最小匹配相关选项），不碰 facade | 模型 1 是否吸收 `DSC_0236–0241`；`mapper_vs_models[*].log_only_ids` 是否清空；`linear_solver_failures` 是否下降 | CPU 约 22 s/次（当前 mapper 22.18 s），可快速多组 |
| E4 | 专项排查 `DSC_0228`：检查 `database.db` 中它的 5 个验证配对、对比初始对 `#19–#6`（config 6）与最终模型缺失原因 | 明确 `#6` 是初始化退化还是后续 BA/过滤丢失；决定它是否可通过配置注册 | CPU 秒级分析 + 一次 mapper 重跑（约 22 s） |
| E5 | 仅在 sparse 改善后重跑 dense 1200 并官方评估，对比 19/26 vs 更高注册率 | 若 F1@5cm/Completeness 随注册数上升，支持“缺失 7 视图限制覆盖”假设；否则需看其他因素 | GPU（当前总墙钟约 173 s，需串行并记录显存/磁盘峰值） |
| E6 | 用非 stdlib 解码器（PIL/cv2 或 WSL 环境）计算逐图亮度/曝光、Laplacian 方差/梯度、熵，替代 `bytes_per_pixel` 代理 | 量化 `DSC_0228` 与 `DSC_0236–0241` 是否存在模糊/过曝/低纹理；验证或排除类别 C | CPU 秒级（只读分析，不改参数） |
| E7 | 用官方 26 个参考位姿计算未注册图与已注册集合的相机中心距离/朝向/共视基线，量化物理重叠 | 区分“物理重叠低（数据限制）”与“匹配弱（配置可修）”；给出每张未注册图的几何邻居列表 | CPU 秒级（stdlib 可解析 `dslr_calibration_undistorted/images.txt`） |

## 5. 限制

- **单一既有运行**：只分析 `D:/KynorbitRuns/BM003/office-independent-sfm/` 一次运行；没有参数扫描、没有重跑对照（`limitations[1]`）。
- **无 ground-truth 遮挡/可见性标签**：重叠仅由两视图验证内点数推断，无法直接测量真实可见重叠（`limitations[2]`）。
- **纹理/画质仅用粗代理**：`keypoints` 数与 JPEG `bytes_per_pixel`；未计算像素梯度/熵（`limitations[0]`）。
- **几何验证分类直接取自数据库**：`two_view_geometries.config` 按 COLMAP 存储值报告（2=CALIBRATED、3=UNCALIBRATED、6=PLANAR_OR_PANORAMIC），未重新做几何验证（`limitations[3]`）。
- **日志与模型差异未定因**：`#6` 出现在重建 #1 初始对但不在最终 `images.txt`，本诊断只记录该事实，未重跑 mapper 定位内部原因。
- **范围**：只针对 office（dev-only）；facade 未触碰；未改任何冻结阈值、验收状态或 dense 结果；本页不声称视觉验收或几何质量已改善。
