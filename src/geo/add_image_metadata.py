#!/usr/bin/env python3
"""
为现有图片添加拍摄时间元数据
从Google Street View metadata API获取拍摄时间信息
"""

import csv
import requests
import time
import os
from datetime import datetime

# 读取.env文件获取API key
def load_env():
    env_vars = {}
    try:
        with open('.env', 'r') as f:
            for line in f:
                if '=' in line and not line.startswith('#'):
                    key, value = line.strip().split('=', 1)
                    env_vars[key] = value
    except FileNotFoundError:
        print("未找到.env文件")
    return env_vars

env_vars = load_env()
GSV_API_KEY = env_vars.get('GSV_API_KEY')
GSV_METADATA_URL = "https://maps.googleapis.com/maps/api/streetview/metadata"

def get_street_view_metadata(lat, lon, radius=50, heading=0):
    """获取Street View的拍摄时间信息"""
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
    """根据拍摄日期确定季节"""
    if capture_date == 'Unknown':
        return 'Unknown'
    
    try:
        # 解析日期 (格式: YYYY-MM)
        year, month = capture_date.split('-')
        month = int(month)
        
        # 澳大利亚季节 (南半球)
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
    """为manifest文件添加拍摄时间元数据"""
    
    # 读取现有manifest
    manifest_path = "data/raw/tiles/manifest_stage_f.csv"
    output_path = "data/raw/tiles/manifest_stage_f_with_metadata.csv"
    
    print("📊 开始为图片添加元数据...")
    
    # 读取POI数据获取坐标
    poi_data = {}
    with open('data/raw/poi_coords_stage_c.csv', 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            poi_data[row['poi_id']] = {
                'lat': float(row['lat']),
                'lon': float(row['lon'])
            }
    
    print(f"   • 加载了 {len(poi_data)} 个POI的坐标信息")
    
    # 处理manifest文件
    enhanced_records = []
    processed_count = 0
    street_view_count = 0
    
    with open(manifest_path, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            enhanced_row = row.copy()
            
            # 只为Street View图片添加元数据
            if row['type'] == 'street' and row['status'] in ['saved', 'cached']:
                street_view_count += 1
                poi_id = row['poi_id']
                
                if poi_id in poi_data:
                    lat = poi_data[poi_id]['lat']
                    lon = poi_data[poi_id]['lon']
                    heading = float(row.get('heading', 0))
                    
                    print(f"   • 处理 {poi_id} (heading: {heading}°)...")
                    
                    # 获取metadata
                    metadata = get_street_view_metadata(lat, lon, heading=heading)
                    
                    # 添加元数据字段
                    enhanced_row['capture_date'] = metadata['capture_date']
                    enhanced_row['pano_id'] = metadata['pano_id']
                    enhanced_row['capture_season'] = determine_season(metadata['capture_date'])
                    enhanced_row['metadata_status'] = metadata['status']
                    
                    # API调用间隔
                    time.sleep(0.1)
                else:
                    # 没有坐标信息
                    enhanced_row['capture_date'] = 'Unknown'
                    enhanced_row['pano_id'] = ''
                    enhanced_row['capture_season'] = 'Unknown'
                    enhanced_row['metadata_status'] = 'NO_COORDS'
            else:
                # 非Street View图片或失败的图片
                enhanced_row['capture_date'] = 'N/A'
                enhanced_row['pano_id'] = ''
                enhanced_row['capture_season'] = 'N/A'
                enhanced_row['metadata_status'] = 'N/A'
            
            enhanced_records.append(enhanced_row)
            processed_count += 1
            
            if processed_count % 100 == 0:
                print(f"   • 已处理 {processed_count} 条记录...")
    
    # 保存增强的manifest
    if enhanced_records:
        fieldnames = list(enhanced_records[0].keys())
        with open(output_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(enhanced_records)
    
    print(f"\n✅ 元数据添加完成!")
    print(f"   • 总记录数: {processed_count}")
    print(f"   • Street View图片: {street_view_count}")
    print(f"   • 输出文件: {output_path}")
    
    # 统计拍摄时间分布
    capture_dates = [r['capture_date'] for r in enhanced_records if r['capture_date'] not in ['Unknown', 'N/A']]
    if capture_dates:
        from collections import Counter
        date_counts = Counter(capture_dates)
        print(f"\n📅 拍摄时间分布:")
        for date, count in date_counts.most_common(10):
            season = determine_season(date)
            print(f"   • {date} ({season}): {count} 张图片")

if __name__ == "__main__":
    add_metadata_to_manifest()
