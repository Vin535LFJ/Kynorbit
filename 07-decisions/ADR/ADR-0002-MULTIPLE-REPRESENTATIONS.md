# ADR-0002：保留多种三维场景表示

- 状态：ACCEPTED
- 日期：2026-12-14

## 决策

不将所有内容强制转换为 Mesh。根据任务保留 Point Cloud、Mesh/CAD、NeRF、3DGS、Rigged Character、Motion 和 Video 等原生表示；跨管线共享轻量元数据和显式转换记录。

## 原因

不同表示在几何、外观、实时性、编辑性和数据保真方面具有不同取舍。强制单一表示会造成信息损失和不必要的复杂度。

## 后果

核心互操作必须先定义对象身份、坐标、单位、时间、相机和 artifact manifest；Core 仍然延后建设。
