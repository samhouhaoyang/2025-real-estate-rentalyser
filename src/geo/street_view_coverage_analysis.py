#!/usr/bin/env python3
"""
Street View Coverage Analysis by SA2 District
Analyzes geographic patterns in Street View image acquisition success rates.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

def analyze_street_view_coverage():
    """Analyze Street View success rates by SA2 district."""
    
    # Load data
    print("📊 Loading data...")
    poi_df = pd.read_csv("data/raw/poi_coords_stage_d.csv")
    manifest_df = pd.read_csv("data/raw/tiles/manifest_stage_f.csv")
    
    print(f"   • POI data: {len(poi_df):,} records")
    print(f"   • Manifest data: {len(manifest_df):,} records")
    
    # Filter to street view data only
    street_df = manifest_df[manifest_df['type'] == 'street'].copy()
    
    # Merge with POI data to get SA2 information
    merged_df = street_df.merge(
        poi_df[['poi_id', 'sa2_code', 'sa2_name']], 
        on='poi_id', 
        how='left'
    )
    
    print(f"   • Street view records: {len(street_df):,}")
    print(f"   • Merged records: {len(merged_df):,}")
    
    # Calculate success rates by SA2
    coverage_stats = []
    
    for sa2_code in merged_df['sa2_code'].unique():
        if pd.isna(sa2_code):
            continue
            
        sa2_data = merged_df[merged_df['sa2_code'] == sa2_code]
        sa2_name = sa2_data['sa2_name'].iloc[0] if len(sa2_data) > 0 else "Unknown"
        
        total_attempts = len(sa2_data)
        successful = len(sa2_data[sa2_data['status'].isin(['saved', 'cached'])])
        failed = len(sa2_data[sa2_data['status'] == 'failed'])
        
        success_rate = (successful / total_attempts * 100) if total_attempts > 0 else 0
        
        coverage_stats.append({
            'sa2_code': sa2_code,
            'sa2_name': sa2_name,
            'total_attempts': total_attempts,
            'successful': successful,
            'failed': failed,
            'success_rate': success_rate
        })
    
    coverage_df = pd.DataFrame(coverage_stats)
    coverage_df = coverage_df.sort_values('success_rate', ascending=True)
    
    # Summary statistics
    print("\n📈 Street View Coverage Summary:")
    print(f"   • Total SA2 districts: {len(coverage_df)}")
    print(f"   • Average success rate: {coverage_df['success_rate'].mean():.1f}%")
    print(f"   • Median success rate: {coverage_df['success_rate'].median():.1f}%")
    
    # Identify problematic districts
    zero_coverage = coverage_df[coverage_df['success_rate'] == 0]
    low_coverage = coverage_df[(coverage_df['success_rate'] > 0) & (coverage_df['success_rate'] < 25)]
    medium_coverage = coverage_df[(coverage_df['success_rate'] >= 25) & (coverage_df['success_rate'] < 75)]
    high_coverage = coverage_df[coverage_df['success_rate'] >= 75]
    
    print(f"\n🚨 Coverage Categories:")
    print(f"   • Zero coverage (0%): {len(zero_coverage)} districts")
    print(f"   • Low coverage (<25%): {len(low_coverage)} districts")
    print(f"   • Medium coverage (25-75%): {len(medium_coverage)} districts")
    print(f"   • High coverage (≥75%): {len(high_coverage)} districts")
    
    # Show worst performing districts
    print(f"\n🔴 Top 10 Worst Performing Districts:")
    worst_10 = coverage_df.head(10)
    for _, row in worst_10.iterrows():
        print(f"   • {row['sa2_name']} ({row['sa2_code']}): {row['success_rate']:.1f}% ({row['successful']}/{row['total_attempts']})")
    
    # Show best performing districts
    print(f"\n🟢 Top 10 Best Performing Districts:")
    best_10 = coverage_df.tail(10)
    for _, row in best_10.iterrows():
        print(f"   • {row['sa2_name']} ({row['sa2_code']}): {row['success_rate']:.1f}% ({row['successful']}/{row['total_attempts']})")
    
    # Save detailed results
    output_path = "data/analysis/street_view_coverage_by_sa2.csv"
    Path("data/analysis").mkdir(parents=True, exist_ok=True)
    coverage_df.to_csv(output_path, index=False)
    print(f"\n💾 Detailed results saved to: {output_path}")
    
    return coverage_df

def create_coverage_visualizations(coverage_df):
    """Create visualizations of Street View coverage patterns."""
    
    print("\n📊 Creating visualizations...")
    
    # Set up the plotting style
    plt.style.use('default')
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    fig.suptitle('Street View Coverage Analysis by SA2 District', fontsize=16, fontweight='bold')
    
    # 1. Success rate distribution histogram
    axes[0, 0].hist(coverage_df['success_rate'], bins=20, alpha=0.7, color='skyblue', edgecolor='black')
    axes[0, 0].axvline(coverage_df['success_rate'].mean(), color='red', linestyle='--', 
                      label=f'Mean: {coverage_df["success_rate"].mean():.1f}%')
    axes[0, 0].axvline(coverage_df['success_rate'].median(), color='orange', linestyle='--', 
                      label=f'Median: {coverage_df["success_rate"].median():.1f}%')
    axes[0, 0].set_xlabel('Success Rate (%)')
    axes[0, 0].set_ylabel('Number of Districts')
    axes[0, 0].set_title('Distribution of Success Rates')
    axes[0, 0].legend()
    axes[0, 0].grid(True, alpha=0.3)
    
    # 2. Success rate vs number of attempts scatter
    scatter = axes[0, 1].scatter(coverage_df['total_attempts'], coverage_df['success_rate'], 
                                alpha=0.6, c=coverage_df['success_rate'], cmap='RdYlGn', s=50)
    axes[0, 1].set_xlabel('Total Attempts per District')
    axes[0, 1].set_ylabel('Success Rate (%)')
    axes[0, 1].set_title('Success Rate vs Sample Size')
    axes[0, 1].grid(True, alpha=0.3)
    plt.colorbar(scatter, ax=axes[0, 1], label='Success Rate (%)')
    
    # 3. Coverage categories pie chart
    zero_count = len(coverage_df[coverage_df['success_rate'] == 0])
    low_count = len(coverage_df[(coverage_df['success_rate'] > 0) & (coverage_df['success_rate'] < 25)])
    medium_count = len(coverage_df[(coverage_df['success_rate'] >= 25) & (coverage_df['success_rate'] < 75)])
    high_count = len(coverage_df[coverage_df['success_rate'] >= 75])
    
    categories = ['Zero Coverage\n(0%)', 'Low Coverage\n(<25%)', 'Medium Coverage\n(25-75%)', 'High Coverage\n(≥75%)']
    counts = [zero_count, low_count, medium_count, high_count]
    colors = ['#ff4444', '#ffaa44', '#44aaff', '#44ff44']
    
    axes[1, 0].pie(counts, labels=categories, colors=colors, autopct='%1.1f%%', startangle=90)
    axes[1, 0].set_title('Coverage Categories Distribution')
    
    # 4. Top 15 worst performing districts
    worst_15 = coverage_df.head(15)
    y_pos = np.arange(len(worst_15))
    bars = axes[1, 1].barh(y_pos, worst_15['success_rate'], color='lightcoral', alpha=0.7)
    axes[1, 1].set_yticks(y_pos)
    axes[1, 1].set_yticklabels([f"{row['sa2_name'][:30]}..." if len(row['sa2_name']) > 30 
                               else row['sa2_name'] for _, row in worst_15.iterrows()], fontsize=8)
    axes[1, 1].set_xlabel('Success Rate (%)')
    axes[1, 1].set_title('15 Worst Performing Districts')
    axes[1, 1].grid(True, alpha=0.3, axis='x')
    
    # Add value labels on bars
    for i, bar in enumerate(bars):
        width = bar.get_width()
        axes[1, 1].text(width + 1, bar.get_y() + bar.get_height()/2, 
                       f'{width:.1f}%', ha='left', va='center', fontsize=8)
    
    plt.tight_layout()
    
    # Save the plot
    output_path = "data/analysis/street_view_coverage_analysis.png"
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"   • Visualization saved to: {output_path}")
    
    plt.show()

def main():
    """Main analysis function."""
    print("🔍 Street View Coverage Analysis")
    print("=" * 50)
    
    try:
        # Run the analysis
        coverage_df = analyze_street_view_coverage()
        
        # Create visualizations
        create_coverage_visualizations(coverage_df)
        
        print("\n✅ Analysis completed successfully!")
        
    except Exception as e:
        print(f"\n❌ Error during analysis: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
