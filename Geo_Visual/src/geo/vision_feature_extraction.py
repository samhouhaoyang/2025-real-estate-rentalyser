import os
import json
import logging
from dataclasses import dataclass
from typing import List, Dict, Any, Optional

import numpy as np
import pandas as pd

import torch
import open_clip
from PIL import Image

try:
    from transformers import CLIPProcessor, CLIPModel
except Exception as e:
    raise RuntimeError("Please install transformers: pip install transformers")

from sklearn.decomposition import PCA
import joblib

logging.basicConfig(level=logging.INFO, format='[%(levelname)s] %(message)s')
logger = logging.getLogger(__name__)


def l2_normalize(x: np.ndarray, eps: float = 1e-9) -> np.ndarray:
    if x.ndim == 1:
        n = np.linalg.norm(x) + eps
        return (x / n).astype("float32")
    n = np.linalg.norm(x, axis=1, keepdims=True) + eps
    return (x / n).astype("float32")


@dataclass
class VisionConfig:
    model_name: str = "openai/clip-vit-base-patch32"  # 512-dim embeddings
    device: str = "auto"  # "cuda", "mps", or "cpu"; "auto" picks best
    pca_dim: int = 64


def load_backbone(model_name: str = "openclip_vitl14", device: str = "cpu") -> Dict[str, Any]:
    """
    Load a vision backbone for Plan C experimentation (defaults to OpenCLIP ViT-L/14).
    """
    if model_name == "openclip_vitl14":
        model, _, preprocess = open_clip.create_model_and_transforms(
            "ViT-L-14", pretrained="openai", device=device
        )
        model.eval()
        out_dim = getattr(model.visual, "output_dim", None) or model.visual.proj.shape[1]
        return {
            "name": model_name,
            "model": model,
            "preprocess": preprocess,
            "out_dim": int(out_dim),
            "device": device,
            "has_text": True,
        }
    raise NotImplementedError(f"backbone {model_name} not implemented yet")


def robust_mean_pool(vecs: np.ndarray, drop_ratio: float = 0.2) -> np.ndarray:
    """
    Robust mean pooling by dropping the lowest-similarity tail before averaging.
    """
    if vecs.size == 0:
        return np.zeros((vecs.shape[1],), dtype="float32")
    if len(vecs) <= 2:
        pooled = vecs.mean(axis=0)
        pooled = pooled / (np.linalg.norm(pooled) + 1e-7)
        return pooled.astype("float32")
    center = np.median(vecs, axis=0)
    norms = np.linalg.norm(vecs, axis=1) * (np.linalg.norm(center) + 1e-7)
    cos = (vecs @ center) / (norms + 1e-7)
    keep = np.argsort(-cos)[: max(1, int(len(vecs) * (1 - drop_ratio)))]
    pooled = vecs[keep].mean(axis=0)
    pooled = pooled / (np.linalg.norm(pooled) + 1e-7)
    return pooled.astype("float32")


def clip_weighted_pool(
    img_feats: np.ndarray,
    backbone: Dict[str, Any],
    text_prompts: Dict[str, str],
    lam: float = 7.5,
) -> np.ndarray:
    """
    CLIP text-guided weighted pooling for street-view embeddings.
    """
    if not backbone.get("has_text", False) or img_feats.size == 0:
        return robust_mean_pool(img_feats)

    device = backbone["device"]
    model = backbone["model"]
    with torch.no_grad():
        tok_pos = open_clip.tokenize([text_prompts["pos"]]).to(device)
        tok_neg = open_clip.tokenize([text_prompts["neg"]]).to(device)
        tpos = model.encode_text(tok_pos)
        tneg = model.encode_text(tok_neg)
        tpos = tpos / tpos.norm(dim=-1, keepdim=True)
        tneg = tneg / tneg.norm(dim=-1, keepdim=True)

    tpos_np = tpos.cpu().numpy().astype("float32")
    tneg_np = tneg.cpu().numpy().astype("float32")
    s_pos = (img_feats @ tpos_np.T).ravel()
    s_neg = (img_feats @ tneg_np.T).ravel()
    score = s_pos - s_neg
    m = score.max()
    w = np.exp(lam * (score - m))
    w = w / (w.sum() + 1e-7)
    pooled = (w[:, None] * img_feats).sum(axis=0)
    pooled = pooled / (np.linalg.norm(pooled) + 1e-7)
    return pooled.astype("float32")


