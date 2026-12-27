# Dataset 交付、存储与完整性规范 v0.1

- **状态：** 已采纳的实施规范草案；代码实现跟踪以 [ACTIVE-BACKLOG.md](../00-program/ACTIVE-BACKLOG.md) 为准。
- **适用范围：** Kynorbit 全部 Benchmark、实验数据、测试 Fixtures 与本地数据缓存。
- **核心原则：** 小型可再分发测试资产随项目交付；真实大型数据按官方链接按需获取；下载完成后必须经过完整性与内容预检；所有代码通过 Dataset ID 加载，不依赖个人电脑绝对路径。

---

## 1. 数据交付模式

Kynorbit 采用三种交付模式，按数据权利、体量与可复现性选择，不以“能下载”作为可以提交 Git 的依据。

| 模式 | 内容 | Git 管理 | 运行时使用 |
|---|---|---|---|
| **A · Repository Fixture** | 自制合成数据、小型单元测试样本、明确允许再分发且体量合适的样本 | 可提交到 `tests/fixtures/datasets/`；必须附来源、许可和哈希 | Clone 后可直接运行，不需要联网 |
| **B · Project-local Dataset Cache** | 已获准使用、可以下载的真实数据集；包含中小型和大型数据 | 原始归档和解压文件放在项目根目录 `data/datasets/`，默认 Git 忽略；只提交 Manifest、下载器、校验规则与报告 | 代码通过 Dataset Resolver 按 ID/Subset/Version 直接加载；缺失时显式下载 |
| **C · External / Restricted Source** | 大型、多 GB、注册申请、登录、签署条款或禁止再分发的数据 | 仓库只保存官方链接、数据包说明、许可状态和可公开的校验规则；不镜像、不提交源数据 | 用户完成授权后按需下载到本地缓存；加载前验证完整性与许可 |

**“放在项目里面”的默认含义：**真实数据获取后存入项目本地的 `data/datasets/`，让项目代码可以直接读取；这不代表把所有原始数据提交到 GitHub。只有权利清楚且适合版本控制的小型 Fixtures 才进入 Git。

当前 R-001 的 `D:\\KynorbitData\\ETH3D\\` 已经存在并有已复核哈希。不得为了统一目录而重复下载或复制这批数据；Dataset Resolver 必须允许通过 `KYNORBIT_DATA_ROOT` 将现有目录接入，迁移属于可选操作。

## 2. 项目目录约定

仓库跟踪的元数据与本机实际数据分离：

```text
Kynorbit/
  05-datasets/
    DATASET-REGISTRY.json
    DATASET-POLICY.md
    manifests/
      <dataset-id>/
        <subset>.manifest.json
    reports/
      <dataset-id>/
        <acquisition-or-preflight-report>.json
  data/                         # 本机数据根目录，默认不提交 Git
    datasets/
      <dataset-id>/
        <version>/
          archives/
          extracted/
          manifests/
    cache/
    runs/
  tests/
    fixtures/
      datasets/                 # 小型、自制或已获准再分发的固定样本
```

路径规则：

1. 默认数据根目录为仓库根目录下的 `data/`。
2. 用户可通过 `KYNORBIT_DATA_ROOT` 指向其他盘符或现有数据目录。
3. `Dataset Manifest` 中只允许相对 URI、官方源 URL 和逻辑数据 ID；不得写入某台电脑的 `D:\\...` 等绝对路径。
4. Windows、WSL2 与 Linux 之间的路径解析由 Resolver 处理；实验脚本不得自行拼接用户机器路径。
5. 解压目录按 Dataset ID + version + subset 隔离；不得覆盖已有完整版本。重新下载/重解压必须进入新版本或显式清理流程。

## 3. 每个数据包必须登记的字段

每个数据集可以包含多个 Subset，每个 Subset 可以由多个 Archive 和多个解压内容组成。

### 3.1 Dataset / Subset Manifest

最少包含：

- `schema_version`、`dataset_id`、`dataset_version`、`subset_id`；
- 官方主页、官方文档、下载 URL、来源域名、采集日期；
- 许可名称、许可 URL、审核状态、允许用途、禁止用途、署名要求；
- Benchmark tier（Smoke / Small / Medium / Long Sequence / Large-scale）；
- 适用能力与实验 ID；
- 采集模式、场景/序列/受试者 ID、图像/帧数、分辨率、传感器信息；
- Ground Truth 种类、坐标系、单位、标定/位姿/对齐元数据；
- Archive 文件名、预期字节数、实际字节数、SHA-256、checksum 来源；
- Archive 内部成员清单、解压后文件数/字节数/哈希清单；
- 下载、校验、解压、预检状态及时间；
- Dev / Validation / Held-out 角色、split 文件路径与 SHA-256；
- 已知限制、缺失文件、失败记录和复核人/复核日期。

