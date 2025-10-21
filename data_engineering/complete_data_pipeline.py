#!/usr/bin/env python3
"""
Complete data pipeline: Join rental data with facility proximity and school rankings
This script does everything without NLP features - clean and comprehensive
"""

import pandas as pd
import numpy as np
from sklearn.neighbors import NearestNeighbors
import warnings
warnings.filterwarnings('ignore')

def load_and_clean_rental_data():
    """Load and clean the base rental data"""
    print("Loading base rental data...")
    
    # Load the original rental data
    df = pd.read_csv('rentals_with_sa2_Jason.csv')
    print(f"Loaded {len(df):,} rental properties")
    
    # Remove any obvious duplicates
    df = df.drop_duplicates()
    print(f"After removing duplicates: {len(df):,} properties")
    
    # Clean up column names and data types
    df['weekly_rent'] = pd.to_numeric(df['weekly_rent'], errors='coerce')
    df['bedrooms'] = pd.to_numeric(df['bedrooms'], errors='coerce')
    df['bathrooms'] = pd.to_numeric(df['bathrooms'], errors='coerce')
    df['carspaces'] = pd.to_numeric(df['carspaces'], errors='coerce')
    df['lat'] = pd.to_numeric(df['lat'], errors='coerce')
    df['lon'] = pd.to_numeric(df['lon'], errors='coerce')
    
    # Remove properties with missing essential data
    df_clean = df.dropna(subset=['weekly_rent', 'lat', 'lon'])
    print(f"After removing missing essential data: {len(df_clean):,} properties")
    
    return df_clean

def add_facility_proximity_data(df):
    """Add proximity data for all facility types"""
    print("\n=== ADDING FACILITY PROXIMITY DATA ===")
    
    facility_types = [
        'commercial_areas',
        'dining_entertainment', 
        'education_facilities',
        'essential_services',
        'healthcare_facilities',
        'recreation_facilities',
        'transport_hubs'
    ]
    
    for facility_type in facility_types:
        print(f"Processing {facility_type}...")
        
        # Load facility data
        try:
            facilities = pd.read_csv(f'{facility_type}.csv')
            print(f"  Loaded {len(facilities):,} {facility_type}")
        except FileNotFoundError:
            print(f"  Warning: {facility_type}.csv not found, skipping...")
            continue
        
        # Clean facility data
        facilities_clean = facilities.dropna(subset=['lat', 'lon'])
        if len(facilities_clean) == 0:
            print(f"  Warning: No valid coordinates in {facility_type}, skipping...")
            continue
        
        # Prepare coordinates
        rental_coords = df[['lat', 'lon']].values
        facility_coords = facilities_clean[['lat', 'lon']].values
        
        # Find nearest facilities
        nn = NearestNeighbors(n_neighbors=1, metric='haversine')
        facility_coords_rad = np.radians(facility_coords)
        rental_coords_rad = np.radians(rental_coords)
        
        nn.fit(facility_coords_rad)
        distances, indices = nn.kneighbors(rental_coords_rad)
        
        # Convert distances to kilometers
        distances_km = distances * 6371.0
        
        # Add nearest facility data
        df[f'min_distance_km_to_{facility_type}'] = distances_km.flatten()
        df[f'nearest_{facility_type}_id'] = facilities_clean.iloc[indices.flatten()]['id'].values
        df[f'nearest_{facility_type}_name'] = facilities_clean.iloc[indices.flatten()]['name'].values
        
        # Count facilities within 1.5km
        nn_radius = NearestNeighbors(radius=1.5/6371.0, metric='haversine')
        nn_radius.fit(facility_coords_rad)
        distances_radius, indices_radius = nn_radius.radius_neighbors(rental_coords_rad)
        
        counts_within_1_5km = [len(indices_radius[i]) for i in range(len(df))]
        df[f'count_within_1_5km_{facility_type}'] = counts_within_1_5km
        
        print(f"  Added proximity data for {facility_type}")
    
    return df

