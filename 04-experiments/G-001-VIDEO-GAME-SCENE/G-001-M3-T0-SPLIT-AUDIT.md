# G-001 M3-T0 帧使用审计与独立验证划分分析

- **日期：** 2026-12-20
- **项目 / 实验：** KYN-LAB / G-001（DS-MGTV-CAT-VIDEO）
- **任务：** TR-007 / M3-T0（M3-T0-A 361 帧使用审计 + M3-T0-B 独立划分分析；对应 spec §5.1、§11 R-02/R-05）
- **审计脚本：** `kynorbit-lab/scripts/g001_m3_t0_split_audit.py`（纯 stdlib，无 numpy/cv2/torch，确定性输出）
- **审计产物：** `artifacts/m3t0/frame_usage_audit.json`（SHA-256 `73e318b73a2ada5f062065970f5885b8fc69b6baff827c034d5259616ebdf681`）
- **输入冻结测试集：** `RENDER-FIDELITY-TESTSET.json`（SHA-256 `f7bf43ea6b0a7d3b201a46df028a7ef410e5664392e9811ce66996aa9d2aff14`，未编辑）
- **源视频：** `artifacts/raw/scene_2082695772019712.mp4`（1280×720，24 fps，361 帧，SHA-256 `9ffd46af0beea11005f58da35b521ad15f50d93856ff2758f431e06ba1a01d03`）
- **资源：** 仅 CPU；未启动 GPU / 渲染器 / SAM；未下载新数据。
- **状态：** 审计完成；**未冻结新划分**；`RENDER-FIDELITY-TESTSET.json` 未修改；阈值与验收状态未修改；**TR-007 保持 `PARTIAL`**。

## 1. 方法

`g001_m3_t0_split_audit.py` 读取冻结测试集（361 帧枚举与 30 个采样帧划分）、M1/M2/M3/M3-B/M4 的实际产物 manifest 与评估结果（`inputs` 字段记录每个输入文件的 SHA-256 与字节数），按字段推导每个帧的使用标签，并在 JSON 的 `usage_tag_sources` 中逐标签记录来源文件、字段与命中帧列表；`frame_table` 的 361 条记录包含 `frame_id`、`frame_index0`、`timestamp_s`、`split`、`testset_status`、`sample_id`、`usage_tags`、`evidence_keys` 以及到最近已使用帧的帧距离。所有标签均来自实际读取的产物字段，未凭猜测：

| 标签 | 帧数 | 来源（文件 / 字段） |
|---|---:|---|
| `used_for_m1_masks` | 30 | `artifacts/m1/masks/instance_masks.json#frames[].frame_id`；`RENDER-FIDELITY-TESTSET.json#masks.per_sample` |
| `used_for_m1_temporal` | 30 | `artifacts/m1/temporal/temporal_consistency.json#frames[].frame_id` |
| `used_for_m1_registration` | 6 | `artifacts/m1/registration/registration.json#frames[].frame_id`（f_001/f_006/f_012/f_018/f_024/f_030） |
| `used_for_state_track` | 30 | `artifacts/m3/dynamic/state_track.json#frames[].frame_id`（`build_state_track()` 遍历 f_001..f_030 掩码） |
| `used_for_static_texture` | 11 | `artifacts/m2/m2a_scene_summary.json#config.texture_stats.build_frames`；`m2a_dev_results.json#config.texture_stats.build_frames` |
| `used_for_build_sprites` | 11 | `artifacts/m3/dynamic/dynamic_manifest.json#sprites[].frame_id` |
| `used_for_texture_audit` | 11 | `artifacts/m3/texture_fidelity_audit.json#build_sprites.entries[].frame_id`；M2-B 纹理审计引用的 M2-A 规范纹理（11 build 帧） |
| `used_for_rig_texture` | 2 | `artifacts/m3b/rig/character_rig.json#base_views.*.source_frame`（f_001、f_016） |
| `used_for_shadow_texture` | 11 | `artifacts/m3b/rig/shadow/shadow_manifest.json#sprites[].frame_id` |
| `used_for_runtime_flipbook` | 2 | `runtime/scene.json#dynamic.cat.states.*.base_view` → `character_rig.base_views.*.source_frame`；`dynamic.cat.source_cat_frame`（f_001、f_016） |
| `used_for_eval_dev` | 8 | `artifacts/m1/testset_pilot.json#dev_frames[]`；`m2a_dev_results.json` / `m2b_dev_results.json` / `m3a_dev_results.json` / `m3b_dev_results.json#per_frame[].frame_id` |
| `used_for_eval_heldout_consumed` | 8 | `artifacts/m2/m2a_heldout_results.json#per_frame[].frame_id`；`m2a_scene_summary.json#held_out_evaluation.single_evaluation_consumed=true` |
| `never_used` | 331 | 上述标签均未命中的帧 |

