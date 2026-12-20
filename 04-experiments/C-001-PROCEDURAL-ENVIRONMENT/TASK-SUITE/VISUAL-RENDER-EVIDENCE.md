# C-001 固定相机/光照视觉渲染证据（TR-008-C，2026-12-20）

- **状态归属**：`C-001-PILOT-RUBRIC` 保持 **REJECTED**（2026-12-18 用户决定）；`TR-008` 保持 `PARTIAL`（TR-008-D 用户重评待做）。本页只补充“从冻结 pilot 包的真实浏览器 WebGL 渲染链路 + 固定相机/光照截图”证据，不改变任何验收状态，也不代表视觉质量通过。
- **目标**：在生成器与任务规格不降级的前提下，用固定相机与固定光照真实渲染 T01/T04/T05，使不同轮次/不同人可复看同一视角的截图，并为 DEC-024 用户重评提供可直接打开的视觉材料。

## 1. 复跑与冻结状态

- **生成器未修改**：`kynorbit-lab/scripts/c001_task_suite.py` 保持冻结 v0.1（`TASK-SUITE-MANIFEST.json` `frozen = true`，pilot 包记录的 `code_commit = b5c1038cb189713726bc1b0e160a8d9dcb07d946`）。本轮**没有**重新生成或修改任何 pilot 包内容文件。
- **可复现性重跑**：2026-12-20 在分支 `t6/tr-008-c-visual-render`（基于 `p1a/tr-005-multicam` `e9a8004`）重跑 `python kynorbit-lab/scripts/c001_reproducibility.py`，结果：**3/3 任务通过、18/18 文件字节一致、`label_injection_used = false`**（两个干净 worktree 在 `b5c1038` 无标签重跑；`run_report_matches` 四项全 true）。重跑仅会使 `pilot-runs/reproducibility-check.json` 的 `generated_at` / `repo_head` 变化，因此已提交的该文件保持原样未改。
- **自动断言**：T01 9/9、T04 14/14、T05 13/13 全部 `PASSED`（`pilot-runs/C001-T0{1,4,5}/assertions.json`，内容未变）。
- **渲染输入**：直接使用已提交的冻结 pilot 包 `pilot-runs/C001-T0{1,4,5}/assets/*.glb` 与 `task_result.json`；每张图的输入 SHA-256 记录在 `pilot-runs/renders/render-meta.json`（GLB 原始字节 `sha256-raw`；`task_result.json` 为 UTF-8 且 CRLF 归一为 LF 后哈希 `sha256-utf8-lf`）。

## 2. 固定相机 / 光照 / 渲染设置

- **页面与脚本**：`c001-render/index.html`（three 0.187.0 + GLTFLoader，经 importmap 指向本地 `/viewer/node_modules/three/...`，无外部网络）+ `c001-render/render.mjs`（playwright-core 1.66.0，启动 `console/server.mjs` 本地静态服务，调用本机 headless Chrome）。
- **固定渲染设置**：视口 **1280×720**、`pixelRatio = 1`、`antialias = true`、`preserveDrawingBuffer = true`、`outputColorSpace = srgb`、`toneMapping = none`、背景 `#0f1218`、材质 `DoubleSide`（使盒体墙/地在室内视角可见内表面）、**只渲染一次**（无动画循环）。相机 `near = 0.05`、`far = 200`、`aspect = 16:9`。
- **视角 1 · `camera_main`**（任务规格相机预设，数值直接取自 `task_result.json` 的 `camera`）：

| 任务 | `task_result.camera.preset_id` | position | target | fov_deg |
|---|---|---|---|---:|
| C001-T01 | `camera_main` | [0.8, 1.65, 3.9] | [3.0, 0.9, 2.25] | 60 |
| C001-T04 | `camera_main` | [0.8, 1.65, 3.9] | [3.0, 0.9, 2.25] | 60 |
| C001-T05 | `camera_delivery` | [1.2, 1.7, 4.1] | [3.0, 0.9, 2.25] | 60 |

> 说明：视图 id 统一记为 `camera_main`（= 该任务的 `task_result.camera` 预设）；C001-T05 的规格预设 id 本身是 `camera_delivery`，在 meta 中如实记录 `preset_id = "camera_delivery"`。

- **视角 2 · `overview`**（固定等轴测总览，由所有 `task_result.objects` 的 AABB 推导，公式写入 meta）：
  - `bounds = union(center - size/2, center + size/2)`；`target = bounds center`；`direction = normalize([1, 1, 1])`；`fov_deg = 50`；`distance = (max_dim / 2) / tan(fov/2) * 1.35`；`position = target + direction * distance`。
  - 三个任务房间 AABB 相同（6.27 × 2.9 × 4.77 m，max_dim = 6.27）：`target = [3.035, 1.35, 2.285]`、`position = [8.275083, 6.590083, 7.525083]`。
- **固定光照**：`task_result.lights` 每条 → `THREE.PointLight(0xffffff, intensity, distance=0, decay=0)`，位置与强度直接取自规格（不做距离衰减）；另加固定 `AmbientLight(0xffffff, 0.35)` + `HemisphereLight(sky #ffffff, ground #404652, 0.35)`。
  - C001-T01 / T04：`ceiling` [3.0, 2.6, 2.25] intensity 1.0。
  - C001-T05：`ceiling` 1.0 + `lamp` [5.5, 1.9, 0.5] intensity 0.6。
