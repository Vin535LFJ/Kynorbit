# Kynorbit Lab — P1 工作区验收记录

## 已完成

- [x] 自包含项目目录 kynorbit-lab/ 在总控仓库中建立。
- [x] README、START_HERE、AGENTS、PROJECT_STATUS、pyproject.toml 已建立。
- [x] Python 包 src/kynorbit_lab 已建立。
- [x] 环境盘点脚本已建立。
- [x] ETH3D 下载器具备许可确认、Git 路径保护、SHA-256 和 manifest。
- [x] R-001 数据 preflight 脚本与合成数据测试已建立。
- [x] 独立实验配置和运行说明已建立。
- [x] 根仓库 CI 编译 Lab 并运行 offline tests。
- [x] 未来可将此目录内容复制到独立仓库根目录；其中不嵌套父仓库 .git。

## 验证证据

- Initial directory merge CI: https://github.com/Vin535LFJ/Kynorbit/actions/runs/49483027867
- R-001 preflight synthetic tests CI: https://github.com/Vin535LFJ/Kynorbit/actions/runs/49484872709
- Master status sync CI: https://github.com/Vin535LFJ/Kynorbit/actions/runs/49485078158

## 尚未完成

- 用户本机环境盘点未运行。
- ETH3D 数据未下载，真实数据 preflight 未运行。
- COLMAP、几何比较、GPU 重建和视觉验收未运行。
- 独立 kynorbit-lab 远端由用户稍后创建并推送，不是当前阻塞项。

## 结论

P1_DIRECTORY_ACCEPTED。P2 以真实数据运行证据继续推进。