def add_school_rankings_data(df):
    """Add secondary school rankings data"""
    print("\n=== ADDING SCHOOL RANKINGS DATA ===")
    
    # Load school data
    schools = pd.read_csv('VIC_2017_2024_School_Profile_Merged_WithRanks.csv')
    print(f"Loaded {len(schools):,} schools")
    
    # Filter to secondary schools only
    secondary_schools = schools[
        (schools['School Type'].isin(['Secondary', 'Combined'])) &
        schools['Latitude'].notna() & 
        schools['Longitude'].notna() &
        schools['rank_2024'].notna()
    ].copy()
    
    print(f"Found {len(secondary_schools):,} secondary/combined schools with rankings")
    
    # Filter rentals with coordinates
    df_with_coords = df[df['lat'].notna() & df['lon'].notna()].copy()
    
    # Prepare coordinates
    rental_coords = df_with_coords[['lat', 'lon']].values
    school_coords = secondary_schools[['Latitude', 'Longitude']].values
    
    # Find nearest secondary school
    print("Finding nearest secondary schools...")
    nn = NearestNeighbors(n_neighbors=1, metric='haversine')
    school_coords_rad = np.radians(school_coords)
    rental_coords_rad = np.radians(rental_coords)
    
    nn.fit(school_coords_rad)
    distances, indices = nn.kneighbors(rental_coords_rad)
    distances_km = distances * 6371.0
    
    # Add nearest school data
    df['nearest_secondary_school_name'] = np.nan
    df['nearest_secondary_school_distance_km'] = np.nan
    df['nearest_secondary_school_rank_2024'] = np.nan
    df['nearest_secondary_school_icsea_2024'] = np.nan
    df['nearest_secondary_school_sector'] = np.nan
    df['nearest_secondary_school_type'] = np.nan
    
    for i, rental_idx in enumerate(df_with_coords.index):
        nearest_school = secondary_schools.iloc[indices[i][0]]
        df.loc[rental_idx, 'nearest_secondary_school_name'] = nearest_school['School Name']
        df.loc[rental_idx, 'nearest_secondary_school_distance_km'] = distances_km[i][0]
        df.loc[rental_idx, 'nearest_secondary_school_rank_2024'] = nearest_school['rank_2024']
        df.loc[rental_idx, 'nearest_secondary_school_icsea_2024'] = nearest_school['ICSEA_2024']
        df.loc[rental_idx, 'nearest_secondary_school_sector'] = nearest_school['School Sector']
        df.loc[rental_idx, 'nearest_secondary_school_type'] = nearest_school['School Type']
    
    # Find best secondary school within 1.5km
    print("Finding best secondary school within 1.5km...")
    nn_radius = NearestNeighbors(radius=1.5/6371.0, metric='haversine')
    nn_radius.fit(school_coords_rad)
    
    df['best_secondary_school_within_1_5km_name'] = np.nan
    df['best_secondary_school_within_1_5km_distance_km'] = np.nan
    df['best_secondary_school_within_1_5km_rank_2024'] = np.nan
    df['best_secondary_school_within_1_5km_icsea_2024'] = np.nan
    df['best_secondary_school_within_1_5km_sector'] = np.nan
    df['best_secondary_school_within_1_5km_type'] = np.nan
    df['count_secondary_schools_within_1_5km'] = np.nan
    
    for i, rental_idx in enumerate(df_with_coords.index):
        distances_radius, indices_radius = nn_radius.radius_neighbors([rental_coords_rad[i]], return_distance=True)
        
        if len(indices_radius[0]) > 0:
            distances_km_radius = distances_radius[0] * 6371.0
            school_indices = indices_radius[0]
            
            # Find best school within 1.5km
            schools_within_1_5km = []
            for j, school_idx in enumerate(school_indices):
                school = secondary_schools.iloc[school_idx]
                schools_within_1_5km.append({
                    'school': school,
                    'distance': distances_km_radius[j],
                    'rank': school['rank_2024']
                })
            
            if schools_within_1_5km:
                best_school_info = min(schools_within_1_5km, key=lambda x: x['rank'])
                best_school = best_school_info['school']
                
                df.loc[rental_idx, 'best_secondary_school_within_1_5km_name'] = best_school['School Name']
                df.loc[rental_idx, 'best_secondary_school_within_1_5km_distance_km'] = best_school_info['distance']
                df.loc[rental_idx, 'best_secondary_school_within_1_5km_rank_2024'] = best_school['rank_2024']
                df.loc[rental_idx, 'best_secondary_school_within_1_5km_icsea_2024'] = best_school['ICSEA_2024']
                df.loc[rental_idx, 'best_secondary_school_within_1_5km_sector'] = best_school['School Sector']
                df.loc[rental_idx, 'best_secondary_school_within_1_5km_type'] = best_school['School Type']
                df.loc[rental_idx, 'count_secondary_schools_within_1_5km'] = len(schools_within_1_5km)
    
    print("Added school rankings data")
    return df

