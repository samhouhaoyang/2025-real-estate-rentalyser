"""
Utility functions for vision feature extraction and processing.
"""

import numpy as np
import pandas as pd
from typing import List, Dict, Tuple
import os
import json
import logging

logger = logging.getLogger(__name__)

def create_image_metadata_from_paths(satellite_dir: str, street_view_dir: str, 
                                   output_path: str, valid_poi_ids: set = None) -> pd.DataFrame:
    """Create metadata dataframe from image directories (flat structure).
    
    Args:
        satellite_dir: Directory containing satellite images
        street_view_dir: Directory containing street view images  
        output_path: Path to save the metadata CSV
        valid_poi_ids: Set of valid POI IDs to filter by (optional)
    """
    metadata_dict = {}
    
    # Process satellite images (flat structure)
    if os.path.exists(satellite_dir):
        for filename in os.listdir(satellite_dir):
            if filename.lower().endswith(('.jpg', '.jpeg', '.png')):
                # Extract POI ID from filename (remove extension)
                poi_id = os.path.splitext(filename)[0]
                
                # Filter by valid POI IDs if provided
                if valid_poi_ids is not None and poi_id not in valid_poi_ids:
                    continue
                    
                filepath = os.path.join(satellite_dir, filename)
                
                if poi_id not in metadata_dict:
                    metadata_dict[poi_id] = {
                        'poi_id': poi_id,
                        'satellite_paths': [],
                        'street_view_paths': []
                    }
                metadata_dict[poi_id]['satellite_paths'].append(filepath)
    
    # Process street view images (flat structure)
    if os.path.exists(street_view_dir):
        for filename in os.listdir(street_view_dir):
            if filename.lower().endswith(('.jpg', '.jpeg', '.png')):
                # Extract POI ID from filename (remove extension and angle suffix)
                # Format: {poi_id}_{angle}.jpg
                base_name = os.path.splitext(filename)[0]
                if '_' in base_name:
                    poi_id = base_name.rsplit('_', 1)[0]  # Remove angle suffix
                else:
                    poi_id = base_name
                
                # Filter by valid POI IDs if provided
                if valid_poi_ids is not None and poi_id not in valid_poi_ids:
                    continue
                    
                filepath = os.path.join(street_view_dir, filename)
                
                if poi_id not in metadata_dict:
                    metadata_dict[poi_id] = {
                        'poi_id': poi_id,
                        'satellite_paths': [],
                        'street_view_paths': []
                    }
                metadata_dict[poi_id]['street_view_paths'].append(filepath)
    
    # Convert to DataFrame and serialize paths
    metadata_list = []
    for poi_id, data in metadata_dict.items():
        metadata_list.append({
            'poi_id': poi_id,
            'satellite_paths': json.dumps(data['satellite_paths']),
            'street_view_paths': json.dumps(data['street_view_paths'])
        })
    
    df = pd.DataFrame(metadata_list)
    df.to_csv(output_path, index=False)
    return df

def validate_embeddings(df: pd.DataFrame) -> Dict[str, int]:
    """Validate embedding data quality."""
    stats = {
        'total_pois': len(df),
        'has_sat_emb': df['clip_sat_emb_64'].notna().sum(),
        'has_sv_emb': df['clip_sv_emb_64'].notna().sum(),
        'has_street_view': df['sv_available'].sum(),
        'missing_sat': df['clip_sat_emb_64'].isna().sum(),
        'missing_sv': df['clip_sv_emb_64'].isna().sum()
    }
    
    # Check embedding dimensions
    if not df['clip_sat_emb_64'].empty:
        sample_emb = df['clip_sat_emb_64'].iloc[0]
        if isinstance(sample_emb, list):
            stats['embedding_dim'] = len(sample_emb)
        else:
            stats['embedding_dim'] = sample_emb.shape[0] if hasattr(sample_emb, 'shape') else 'unknown'
    
    return stats

