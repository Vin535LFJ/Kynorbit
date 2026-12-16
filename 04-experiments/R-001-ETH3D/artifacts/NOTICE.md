# Attribution and License Notice — R-001 ETH3D `delivery_area` artifacts

## Dataset

The raw inputs in `raw/` and the Release archives `delivery_area_dslr_undistorted.7z` /
`delivery_area_dslr_scan_eval.7z`, `scan1.ply`, `scan2.ply` are from the **ETH3D** benchmark dataset:

- Source: <https://www.eth3d.net/data/> (scene `delivery_area`, DSLR undistorted images + scan_eval)
- Citation: T. Schöps, J. L. Schönberger, S. Galliani, T. Sattler, K. Schindler, M. Pollefeys, A. Geiger.
  "A Multi-View Stereo Benchmark with High-Resolution Images and Multi-Camera Videos." CVPR 2017.
- License: **Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International (CC BY-NC-SA 4.0)**
  <https://creativecommons.org/licenses/by-nc-sa/4.0/>

Use is limited to non-commercial experimentation, research and discussion. Redistribution must keep
attribution and the same license; no commercial use is authorized.

## Derived artifacts

`dense-1200/`, `dense-2400/`, `evaluation-1200/`, `evaluation-2400/`, `previews-1200/`, `previews-2400/`
and the Release assets derived from them were produced by Kynorbit (experiment R-001) from the ETH3D
`delivery_area` data and are shared under the same CC BY-NC-SA 4.0 terms.

## Tools

- COLMAP 3.13.0 (BSD-3-Clause; conda-forge build with CUDA 12.6) — PatchMatch Stereo, Stereo Fusion, Poisson mesher.
- ETH3D multi-view-evaluation commit `0daa4f4de036d47d37a6ba054c51fd66642ef896` (BSD; bundled third-party dependencies keep their own licenses).
- Open3D 0.20.0 (MIT) — preview rendering.
