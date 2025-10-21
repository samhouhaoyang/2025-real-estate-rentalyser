#!/usr/bin/env python3
"""
Test script to verify Stage D setup is working correctly
"""

import os
import sys
import pandas as pd

def test_file_paths():
    """Test that all required files exist"""
    print("=== Testing File Paths ===")
    
    required_files = [
        "data/raw/poi_coords_stage_c.csv",
        "data/raw/SA2_VIC_clean.parquet",
        "src/stage_d_osm_optimized.py",
        "src/geo/stage_d_runner.py"
    ]
    
    missing_files = []
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path}")
            missing_files.append(file_path)
    
    return len(missing_files) == 0

def test_data_format():
    """Test that data files have correct format and columns"""
    print("\n=== Testing Data Format ===")
    
    try:
        # Test POI data
        poi_df = pd.read_csv("data/raw/poi_coords_stage_c.csv")
        required_poi_cols = {"poi_id", "lat", "lon"}
        
        if required_poi_cols.issubset(set(poi_df.columns)):
            print(f"✅ POI data: {len(poi_df)} rows, required columns present")
            print(f"   Columns: {list(poi_df.columns)}")
        else:
            print(f"❌ POI data missing required columns: {required_poi_cols - set(poi_df.columns)}")
            return False
        
        # Test SA2 data
        import geopandas as gpd
        sa2_df = gpd.read_parquet("data/raw/SA2_VIC_clean.parquet")
        print(f"✅ SA2 data: {len(sa2_df)} rows, CRS: {sa2_df.crs}")
        
        return True
        
    except Exception as e:
        print(f"❌ Data format test failed: {e}")
        return False

def test_imports():
    """Test that imports work correctly"""
    print("\n=== Testing Imports ===")
    
    try:
        # Add src/geo to path for testing
        sys.path.insert(0, "src/geo")
        
        from stage_d_runner import run_stage_d
        print("✅ Successfully imported run_stage_d")
        
        # Test if we can import the main module
        sys.path.insert(0, "src")
        import stage_d_osm_optimized
        print("✅ Successfully imported stage_d_osm_optimized")
        
        return True
        
    except Exception as e:
        print(f"❌ Import test failed: {e}")
        return False

def test_cache_directory():
    """Test cache directory setup"""
    print("\n=== Testing Cache Directory ===")
    
    cache_dir = ".cache/overpass"
    if os.path.exists(cache_dir):
        print(f"✅ Cache directory exists: {cache_dir}")
        return True
    else:
        print(f"❌ Cache directory missing: {cache_dir}")
        try:
            os.makedirs(cache_dir, exist_ok=True)
            print(f"✅ Created cache directory: {cache_dir}")
            return True
        except Exception as e:
            print(f"❌ Failed to create cache directory: {e}")
            return False

def main():
    """Run all tests"""
    print("Stage D Setup Verification")
    print("=" * 50)
    
    tests = [
        ("File Paths", test_file_paths),
        ("Data Format", test_data_format), 
        ("Imports", test_imports),
        ("Cache Directory", test_cache_directory)
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} test crashed: {e}")
            results.append((test_name, False))
    
    print("\n" + "=" * 50)
    print("SUMMARY:")
    
    all_passed = True
    for test_name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status}: {test_name}")
        if not passed:
            all_passed = False
    
    if all_passed:
        print("\n🎉 All tests passed! Stage D setup is ready.")
        print("\nYou can now run the Stage D cell in your notebook.")
    else:
        print("\n⚠️  Some tests failed. Please fix the issues above.")
    
    return all_passed

if __name__ == "__main__":
    main()






