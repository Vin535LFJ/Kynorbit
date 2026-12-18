# Benchmark Coverage Matrix（自动生成）

- **生成器**：`scripts/generate_benchmark_coverage.py`（请勿手工编辑）
- **生成时间**：2026-12-19T00:04:11+08:00
- **状态来源**：subset manifest、Integrity Manifest、许可门禁、Dataset Registry、Experiment Registry
- **状态统计**：`{"NOT_PLANNED": 0, "PLANNED": 0, "SOURCE_LINKED": 1, "ACQUIRED": 0, "VERIFIED": 0, "PREFLIGHTED": 1, "EVALUATED": 4, "ACCEPTED": 0, "BLOCKED_LICENSE": 1, "WAITING_USER": 0}`

## 档位 × 数据集

| 档位 | Dataset / Subset | 角色 | 状态 | 许可决定 | 指标 | 证据 | 说明 |
|---|---|---|---|---|---|---|---|
| SMOKE | DS-ETH3D / delivery_area-smoke-4to6 | SMOKE | `PREFLIGHTED` | ALLOWED_RESEARCH_ONLY | schema_and_hash_checks_passed, mesh_load_checks_passed | 05-datasets/LICENSE-GATES.json#DS-ETH3D<br>05-datasets/manifests/DS-ETH3D/delivery_area-smoke-4to6.manifest.json<br>05-datasets/reports/DS-ETH3D/delivery_area-smoke-4to6.integrity.json | derived subset preflighted; parent experiment results do not transfer |
| SMALL | DS-ETH3D / delivery_area | HISTORICAL_DEV_BASELINE | `EVALUATED` | ALLOWED_RESEARCH_ONLY | accuracy, completeness, f1, boundary_edge_ratio, connected_components | 05-datasets/LICENSE-GATES.json#DS-ETH3D<br>05-datasets/manifests/DS-ETH3D/delivery_area.manifest.json<br>05-datasets/reports/DS-ETH3D/delivery_area.integrity.json<br>04-experiments/EXPERIMENT-REGISTRY.json#R-001<br>04-experiments/EXPERIMENT-REGISTRY.json#R-003 | experiment evaluated on this dataset |
| MEDIUM | DS-ETH3D / office | DEV | `EVALUATED` | ALLOWED_RESEARCH_ONLY | accuracy, completeness, f1, boundary_edge_ratio | 05-datasets/LICENSE-GATES.json#DS-ETH3D<br>05-datasets/manifests/DS-ETH3D/office.manifest.json<br>05-datasets/reports/DS-ETH3D/office.integrity.json<br>04-experiments/EXPERIMENT-REGISTRY.json#R-001<br>04-experiments/EXPERIMENT-REGISTRY.json#R-003 | experiment evaluated on this dataset |
| MEDIUM | DS-ETH3D / courtyard | DEV | `EVALUATED` | ALLOWED_RESEARCH_ONLY | accuracy, completeness, f1, boundary_edge_ratio | 05-datasets/LICENSE-GATES.json#DS-ETH3D<br>05-datasets/manifests/DS-ETH3D/courtyard.manifest.json<br>05-datasets/reports/DS-ETH3D/courtyard.integrity.json<br>04-experiments/EXPERIMENT-REGISTRY.json#R-001<br>04-experiments/EXPERIMENT-REGISTRY.json#R-003 | experiment evaluated on this dataset |
| MEDIUM | DS-ETH3D / facade | HELD_OUT | `SOURCE_LINKED` | ALLOWED_RESEARCH_ONLY | accuracy, completeness, f1, boundary_edge_ratio | 05-datasets/LICENSE-GATES.json#DS-ETH3D<br>05-datasets/manifests/DS-ETH3D/facade.manifest.json | official URL and expected bytes checked; not acquired |
| LONG_SEQUENCE | DS-MGTV-CAT-VIDEO / G-001-361-frames | LONG_SEQUENCE | `BLOCKED_LICENSE` | BLOCKED_LICENSE_FOR_BENCHMARK | source_view_psnr, temporal_consistency_drift | 05-datasets/LICENSE-GATES.json#DS-MGTV-CAT-VIDEO | Upstream content rights are not independently verified; upload permission is not a content license. |
| LARGE_SCALE | DS-ETH3D / delivery_area | LARGE_SCALE | `EVALUATED` | ALLOWED_RESEARCH_ONLY | f1, run_resource_hours | 05-datasets/LICENSE-GATES.json#DS-ETH3D<br>05-datasets/manifests/DS-ETH3D/delivery_area.manifest.json<br>05-datasets/reports/DS-ETH3D/delivery_area.integrity.json<br>04-experiments/EXPERIMENT-REGISTRY.json#R-001<br>04-experiments/EXPERIMENT-REGISTRY.json#R-003 | experiment evaluated on this dataset |

## 档位 × A–E 能力

| 档位 | 能力 | 在 Benchmark 中声明 | 状态 |
|---|---|---|---|
| SMOKE | A | 是 | `PREFLIGHTED` |
| SMOKE | B | 是 | `PREFLIGHTED` |
| SMOKE | C | 否 | `NOT_PLANNED` |
| SMOKE | D | 是 | `PREFLIGHTED` |
| SMOKE | E | 是 | `PREFLIGHTED` |
| SMALL | A | 是 | `EVALUATED` |
| SMALL | B | 是 | `EVALUATED` |
| SMALL | C | 否 | `NOT_PLANNED` |
| SMALL | D | 是 | `EVALUATED` |
| SMALL | E | 是 | `EVALUATED` |
| MEDIUM | A | 是 | `SOURCE_LINKED` |
| MEDIUM | B | 是 | `SOURCE_LINKED` |
| MEDIUM | C | 否 | `NOT_PLANNED` |
| MEDIUM | D | 是 | `SOURCE_LINKED` |
| MEDIUM | E | 是 | `SOURCE_LINKED` |
| LONG_SEQUENCE | A | 是 | `BLOCKED_LICENSE` |
| LONG_SEQUENCE | B | 是 | `BLOCKED_LICENSE` |
| LONG_SEQUENCE | C | 是 | `BLOCKED_LICENSE` |
| LONG_SEQUENCE | D | 是 | `BLOCKED_LICENSE` |
| LONG_SEQUENCE | E | 是 | `BLOCKED_LICENSE` |
| LARGE_SCALE | A | 是 | `EVALUATED` |
| LARGE_SCALE | B | 是 | `EVALUATED` |
| LARGE_SCALE | C | 是 | `EVALUATED` |
| LARGE_SCALE | D | 是 | `EVALUATED` |
| LARGE_SCALE | E | 是 | `EVALUATED` |

## 判定规则

- `BLOCKED_LICENSE`：许可门禁或 Registry 许可状态阻断。
- `WAITING_USER`：数值评价已完成，但用户视觉验收未给出。
- `PREFLIGHTED` / `VERIFIED` / `ACQUIRED`：分别对应 Integrity Manifest 的 `RESOLVABLE`、中间生命周期、仅归档哈希固定。
- `SOURCE_LINKED`：只核对了官方 URL 与预期字节数，尚未获取。
- `PLANNED` / `NOT_PLANNED`：只有清单或完全没有登记。