def extract_embeddings_records(
    records: List[Dict[str, Any]],
    backbone: Dict[str, Any],
    pooling: str = "robust",
    sv_weighted: bool = False,
    text_prompts: Optional[Dict[str, str]] = None,
) -> List[Dict[str, Any]]:
    """
    Minimal Plan C extractor that ingests POI records and emits pooled embeddings.
    """
    model = backbone["model"]
    preprocess = backbone["preprocess"]
    device = backbone["device"]
    outs: List[Dict[str, Any]] = []

    with torch.no_grad():
        for rec in records:
            feats: List[np.ndarray] = []
            for path in rec.get("paths", []):
                try:
                    img = Image.open(path).convert("RGB")
                except Exception:
                    continue
                x = preprocess(img).unsqueeze(0).to(device)
                feat = model.encode_image(x)
                feat = feat / feat.norm(dim=-1, keepdim=True)
                feats.append(feat.cpu().numpy().astype("float32"))

            if not feats:
                outs.append({"poi_id": rec.get("poi_id"), "emb": None})
                continue

            vecs = np.vstack(feats)
            if pooling == "robust":
                if sv_weighted and text_prompts:
                    pooled = clip_weighted_pool(vecs, backbone, text_prompts)
                else:
                    pooled = robust_mean_pool(vecs)
            else:
                pooled = vecs.mean(axis=0)
                pooled = pooled / (np.linalg.norm(pooled) + 1e-7)
                pooled = pooled.astype("float32")

            outs.append({"poi_id": rec.get("poi_id"), "emb": pooled})

    return outs


