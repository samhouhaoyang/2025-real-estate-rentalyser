import os
import sys
import json
import argparse
import logging
from typing import List, Dict, Any

import numpy as np
import pandas as pd

from vision_feature_extraction import (
    VisionFeatureExtractor,
    VisionConfig,
    load_backbone,
    extract_embeddings_records,
)
from vision_segmentation import aggregate_seg_by_poi

logging.basicConfig(level=logging.INFO, format='[%(levelname)s] %(message)s')
logger = logging.getLogger(__name__)

DEFAULT_SV_PROMPTS: Dict[str, str] = {
    "pos": "pleasant, well maintained residential street view",
    "neg": "run down, poorly lit industrial streetscape",
}


def load_meta(meta_path: str) -> pd.DataFrame:
    df = pd.read_csv(meta_path)
    # normalize JSON list columns if present
    for col in ["satellite_paths", "street_view_paths"]:
        if col in df.columns:
            df[col] = df[col].apply(lambda s: json.loads(s) if isinstance(s, str) and s.strip().startswith('[') else [])
    return df


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--data_dir', required=True, help='Directory containing image_metadata.csv and where parquet outputs go')
    ap.add_argument('--model_dir', required=True, help='Directory to save/load PCA models (sat_pca.joblib / sv_pca.joblib)')
    ap.add_argument('--output_dir', required=True, help='Directory to save final 64D parquet (vision_embeddings_min.parquet)')
    ap.add_argument('--batch_size', type=int, default=32)
    ap.add_argument('--device', default='auto')
    ap.add_argument('--model', default='openclip_vitl14', choices=['openclip_vitl14'], help='Plan C backbone to use for high-capacity embeddings')
    ap.add_argument('--pooling', default='robust', choices=['robust', 'mean'], help='Pooling strategy for Plan C embeddings')
    ap.add_argument('--sv-weighted', dest='sv_weighted', action='store_true', help='Enable CLIP text-weighted pooling for street-view Plan C embeddings')
    ap.add_argument('--do-seg', dest='do_seg', action='store_true', help='Export street-view segmentation ratios (Plan C auxiliary)')
    args = ap.parse_args()

    os.makedirs(args.model_dir, exist_ok=True)
    os.makedirs(args.output_dir, exist_ok=True)

    # 1) Build 512D per-POI & fit per-modality PCA (Plan A)
    extractor = VisionFeatureExtractor(VisionConfig(device=args.device))
    extractor.prepare_training_data(data_dir=args.data_dir, output_dir=args.model_dir, batch_size=args.batch_size)

    # 2) Load both PCA models
    extractor.load_pca_sat(os.path.join(args.model_dir, 'sat_pca.joblib'))
    extractor.load_pca_sv(os.path.join(args.model_dir, 'sv_pca.joblib'))

    # 3) Produce 64D per POI for both modalities
    meta_path = os.path.join(args.data_dir, 'image_metadata.csv')
    meta = load_meta(meta_path)

    rows = []
    for i, r in meta.iterrows():
        poi = r['poi_id']
        sat_paths: List[str] = r.get('satellite_paths', []) or []
        sv_paths:  List[str] = r.get('street_view_paths', []) or []
        out = extractor.process_poi_images(poi, sat_paths, sv_paths, batch_size=args.batch_size)
        rows.append(out)
        if (i + 1) % 50 == 0:
            logger.info(f"Processed {i+1}/{len(meta)} POIs → 64D")

    df64 = pd.DataFrame(rows)
    # ensure list type for parquet friendliness
    df64['clip_sat_emb_64'] = df64['clip_sat_emb_64'].apply(lambda v: np.asarray(v, dtype='float32').tolist())
    df64['clip_sv_emb_64']  = df64['clip_sv_emb_64'].apply(lambda v: np.asarray(v, dtype='float32').tolist())

    out_parquet = os.path.join(args.output_dir, 'vision_embeddings_min.parquet')
    df64.to_parquet(out_parquet, index=False)
    logger.info(f"Saved 64D embeddings to {out_parquet}")

    argv = sys.argv[1:]
    model_flag = any(arg.startswith('--model') for arg in argv)
    pooling_flag = any(arg.startswith('--pooling') for arg in argv)
    plan_c_enabled = args.sv_weighted or args.do_seg or model_flag or pooling_flag

    def ensure_list(value: Any) -> List[str]:
        if isinstance(value, list):
            return value
        if isinstance(value, str) and value.strip().startswith('['):
            try:
                parsed = json.loads(value)
                return parsed if isinstance(parsed, list) else []
            except json.JSONDecodeError:
                return []
        if pd.isna(value):
            return []
        if isinstance(value, (tuple, set)):
            return list(value)
        return []

    if plan_c_enabled:
        logger.info("Plan C extraction enabled; generating high-capacity embeddings.")
        plan_c_dir = os.path.join(args.output_dir, 'plan_c_outputs')
        os.makedirs(plan_c_dir, exist_ok=True)

        has_sat_paths = "satellite_paths" in meta.columns
        has_sv_paths = "street_view_paths" in meta.columns
        backbone_device = getattr(extractor, "device", args.device if args.device != "auto" else "cpu")
        backbone = load_backbone(args.model, device=backbone_device)

        if has_sat_paths:
            records_sat = [
                {"poi_id": row["poi_id"], "paths": ensure_list(row["satellite_paths"])}
                for _, row in meta.iterrows()
            ]
            sat_embs = extract_embeddings_records(
                records_sat,
                backbone=backbone,
                pooling=args.pooling,
                sv_weighted=False,
            )
            sat_df = pd.DataFrame(
                {
                    "poi_id": [item["poi_id"] for item in sat_embs],
                    "clip_sat_emb_768": [
                        item["emb"].tolist() if isinstance(item["emb"], np.ndarray) else None
                        for item in sat_embs
                    ],
                }
            )
            sat_path = os.path.join(plan_c_dir, 'clip_sat_emb_768_planC.parquet')
            sat_df.to_parquet(sat_path, index=False)
            logger.info(f"Saved Plan C satellite embeddings to {sat_path}")

        if has_sv_paths:
            records_sv = [
                {"poi_id": row["poi_id"], "paths": ensure_list(row["street_view_paths"])}
                for _, row in meta.iterrows()
            ]
            sv_embs = extract_embeddings_records(
                records_sv,
                backbone=backbone,
                pooling=args.pooling,
                sv_weighted=args.sv_weighted,
                text_prompts=DEFAULT_SV_PROMPTS if args.sv_weighted else None,
            )
            sv_df = pd.DataFrame(
                {
                    "poi_id": [item["poi_id"] for item in sv_embs],
                    "clip_sv_emb_768": [
                        item["emb"].tolist() if isinstance(item["emb"], np.ndarray) else None
                        for item in sv_embs
                    ],
                }
            )
            sv_path = os.path.join(plan_c_dir, 'clip_sv_emb_768_planC.parquet')
            sv_df.to_parquet(sv_path, index=False)
            logger.info(f"Saved Plan C street-view embeddings to {sv_path}")

            if args.do_seg:
                logger.info("Computing street-view segmentation ratios (Plan C).")
                seg_records = []
                for _, row in meta.iterrows():
                    sv_paths = ensure_list(row["street_view_paths"])
                    seg_stats = aggregate_seg_by_poi(sv_paths, device="cpu")
                    seg_records.append({"poi_id": row["poi_id"], **seg_stats})
                seg_df = pd.DataFrame(seg_records)
                seg_path = os.path.join(plan_c_dir, 'sv_seg_stats.parquet')
                seg_df.to_parquet(seg_path, index=False)
                logger.info(f"Saved Plan C segmentation stats to {seg_path}")


if __name__ == '__main__':
    main()
