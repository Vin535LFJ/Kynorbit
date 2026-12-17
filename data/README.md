# Kynorbit 本地数据目录

本目录用于保存项目本机的数据集归档、解压内容、缓存和本地运行资产。真实数据通常不提交 Git；数据源、版本、许可、完整性 Manifest 和加载逻辑保存在仓库的 `05-datasets/` 与代码中。

## 目录结构

```text
data/
  datasets/
    <dataset-id>/
      <version>/
        archives/
        extracted/
        manifests/
  cache/
  runs/
```

## 加载规则

- 默认根目录：本项目的 `data/`。
- 可通过环境变量 `KYNORBIT_DATA_ROOT` 使用其他位置。
- 当前 R-001 已有数据位于 `D:\\KynorbitData\\ETH3D\\`；不要为此重复下载。未来 Dataset Resolver 接入时，应把这个现有目录注册为一个可用数据根。
- 不要从任意绝对路径直接加载。实验代码通过 Dataset ID / subset / version 解析数据。
- 真实数据必须通过 SHA-256、归档测试、文件清单与语义预检；详细规范见 `05-datasets/DATASET-DELIVERY-AND-INTEGRITY.md`。
- 大型数据缺失时只提示显式 fetch，不在普通导入或 CI 中自动联网下载。
- 不要手动修改 Registry 中的校验值来绕过验证。

## Git 规则

该目录下的数据文件、缓存和运行数据默认被 Git 忽略。只跟踪本 README；小型、自制或许可明确的 Fixtures 放在 `tests/fixtures/datasets/`，不放在这里。