class VisionFeatureExtractor:
    def __init__(self, cfg: Optional[VisionConfig] = None):
        self.cfg = cfg or VisionConfig()
        self.device = self._pick_device(self.cfg.device)
        logger.info(f"Using device: {self.device}")

        # CLIP
        self.model = CLIPModel.from_pretrained(self.cfg.model_name)
        self.processor = CLIPProcessor.from_pretrained(self.cfg.model_name)
        self.model.to(self.device)
        self.model.eval()

        # Per-modality PCA
        self.pca_sat: Optional[PCA] = None
        self.pca_sv: Optional[PCA] = None

    @staticmethod
    def _pick_device(requested: str) -> str:
        if requested == "auto":
            if torch.cuda.is_available():
                return "cuda"
            if hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
                return "mps"
            return "cpu"
        return requested

    # ---------- Embedding ----------
    @torch.no_grad()
    def embed_image(self, image_path: str) -> Optional[np.ndarray]:
        try:
            if not os.path.exists(image_path):
                logger.debug(f"Image not found: {image_path}")
                return None
            img = Image.open(image_path).convert("RGB")
            inputs = self.processor(images=img, return_tensors="pt")
            inputs = {k: v.to(self.device) for k, v in inputs.items()}
            image_emb = self.model.get_image_features(**inputs)  # (1, 512)
            image_emb = image_emb.cpu().numpy().reshape(-1)
            return l2_normalize(image_emb)
        except Exception as e:
            logger.warning(f"Failed to embed {image_path}: {e}")
            return None

    @torch.no_grad()
    def extract_clip_embeddings(self, paths: List[str], batch_size: int = 32) -> np.ndarray:
        # Simple per-image loop (robust & clear); you can batch-optimize later
        vecs: List[np.ndarray] = []
        for p in paths:
            v = self.embed_image(p)
            if v is not None:
                vecs.append(v)
        if not vecs:
            return np.zeros((0, 512), dtype="float32")
        return np.vstack(vecs).astype("float32")

    @staticmethod
    def aggregate_embeddings(embs: np.ndarray, how: str = "mean") -> np.ndarray:
        if embs.size == 0:
            return np.zeros((512,), dtype="float32")
        if how == "mean":
            return l2_normalize(embs.mean(axis=0))
        raise ValueError("Unsupported aggregation: " + how)

    # ---------- PCA (per modality) ----------
    def fit_pca_sat(self, X: np.ndarray, n_components: Optional[int] = None, save_path: str = "models/sat_pca.joblib"):
        n_components = n_components or self.cfg.pca_dim
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        self.pca_sat = PCA(n_components=n_components, random_state=42).fit(X)
        joblib.dump(self.pca_sat, save_path)
        logger.info(f"Satellite PCA saved to {save_path}")

    def fit_pca_sv(self, X: np.ndarray, n_components: Optional[int] = None, save_path: str = "models/sv_pca.joblib"):
        n_components = n_components or self.cfg.pca_dim
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        self.pca_sv = PCA(n_components=n_components, random_state=42).fit(X)
        joblib.dump(self.pca_sv, save_path)
        logger.info(f"StreetView PCA saved to {save_path}")

    def load_pca_sat(self, path: str = "models/sat_pca.joblib"):
        self.pca_sat = joblib.load(path)
        logger.info(f"Loaded Satellite PCA from {path}")

    def load_pca_sv(self, path: str = "models/sv_pca.joblib"):
        self.pca_sv = joblib.load(path)
        logger.info(f"Loaded StreetView PCA from {path}")

    def transform_sat(self, emb_512: np.ndarray) -> np.ndarray:
        if self.pca_sat is None:
            raise ValueError("pca_sat not loaded")
        if emb_512.ndim == 1:
            emb_512 = emb_512.reshape(1, -1)
        return self.pca_sat.transform(emb_512).reshape(-1).astype("float32")

    def transform_sv(self, emb_512: np.ndarray) -> np.ndarray:
        if self.pca_sv is None:
            raise ValueError("pca_sv not loaded")
        if emb_512.ndim == 1:
            emb_512 = emb_512.reshape(1, -1)
        return self.pca_sv.transform(emb_512).reshape(-1).astype("float32")

    # ---------- Data prep (build 512D parquet + fit both PCAs) ----------
    def prepare_training_data(self, data_dir: str, output_dir: str, batch_size: int = 32):
        """
        Builds per‑POI 512D embeddings for Satellite & Street View (if missing),
        then fits & saves two PCA models (sat/sv) to `output_dir`.
        Expects `image_metadata.csv` with columns: poi_id, satellite_paths, street_view_paths
        where path columns are JSON lists of local image paths.
        """
        data_dir = os.path.abspath(data_dir)
        output_dir = os.path.abspath(output_dir)
        os.makedirs(output_dir, exist_ok=True)

        sat_embeddings_path = os.path.join(data_dir, "clip_sat_emb_512.parquet")
        sv_embeddings_path  = os.path.join(data_dir, "clip_sv_emb_512.parquet")
        meta_path = os.path.join(data_dir, "image_metadata.csv")

        # --- Satellite 512D ---
        if os.path.exists(sat_embeddings_path):
            sat_df = pd.read_parquet(sat_embeddings_path)
            logger.info(f"Loaded satellite embeddings: {len(sat_df)} POIs")
        else:
            if not os.path.exists(meta_path):
                raise FileNotFoundError(f"Image metadata not found at {meta_path}")
            meta = pd.read_csv(meta_path)
            rows = []
            for i, r in meta.iterrows():
                poi = r["poi_id"]
                try:
                    sat_paths = json.loads(r["satellite_paths"]) if pd.notna(r["satellite_paths"]) else []
                except Exception:
                    sat_paths = []
                if sat_paths:
                    embs = self.extract_clip_embeddings(sat_paths, batch_size=batch_size)
                    if embs.size > 0:
                        pooled = self.aggregate_embeddings(embs).tolist()
                        rows.append({"poi_id": poi, "emb_512": pooled})
                if (i + 1) % 50 == 0:
                    logger.info(f"[SAT] processed {i+1}/{len(meta)}")
            sat_df = pd.DataFrame(rows, columns=["poi_id", "emb_512"]).dropna()
            sat_df.to_parquet(sat_embeddings_path, index=False)
            logger.info(f"Built SAT 512D: {len(sat_df)} POIs → {sat_embeddings_path}")

        # --- Street View 512D ---
        if os.path.exists(sv_embeddings_path):
            sv_df = pd.read_parquet(sv_embeddings_path)
            logger.info(f"Loaded street-view embeddings: {len(sv_df)} POIs")
        else:
            if not os.path.exists(meta_path):
                raise FileNotFoundError(f"Image metadata not found at {meta_path}")
            meta = pd.read_csv(meta_path)
            rows = []
            for i, r in meta.iterrows():
                poi = r["poi_id"]
                try:
                    sv_paths = json.loads(r["street_view_paths"]) if pd.notna(r["street_view_paths"]) else []
                except Exception:
                    sv_paths = []
                if sv_paths:
                    embs = self.extract_clip_embeddings(sv_paths, batch_size=batch_size)
                    if embs.size > 0:
                        pooled = self.aggregate_embeddings(embs).tolist()
                        rows.append({"poi_id": poi, "emb_512": pooled})
                if (i + 1) % 50 == 0:
                    logger.info(f"[SV] processed {i+1}/{len(meta)}")
            sv_df = pd.DataFrame(rows, columns=["poi_id", "emb_512"]).dropna()
            sv_df.to_parquet(sv_embeddings_path, index=False)
            logger.info(f"Built SV 512D: {len(sv_df)} POIs → {sv_embeddings_path}")

        # --- Aggregate to matrices (per-POI single row) ---
        def df_to_matrix(df: pd.DataFrame) -> np.ndarray:
            if df.empty:
                return np.zeros((0, 512), dtype="float32")
            if isinstance(df.iloc[0]["emb_512"], (list, tuple, np.ndarray)):
                X = np.vstack(df["emb_512"].apply(lambda v: np.array(v, dtype="float32")).to_numpy())
            else:
                # e0..e511 wide columns fallback
                ecols = [c for c in df.columns if c.startswith("e")]
                X = df[ecols].to_numpy().astype("float32")
            return X

        X_sat = df_to_matrix(sat_df)
        X_sv  = df_to_matrix(sv_df)

        # --- Fit & save PCA (separate models) ---
        if X_sat.shape[0] > 0:
            self.fit_pca_sat(X_sat, n_components=self.cfg.pca_dim, save_path=os.path.join(output_dir, "sat_pca.joblib"))
        else:
            logger.warning("No SAT samples to fit PCA.")

        if X_sv.shape[0] > 0:
            self.fit_pca_sv(X_sv, n_components=self.cfg.pca_dim, save_path=os.path.join(output_dir, "sv_pca.joblib"))
        else:
            logger.warning("No SV samples to fit PCA.")

        logger.info("Finished fitting per-modality PCA models.")

    # ---------- Inference for a single POI (produce 64D per modality) ----------
    def process_poi_images(self, poi_id: Any, sat_paths: List[str], sv_paths: List[str], batch_size: int = 32) -> Dict[str, Any]:
        out: Dict[str, Any] = {
            "poi_id": poi_id,
            "clip_sat_emb_64": np.zeros((self.cfg.pca_dim,), dtype="float32"),
            "clip_sv_emb_64":  np.zeros((self.cfg.pca_dim,), dtype="float32"),
            "sv_available": 0,
        }

        # Satellite → sat_pca
        if sat_paths:
            sat_embs = self.extract_clip_embeddings(sat_paths, batch_size=batch_size)
            if sat_embs.size > 0:
                sat_agg = self.aggregate_embeddings(sat_embs)
                if self.pca_sat is not None:
                    out["clip_sat_emb_64"] = self.transform_sat(sat_agg)

        # Street View → sv_pca
        if sv_paths:
            sv_embs = self.extract_clip_embeddings(sv_paths, batch_size=batch_size)
            if sv_embs.size > 0:
                sv_agg = self.aggregate_embeddings(sv_embs)
                if self.pca_sv is not None:
                    out["clip_sv_emb_64"] = self.transform_sv(sv_agg)
                    out["sv_available"] = 1

        return out
