# 新专业仓库初始化规范

新建专业仓库时至少复制以下文件/结构：

```text
<repo>/
├── README.md
├── START_HERE.md
├── AGENTS.md
├── PROJECT_STATUS.json
├── LICENSE-DECISION.md
├── .gitignore
├── docs/
│   ├── ARCHITECTURE.md
│   ├── ROADMAP.md
│   └── ACCEPTANCE.md
├── src/                 # 按项目语言和工具链决定
├── tests/
├── examples/
├── configs/
├── scripts/
└── reports/
```

规则：
- `PROJECT_STATUS.json` 从 `templates/PROJECT_STATUS.template.json` 复制，并填入真实值。
- 未决定许可证前，不要随意选 MIT/Apache/GPL；先建立 `LICENSE-DECISION.md` 并明确当前状态。
- 依赖必须锁版本；GPU/驱动/模型版本进入环境说明。
- 大型数据、模型权重和生成缓存不进入 Git。
- 第一提交必须能执行最小验证脚本。
- 创建远端后更新总控注册表，提交仓库 URL、默认分支和初始化 Commit。