## 2. 使用汇总

**总计 361 帧：30 帧被使用（全部为 2 fps 采样帧），331 帧从未使用。** 划分计数：build 11 / dev 8 / held-out 8 / mask-limited 3 / guard_band_excluded 96 / unsampled 235。

| 划分 | 帧数 | 时间范围（采样帧时间戳） | 实际用途 | 证据 |
|---|---:|---|---|---|
| build | 11 | 0.208–14.708 s（frame_006/030/054/078/102/126/138/174/186/318/354） | 场景静态纹理（M2-A 规范背景、M2-B 对象纹理）、M3-A 猫/手抠图与状态轨、M3-B 绑定纹理与 11 个阴影 sprite、M4-A 运行时静态资产与 flipbook 基底（f_001/f_016）、纹理保真审计 | `m2a_scene_summary.json`、`dynamic_manifest.json`、`character_rig.json`、`shadow_manifest.json`、`runtime/scene.json` |
| dev | 8 | 0.708–13.708 s（frame_018/066/114/162/210/258/282/330） | M1 pilot 阈值基线；M2-A/M2-B/M3-A/M3-B 的 dev 评估与调参（共 4 次 dev 评估 + pilot） | `testset_pilot.json`、`m2a_dev_results.json`、`m2b_dev_results.json`、`m3a_dev_results.json`、`m3b_dev_results.json` |
| held-out | 8 | 1.708–14.208 s（frame_042/090/150/198/222/270/294/342） | **已在 M2-A 单次 held-out 评价中消耗**（`single_evaluation_consumed=true`）；同时属于 30 帧 M1 掩码/时序与 M3-A 状态轨输入；M2-B/M3-A/M3-B 均未重评 | `m2a_heldout_results.json`、`m2a_scene_summary.json` |
| mask-limited | 3 | frame_234/246/306（f_020/f_021/f_026） | M1 掩码/时序与 M3-A 状态轨输入（低置信；排除出评分） | `instance_masks.json`、`state_track.json`、`masks_v8/` |
| guard_band_excluded | 96 | 各 held-out 帧前后 ±6 帧 | 从未用于任何产物 | `frame_table` |
| unsampled | 235 | 其余未采样帧 | 从未用于任何产物 | `frame_table` |

### 30 个已使用采样帧的使用标签