### 3.2 校验状态不得混用

建议使用以下显式状态：

| 状态 | 含义 | 是否允许正式实验 |
|---|---|---|
| `UNVERIFIED` | 尚无可信完整性证据 | 否 |
| `SOURCE_METADATA_CHECKED` | 已检查官方 URL/HTTP 元数据/预期大小，尚未获得文件 | 否 |
| `LOCAL_HASH_PINNED` | 首次通过下载与内部检查后，项目记录并固定本地 SHA-256；上游未发布官方 checksum | 仅在完成内容预检后 |
| `PUBLISHED_CHECKSUM_VERIFIED` | 下载文件与数据发布方提供的官方 checksum 一致 | 仅在完成内容预检后 |
| `ARCHIVE_TESTED` | 压缩包完整性测试通过，成员清单已生成 | 仍需解压预检 |
| `EXTRACTED_TREE_VERIFIED` | 解压文件数、大小、路径和内容哈希均与记录一致 | 仍需数据集结构预检 |
| `PREFLIGHT_PASSED` | 图像/帧、标定、位姿、Ground Truth、坐标单位等检查通过 | 是 |
| `FAILED` / `BLOCKED_LICENSE` | 校验失败或许可阻塞 | 否 |

**官方没有发布 SHA-256 时：**项目第一次从官方 HTTPS 源下载后计算 SHA-256，配合 Content-Length、压缩包测试、精确成员清单和数据语义预检，形成 `LOCAL_HASH_PINNED`。这只能证明后续复用的文件与首次验收版本一致，不能宣称该 SHA-256 是官方发布值，也不能单凭哈希证明首次下载内容的真实性。

## 4. 下载、验证和解压必须原子化

未来 Dataset Manager 的下载流程必须满足：

1. 在下载前检查许可状态；`LEGAL_REVIEW_REQUIRED`、`RESTRICTED` 或用途未授权时阻止下载/实验，除非存在对应的用户授权流程。
2. 只允许 Manifest 内登记的 HTTPS 官方源或审核通过的镜像域名；不接受任意 Shell/URL 注入。
3. 先读取 HTTP 状态与 Content-Length；若有已登记预期字节数，不一致则停止。
4. 下载到 `.part` 临时文件，边读边计算 SHA-256；网络中断不留下可被 Resolver 识别为完整的目标文件。
5. 对比官方 checksum（若有）；否则对比项目已固定的本地 checksum（若已有）。
6. 运行归档格式测试（例如 7z 的 `t`），并输出完整成员清单；成员路径必须拒绝绝对路径、`..` 路径穿越和不安全链接。
7. 将归档原子重命名为正式文件；解压到临时目录，检查预期目录和内容后再原子切换到正式目录。
8. 为解压内容生成逐文件 SHA-256、字节数和相对路径清单；记录完整预检报告。
9. 任一阶段失败，标记 `FAILED`，保留错误证据，不得把半成品当作已获取数据。
10. 对已有版本复用前重新验证文件是否存在、大小和 SHA-256；支持 `verify` 单独检查。

若来源站点不提供精确成员清单，必须在首次验收时保存实际清单，并与数据官方说明中的预期图像数、标定、位姿、扫描真值等语义要求交叉检查。不能只凭“7z 可以打开”判断数据集完整。

## 5. Dataset Resolver：所有实验统一加载入口

实验代码不得自己下载数据、自己猜测数据目录或硬编码用户绝对路径。统一接口的目标形态：

```python
dataset = resolver.resolve(
    dataset_id="DS-ETH3D",
    subset="delivery_area",
    version="<pinned-version>",
    ensure=False,
    verify="strict",
)
images_dir = dataset.path("images")
ground_truth = dataset.path("scan_eval")
```

命令行接口目标形态（命令名称可在实现时按现有 CLI 风格调整）：

```bash
# 列出数据状态，不下载
python -m kynorbit_lab.datasets list

# 显式按登记 ID 获取所需 subset
python -m kynorbit_lab.datasets fetch --id DS-ETH3D --subset office

# 检查现有数据是否完整
python -m kynorbit_lab.datasets verify --id DS-ETH3D --subset office

# 运行语义预检
python -m kynorbit_lab.datasets preflight --id DS-ETH3D --subset office

# 纯离线模式：数据缺失时明确失败，不尝试联网
python -m kynorbit_lab.datasets verify --id DS-ETH3D --subset delivery_area --offline
```

规则：

