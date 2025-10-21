#!/usr/bin/env python3
import csv
from collections import defaultdict

# read POI data and obtain SA2 information
poi_data = {}
with open('data/raw/poi_coords_stage_c.csv', 'r') as f:
    reader = csv.DictReader(f)
    for row in reader:
        poi_data[row['poi_id']] = {
            'sa2_code': row['sa2_code'],
            'sa2_name': row['sa2_name']
        }

# analyse Street View result
sa2_stats = defaultdict(lambda: {'total': 0, 'failed': 0, 'successful': 0})

with open('data/raw/tiles/manifest_stage_f.csv', 'r') as f:
    reader = csv.DictReader(f)
    for row in reader:
        if row['type'] == 'street':
            poi_id = row['poi_id']
            if poi_id in poi_data:
                sa2_code = poi_data[poi_id]['sa2_code']
                sa2_name = poi_data[poi_id]['sa2_name']
                
                sa2_stats[sa2_code]['total'] += 1
                if row['status'] == 'failed':
                    sa2_stats[sa2_code]['failed'] += 1
                elif row['status'] in ['saved', 'cached']:
                    sa2_stats[sa2_code]['successful'] += 1
                sa2_stats[sa2_code]['name'] = sa2_name

# calculate success rate and sort
results = []
for sa2_code, stats in sa2_stats.items():
    if stats['total'] > 0:
        success_rate = (stats['successful'] / stats['total']) * 100
        results.append({
            'sa2_code': sa2_code,
            'sa2_name': stats['name'],
            'total': stats['total'],
            'successful': stats['successful'],
            'failed': stats['failed'],
            'success_rate': success_rate
        })

# sort by success rate
results.sort(key=lambda x: x['success_rate'])

print("=== Street View Coverage Analysis Results ===")
print(f"Total number of SA2 regions: {len(results)}")
print(f"Average success rate: {sum(r['success_rate'] for r in results) / len(results):.1f}%")

# Coverage distribution statistics
zero_coverage = [r for r in results if r['success_rate'] == 0]
low_coverage = [r for r in results if 0 < r['success_rate'] < 25]
medium_coverage = [r for r in results if 25 <= r['success_rate'] < 75]
high_coverage = [r for r in results if r['success_rate'] >= 75]

print(f"\nCoverage distribution:")
print(f"  Zero coverage (0%): {len(zero_coverage)} regions")
print(f"  Low coverage (<25%): {len(low_coverage)} regions")
print(f"  Medium coverage (25-75%): {len(medium_coverage)} regions")
print(f"  High coverage (≥75%): {len(high_coverage)} regions")

print(f"\n🔴 10 Regions with Lowest Coverage:")
for i, result in enumerate(results[:10]):
    print(f"  {i+1}. {result['sa2_name']} ({result['sa2_code']})")
    print(f"     Success rate: {result['success_rate']:.1f}% ({result['successful']}/{result['total']})")

print(f"\n🟢 10 Regions with Highest Coverage:")
for i, result in enumerate(results[-10:]):
    print(f"  {i+1}. {result['sa2_name']} ({result['sa2_code']})")
    print(f"     Success rate: {result['success_rate']:.1f}% ({result['successful']}/{result['total']})")

# Check regions with zero coverage
if zero_coverage:
    print(f"\n❌ Regions with NO Street View coverage ({len(zero_coverage)} total):")
    for result in zero_coverage[:20]:  # Show up to first 20
        print(f"  • {result['sa2_name']} ({result['sa2_code']}) - All {result['total']} attempts failed")