def merge_with_listings(embeddings_df: pd.DataFrame, listings_df: pd.DataFrame, 
                       merge_key: str = 'listing_id') -> pd.DataFrame:
    """Merge visual features with listing data."""
    merged = listings_df.merge(embeddings_df, on=merge_key, how='left')
    
    # Handle missing embeddings
    missing_mask = merged['clip_sat_emb_64'].isna()
    if missing_mask.any():
        logger.warning(f"{missing_mask.sum()} listings missing visual features")
        # Fill with zero vectors
        merged.loc[missing_mask, 'clip_sat_emb_64'] = merged.loc[missing_mask, 'clip_sat_emb_64'].apply(
            lambda x: [0.0] * 64 if pd.isna(x) else x
        )
        merged.loc[missing_mask, 'clip_sv_emb_64'] = merged.loc[missing_mask, 'clip_sv_emb_64'].apply(
            lambda x: [0.0] * 64 if pd.isna(x) else x
        )
        merged.loc[missing_mask, 'sv_available'] = 0
    
    return merged

def export_features_for_modeling(df: pd.DataFrame, output_dir: str):
    """Export features in formats suitable for modeling."""
    os.makedirs(output_dir, exist_ok=True)
    
    # Export as parquet (recommended)
    df.to_parquet(os.path.join(output_dir, 'vision_features.parquet'), index=False)
    
    # Export flattened version for tree models
    flattened_df = df.copy()
    
    # Flatten satellite embeddings
    sat_cols = [f'sat_emb_{i}' for i in range(64)]
    flattened_df[sat_cols] = pd.DataFrame(flattened_df['clip_sat_emb_64'].tolist())
    
    # Flatten street view embeddings
    sv_cols = [f'sv_emb_{i}' for i in range(64)]
    flattened_df[sv_cols] = pd.DataFrame(flattened_df['clip_sv_emb_64'].tolist())
    
    # Drop original embedding columns
    flattened_df = flattened_df.drop(['clip_sat_emb_64', 'clip_sv_emb_64'], axis=1)
    
    flattened_df.to_csv(os.path.join(output_dir, 'vision_features_flat.csv'), index=False)
    
    # Export feature names for reference
    feature_names = {
        'satellite_embeddings': sat_cols,
        'street_view_embeddings': sv_cols,
        'availability_features': ['sv_available']
    }
    
    with open(os.path.join(output_dir, 'feature_names.json'), 'w') as f:
        json.dump(feature_names, f, indent=2)
    
    return flattened_df

def compute_feature_importance_scores(model, feature_names: List[str]) -> Dict[str, float]:
    """Compute feature importance for visual features."""
    if hasattr(model, 'feature_importances_'):
        importances = dict(zip(feature_names, model.feature_importances_))
        
        # Group by feature type
        grouped_importance = {
            'satellite_importance': sum(v for k, v in importances.items() if k.startswith('sat_emb_')),
            'street_view_importance': sum(v for k, v in importances.items() if k.startswith('sv_emb_')),
            'availability_importance': importances.get('sv_available', 0)
        }
        
        return grouped_importance
    
    return {}

def create_feature_summary_report(df: pd.DataFrame) -> Dict:
    """Create a summary report of visual features."""
    report = {
        'data_overview': {
            'total_listings': len(df),
            'coverage_rate': (df['clip_sat_emb_64'].notna().sum() / len(df)) * 100,
            'street_view_coverage': (df['sv_available'].sum() / len(df)) * 100
        },
        'feature_statistics': {
            'satellite_embeddings': {
                'mean_norm': np.mean([np.linalg.norm(emb) for emb in df['clip_sat_emb_64'].dropna()]),
                'std_norm': np.std([np.linalg.norm(emb) for emb in df['clip_sat_emb_64'].dropna()])
            } if df['clip_sat_emb_64'].notna().any() else {},
            'street_view_embeddings': {
                'mean_norm': np.mean([np.linalg.norm(emb) for emb in df['clip_sv_emb_64'].dropna()]),
                'std_norm': np.std([np.linalg.norm(emb) for emb in df['clip_sv_emb_64'].dropna()])
            } if df['clip_sv_emb_64'].notna().any() else {}
        }
    }
    
    return report
