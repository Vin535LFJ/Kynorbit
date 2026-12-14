# 项目状态契约

每个独立仓库在根目录提供 `PROJECT_STATUS.json`。总控注册表通过项目 ID 和仓库路径映射到它。

## 状态机

- `PLANNED`：只完成规划。
- `INITIALIZED`：仓库与基础结构已创建。
- `IMPLEMENTED`：功能代码存在，未声明运行通过。
- `STATIC_VERIFIED`：静态检查通过。
- `RUNTIME_VERIFIED`：在记录的环境中真实运行通过。
- `VISUAL_VERIFIED`：有真实渲染输出并经过视觉检查。
- `ACCEPTED`：通过预先定义的项目验收门槛。
- `BLOCKED`：存在明确阻塞。
- `REJECTED`：当前方案未通过验收。
- `ARCHIVED`：不再活动，但保留历史。

状态不是只能单向推进；新改动可能使之前的验证失效。必须记录每个验证对应的 Commit SHA。

## 验证记录最小字段

`check_id`、`commit`、`environment`、`command`、`result`、`started_at`、`finished_at`、`evidence`、`notes`。

没有证据路径的 `VISUAL_VERIFIED` 不合法；没有环境与命令记录的 `RUNTIME_VERIFIED` 不充分。
