# Kynorbit Lab Agent Rules

1. 每项任务必须引用 `project_id=KYN-LAB` 和 `experiment_id`。
2. 开始前读取 `PROJECT_STATUS.json`、实验配置、数据 manifest 和本目录规则。
3. 若 Agent 实际具备本地仓库访问权，检查分支、工作树和 HEAD；若只能访问 GitHub 远端，必须明确说明，不能声称检查过用户本机。
4. 下载数据前核验精确数据包的许可证与使用范围。ETH3D 当前实验只允许在确认符合 CC BY-NC-SA 4.0 非商业条件后启动。
5. 原始数据、扫描、视频、模型权重和缓存默认放在仓库外部，不提交 Git。例外：用户明确授权公开用于专家讨论的实验资料按 `04-experiments/R-001-ETH3D/artifacts/README.md` 的约定提交（单文件 <100 MB 进 Git，>100 MB 作为 GitHub Release 附件），并附许可与署名说明。
6. 每次运行记录命令、退出码、日志、环境、Commit、数据版本和 SHA-256。
7. 几何精度必须与独立参考数据比较；新视角质量必须检查实际渲染输出。
8. 静态检查通过不代表 GPU 执行成功；渲染成功也不代表视觉或几何验收通过。
9. 失败结果必须归档，不得通过降低预先登记的阈值来宣称成功。
10. 更新 `PROJECT_STATUS.json` 和实验报告，并提供可复现命令。
