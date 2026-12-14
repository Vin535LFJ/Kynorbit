# Kynorbit Lab Agent Rules

1. 每项任务必须引用 project_id 和 experiment_id。
2. 开始前检查分支、工作区、HEAD、Python、GPU 驱动、COLMAP 和输入数据 manifest。
3. 下载数据前核验确切数据包许可；ETH3D 当前实验仅限 CC BY-NC-SA 4.0 非商业研究用途。
4. 原始数据、扫描、视频、模型权重和缓存放在仓库外部，不提交 Git。
5. 每次运行记录命令、退出码、日志、环境、Commit、数据版本和 SHA-256。
6. 几何精度必须与独立参考数据比较；新视角画面必须实际渲染。
7. 静态检查通过不代表 GPU 执行成功；渲染成功也不代表视觉或几何验收通过。
8. 失败结果必须归档，不得通过降低预先登记的阈值来宣称成功。
9. 更新 PROJECT_STATUS.json 和实验报告，并提供可复现命令。