| 帧 | 采样 | 时间 (s) | 划分 | 使用标签 |
|---|---|---|---:|---|
| frame_006 | f_001 | 0.208 | build | m1_masks, m1_temporal, m1_registration, state_track, static_texture, build_sprites, texture_audit, rig_texture, shadow_texture, runtime_flipbook |
| frame_018 | f_002 | 0.708 | dev | m1_masks, m1_temporal, state_track, eval_dev |
| frame_030 | f_003 | 1.208 | build | m1_masks, m1_temporal, state_track, static_texture, build_sprites, texture_audit, shadow_texture |
| frame_042 | f_004 | 1.708 | held_out | m1_masks, m1_temporal, state_track, eval_heldout_consumed |
| frame_054 | f_005 | 2.208 | build | m1_masks, m1_temporal, state_track, static_texture, build_sprites, texture_audit, shadow_texture |
| frame_066 | f_006 | 2.708 | dev | m1_masks, m1_temporal, m1_registration, state_track, eval_dev |
| frame_078 | f_007 | 3.208 | build | m1_masks, m1_temporal, state_track, static_texture, build_sprites, texture_audit, shadow_texture |
| frame_090 | f_008 | 3.708 | held_out | m1_masks, m1_temporal, state_track, eval_heldout_consumed |
| frame_102 | f_009 | 4.208 | build | m1_masks, m1_temporal, state_track, static_texture, build_sprites, texture_audit, shadow_texture |
| frame_114 | f_010 | 4.708 | dev | m1_masks, m1_temporal, state_track, eval_dev |
| frame_126 | f_011 | 5.208 | build | m1_masks, m1_temporal, state_track, static_texture, build_sprites, texture_audit, shadow_texture |
| frame_138 | f_012 | 5.708 | build | m1_masks, m1_temporal, m1_registration, state_track, static_texture, build_sprites, texture_audit, shadow_texture |
| frame_150 | f_013 | 6.208 | held_out | m1_masks, m1_temporal, state_track, eval_heldout_consumed |
| frame_162 | f_014 | 6.708 | dev | m1_masks, m1_temporal, state_track, eval_dev |
| frame_174 | f_015 | 7.208 | build | m1_masks, m1_temporal, state_track, static_texture, build_sprites, texture_audit, shadow_texture |
| frame_186 | f_016 | 7.708 | build | m1_masks, m1_temporal, state_track, static_texture, build_sprites, texture_audit, rig_texture, shadow_texture, runtime_flipbook |
| frame_198 | f_017 | 8.208 | held_out | m1_masks, m1_temporal, state_track, eval_heldout_consumed |
| frame_210 | f_018 | 8.708 | dev | m1_masks, m1_temporal, m1_registration, state_track, eval_dev |
| frame_222 | f_019 | 9.208 | held_out | m1_masks, m1_temporal, state_track, eval_heldout_consumed |
| frame_234 | f_020 | 9.708 | mask_limited | m1_masks, m1_temporal, state_track |
| frame_246 | f_021 | 10.208 | mask_limited | m1_masks, m1_temporal, state_track |
| frame_258 | f_022 | 10.708 | dev | m1_masks, m1_temporal, state_track, eval_dev |
| frame_270 | f_023 | 11.208 | held_out | m1_masks, m1_temporal, state_track, eval_heldout_consumed |
| frame_282 | f_024 | 11.708 | dev | m1_masks, m1_temporal, m1_registration, state_track, eval_dev |
| frame_294 | f_025 | 12.208 | held_out | m1_masks, m1_temporal, state_track, eval_heldout_consumed |
| frame_306 | f_026 | 12.708 | mask_limited | m1_masks, m1_temporal, state_track |
| frame_318 | f_027 | 13.208 | build | m1_masks, m1_temporal, state_track, static_texture, build_sprites, texture_audit, shadow_texture |
| frame_330 | f_028 | 13.708 | dev | m1_masks, m1_temporal, state_track, eval_dev |
| frame_342 | f_029 | 14.208 | held_out | m1_masks, m1_temporal, state_track, eval_heldout_consumed |
| frame_354 | f_030 | 14.708 | build | m1_masks, m1_temporal, m1_registration, state_track, static_texture, build_sprites, texture_audit, shadow_texture |

（标签全名见 §1 与 JSON `usage_tag_sources`；`used_for_eval_dev` 等前缀 `used_for_` 已省略。）

## 3. 泄漏风险分析

### 3.1 旧 held-out 不可重用

- 8 个 held-out 帧（frame_042/090/150/198/222/270/294/342）已于 2026-12-18 在 M2-A 中完成**单次 held-out 评价**（`artifacts/m2/m2a_heldout_results.json`；`m2a_scene_summary.json#held_out_evaluation.single_evaluation_consumed=true`），评价结果与阈值诊断已被查看。
- 这 8 帧同时属于 M1 的 30 帧掩码/时序输入与 M3-A 启发式状态轨输入（`state_track.json` 遍历 f_001..f_030），并非“未触碰”的帧。
- 因此重用旧 held-out 既不满足“单次评价后消耗”的纪律，也不满足独立性（其掩码特征已影响状态轨），**不得作为 M3-C/M3-D 的新验证集**。

### 3.2 剩余未使用帧的时间独立性（guard band）

