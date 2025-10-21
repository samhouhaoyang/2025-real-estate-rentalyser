#!/usr/bin/env python3
"""
Add capture date metadata to existing images.
Fetch capture date information from the Google Street View metadata API.
"""

import csv
import requests
import time
import os
from datetime import datetime

# Read .env file to get API key
def load_env():
    env_vars = {}
    try:
        with open('.env', 'r') as f:
            for line in f:
                if '=' in line and not line.startswith('#'):
                    key, value = line.strip().split('=', 1)
                    env_vars[key] = value
    except FileNotFoundError:
        print("Could not find .env file")
    return env_vars

env_vars = load_env()
GSV_API_KEY = env_vars.get('GSV_API_KEY')
GSV_METADATA_URL = "https://maps.googleapis.com/maps/api/streetview/metadata"

def get_street_view_metadata(lat, lon, radius=50, heading=0):
    """Fetch capture date information from Street View metadata"""
    params = {
        'key': GSV_API_KEY,
        'location': f"{lat},{lon}",
        'radius': radius,
        'heading': heading,
        'source': 'outdoor'
    }
    
    try:
        response = requests.get(GSV_METADATA_URL, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        if data.get('status') == 'OK':
            return {
                'capture_date': data.get('date', 'Unknown'),
                'pano_id': data.get('pano_id', ''),
                'status': 'OK'
            }
        else:
            return {
                'capture_date': 'Unknown',
                'pano_id': '',
                'status': data.get('status', 'ERROR')
            }
    except Exception as e:
        return {
            'capture_date': 'Unknown',
            'pano_id': '',
            'status': f'ERROR: {str(e)}'
        }

def determine_season(capture_date):
    """Determine season based on capture date"""
    if capture_date == 'Unknown':
        return 'Unknown'
    
    try:
        # Parse date (format: YYYY-MM)
        year, month = capture_date.split('-')
        month = int(month)
        
        # Australia seasons (Southern Hemisphere)
        if month in [12, 1, 2]:
            return 'Summer'
        elif month in [3, 4, 5]:
            return 'Autumn'
        elif month in [6, 7, 8]:
            return 'Winter'
        elif month in [9, 10, 11]:
            return 'Spring'
        else:
            return 'Unknown'
    except:
        return 'Unknown'

def add_metadata_to_manifest():
    """Add capture date metadata to the manifest file"""
    
    # Read existing manifest
    manifest_path = "data/raw/tiles/manifest_stage_f.csv"
    output_path = "data/raw/tiles/manifest_stage_f_with_metadata.csv"
    
    print("📊 Starting to add metadata to images...")

    # Read POI data to get coordinates
    poi_data = {}
    with open('data/raw/poi_coords_stage_c.csv', 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            poi_data[row['poi_id']] = {
                'lat': float(row['lat']),
                'lon': float(row['lon'])
            }
    
    print(f"   • Loaded coordinates for {len(poi_data)} POIs.")
    
    # Process manifest file
    enhanced_records = []
    processed_count = 0
    street_view_count = 0
    
    with open(manifest_path, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            enhanced_row = row.copy()
            
            # Only add metadata for Street View images
            if row['type'] == 'street' and row['status'] in ['saved', 'cached']:
                street_view_count += 1
                poi_id = row['poi_id']
                
                if poi_id in poi_data:
                    lat = poi_data[poi_id]['lat']
                    lon = poi_data[poi_id]['lon']
                    heading = float(row.get('heading', 0))
                    
                    print(f"   • Processing {poi_id} (heading: {heading}°)...")
                    
                    # Get metadata
                    metadata = get_street_view_metadata(lat, lon, heading=heading)
                    
                    # Add metadata fields
                    enhanced_row['capture_date'] = metadata['capture_date']
                    enhanced_row['pano_id'] = metadata['pano_id']
                    enhanced_row['capture_season'] = determine_season(metadata['capture_date'])
                    enhanced_row['metadata_status'] = metadata['status']
                    
                    # API call interval
                    time.sleep(0.1)
                else:
                    # No coordinate info found
                    enhanced_row['capture_date'] = 'Unknown'
                    enhanced_row['pano_id'] = ''
                    enhanced_row['capture_season'] = 'Unknown'
                    enhanced_row['metadata_status'] = 'NO_COORDS'
            else:
                # Not a Street View image or not a valid image
                enhanced_row['capture_date'] = 'N/A'
                enhanced_row['pano_id'] = ''
                enhanced_row['capture_season'] = 'N/A'
                enhanced_row['metadata_status'] = 'N/A'
            
            enhanced_records.append(enhanced_row)
            processed_count += 1
            
            if processed_count % 100 == 0:
                print(f"   • Processed {processed_count} records...")
    
    # Save the enhanced manifest
    if enhanced_records:
        fieldnames = list(enhanced_records[0].keys())
        with open(output_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(enhanced_records)
    
    print(f"\n✅ Metadata addition complete!")
    print(f"   • Total records: {processed_count}")
    print(f"   • Street View images: {street_view_count}")
    print(f"   • Output file: {output_path}")
    
    # Show distribution of capture dates
    capture_dates = [r['capture_date'] for r in enhanced_records if r['capture_date'] not in ['Unknown', 'N/A']]
    if capture_dates:
        from collections import Counter
        date_counts = Counter(capture_dates)
        print(f"\n📅 Capture date distribution:")
        for date, count in date_counts.most_common(10):
            season = determine_season(date)
            print(f"   • {date} ({season}): {count} images")

if __name__ == "__main__":
    add_metadata_to_manifest()
