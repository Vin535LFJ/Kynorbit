# PR #16 当前 HEAD 定向审查记录 v0.1

- **状态：VERIFIED FINDINGS / ACTION REQUIRED**
- **审查日期：2026-12-21**
- **PR：** [#16 execution(v0.3)](https://github.com/Vin535LFJ/Kynorbit/pull/16)
- **审查 HEAD：** `95e6f5b19dbb7f650f07324901566b00cf4a1cdd`
- **范围：** 只复核 PR #16 既有三个代码审查 finding；不是完整安全审计或全仓库代码审查。

## 结果摘要

| Finding | 文件 | 当前 HEAD 结果 | 风险 | 建议 |
|---|---|---|---|---|
| R3GS-LEAK-001 | `kynorbit-lab/scripts/run_r003_3dgs.py` | **仍存在** | held-out camera centers 被用于训练归一化中心/半径；训练初始化过滤范围因此受 held-out 元数据影响 | 归一化、过滤边界只由 train/dev-train 视图推导；held-out 仅用于最终评价 |
| DATA-INTEGRITY-001 | `kynorbit-lab/src/kynorbit_lab/datasets.py` | **仍存在** | Manifest 声明 integrity report URI，但文件缺失时跳过验证并返回 extracted path | 声明了报告但报告缺失、不可解析或校验失败时必须 fail-closed |
| C001-NORMAL-001 | `kynorbit-lab/scripts/c001_task_suite.py` | **仍存在** | unit box 的 z=-1 面 normal 为 +Z，z=+1 面 normal 为 -Z | 修正 normal 与 winding，并增加几何/GLB 回归测试 |

## 逐项复核证据

### 1. R3GS-LEAK-001 — held-out metadata leakage

当前代码在 `run_r003_3dgs.py` 中：

```python
centers = np.stack([all_images[name]["center"] for name in train_names + val_names + held_names])
center = centers.mean(axis=0)
radius = float(np.linalg.norm(centers - center, axis=1).max())
```

后续对 train、validation 和 held-out 图像都使用同一归一化变换。由此 held-out camera centers 影响训练使用的场景归一化参数。修复原则：训练归一化统计量和初始化点过滤边界只由训练组计算；held-out 相机位姿只能进入最终 evaluation 路径。Validation 是否可参与归一化需在协议中明确，默认采用 train-only，避免不同 split 语义混杂。

建议测试：
- 改变 held-out camera pose，不应改变训练归一化参数和训练初始化点集合。
- 删除/替换 held-out 图像不能改变训练阶段的输入集合。
- 训练阶段日志/manifest 明确记录 normalization source split。

### 2. DATA-INTEGRITY-001 — missing declared integrity report fails open

当前 Resolver 逻辑：

```python
if report_uri:
    report_path = self.project_root / report_uri
    if report_path.is_file():
        integrity = json.loads(report_path.read_text(encoding="utf-8"))
        errors = contracts.validate_integrity_tree(extracted, integrity, allow_extra=True)
        if errors:
            raise DatasetIntegrityError(...)
return extracted
```

当 `report_uri` 非空但文件不存在时，代码不会报错，仍返回 extracted path。该行为允许依赖过期 preflight 状态绕过完整性复核。

修复原则：
- 未声明 integrity report：仅在该 subset 的契约明确允许时按兼容策略处理。
- 已声明 integrity report：文件必须存在、可解析、Schema 有效、tree hash 校验通过。
- 报告缺失、损坏、URI 越界、校验失败均拒绝解析。
- 不允许自动降级为“跳过完整性校验”。

建议测试：
- report URI 指向缺失文件 → DatasetIntegrityError。
- report JSON 无法解析/Schema 无效 → DatasetIntegrityError。
- 报告存在但文件 hash 不符 → DatasetIntegrityError。
- 合法报告和合法数据树 → 正常解析。

### 3. C001-NORMAL-001 — unit-box Z-face normals

当前 `_unit_box()` 中：
- 第一面顶点均位于 z=-1，但 normal 为 (0, 0, +1)。
- 第二面顶点均位于 z=+1，但 normal 为 (0, 0, -1)。

这与表面外法线方向相反，可能导致 GLB 光照结果错误。修复时同时检查三角形 winding 与 normal 一致，不能只改 normal 常量而留下反向 winding。

建议测试：
- 每个面三角形叉积方向与声明 normal 点积为正。
- 六个面法线方向分别与预期 ±X/±Y/±Z 一致。
- GLB 导出后读取 POSITION/NORMAL/indices，检查仍一致。

## 处理建议

1. 将三个 finding 保持为 PR #16 未解决项，直到代码与测试证据确认修复。
2. 不要因为 PR 描述中存在其他已完成的审查记录，就推断这些 finding 已修复。
3. 修复应提交在 PR #16 的执行分支，并由自动化测试验证；本架构提案分支不直接改写其代码。
4. 修复后重新触发 review，并检查 review thread 是否被明确解决。
5. 在所有 finding 关闭前，PR #16 不应转 Ready 或合并。

## 复核限制

本记录只读取上述三个文件在指定 HEAD 的代码片段和 PR #16 review threads。没有在本轮执行 Python 单测、GPU 实验或本地 GLB 浏览器验证；因此“仍存在”指代码路径仍呈现 finding 所描述的行为，修复后的运行时效果尚未测试。