已使用集合定义：build 11 + dev 8 + held-out 已消耗 8 + mask-limited 3 = **30 个采样帧**（M1 掩码/时序与 M3-A 状态轨覆盖全部 30 帧）。对 361 帧逐帧计算到最近已使用帧的帧距离：

- 最大距离 **7 帧**（仅 `frame_361`，index0=360，15.0 s，距最后一个已使用帧 `frame_354` 7 帧）；
- 距离分布（帧数）：d=0: 30；d=1: 60；d=2: 60；d=3: 60；d=4: 60；d=5: 60；d=6: 30；d=7: 1；均值 3.011 帧。
- 采样网格每 12 帧一个已使用帧，因此所有采样间空隙宽度仅 11 帧，且两端都紧邻已使用采样帧。

保护带结果（候选帧 = 从未用于任何产物且到所有已使用帧的距离 **严格大于** 保护带）：

| 保护带 | 候选帧数 | 候选帧列表 | 最长连续候选区间 | 是否满足 ≥8 帧 | 是否满足 ≥3 s | 可否形成可用 held-out |
|---|---:|---|---|---|---|---|
| ±6 帧（±0.25 s） | **1** | `frame_361`（15.0 s） | 1 帧 / 0.0417 s | 否 | 否 | **否** |
| ±12 帧（±0.5 s） | **0** | — | — | 否 | 否 | **否** |
| ±24 帧（±1.0 s） | **0** | — | — | 否 | 否 | **否** |

补充（不设保护带）：从未使用帧共 331 帧，分成 31 段连续区间；最长连续区间 11 帧（0.458 s，共 29 段，例如 frame_007–frame_017），均被已使用采样帧夹在中间，且这些采样帧已用于 M1 掩码/时序与 M3-A 状态轨，因此即使忽略保护带也不构成时间独立的验证集；且仍远小于 3 s（72 帧）。

**结论：** 在本视频内，±6/±12/±24 帧保护带下分别只有 1/0/0 个候选帧，最长连续候选区间 1 帧（0.0417 s），**无法形成 ≥8 帧 / ≥3 s 的可用独立 held-out 集**（JSON `guard_band_analysis.usable_held_out_set_formable=false`）。

### 3.3 掩码可用性依赖

- 冻结测试集与 M1 仅对 **30 个 2 fps 采样帧**提供 M1 实例掩码（`artifacts/m1/masks/f_001..f_030*.png`；f_021 改进版在 `masks_v8/`）；`masked_sample_count=30`，`masked_frame_count_in_never_used=0`。
- 各保护带的候选帧均无掩码（`candidate_frames_with_masks = {"6": [], "12": [], "24": []}`；±6 的唯一候选 `frame_361` 无掩码）。
- 新帧掩码需要运行 M1 的 SAM/SegFormer 流水线（`instance_masks.json#models`：`facebook/sam-vit-base`、`nvidia/segformer-b4-finetuned-ade-512-512`），需 GPU、模型权重与人工复核，并按冻结规则生成新掩码版本/哈希。
- **本任务（CPU only）未运行 SAM/GPU、未提取任何新掩码**；`leakage_policy.masks_and_preprocessing_frozen_with_split=true`，掩码随划分一起冻结。

## 4. DEC-023 建议

**推荐 Option B（新视频/独立序列 + 权利审查）；Option A 在当前证据下不可行。** DEC-023 仍为 `PENDING_USER_DECISION`，本审计不代替用户决策。

### Option A — 使用同一视频空隙帧 + 新掩码

- **可行性：否（无法形成独立验证集）。**
- 候选范围：±6 帧仅 `frame_361`（1 帧，无掩码）；±12 帧与 ±24 帧均无候选；不设保护带时最长连续未使用区间仅 11 帧（0.458 s）且紧邻已使用采样帧。
- 额外问题：
  1. 同一视频、固定机位、同一光照/外观/动作分布，相邻帧高度相关，独立性弱；
  2. 候选帧没有 M1 掩码，需要 SAM/SegFormer GPU 提取与复核；
  3. 若强行采用相邻帧或重定义“已使用”，必须如实标为弱独立/非独立，不能冒充严格 held-out；
  4. 需要新 run id、新的 `RENDER-FIDELITY-TESTSET.json` 修订，并在评价前预注册阈值；不得降低已冻结阈值。

