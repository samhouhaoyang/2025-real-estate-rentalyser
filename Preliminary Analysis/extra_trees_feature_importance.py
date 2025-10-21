#!/usr/bin/env python3
"""
Extra Trees Feature Importance Analysis
Calculates and displays the top 20 feature importance using Extra Trees Regressor.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
import warnings
warnings.filterwarnings('ignore')

def load_and_prepare_data():
    """Load and prepare the Stage C dataset for Extra Trees analysis."""
    print("Loading Stage C dataset for Extra Trees feature importance analysis...")
    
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

def extra_trees_feature_importance():
    """Get top 20 feature importance using Extra Trees Regressor."""
    print("\n🌲 CALCULATING EXTRA TREES FEATURE IMPORTANCE")
    print("=" * 60)
    
    # Load data
    df = load_and_prepare_data()
    if df is None:
        return []
    
    # Select features
    feature_columns, feature_names = select_features(df)
    
    print(f"Analyzing {len(feature_columns)} features")
    
    # Prepare data
    X = df[feature_columns].fillna(df[feature_columns].median())
    y = df['weekly_rent']
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Scale features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Train Extra Trees model
    print("Training Extra Trees model...")
    et_model = ExtraTreesRegressor(
        n_estimators=100,
        max_depth=20,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1
    )
    
    et_model.fit(X_train_scaled, y_train)
    
    # Get feature importance
    importance_scores = et_model.feature_importances_
    
    # Create results
    results = []
    for i, (col, name, importance) in enumerate(zip(feature_columns, feature_names, importance_scores)):
        results.append({
            'feature': col,
            'name': name,
            'importance': importance,
            'rank': i + 1
        })
    
    # Sort by importance
    results.sort(key=lambda x: x['importance'], reverse=True)
    
    # Get top 20
    top20 = results[:20]
    
    print(f"Top 20 Extra Trees feature importance:")
    print("-" * 80)
    
    for i, result in enumerate(top20, 1):
        importance = result['importance']
        strength = "Very High" if importance > 0.05 else "High" if importance > 0.02 else "Medium" if importance > 0.01 else "Low"
        
        print(f"{i:2d}. {result['name']:30} | {importance:6.4f} | {strength:10}")
    
    # Evaluate model performance
    y_pred = et_model.predict(X_test_scaled)
    r2 = r2_score(y_test, y_pred)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    mae = mean_absolute_error(y_test, y_pred)
    
    print(f"\n📊 MODEL PERFORMANCE:")
    print(f"R² Score: {r2:.4f}")
    print(f"RMSE: {rmse:.2f}")
    print(f"MAE: {mae:.2f}")
    
    return top20, et_model, scaler

def create_visualization(top20):
    """Create visualization of top 20 Extra Trees feature importance."""
    print("\n📊 CREATING VISUALIZATION")
    print("=" * 60)
    
    # Create figure
    fig, ax = plt.subplots(figsize=(12, 10))
    
    # Prepare data
    features = [result['name'] for result in top20]
    importances = [result['importance'] for result in top20]
    colors = plt.cm.viridis(np.linspace(0, 1, len(features)))
    
    # Create horizontal bar chart
    bars = ax.barh(range(len(features)), importances, color=colors, alpha=0.8)
    
    # Customize plot
    ax.set_yticks(range(len(features)))
    ax.set_yticklabels(features, fontsize=10)
    ax.set_xlabel('Feature Importance Score', fontsize=12, fontweight='bold')
    ax.set_title('Top 20 Extra Trees Feature Importance\n' + 
                 'Higher scores indicate more important features for predicting rental prices', 
                 fontsize=14, fontweight='bold')
    ax.grid(True, alpha=0.2)
    
    # Add importance values as labels
    for i, (bar, importance) in enumerate(zip(bars, importances)):
        ax.text(bar.get_width() + 0.001, bar.get_y() + bar.get_height()/2, 
                f'{importance:.4f}', va='center', ha='left', fontsize=9)
    
    plt.tight_layout()
    plt.savefig('extra_trees_top20_importance.png', dpi=300, bbox_inches='tight')
    plt.show()

def save_results(top20):
    """Save results to CSV."""
    print("\n💾 SAVING RESULTS")
    print("=" * 60)
    
    # Create DataFrame
    results_df = pd.DataFrame(top20)
    
    # Save to CSV
    results_df.to_csv('extra_trees_top20_importance.csv', index=False)
    print("Results saved to extra_trees_top20_importance.csv")
    
    # Print summary
    print(f"\n📊 SUMMARY:")
    print("=" * 30)
    print(f"Total features analyzed: {len(top20)}")
    print(f"Very High importance (>0.05): {sum(1 for r in top20 if r['importance'] > 0.05)}")
    print(f"High importance (0.02-0.05): {sum(1 for r in top20 if 0.02 <= r['importance'] <= 0.05)}")
    print(f"Medium importance (0.01-0.02): {sum(1 for r in top20 if 0.01 <= r['importance'] < 0.02)}")
    print(f"Low importance (<0.01): {sum(1 for r in top20 if r['importance'] < 0.01)}")
    
    return results_df

def main():
    """Main function to run Extra Trees feature importance analysis."""
    print("🌲 EXTRA TREES FEATURE IMPORTANCE ANALYSIS")
    print("=" * 60)
    
    # Calculate feature importance
    top20, model, scaler = extra_trees_feature_importance()
    
    if len(top20) == 0:
        print("No features found!")
        return
    
    # Create visualization
    create_visualization(top20)
    
    # Save results
    results_df = save_results(top20)
    
    print(f"\n✅ Analysis complete!")
    print(f"Files created:")
    print(f"  - extra_trees_top20_importance.png")
    print(f"  - extra_trees_top20_importance.csv")
    
    return results_df

if __name__ == "__main__":
    main()

