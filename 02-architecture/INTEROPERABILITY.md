# 互操作与场景交付约定

## 不先规定万能格式

不同技术管线先保留适合自己的表示。跨项目交流使用小型 manifest，而不是强制转换全部几何。

## Artifact Manifest 建议字段

```json
{
  "artifact_id": "unique-id",
  "representation_type": "mesh | point_cloud | gaussian_splat | nerf | rigged_character | motion | video",
  "uri": "relative-or-versioned-location",
  "coordinate_system": "declared-coordinate-system",
  "units": "meters",
  "producer": {"tool": "name", "version": "version", "commit": "sha"},
  "source_dataset_ids": [],
  "source_asset_ids": [],
  "config_sha256": "sha256-or-null",
  "license_status": "verified | research_only | pending | restricted",
  "quality_report": "path-or-uri"
}
```

## 转换需显式声明

每次转换必须记录：源表示、目标表示、转换器及版本、参数、可能的信息损失、验证指标和输出哈希。不同表示之间的转换不保证可逆。
