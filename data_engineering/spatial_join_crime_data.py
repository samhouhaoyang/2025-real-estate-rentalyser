#!/usr/bin/env python3
"""
Spatial join script to add 2025 crime data to property data using LGA shapefile.
This script performs a spatial join between property coordinates and LGA boundaries,
then adds crime rate data for 2025.
"""

import pandas as pd
import geopandas as gpd
from shapely.geometry import Point
import numpy as np

def clean_crime_data():
    """Clean and prepare the crime data from Excel file."""
    print("Loading and cleaning crime data...")
    
    # Read the Excel file
    df = pd.read_excel('CI_LGAb.xlsx')
    
    # The first row contains the column headers, second row has the actual data
    # We need to clean this up
    df_clean = df.copy()
    
    # Set proper column names - the years are in the columns
    years = ['2016', '2017', '2018', '2019', '2020', '2021', '2022', '2023', '2024', '2025']
    df_clean.columns = ['Police_Region', 'LGA_Name'] + years
    
    # Remove the first row (which was the header)
    df_clean = df_clean.iloc[1:].reset_index(drop=True)
    
    # Remove rows where LGA_Name is NaN (these are region headers)
    df_clean = df_clean.dropna(subset=['LGA_Name'])
    
    # Convert year columns to numeric
    for year in years:
        df_clean[year] = pd.to_numeric(df_clean[year], errors='coerce')
    
    # Focus on 2025 data and clean LGA names
    crime_2025 = df_clean[['LGA_Name', '2025']].copy()
    crime_2025 = crime_2025.dropna(subset=['2025'])
    crime_2025['LGA_Name'] = crime_2025['LGA_Name'].str.strip()
    crime_2025 = crime_2025.rename(columns={'2025': 'crime_rate_2025'})
    
    print(f"Crime data shape: {crime_2025.shape}")
    print(f"Sample crime data:")
    print(crime_2025.head())
    
    return crime_2025

def load_property_data():
    """Load the property data with coordinates."""
    print("Loading property data...")
    
    # Read the property data
    properties = pd.read_csv('rentals_with_sa2_Jason.csv')
    
    print(f"Property data shape: {properties.shape}")
    print(f"Sample property data columns: {properties.columns.tolist()[:10]}")
    
    return properties

def load_lga_shapefile():
    """Load the LGA shapefile."""
    print("Loading LGA shapefile...")
    
    # Read the shapefile
    gdf = gpd.read_file('LGA_2025_AUST_GDA2020/LGA_2025_AUST_GDA2020.shp')
    
    # Filter for Victoria only (STE_CODE21 = 2 for Victoria)
    gdf_vic = gdf[gdf['STE_CODE21'] == '2'].copy()
    
    print(f"LGA shapefile shape: {gdf_vic.shape}")
    print(f"Sample LGA names: {gdf_vic['LGA_NAME25'].head().tolist()}")
    
    return gdf_vic

def perform_spatial_join(properties, lga_gdf, crime_data):
    """Perform spatial join between properties and LGA boundaries."""
    print("Performing spatial join...")
    
    # Create geometry points from lat/lon
    properties['geometry'] = [Point(lon, lat) for lon, lat in zip(properties['lon'], properties['lat'])]
    
    # Convert to GeoDataFrame
    properties_gdf = gpd.GeoDataFrame(properties, geometry='geometry', crs='EPSG:4326')
    
    # Convert to the same CRS as the LGA data
    properties_gdf = properties_gdf.to_crs(lga_gdf.crs)
    
    # Perform spatial join
    joined = gpd.sjoin(properties_gdf, lga_gdf[['LGA_NAME25', 'geometry']], 
                      how='left', predicate='within')
    
    print(f"After spatial join: {joined.shape}")
    print(f"Properties matched to LGAs: {joined['LGA_NAME25'].notna().sum()}")
    
    return joined

def merge_crime_data(joined_data, crime_data):
    """Merge crime data with the spatially joined data."""
    print("Merging crime data...")
    
    # Clean LGA names for matching
    joined_data['LGA_NAME25_clean'] = joined_data['LGA_NAME25'].str.strip()
    crime_data['LGA_Name_clean'] = crime_data['LGA_Name'].str.strip()
    
    # Merge crime data
    final_data = joined_data.merge(crime_data, 
                                 left_on='LGA_NAME25_clean', 
                                 right_on='LGA_Name_clean', 
                                 how='left')
    
    # Drop the temporary columns
    final_data = final_data.drop(['LGA_NAME25_clean', 'LGA_Name_clean'], axis=1)
    
    print(f"Final data shape: {final_data.shape}")
    print(f"Properties with crime data: {final_data['crime_rate_2025'].notna().sum()}")
    
    return final_data

def main():
    """Main function to execute the spatial join process."""
    print("Starting spatial join process...")
    
    try:
        # Load data
        crime_data = clean_crime_data()
        properties = load_property_data()
        lga_gdf = load_lga_shapefile()
        
        # Perform spatial join
        joined_data = perform_spatial_join(properties, lga_gdf, crime_data)
        
        # Merge crime data
        final_data = merge_crime_data(joined_data, crime_data)
        
        # Save the result
        output_file = 'rentals_with_sa2_jason_crime_2025.csv'
        final_data.to_csv(output_file, index=False)
        
        print(f"\nSpatial join completed successfully!")
        print(f"Output saved to: {output_file}")
        print(f"Final dataset shape: {final_data.shape}")
        print(f"Properties with crime data: {final_data['crime_rate_2025'].notna().sum()}")
        
        # Show sample of the result
        print(f"\nSample of final data:")
        sample_cols = ['suburb', 'postcode', 'weekly_rent', 'lat', 'lon', 'LGA_NAME25', 'crime_rate_2025']
        available_cols = [col for col in sample_cols if col in final_data.columns]
        print(final_data[available_cols].head())
        
        # Show crime rate statistics
        if 'crime_rate_2025' in final_data.columns:
            print(f"\nCrime rate 2025 statistics:")
            print(final_data['crime_rate_2025'].describe())
        
    except Exception as e:
        print(f"Error during spatial join: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

