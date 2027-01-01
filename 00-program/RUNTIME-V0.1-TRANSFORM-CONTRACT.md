# Runtime v0.1 — Transform 契约与 Golden 测试规格

- **状态：** 历史设计交付（RT-002 / PR [#23](https://github.com/Vin535LFJ/Kynorbit/pull/23)）；其数学与坐标约定已由后续 RT-004 生产 Schema、Python/TypeScript Validator 和 golden fixtures 落地并合并到 `master`。本文件保留设计推导与测试规格原貌，当前实现状态以 [Runtime Scene Schema](../schemas/runtime-scene-v0.1.schema.json)、[生产契约说明](RT-004-PRODUCTION-CONTRACT.md) 与 CI 为准。
- **日期：** 2026-12-21
- **任务：** PD-009 / RT-002；实现归属 RT-007
- **关联：** [RUNTIME-V0.1-SCENE-GRAPH-DESIGN.md](RUNTIME-V0.1-SCENE-GRAPH-DESIGN.md)、ADR-0012 §7（ACCEPTED）、ADR-0015（ACCEPTED 2026-12-21）
- **机器可读 golden：** [schemas/fixtures/golden/runtime-transform.golden.json](../schemas/fixtures/golden/runtime-transform.golden.json)
- **测试：** `kynorbit-lab/tests/test_runtime_scene_design.py`（设计期；非生产契约测试）

> 本文定义 Runtime Scene Document 的数学约定，目的是消除“蓝图说 XYZW/column-major、ADR-0012 fixtures 用 wxyz/row_major、Three.js 用 XYZW”之间的歧义。ADR-0015 已于 2026-12-21 获项目负责人批准（ACCEPTED），正式确认右手系、Y-up、米制目标、Column Vector、`L=T×R×S`、`W_child=W_parent×L_child`、JSON 矩阵 Row-major、四元数 wxyz；具体生产 Schema 字段与 Validator 已由 RT-004 落地。

## 1. 约定总表（v0.1 固定）

| 项 | 值 | 说明 |
|---|---|---|
| 坐标系手性 | `right_handed` | 与 ADR-0012、glTF 2.0、Three.js 一致 |
| 向量约定 | `column_vector` | 点/向量是列向量，矩阵左乘：`p' = M * p` |
| 矩阵序列化 | `row_major` | 4×4 行优先嵌套数组或 16 元素展平；平移在最后一列 `m[0][3], m[1][3], m[2][3]` |
| 四元数顺序 | `wxyz` | `[w, x, y, z]`；与 ADR-0012 golden/fixtures 一致；glTF/Three.js 内部 `xyzw` 在边界转换 |
| 组合顺序 | `TRS` | `L = T(t) * R(q) * S(s)`，即先缩放、再旋转、再平移 |
| up-axis | 规范目标 `+Y`；`coordinate_system.up_axis` 显式声明实际轴（`+Y` / `+Z`） | 不隐式换轴；非 +Y 来源必须由显式 Asset Coordinate Adapter 转换并保留来源状态，不得伪装为规范坐标系 |
| 单位 | 规范目标 `m`；`coordinate_system.unit` 显式声明实际单位（`m` / `cm` / `mm` / `arbitrary`） | 不隐式换算；非米制来源必须显式换算并保留 `scale_status`（`UNKNOWN`/`ARBITRARY` 不得伪装为 `METRIC_VERIFIED`） |
| 缩放分量 | 有限且 `> 0` | 拒绝 0/负缩放；v0.1 不支持镜像/负缩放 |
| 旋转四元数 | 单位四元数，`abs(‖q‖ - 1) <= 1e-6` | 加载校验；编辑后归一化；`q` 与 `-q` 等价 |
| 平移分量 | 有限数（场景单位） | 相对父坐标系；根对象相对场景世界坐标系 |

## 2. 数学定义

对象局部变换为 TRS：

```text
L = T(t) · R(q) · S(s)

p_parent = t + R(q) · (s ⊙ p_local)
```

其中 `s ⊙ p_local` 为逐分量缩放，`R(q)` 由 wxyz 四元数得到（与 ADR-0012 `quaternion_to_matrix` 相同）：

```text
R = [ 1-2(y²+z²)   2(xy - zw)     2(xz + yw)   ]
    [ 2(xy + zw)   1-2(x²+z²)     2(yz - xw)   ]
    [ 2(xz - yw)   2(yz + xw)     1-2(x²+y²)   ]
```

4×4 矩阵（row-major 嵌套）：

```text
L = [ R00*sx  R01*sy  R02*sz  tx ]
    [ R10*sx  R11*sy  R12*sz  ty ]
    [ R20*sx  R21*sy  R22*sz  tz ]
    [   0       0       0       1 ]
```

展平为 16 元素 row-major 数组时顺序为 `m00, m01, m02, m03, m10, ..., m33`。

### 2.1 父子组合

```text
W_root   = L_root
W_child  = W_parent · L_child
q_world  = q_parent ⊗ q_child          (Hamilton 乘积，wxyz)
p_world  = W_root_chain · p_local
```

世界变换是派生值，不持久化。逆变换（刚体，或可逆仿射）用于 local/world 转换；刚体逆矩阵使用转置旋转 + `-Rᵀ t`。

## 3. 四元数规则

- **顺序：** 持久化与所有 API 使用 `[w, x, y, z]`。
- **单位性：** 加载时 `‖q‖` 必须在 `1 ± 1e-6` 内，否则 `RT_QUATERNION_NOT_UNIT`；零四元数同样拒绝。
- **符号：** `q` 与 `-q` 表示同一旋转；保存时保留作者符号，不做静默翻转；比较旋转时比较矩阵。
- **归一化：** 任何旋转编辑/组合后归一化到单位长度；不把非单位四元数写入文档。
- **组合顺序：** 父旋转左乘子旋转：`q_world = q_parent ⊗ q_child`；不同顺序结果不同（见 golden `parent_child_compose`）。
- **Euler 边界：** UI 若用 Euler 输入，只在输入/显示边界转换；内部与持久化始终用四元数，避免万向锁与多次往返漂移。
- **glTF 边界：** glTF/Three.js `Quaternion` 为 `(x, y, z, w)`；转换 `wxyz = [xyzw[3], xyzw[0], xyzw[1], xyzw[2]]`；反向同理。该转换只发生在资产导入/导出/渲染边界，不改变文档约定。

## 4. Local / World 编辑语义

### 4.1 Local 模式（默认）

- Move：`t' = t + delta_local`（平移分量在父坐标系中表达；若 delta 以对象局部轴给出，需先乘 `R(q)`）
- Rotate：`q' = normalize(q ⊗ q_delta)`（local 轴旋转右乘当前局部旋转；`q_delta` 以对象局部轴表达。绕父/世界轴旋转才是左乘 `q_delta ⊗ q`）
- Scale：`s' = s ⊙ s_delta`（逐分量，保持 `> 0`）
- 仅修改该对象的 `local_transform`；不触碰父/子/其他实例/源 Asset。

### 4.2 World 模式

1. 由父链计算 `W_parent` 与当前 `W = W_parent · L`。
2. 构造世界空间增量 `D`（平移/旋转/缩放）。
3. 期望世界变换 `W' = D · W`（绕对象自身枢轴旋转时 `D = T(p) · R · T(-p)`）。
4. 回写局部：`L' = inverse(W_parent) · W'`。
5. 将 `L'` 分解为 TRS：平移取最后一列；缩放取三个列向量长度；旋转由归一化列构造；检查重构误差与行列式符号。
6. 若父链含非均匀缩放且子对象带旋转，`L'` 可能含剪切（shear），无法用 TRS 无损表示：返回 `TRANSFORM_NON_DECOMPOSABLE`，不静默丢弃/近似；UI 提示改用 local 模式或先消除非均匀缩放。
7. 分解容差：重构矩阵元素误差 `<= 1e-6`（RT-007 可收紧/记录）。

### 4.3 删除父节点时的变换保持

删除对象 `P`（父为 `G`，`G = null` 表示世界，`W_G = I`）时，对每个直接子节点 `C`：

```text
L_C' = inverse(W_G) · W_C = inverse(W_G) · W_P · L_C = L_P · L_C
```

- 若 `P` 是根（`G = null`）：`W_G = I`，`L_C' = W_C = L_P · L_C`，子节点成为根并保持世界变换不变（仅当 `L_P` 为单位变换时才等于 `L_C`）。
- 若 `P` 有父节点：子节点挂到 `G`，新局部变换为 `L_P · L_C`（必须用矩阵重新计算/校验，不能简单沿用 `L_C`）。
- 实现时统一用矩阵验证 `W_C' == W_C`，防止父链状态过期。删除 `P` 不级联删除子树；`P` 的 ID 不再重用。

## 5. 浮点误差与稳定性规则

1. 持久化只存 local TRS；不存 world/缓存矩阵；每次加载由父链重算。
2. 使用 IEEE 754 binary64；不使用 float32 存储；JSON 数字保留 double 精度。
3. 比较矩阵/点使用绝对容差 `1e-9`（golden）；四元数单位容差 `1e-6`；JSON 往返后数值应完全一致（double 文本往返）。
4. 组合顺序固定，禁止在同一实现中混用行/列向量公式；矩阵乘法顺序 `W_parent · L` 不得交换。
5. 所有输入先做有限数检查（拒绝 NaN/Infinity）；缩放必须 `> 0`。
6. 每次编辑后归一化四元数；避免通过 Euler 反复转换。
7. 世界坐标拾取/拖拽使用 double 计算，仅渲染上传 GPU 时用 float32；不回写 float32 结果到文档。
8. RT-007 必须包含：golden 用例 + 随机 TRS 矩阵→TRS→矩阵往返属性测试（可分解情形）+ 深层父子链误差检查。

## 6. 单位、尺度与 Up-Axis

- **规范目标与显式适配（ADR-0015 ACCEPTED）：** Runtime 规范目标为右手系、Y-up、米制；本设计用 `coordinate_system` 显式声明实际轴/单位，非规范来源必须由显式 Asset Coordinate Adapter 转换并保留真实 `scale_status`，不得隐式换轴或隐式缩放；具体生产 Schema 字段（是否固定规范帧/是否允许声明式来源帧）由 RT-004 审查确定。
- **不隐式换算：** 文档内所有平移/缩放数值使用 `coordinate_system.unit` 声明的场景单位；不在导入时自动乘 0.01/0.001 或换轴。
- **`scale_status`：**
  - `METRIC_VERIFIED`：有独立证据确认场景单位对应真实米制；仅当 `unit` 为 `m/cm/mm` 时允许。
  - `ARBITRARY`：任意场景单位（如 G-001 相机高度=1.0）；仅当 `unit = arbitrary` 时允许；必须保留真实状态，不得伪装米制。
  - `UNKNOWN`：单位已声明但尺度未独立验证；任何 `unit` 均可使用（推荐默认值）；不得显示为已验证米制。
  - 冲突返回 `RT_SCALE_STATUS_UNIT_CONFLICT`。
- **glTF 边界：** glTF 规范为右手系、+Y up、米；若 Scene Manifest 声明 `+Z` 或 `arbitrary`，适配器/渲染器必须显式记录并处理（例如仅渲染层做展示性基变换时必须在能力/证据中标注），不得写回文档伪装成源数据已转换；不得根据文件扩展名做未经验证的隐式转换。
- **+Z up：** 变换公式不变；`up_axis_z_no_implicit_swap` golden 断言绕 Z 旋转仍按右手系公式计算，不因 up-axis 改变矩阵；文档若声明 +Z 必须由显式适配层处理，不能假装是 +Y。

## 7. 拒绝的替代方案

| 方案 | 拒绝理由 |
|---|---|
| 持久化 4×4 矩阵作为唯一变换 | 旋转/缩放耦合、编辑后累积漂移、父子更新需重算全部；TRS 更易校验与回写 |
| 同时持久化 local 与 world | 两份真值会漂移；world 可派生 |
| 使用 Euler 角持久化 | 万向锁、顺序依赖、往返误差 |
| 隐式假定 XYZW 或 column-major（不声明） | 与 ADR-0012 fixtures 冲突，跨语言易错；本契约显式固定并 golden 锁定 |
| 允许负/零缩放 | 翻转绕序/手性、破坏法线/拾取；v0.1 不支持 |
| 自动转换单位/up-axis | 会把 arbitrary 当米制或掩盖坐标错误；必须在边界显式声明 |

## 8. 与现有 v1 坐标 Golden 的关系

- ADR-0012 的 `schemas/fixtures/golden/coordinate-conversions.golden.json` 继续有效，覆盖相机位姿方向 `T_cw/T_wc`、单位换算、像素中心、针孔投影与 wxyz/xyzw 旋转示例。
- 本文 golden 专注 **Runtime 对象实例 TRS、父子组合、逆变换、world 编辑回写、glTF 边界转换、显式坐标适配（不隐式换轴）**；两者共享同一四元数→矩阵公式（`contracts.quaternion_to_matrix`）。
- 相机/像素中心约定属于 Scene Manifest v1 与相机契约，不混入 Runtime 对象变换。

## 9. Golden 测试规格

**文件：** `schemas/fixtures/golden/runtime-transform.golden.json`
**容差：** 矩阵/向量 `1e-9`，四元数 `1e-9`（比较用），单位范数 `1e-6`。
**执行：** `python -m unittest kynorbit-lab/tests/test_runtime_scene_design.py -v`（设计期参考实现；RT-007 在 TypeScript 实现同一批断言）。

### 9.1 TRS → 点 / 矩阵

| 用例 | t | q (wxyz) | s | p_local | 期望 p_parent | 期望 L (row-major 4×4) |
|---|---|---|---|---|---|---|
| `identity` | [0,0,0] | [1,0,0,0] | [1,1,1] | [1,2,3] | [1,2,3] | 单位矩阵 |
| `scale_rotate_translate` | [1,2,3] | [√½,0,√½,0]（绕 Y 90°） | [2,1,0.5] | [1,0,0] | [1,2,1] | `[[0,0,0.5,1],[0,1,0,2],[-2,0,0,3],[0,0,0,1]]` |

### 9.2 父子组合

| 用例 | 父 TRS | 子 TRS | p_child_local | 期望 world 点 / 矩阵 |
|---|---|---|---|---|
| `parent_child_compose` | t=[10,0,0], q=绕 Y 90°, s=1 | t=[0,2,0], q=绕 Z 90°, s=1 | [1,0,0] | [10,3,0]；W=`[[0,0,1,10],[1,0,0,2],[0,1,0,0],[0,0,0,1]]`；q_world=[0.5,0.5,0.5,0.5] |
| `nonuniform_scale_child_rotation` | t=0, q=identity, s=[2,1,1] | t=[1,0,0], q=绕 Z 90°, s=1 | [1,0,0] | [2,1,0]；W=`[[0,-2,0,2],[1,0,0,0],[0,0,1,0],[0,0,0,1]]` |
| `three_level_translation_chain` | root t=[1,0,0] → middle t=[0,2,0] → leaf t=[0,0,3] | — | [0,0,0] | [1,2,3] |

### 9.3 逆变换与 World 编辑

| 用例 | 输入 | 期望 |
|---|---|---|
| `rigid_inverse_roundtrip` | t=[1,2,3], q=绕 Y 90°, p_local=[1,0,0] | p_world=[1,2,2]；L⁻¹=`[[0,0,-1,3],[0,1,0,-2],[1,0,0,-1],[0,0,0,1]]`；逆变换回 [1,0,0] |
| `world_translate_under_rotated_parent` | 父 q=绕 Y 90°；子 local t=[1,0,0]；世界平移 Δ=[0,0,-1] | 子世界原点 [0,0,-1] → [0,0,-2]；新 local t=[2,0,0]；L'=`[[1,0,0,2],[0,1,0,0],[0,0,1,0],[0,0,0,1]]` |

### 9.4 四元数与边界转换

| 用例 | 输入 | 期望 |
|---|---|---|
| `sign_equivalence_q_and_minus_q` | q=[√½,0,√½,0] 与 -q | 旋转矩阵均为 `[[0,0,1],[0,1,0],[-1,0,0]]` |
| `gltf_xyzw_to_kynorbit_wxyz` | glTF xyzw=[0,0,√½,√½] | wxyz=[√½,0,0,√½]；点 [1,0,0]→[0,1,0] |
| `up_axis_z_no_implicit_swap` | up=+Z, q=[√½,0,0,√½]（绕 Z 90°） | 点 [1,0,0]→[0,1,0]；矩阵 `[[0,-1,0],[1,0,0],[0,0,1]]` |

### 9.5 RT-007 实现时必须新增的测试

1. 同一批 golden 在 TypeScript 实现中逐项断言（容差一致）。
2. 随机可分解 TRS 的矩阵→TRS→矩阵往返（≥1000 组，误差 <= 1e-9）。
3. 深层父子链（≥5 层）组合与逆变换误差检查。
4. world 模式旋转/缩放绕对象枢轴（`D = T(p) R T(-p)`）。
5. 非均匀缩放链下 world 编辑触发 `TRANSFORM_NON_DECOMPOSABLE` 的负向测试。
6. 非法输入：NaN/Infinity、0/负缩放、非单位四元数、长度错误全部拒绝。
7. 删除父节点后子节点世界变换保持（矩阵对比）。
8. 保存/重载后 TRS 逐位（double 文本）往返一致。