def clean_final_dataset(df):
    """Clean and finalize the dataset"""
    print("\n=== CLEANING FINAL DATASET ===")
    
    # Remove any remaining duplicates
    df_clean = df.drop_duplicates()
    print(f"Final dataset: {len(df_clean):,} properties")
    
    # Remove any properties with missing essential data
    df_clean = df_clean.dropna(subset=['weekly_rent', 'lat', 'lon'])
    print(f"After removing missing essential data: {len(df_clean):,} properties")
    
    # Sort by suburb and weekly rent for consistency
    df_clean = df_clean.sort_values(['suburb', 'weekly_rent'])
    
    return df_clean

def main():
    """Main pipeline function"""
    print("=== COMPLETE RENTAL DATA PIPELINE ===")
    print("This script joins rental data with facility proximity and school rankings")
    print("NO NLP features - clean and comprehensive dataset")
    print()
    
    # Step 1: Load and clean rental data
    df = load_and_clean_rental_data()
    
    # Step 2: Add facility proximity data
    df = add_facility_proximity_data(df)
    
    # Step 3: Add school rankings data
    df = add_school_rankings_data(df)
    
    # Step 4: Clean final dataset
    df_final = clean_final_dataset(df)
    
    # Save the final dataset
    output_file = 'merged_rental.csv'
    df_final.to_csv(output_file, index=False)
    
    print(f"\n✅ COMPLETE DATASET SAVED: {output_file}")
    print(f"Final shape: {df_final.shape}")
    print(f"Columns: {len(df_final.columns)}")
    
    # Summary statistics
    print(f"\n=== DATASET SUMMARY ===")
    print(f"Properties: {len(df_final):,}")
    print(f"Suburbs: {df_final['suburb'].nunique():,}")
    print(f"Price range: ${df_final['weekly_rent'].min():.0f} - ${df_final['weekly_rent'].max():.0f}/week")
    print(f"Average price: ${df_final['weekly_rent'].mean():.0f}/week")
    print(f"Properties with school data: {df_final['nearest_secondary_school_name'].notna().sum():,}")
    print(f"Properties with best school within 1.5km: {df_final['best_secondary_school_within_1_5km_name'].notna().sum():,}")
    
    print(f"\n=== COLUMN CATEGORIES ===")
    core_cols = ['suburb', 'postcode', 'weekly_rent', 'days_listed', 'bedrooms', 'bathrooms', 'carspaces', 'property_type', 'lat', 'lon']
    facility_cols = [col for col in df_final.columns if any(term in col for term in ['distance_km_to_', 'nearest_', 'count_within_1_5km_'])]
    school_cols = [col for col in df_final.columns if 'school' in col.lower()]
    
    print(f"Core rental data: {len(core_cols)} columns")
    print(f"Facility proximity: {len(facility_cols)} columns")
    print(f"School rankings: {len(school_cols)} columns")
    print(f"Other: {len(df_final.columns) - len(core_cols) - len(facility_cols) - len(school_cols)} columns")
    
    print(f"\n🎯 Your complete dataset is ready: {output_file}")
    print("This includes all facility proximity data and school rankings without any NLP features!")

if __name__ == "__main__":
    main()
