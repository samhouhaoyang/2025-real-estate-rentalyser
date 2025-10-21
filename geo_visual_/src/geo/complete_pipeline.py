#!/usr/bin/env python3
"""
Complete Vision Feature Extraction Pipeline
This script completes the full pipeline from 512D embeddings to final 64D features.
"""

import os
import sys
import pandas as pd
import numpy as np
import json
from pathlib import Path

# Add current directory to path for imports
sys.path.append(str(Path(__file__).parent))

from vision_feature_extraction import VisionFeatureExtractor, VisionFeaturePipeline

def main():
    print("🚀 Complete Vision Feature Extraction Pipeline")
    print("=" * 60)
    
    # Configuration
    config = {
        'data_dir': '../../data/processed',
        'model_dir': 'models',  # Relative to current script location (src/geo/models)
        'output_path': '../../data/processed/vision_embeddings_min.parquet',
        'metadata_path': '../../data/processed/image_metadata.csv',
        'batch_size': 32
    }
    
    # Step 1: Check existing files
    print("\n📋 Step 1: Checking existing files...")
    
    required_files = {
        'satellite_512d': os.path.join(config['data_dir'], 'clip_sat_emb_512.parquet'),
        'metadata': config['metadata_path'],
        'sat_pca_model': os.path.join(config['model_dir'], 'sat_pca.joblib'),
        'sv_pca_model': os.path.join(config['model_dir'], 'sv_pca.joblib')
    }
    
    for name, path in required_files.items():
        if os.path.exists(path):
            size = os.path.getsize(path)
            print(f"✅ {name}: {os.path.basename(path)} ({size:,} bytes)")
        else:
            print(f"❌ {name}: {os.path.basename(path)} - NOT FOUND")
            if name in ['satellite_512d', 'metadata', 'pca_model']:
                print(f"   Cannot proceed without {name}")
                return False
    
    # Step 2: Initialize extractor and pipeline
    print("\n📡 Step 2: Initializing CLIP model and pipeline...")
    extractor = VisionFeatureExtractor(device="auto")
    pipeline = VisionFeaturePipeline(extractor)
    print(f"✅ CLIP model loaded on device: {extractor.device}")
    
    # Step 3: Load PCA model
    print("\n🎯 Step 3: Loading dual PCA models...")
    sat_pca_path = required_files['sat_pca_model']
    sv_pca_path = required_files['sv_pca_model']
    
    try:
        extractor.load_pca_sat(sat_pca_path)
        print("✅ Satellite PCA model loaded successfully")
    except Exception as e:
        print(f"❌ Failed to load satellite PCA model: {e}")
        return
        
    try:
        extractor.load_pca_sv(sv_pca_path)
        print("✅ Street view PCA model loaded successfully")
    except Exception as e:
        print(f"⚠️  Failed to load street view PCA model: {e}")
        print("   Continuing with satellite PCA only...")
    
    # Step 4: Process all POIs
    print("\n🔄 Step 4: Processing all POIs for final 64D features...")
    print("   This will process both satellite and street view images...")
    
    try:
        features_df = pipeline.process_all_pois(
            image_metadata_path=config['metadata_path'],
            output_path=config['output_path'],
            batch_size=config['batch_size']
        )
        
        print("✅ Final features created successfully!")
        print(f"📊 Final features shape: {features_df.shape}")
        print(f"📋 Columns: {list(features_df.columns)}")
        
        # Show statistics
        if 'sv_available' in features_df.columns:
            sv_coverage = features_df['sv_available'].mean()
            print(f"📈 Street view coverage: {sv_coverage:.1%}")
        
        # Check embedding dimensions
        if 'clip_sat_emb_64' in features_df.columns and len(features_df) > 0:
            sat_emb_dim = len(features_df['clip_sat_emb_64'].iloc[0])
            print(f"🧠 Satellite embedding dimension: {sat_emb_dim}")
        
        if 'clip_sv_emb_64' in features_df.columns and len(features_df) > 0:
            sv_emb_dim = len(features_df['clip_sv_emb_64'].iloc[0])
            print(f"🧠 Street view embedding dimension: {sv_emb_dim}")
        
        print(f"\n🎉 Pipeline completed successfully!")
        print(f"📁 Final features saved to: {config['output_path']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error processing POIs: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    if success:
        print("\n✅ Pipeline completed successfully!")
    else:
        print("\n❌ Pipeline failed!")
        sys.exit(1)
