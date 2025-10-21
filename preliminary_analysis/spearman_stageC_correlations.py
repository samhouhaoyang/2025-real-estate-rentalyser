#!/usr/bin/env python3
"""
Spearman Top 20 Correlations Analysis with Stage C Dataset
Calculates and displays the top 20 Spearman correlations with weekly rent using Stage C data.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import spearmanr
import warnings
warnings.filterwarnings('ignore')

def load_and_prepare_data():
    """Load and prepare the Stage C dataset for Spearman correlation analysis."""
    print("Loading Stage C dataset for Spearman correlation analysis...")
    
    try:
        df = pd.read_csv('rentals_with_sa2_satellite_features_stageC_merged.csv')
        print(f"Loaded Stage C dataset with {len(df)} records")
    except FileNotFoundError:
        print("Stage C dataset not found!")
        return None
    
    # Clean the data
    df = df.dropna(subset=['weekly_rent'])
    df = df[(df['weekly_rent'] > 0) & (df['weekly_rent'] <= 2000)]
    
    print(f"After cleaning: {len(df)} records")
    return df

def select_features(df):
    """Select all available features from Stage C dataset."""
    # Get all numeric columns except weekly_rent
    numeric_columns = df.select_dtypes(include=[np.number]).columns.tolist()
    numeric_columns = [col for col in numeric_columns if col != 'weekly_rent']
    
    # Create meaningful names for the features
    feature_names = []
    for col in numeric_columns:
        # Create readable names
        if 'bedrooms' in col.lower():
            feature_names.append('Bedrooms')
        elif 'bathrooms' in col.lower():
            feature_names.append('Bathrooms')
        elif 'carspaces' in col.lower():
            feature_names.append('Car Spaces')
        elif 'lat' in col.lower():
            feature_names.append('Latitude')
        elif 'lon' in col.lower():
            feature_names.append('Longitude')
        elif 'postcode' in col.lower():
            feature_names.append('Postcode')
        elif 'days_listed' in col.lower():
            feature_names.append('Days Listed')
        elif 'Median_tot_prsnl_inc_weekly' in col:
            feature_names.append('Personal Income')
        elif 'Median_tot_hhd_inc_weekly' in col:
            feature_names.append('Household Income')
        elif 'pop_density_p_km2' in col:
            feature_names.append('Population Density')
        elif 'Tot_P_P' in col:
            feature_names.append('Total Population')
        elif 'prop_both_parents_overseas' in col:
            feature_names.append('Overseas Parents')
        elif 'crime_rate_2025' in col:
            feature_names.append('Crime Rate')
        elif 'nearest_secondary_school_rank_2024' in col:
            feature_names.append('Nearest School Rank')
        elif 'best_secondary_school_within_1_5km_rank_2024' in col:
            feature_names.append('Best School Rank')
        elif 'nearest_secondary_school_icsea_2024' in col:
            feature_names.append('Nearest School ICSEA')
        elif 'best_secondary_school_within_1_5km_icsea_2024' in col:
            feature_names.append('Best School ICSEA')
        elif 'count_secondary_schools_within_1_5km' in col:
            feature_names.append('School Count')
        elif 'min_distance_km_to_commercial_areas' in col:
            feature_names.append('Commercial Distance')
        elif 'count_within_1_5km_commercial_areas' in col:
            feature_names.append('Commercial Count')
        elif 'min_distance_km_to_dining_entertainment' in col:
            feature_names.append('Dining Distance')
        elif 'count_within_1_5km_dining_entertainment' in col:
            feature_names.append('Dining Count')
        elif 'min_distance_km_to_education_facilities' in col:
            feature_names.append('Education Distance')
        elif 'count_within_1_5km_education_facilities' in col:
            feature_names.append('Education Count')
        elif 'min_distance_km_to_essential_services' in col:
            feature_names.append('Essential Distance')
        elif 'count_within_1_5km_essential_services' in col:
            feature_names.append('Essential Count')
        elif 'min_distance_km_to_healthcare_facilities' in col:
            feature_names.append('Healthcare Distance')
        elif 'count_within_1_5km_healthcare_facilities' in col:
            feature_names.append('Healthcare Count')
        elif 'min_distance_km_to_recreation_facilities' in col:
            feature_names.append('Recreation Distance')
        elif 'count_within_1_5km_recreation_facilities' in col:
            feature_names.append('Recreation Count')
        elif 'min_distance_km_to_transport_hubs' in col:
            feature_names.append('Transport Distance')
        elif 'count_within_1_5km_transport_hubs' in col:
            feature_names.append('Transport Count')
        elif 'sa2_noise_frac' in col:
            feature_names.append('Noise Fraction')
        elif 'sa2_built_share' in col:
            feature_names.append('Built Share')
        elif 'sa2_entropy' in col:
            feature_names.append('Entropy')
        elif 'sa2_jsd_vs_global' in col:
            feature_names.append('JSD vs Global')
        elif 'sa2_cls0_frac' in col:
            feature_names.append('Class 0 Fraction')
        elif 'sa2_cls1_frac' in col:
            feature_names.append('Class 1 Fraction')
        elif 'sa2_built_knn_med' in col:
            feature_names.append('Built KNN Median')
        elif 'sa2_built_cent_med' in col:
            feature_names.append('Built Centroid Median')
        elif 'sa2_built_margin_med' in col:
            feature_names.append('Built Margin Median')
        elif 'urbanisation_score_v2' in col:
            feature_names.append('Urbanisation Score')
        else:
            # Use column name as fallback
            feature_names.append(col.replace('_', ' ').title())
    
    return numeric_columns, feature_names

def spearman_top20_correlations():
    """Get top 20 Spearman correlations with weekly rent."""
    print("\n📊 CALCULATING SPEARMAN CORRELATIONS")
    print("=" * 60)
    
    # Load data
    df = load_and_prepare_data()
    if df is None:
        return []
    
    # Select features
    feature_columns, feature_names = select_features(df)
    
    print(f"Analyzing {len(feature_columns)} features")
    
    # Calculate Spearman correlations
    correlations = []
    weekly_rent = df['weekly_rent']
    
    for col, name in zip(feature_columns, feature_names):
        if col in df.columns:
            # Get non-null data
            feature_data = df[col].dropna()
            rent_data = weekly_rent[df[col].notna()]
            
            if len(feature_data) > 10:  # Need sufficient data
                try:
                    corr, p_value = spearmanr(feature_data, rent_data)
                    if not np.isnan(corr):
                        correlations.append({
                            'feature': col,
                            'name': name,
                            'correlation': corr,
                            'p_value': p_value,
                            'abs_correlation': abs(corr),
                            'sample_size': len(feature_data)
                        })
                except:
                    pass
    
    # Sort by absolute correlation
    correlations.sort(key=lambda x: x['abs_correlation'], reverse=True)
    
    # Get top 20
    top20 = correlations[:20]
    
    print(f"Found {len(correlations)} valid correlations")
    print(f"Top 20 Spearman correlations:")
    print("-" * 80)
    
    for i, corr in enumerate(top20, 1):
        strength = "Very Strong" if abs(corr['correlation']) > 0.7 else "Strong" if abs(corr['correlation']) > 0.5 else "Moderate" if abs(corr['correlation']) > 0.3 else "Weak"
        
        print(f"{i:2d}. {corr['name']:30} | {corr['correlation']:6.3f} | {strength:12} | p={corr['p_value']:.3f}")
    
    return top20

def create_visualization(top20):
    """Create visualization of top 20 Spearman correlations."""
    print("\n📊 CREATING VISUALIZATION")
    print("=" * 60)
    
    # Create figure
    fig, ax = plt.subplots(figsize=(12, 10))
    
    # Prepare data
    features = [corr['name'] for corr in top20]
    correlations = [corr['correlation'] for corr in top20]
    colors = ['red' if c < 0 else 'blue' for c in correlations]
    
    # Create horizontal bar chart
    bars = ax.barh(range(len(features)), correlations, color=colors, alpha=0.7)
    
    # Customize plot
    ax.set_yticks(range(len(features)))
    ax.set_yticklabels(features, fontsize=10)
    ax.set_xlabel('Spearman Correlation Coefficient', fontsize=12, fontweight='bold')
    ax.set_title('Top 20 Spearman Correlations with Weekly Rent (Stage C Dataset)\n' + 
                 'Red = Negative Correlation, Blue = Positive Correlation', 
                 fontsize=14, fontweight='bold')
    ax.grid(True, alpha=0.2)
    
    # Add correlation values as labels
    for i, (bar, corr) in enumerate(zip(bars, correlations)):
        ax.text(bar.get_width() + (0.01 if corr > 0 else -0.01), bar.get_y() + bar.get_height()/2, 
                f'{corr:.3f}', va='center', ha='left' if corr > 0 else 'right', fontsize=9)
    
    # Significance indicators removed
    
    plt.tight_layout()
    plt.savefig('spearman_stageC_top20_correlations.png', dpi=300, bbox_inches='tight')
    plt.show()

def save_results(top20):
    """Save results to CSV."""
    print("\n💾 SAVING RESULTS")
    print("=" * 60)
    
    # Create DataFrame
    results_df = pd.DataFrame(top20)
    
    # Save to CSV
    results_df.to_csv('spearman_stageC_top20_correlations.csv', index=False)
    print("Results saved to spearman_stageC_top20_correlations.csv")
    
    # Print summary
    print(f"\n📊 SUMMARY:")
    print("=" * 30)
    print(f"Total features analyzed: {len(top20)}")
    print(f"Strong correlations (|r| > 0.5): {sum(1 for c in top20 if abs(c['correlation']) > 0.5)}")
    print(f"Moderate correlations (0.3 < |r| ≤ 0.5): {sum(1 for c in top20 if 0.3 < abs(c['correlation']) <= 0.5)}")
    print(f"Significant correlations (p < 0.05): {sum(1 for c in top20 if c['p_value'] < 0.05)}")
    
    return results_df

def main():
    """Main function to run Spearman correlation analysis."""
    print("📊 SPEARMAN TOP 20 CORRELATIONS ANALYSIS (STAGE C DATASET)")
    print("=" * 70)
    
    # Calculate correlations
    top20 = spearman_top20_correlations()
    
    if len(top20) == 0:
        print("No correlations found!")
        return
    
    # Create visualization
    create_visualization(top20)
    
    # Save results
    results_df = save_results(top20)
    
    print(f"\n✅ Analysis complete!")
    print(f"Files created:")
    print(f"  - spearman_stageC_top20_correlations.png")
    print(f"  - spearman_stageC_top20_correlations.csv")
    
    return results_df

if __name__ == "__main__":
    main()