### Option B — 新视频/独立序列 + 权利审查（推荐）

- **可行性：是（唯一能提供真正时间/内容独立的验证集的路径）。**
- 要求：
  1. **M3-T0-C：** 完成新视频/序列的权利审查与登记（`DATASET-REGISTRY` / `LICENSE-GATES`）；未核验权利前不得用于最终验收；
  2. 提供新的视频或独立序列（非 `scene_2082695772019712.mp4` 的帧）；
  3. 为新序列抽帧、提取猫/手掩码与参考图，记录 SHA-256 与掩码 provenance；
  4. **M3-T0-D：** 在**任何评价之前**冻结新 build/dev/held-out 划分、掩码、评价规则与阈值（预注册；不得降低已冻结阈值）；
  5. 以新 run id 更新 `RENDER-FIDELITY-TESTSET.json` 修订；配置冻结后 held-out 只评一次。
- 若用户无法提供新视频/独立序列：接受 M3-C/M3-D **仅报告 Dev 结果**，并明确标注为 Dev-only，不宣称最终质量验收通过。

### 预注册要求（若冻结新划分）

- 评价前冻结新划分帧号/时间戳、掩码及哈希；
- 评价前预注册评价区域、指标与阈值；不得降低任何已冻结阈值；
- 使用新 run id 并记录输入 SHA-256 与 commit；
- 配置冻结后 held-out 只评价一次。

## 5. 明确约束声明

> **在 DEC-023 决定并冻结新的独立验证划分之前，M3-C / M3-D 只能报告 Dev 结果，不得宣称通过最终质量验收。**
>
> - **TR-007 保持 `PARTIAL`**；
> - **未修改任何阈值或验收状态**；
> - **未编辑 `RENDER-FIDELITY-TESTSET.json`**（哈希仍为 `f7bf43ea…`），**未冻结新划分**；
> - 未运行 GPU、SAM 或新数据下载；未提取新帧掩码；
> - 测试集/划分/掩码的修订留待 DEC-023 与 M3-T0-C/M3-T0-D。

## 6. 验证与真实性声明

- **修改/新增文件：** `kynorbit-lab/scripts/g001_m3_t0_split_audit.py`；`kynorbit-lab/tests/test_g001_m3_t0_audit.py`；`04-experiments/G-001-VIDEO-GAME-SCENE/artifacts/m3t0/frame_usage_audit.json`；本报告；`04-experiments/G-001-VIDEO-GAME-SCENE/README.md` 与 `ACCEPTANCE.md` 小指针；`09-dashboard/EXECUTION-PROGRESS.json` 的 TR-007 证据/备注及由 `scripts/update_progress.py` 重新生成的 `00-program/EXECUTION-TRACKER-v0.3.md`（状态仍为 `PARTIAL`）。
- **实际执行命令：** `python kynorbit-lab/scripts/g001_m3_t0_split_audit.py`（两次运行产物 SHA-256 一致，确定性）；`python -m unittest kynorbit-lab/tests/test_g001_m3_t0_audit.py`；`python -m unittest discover -s kynorbit-lab/tests`；`python scripts/update_progress.py`；`python scripts/validate_program.py`；`git diff --check`。
- **通过/失败/未运行：** 新增 14 项测试通过；全量 stdlib 测试与 `validate_program.py` 见本轮最终验证记录；未运行任何 GPU 渲染、SAM 掩码提取、LPIPS 重评或新数据下载。
- **是否启动 GPU/渲染器：** 否。
- **是否检查实际输出画面：** 不适用（本任务仅输出 JSON 审计与文档，无渲染画面；未替代用户视觉验收）。
- **使用数据/资产：** 冻结 `RENDER-FIDELITY-TESTSET.json`、G-001 既有 M1/M2/M3/M3-B/M4 产物与脚本（SHA-256 见 JSON `inputs`）。
- **限制与下一步：** 审计为纯文件/字段级使用追踪（不重新执行旧管线）；DEC-023 待用户决定；若选 Option B 需先完成 M3-T0-C 权利审查与登记，再执行 M3-T0-D 预注册冻结。
