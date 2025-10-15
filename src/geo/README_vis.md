### Vision pipeline (Plan A/Plan C) — src/geo

This README documents the vision feature extraction workflow used by the geo pipeline. It covers dependencies, input schema, how to run the CLI, and outputs.

### Dependencies
- Core: numpy, pandas, pyarrow, tqdm, requests, joblib, Pillow, scikit-learn
- Vision: torch, torchvision, open-clip-torch, transformers
- Viz (optional for analysis scripts): matplotlib, seaborn
- Install: `pip install -r requirement.txt` (root) or `pip install -r src/geo/requirements_vision.txt`

GPU is optional. Set `--device cpu|cuda|mps` or `auto`. Install the correct PyTorch build for your system (CUDA if available).

### Input data schema
Provide a CSV at `<data_dir>/image_metadata.csv` with at least:
- poi_id: string/ID
- satellite_paths: JSON array of filepaths (e.g., '["/path/a.jpg","/path/b.jpg"]') or Python list already parsed
- street_view_paths: JSON array of filepaths or parsed list

The runner auto-parses JSON strings into lists.

### Outputs
- 64D embeddings parquet: `<output_dir>/vision_embeddings_min.parquet`
  - Columns: `poi_id`, `clip_sat_emb_64` (list[64]), `clip_sv_emb_64` (list[64])
- If Plan C enabled (`--sv-weighted` or `--do-seg` or custom `--model/--pooling`):
  - `<output_dir>/plan_c_outputs/` with high-capacity artifacts (embeddings/aux as produced)
- If segmentation enabled (`--do-seg`), aggregated ratios per POI may include:
  - building, sky, road, vegetation, water, other (floats in [0,1])

### Quick start (CLI)
```bash
python src/geo/run_vision_extraction.py \
  --data_dir data/vision \
  --model_dir models/vision \
  --output_dir data/analysis/vision \
  --batch_size 32 \
  --device auto \
  --model openclip_vitl14 \
  --pooling robust \
  --sv-weighted \
  --do-seg
```
- The script ensures `model_dir`/`output_dir` exist.
- It prepares training data and saves PCA models (sat_pca.joblib / sv_pca.joblib) under `model_dir`, then loads them and writes 64D outputs to parquet.

### Programmatic usage (minimal)
```python
from src.geo.vision_feature_extraction import VisionFeatureExtractor, VisionConfig
from src.geo.run_vision_extraction import load_meta

extractor = VisionFeatureExtractor(VisionConfig(device="auto"))
meta = load_meta("data/vision/image_metadata.csv")
# Fit/reuse PCA via extractor APIs, then process rows to get per-POI dicts.
```

### Segmentation utility (optional)
- `vision_segmentation.py` provides a lightweight DeepLabV3 workflow for coarse ratios.
- Uses `torch`, `torchvision`; works on CPU/GPU. Enable via `--do-seg`.

### Analysis helpers (optional)
- `street_view_coverage_analysis.py`: reads pipeline CSVs to summarize coverage and output plots.
- `analyze_coverage.py`: CLI summary of coverage by SA2 from Stage F manifest (text output).

### Tips
- Torch install: follow PyTorch’s site for CUDA-specific wheels; otherwise CPU build is fine.
- macOS (MPS): use `--device mps` (Apple Silicon).
- Large image sets: increase `--batch_size` only if you have VRAM; otherwise keep ≤32.

### Troubleshooting
- Transformers not installed: install `transformers`.
- CUDA OOM: reduce `--batch_size`, switch `--device cpu`, or close other GPU apps.
- Parquet write errors: ensure `pyarrow` installed and list columns are JSON-serializable (runner normalizes them).

### File map
- run_vision_extraction.py: CLI entrypoint, orchestration
- vision_feature_extraction.py: embedding backbones (OpenCLIP), PCA, pooling
- vision_segmentation.py: segmentation and aggregation helpers
- vision_feature_utils.py: utility functions (if present)
- requirements_vision.txt: focused deps for vision stack