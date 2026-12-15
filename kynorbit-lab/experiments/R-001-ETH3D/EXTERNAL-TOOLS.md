# R-001 External Tools and Licenses

| Component | Pinned version | License | Role |
|---|---|---|---|
| COLMAP | User-installed version recorded in the run manifest | BSD-3-Clause for COLMAP; dependencies retain their own licenses | Calibrated PatchMatch MVS and stereo fusion |
| ETH3D Multi-View Evaluation | Commit 0daa4f4de036d47d37a6ba054c51fd66642ef896 | BSD; bundled third-party dependencies have separate licenses | Official laser-scan Accuracy, Completeness and F1 evaluation |
| ETH3D delivery_area data | Acquired archive version in download manifest | CC BY-NC-SA 4.0 | Current non-commercial experiment only |

The evaluator Dockerfile checks out the exact ETH3D evaluator commit above. The upstream CMake file declares C++17 and also appends an older -std=c++11 flag; the Docker build changes that override to -std=c++17. The evaluator source is not vendored into the Kynorbit repository.

The evaluator needs a MeshLab project (.mlp) defining scan coordinate transforms. prepare_r001_ground_truth_mlp.py preserves original scan_alignment.mlp matrices. Identity alignment is synthesized only for a single scan_eval PLY when no alignment file is present. Multiple scans without an alignment file are rejected.

Official evaluator input form:

~~~bash
ETH3DMultiViewEvaluation \
  --reconstruction_ply_path reconstruction.ply \
  --ground_truth_mlp_path scan_alignment.mlp \
  --tolerances 0.01,0.02,0.05,0.1,0.2,0.5
~~~

Docker evaluation requests accuracy and completeness point-cloud outputs at each tolerance. The evaluator container may require substantial RAM; start with at least 8 GB available to Docker.

References:
- https://github.com/ETH3D/multi-view-evaluation
- https://www.eth3d.net/documentation
- https://creativecommons.org/licenses/by-nc-sa/4.0/
