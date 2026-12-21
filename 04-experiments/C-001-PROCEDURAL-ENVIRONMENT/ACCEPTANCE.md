# C-001 验收标准

## 启动前置条件

- [x] 已建立并冻结 C-001 Procedural Task Suite：5 个任务（T01–T05）的任务规格、自动检查与通过条件、视觉 rubric、任务集版本与文件哈希齐备（2026-12-17，`TASK-SUITE/TASK-SUITE-MANIFEST.json`，v0.1）。
- [ ] 首轮仅选择 2–3 个 Pilot 任务，验证自动检查与人工 rubric 后再扩展。（PARTIAL：T01/T04/T05 已生成并通过自动断言；人工 rubric 2026-12-18 由用户给出 **REJECTED**：三任务均为 instruction_following=2、visual_quality=2、editability=0、reproducibility=1，后两项低于 ≥2 门槛；需返工后重新评审，见 `TASK-SUITE/README.md` 与 `09-dashboard/HUMAN-ACCEPTANCE.json#C-001-PILOT-RUBRIC`。）
- [ ] 在任务集规格确定并进入正式实验准备阶段前，不创建 `DS-C001-PROCEDURAL-TASKS` 的 Dataset Registry 条目；未完成上述前置条件不启动 C-001 正式实验。

## 场景与流程验收

- [ ] 自然语言 brief 转为明确的场景规格和验收清单。
- [ ] 场景由程序生成，不依赖预制 3D 城市/建筑资产的验收变体可运行。
- [ ] 真实浏览器/引擎 GPU 渲染成功，保存真实截图；不接受离线概念图代替。
- [ ] 相机可旋转/漫游，关键对象可单独控制或替换。
- [ ] 参数与随机种子可复现；相同输入生成相同结构（声明非确定性时另说明）。
- [ ] 材质、光照、比例、重复规律和环境细节通过人工视觉检查。
- [ ] 记录 FPS、场景复杂度、纹理尺寸、显存/内存、首次加载时间。
- [ ] AI 的修改记录和每轮结果可追溯。

视觉评分采用预先定义的维度表，不能用代码行数、构件数量或静态检查代替视觉验收。
