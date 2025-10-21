"""
Lightweight segmentation utilities for Plan C (CPU-friendly DeepLabV3 workflow).
"""

from typing import Dict, List

import numpy as np
import torch
from PIL import Image
from torchvision import transforms
from torchvision.models.segmentation import deeplabv3_resnet50

_SEG_MODEL_CACHE: Dict[str, tuple] = {}


def _remap_to6(mask_np: np.ndarray) -> Dict[str, float]:
    """Collapse Cityscapes-style labels into six coarse super-classes."""
    h, w = mask_np.shape
    total = float(h * w) if h and w else 1.0

    building = (mask_np == 2) | (mask_np == 3) | (mask_np == 11)
    sky = mask_np == 10
    road = (mask_np == 0) | (mask_np == 1) | (mask_np == 9)
    vegetation = mask_np == 8
    water = mask_np == 12
    other = ~(building | sky | road | vegetation | water)

    def ratio(mask: np.ndarray) -> float:
        return float(mask.sum()) / total

    return {
        "building": ratio(building),
        "sky": ratio(sky),
        "road": ratio(road),
        "vegetation": ratio(vegetation),
        "water": ratio(water),
        "other": ratio(other),
    }


def load_seg_model(device: str = "cpu"):
    """Load a pre-trained DeepLabV3 segmentation model."""
    dev_key = device or "cpu"
    if dev_key in _SEG_MODEL_CACHE:
        return _SEG_MODEL_CACHE[dev_key]

    model = deeplabv3_resnet50(weights="DEFAULT").to(dev_key)
    model.eval()
    tfm = transforms.Compose(
        [
            transforms.ToTensor(),
            transforms.Normalize(mean=(0.485, 0.456, 0.406), std=(0.229, 0.224, 0.225)),
        ]
    )
    bundle = (model, tfm, dev_key)
    _SEG_MODEL_CACHE[dev_key] = bundle
    return bundle


@torch.no_grad()
def seg_ratios_per_image(path: str, model, tfm, device: str = "cpu") -> Dict[str, float]:
    """Run DeepLabV3 on a single image and return six-way area fractions."""
    img = Image.open(path).convert("RGB")
    tensor = tfm(img).unsqueeze(0).to(device)
    mask = model(tensor)["out"].argmax(1).squeeze(0).cpu().numpy()
    return _remap_to6(mask)


def aggregate_seg_by_poi(
    paths: List[str],
    drop_ratio: float = 0.2,
    device: str = "cpu",
) -> Dict[str, float]:
    """
    Aggregate per-image segmentation ratios to POI-level stats.
    Drops the lowest-signal tail before averaging for robustness.
    """
    model, tfm, device = load_seg_model(device)
    stats = []
    for path in paths:
        try:
            stats.append(seg_ratios_per_image(path, model, tfm, device))
        except Exception:
            continue

    if not stats:
        return {
            "building": 0.0,
            "sky": 0.0,
            "road": 0.0,
            "vegetation": 0.0,
            "water": 0.0,
            "other": 1.0,
        }

    signal = [s["building"] + s["road"] + s["vegetation"] for s in stats]
    keep = np.argsort(signal)[-max(1, int(len(stats) * (1 - drop_ratio))):]
    keys = stats[0].keys()
    averaged = {k: float(np.mean([stats[idx][k] for idx in keep])) for k in keys}
    return averaged
