# P0 — 总控仓库验收记录

## 验收范围

P0 验收总控仓库身份、入口、项目注册表、实验/数据集注册表、状态一致性、自动验证流程，以及子项目与总控边界。

## 验收项

- [x] 总控仓库为 Vin535LFJ/Kynorbit，默认分支 master。
- [x] START_HERE.md 是首要入口；AGENTS.md 定义 AI 操作约束。
- [x] 机器可读项目注册表和总控状态存在。
- [x] 机器可读实验注册表和数据集注册表存在。
- [x] 生成式 dashboard 与注册表有 CI 一致性检查。
- [x] GitHub Actions 验证必需文件、JSON 注册表引用、Markdown 本地链接、Lab Python、JSON/TOML 和安全测试。
- [x] Lab 作为自包含目录存在；未虚构独立远端 URL。
- [x] 原始数据、模型权重和输出不进入总控仓库。
- [x] ETH3D、AIST++、KITTI-360 的许可状态独立登记。
- [x] kynorbit-recon 拆分门槛绑定实际 R-001 证据。

## 最新基线

- Verified commit: 0bbd13790b764ef83b3bb3069a1ee2198e85b55f
- GitHub Actions run: 49485078158 — PASS
- CI URL: https://github.com/Vin535LFJ/Kynorbit/actions/runs/49485078158

## 限制

P0 通过表示总控结构与远端自动化验收通过，不代表 P2 数据已经下载或重建，也不代表已检查用户本机工作树。用户已声明本机以远端为准；assistant 只核验 GitHub 远端。

## 结论

P0_ACCEPTED_REMOTE_BASELINE。后续总控变更仍必须通过 GitHub Actions。
