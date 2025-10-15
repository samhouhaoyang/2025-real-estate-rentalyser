# project-2-group-real-estate-industry-project8-2025
project-2-group-real-estate-industry-project8-2025 created by GitHub Classroom

## Real Estate Industry Project 8 (2025)

End-to-end geo-vision pipeline for POI analysis, with notebooks and scripts for preprocessing, feature extraction, and analysis.

### Quick start
- Python 3.10+ recommended
- Create env and install:
```bash
python -m venv .venv && source .venv/bin/activate
pip install -U pip
pip install -r requirement.txt
```

### Repo layout
- `src/geo/` — vision pipeline code and utilities
  - `run_vision_extraction.py` – CLI to produce 64D POI embeddings
  - `vision_feature_extraction.py` – OpenCLIP backbone, PCA, pooling
  - `vision_segmentation.py` – optional DeepLabV3 ratios
  - `README_vis.md` – details for the vision pipeline
- `models/` — model artifacts, notebooks
- `data/` — input/output data (you create/populate locally)

### Vision pipeline (Plan A/Plan C)
See `src/geo/README_vis.md` for full details.

Minimal CLI example:
```bash
python src/geo/run_vision_extraction.py \
  --data_dir data/vision \
  --model_dir models/vision \
  --output_dir data/analysis/vision \
  --batch_size 32 --device auto \
  --model openclip_vitl14 --pooling robust \
  --sv-weighted --do-seg
```
Inputs: `<data_dir>/image_metadata.csv` with columns `poi_id`, `satellite_paths`, `street_view_paths` (JSON arrays or parsed lists).  
Outputs: `<output_dir>/vision_embeddings_min.parquet` (+ optional `plan_c_outputs/`).

### Notebooks
- `src/geo/geo_feature_planA.ipynb`, `geo_feature_planB.ipynb`, `geo_feature_planC.ipynb` — feature exploration
- `src/geo/geo_preprocessing.ipynb` — data preparation
- `models/Q1model.ipynb` — tabular modeling

Tip: run notebooks in the project root so relative paths resolve.

### Requirements
Install from `requirement.txt`. Vision-specific extras are listed in `src/geo/requirements_vision.txt` (PyTorch, torchvision, open-clip-torch, transformers). Use the correct PyTorch build for your CUDA/MPS/CPU.

### Utilities
- `src/geo/street_view_coverage_analysis.py` — coverage summary + plots
- `src/geo/analyze_coverage.py` — SA2 coverage stats (text)
- `src/geo/test_stage_d_setup.py` — environment sanity checks