- 默认 `ensure=False`：加载缺失时返回明确提示，不在普通代码导入或 CI 中静默下载大数据。
- 只有用户显式执行 `fetch` 或明确设置 `ensure=True` 才开始下载。
- 下载、验证和加载三者有独立状态。
- 所有 Loader 返回经过验证的数据根目录与 Manifest，而不是裸绝对路径。
- Viewer / Runner / 实验脚本均使用相同的 Dataset ID 与 Asset URI 契约。
- 支持离线运行；下载不可用时不能静默改用未审核镜像。

## 6. CI 与大数据运行策略

- 普通 CI 只使用小型、固定、可再分发 Fixtures；默认离线，不自动下载 ETH3D、AIST++、KITTI-360、视频或模型权重。
- 大型数据的下载/完整预检使用用户本机命令或显式手动触发的 Workflow；不能由每次 Push 自动执行。
- CI 的 Fixture 测试证明 Loader/Manifest/路径与校验代码正确，不代表真实数据集已下载或预检。
- 真实数据集通过后，保存 Dataset Integrity Manifest、Preflight Report、版本、SHA-256 与运行证据。
- 大型二进制不直接塞进 Git；若考虑 Git LFS 或 Release，必须逐项审核许可、存储成本、版本策略并获得用户同意。

## 7. 五档 Benchmark 的数据交付要求

| 规模层级 | 首批目标 | 最低数据包内容 | 数据准备出口 |
|---|---|---|---|
| **Smoke** | ETH3D `delivery_area` 固定 4–6 图子集；自制小型点云/网格/Manifest Fixture | 固定图像名清单、对应相机参数/位姿、subset 哈希；小型自制 PLY/GLB 测试件 | 离线可重复跑完数据解析、预检、Manifest、Loader、Viewer 基本加载 |
| **Small** | ETH3D `delivery_area` 44 图；G-001 作为单独的视频序列资产 | 完整最小归档、标定、位姿、scan_eval、来源和许可 | 真实数据预检通过，R-001 历史实验可由统一 Resolver 找到并复核 |
| **Medium** | ETH3D `office` + `courtyard` Dev；`facade` 单独作为后续 held-out | 每场景独立归档、标定/位姿/scan_eval、split 与配置 | 两个 Dev 场景分别完成预检、重建、官方 fused 点云评价和报告；facade 只在流程冻结后评一次 |
| **Long Sequence** | G-001 361 帧；AIST++ 1–2 个序列；KITTI-360 一个短序列（按权利门槛逐项选择） | 帧/序列清单、时间戳、相机/传感器标定、标注/参考、连续块 split 与间隔 | 测试帧/序列无泄漏，时序指标/视觉验收与单帧几何指标分开 |
| **Large-scale** | ETH3D 更多训练场景；AIST++ 更多受试者；KITTI-360 更长序列/多传感器 | 批次清单、资源配额、分块 Manifest、缓存策略、批量日志 | 能检查批次完整性、断点续传/失败恢复、逐场景/序列指标与资源曲线 |

说明：Long Sequence 的用户提供 G-001 源素材有上传讨论授权，但权利未独立核实；不能据此推定可扩散、商用或用于其他服务。AIST++ 标注、视频和 SMPL 许可分别核验；KITTI-360 申请与许可完成前不下载。

## 8. 当前已知数据状态（初始快照）

- `DS-ETH3D/delivery_area`：本地已获取；现有两个归档 SHA-256 和字节数已在 `DATASET-REGISTRY.json` 记录；预检与 R-001 实验有报告。已有路径 `D:\\KynorbitData\\ETH3D\\`；Resolver 要通过配置接入，不重复下载。
- `DS-ETH3D/office`、`courtyard`、`facade`：仅有官方 HTTPS URL、2026-12-17 HTTP HEAD 预期字节数；尚无已下载归档或 SHA-256；不得标成已获取。
- `DS-AISTPP`、`DS-KITTI360`：未下载；许可待审。
- `DS-MGTV-CAT-VIDEO`：视频与参考图已获取并上传到仓库供专家讨论；上游权利未独立核实，不扩大用途。
- `DS-C001-PROCEDURAL-TASKS`：任务集未创建，不得注册成已存在数据集。

## 9. 安全与禁止事项

- 不将原始数据、受限数据、个人/敏感数据、模型权重、缓存或密钥提交 Git。
- 不因为下载 URL 可访问就认定可以商用、再分发或公开。
- 不自动访问需要注册、登录、签署或接受额外条款的数据源。
- 不把本地首次固定 checksum 说成官方 checksum。
- 不把 Archive Test PASS 说成 Dataset Preflight PASS。
- 不把数据下载完成说成 Benchmark 实验完成。
- 不把 CI Fixture PASS 说成真实数据集验证完成。
