# 术语表

| 术语 | 含义 | 不应混淆为 |
|---|---|---|
| Modeling | 定义几何/结构 | Rendering |
| Rendering | 将场景和视点转换为像素 | Modeling 或 AI video generation |
| Rasterization | 将图元投影到屏幕并覆盖像素 | Ray tracing |
| Ray tracing | 沿光线路径求交与光传输 | Diffusion |
| Path tracing | 通过随机路径采样估计光传输 | 单纯后期滤镜 |
| PBR | 基于物理的材质/光照模型 | 自动保证照片级真实 |
| SfM | Structure from Motion，从多视角图像估计相机运动与稀疏结构 | LiDAR 扫描 |
| MVS | Multi-View Stereo，多视图稠密几何估计 | 单目深度真值 |
| SLAM | 同步定位与地图构建 | 纯粹的 Mesh 建模 |
| LiDAR | 通过激光测距获得空间观测 | 普通无线电雷达 |
| Point Cloud | 离散三维采样点 | 拓扑完整网格 |
| Mesh | 顶点、边、面构成的表面表示 | 点云或 Gaussian |
| NeRF | 学习空间位置/方向到辐射与密度的连续场 | 网格模型 |
| 3D Gaussian Splatting | 以三维高斯基元表达并渲染场景外观 | 扩散模型或 Mesh |
| SMPL | 参数化人体形状与姿态模型 | 完整真实皮肤/头发扫描 |
| 4D Reconstruction | 同时表达三维空间和时间变化 | 仅指 4D Gaussian |
| Image/Video Generation | 从条件生成图像/视频像素序列 | 自动获得可编辑 3D 工程 |
| Digital Twin | 与真实对象/环境有数据联系的数字表示 | 任意虚构 3D 场景 |