- **渲染环境**（写入 meta `tool_versions` / `renderer`）：Chrome `159.0.8154.58` headless（`--use-angle=swiftshader --enable-unsafe-swiftshader --ignore-gpu-blocklist`）、Node `v22.23.4`、three `0.187.0`、playwright-core `1.66.0`；WebGL 2.0，渲染器为 **ANGLE SwiftShader（CPU 软件光栅化）**——不是 GPU 硬件渲染，不宣称 GPU 执行。

## 3. 命令、输出与截图

```bash
# 在仓库根目录（需要 viewer/node_modules 提供 playwright-core 与 three）
node c001-render/render.mjs
python kynorbit-lab/scripts/c001_render_evidence_check.py   # 254 项检查，退出码 0 = 全部通过
python -m unittest kynorbit-lab/tests/test_c001_render_evidence.py
```

- 产物目录：`pilot-runs/renders/`（6 张 1280×720 PNG + `render-meta.json`）。`render.mjs` 连续两次运行得到**逐字节一致的 6 张 PNG 与逐字节一致的 `render-meta.json`**（meta 不含时间戳/绝对路径）。
- 元数据：[pilot-runs/renders/render-meta.json](pilot-runs/renders/render-meta.json)（`project_id = KYN-LAB`、`experiment_id = C-001`、`task_ids = ["TR-008", "BM-010"]`；6 个 render 条目，**0 console / 0 page / 0 request 错误**；T01/T04 各 13 对象 / 156 三角，T05 16 对象 / 192 三角）。

| 任务 | 视图 | 截图 | 大小 (bytes) | PNG SHA-256（前 16 位） |
|---|---|---|---:|---|
| C001-T01 | `camera_main` | [T01_camera_main.png](pilot-runs/renders/T01_camera_main.png) | 62111 | `855df4720cb7723a` |
| C001-T01 | `overview` | [T01_overview.png](pilot-runs/renders/T01_overview.png) | 59192 | `ddcc4744ed8388e5` |
| C001-T04 | `camera_main` | [T04_camera_main.png](pilot-runs/renders/T04_camera_main.png) | 61209 | `f3cd6edd68f20367` |
| C001-T04 | `overview` | [T04_overview.png](pilot-runs/renders/T04_overview.png) | 59586 | `983bddc5bece8394` |
| C001-T05 | `camera_main` | [T05_camera_main.png](pilot-runs/renders/T05_camera_main.png) | 73030 | `13cfb904d874910e` |
| C001-T05 | `overview` | [T05_overview.png](pilot-runs/renders/T05_overview.png) | 61115 | `8b24a871e1ed519e` |

## 4. 截图实际内容（诚实描述）

- 画面由**纯盒体程序化几何 + 平坦 PBR 材质**组成（roughness 0.9、metallic 0；无贴图、无 HDRI、无外部模型、无 AI 生成资产）。
- `camera_main`：从任务相机预设看室内——棕色地面、米白墙面、门/窗、桌/椅/架/沙发盒体。C001-T04 可见被编辑后的 `table` 明显更宽、颜色更深（1.8×0.76×0.8 m，颜色 [0.35, 0.22, 0.12]）；C001-T05 视角略不同，可见 `prop_rug`（地面浅色薄板）、`prop_plant`、`prop_lamp` 等道具盒体，并有第二盏灯（lamp）。
- `overview`：固定等轴测角度看到整个房间盒体外壳与门/窗/家具/道具；因墙是实体盒体，外墙遮挡部分室内物体，这是盒体房间的预期表现。
- **这是受限的几何/渲染链路核查**：证明冻结 GLB 能在真实浏览器 WebGL 中按固定相机/光照被实际渲染、截图可复现、元数据可校验；**不是**写实视觉质量，也不代表视觉 rubric 分数会提高。

## 5. 仍未被证明 / 用户重评（DEC-024）

- **未证明**：人工视觉质量（instruction_following / visual_quality 仍需用户按原四项 0–4 rubric 打分）；`C-001-PILOT-RUBRIC` 保持 **REJECTED**，`TR-008` 保持 `PARTIAL`；T02/T03 未纳入；未做 GPU 硬件渲染（SwiftShader 软件光栅化）；无纹理/材质写实度。
- **用户重评（DEC-024）**：结合 `c001-edit/index.html`（交互编辑/重载）、[EDITABILITY-EVIDENCE.md](EDITABILITY-EVIDENCE.md)（TR-008-B）、`pilot-runs/reproducibility-check.json` v2（TR-008-A）与本页固定视角渲染截图，按原四项 rubric 重新给 T01/T04/T05 打分；在用户给出新结论前不修改任何状态。
- 自动化校验：`kynorbit-lab/tests/test_c001_render_evidence.py`（14 项，stdlib-only，CI 无 Chrome/three 也可运行）与 `kynorbit-lab/scripts/c001_render_evidence_check.py`（254 项检查）均通过。
