"""
Livability Recommendations System
Creates personalized suburb recommendations for different target audiences
based on weighted scoring of various factors.
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler
import warnings
warnings.filterwarnings('ignore')

def load_and_clean_data():
    """Load and clean the property data"""
    print("Loading and cleaning data...")
    
    df = pd.read_csv('rentals_with_sa2_jason_crime_2025_clean.csv')
    print(f"Original dataset: {len(df)} properties")
    
    # Clean data - remove extreme outliers
    df_clean = df[
        (df['weekly_rent'] > 100) & 
        (df['weekly_rent'] < 5000) &
        (df['weekly_rent'].notna())
    ].copy()
    
    print(f"After cleaning: {len(df_clean)} properties")
    
    # Fill missing values
    df_clean['crime_rate_2025'] = df_clean['crime_rate_2025'].fillna(df_clean['crime_rate_2025'].median())
    df_clean['nearest_secondary_school_rank_2024'] = df_clean['nearest_secondary_school_rank_2024'].fillna(100)
    
    return df_clean

def create_livability_scores(df):
    """Create livability scores for different target audiences"""
    print("Creating livability scores...")
    
    # Aggregate data by suburb (SA2)
    suburb_data = df.groupby(['SA2_CODE_2021', 'suburb']).agg({
        'weekly_rent': 'median',
        'nearest_secondary_school_rank_2024': 'mean',
        'nearest_secondary_school_distance_km': 'mean',
        'count_secondary_schools_within_1_5km': 'mean',
        'min_distance_km_to_commercial_areas': 'mean',
        'count_within_1_5km_commercial_areas': 'mean',
        'min_distance_km_to_dining_entertainment': 'mean',
        'count_within_1_5km_dining_entertainment': 'mean',
        'min_distance_km_to_healthcare_facilities': 'mean',
        'count_within_1_5km_healthcare_facilities': 'mean',
        'min_distance_km_to_recreation_facilities': 'mean',
        'count_within_1_5km_recreation_facilities': 'mean',
        'min_distance_km_to_transport_hubs': 'mean',
        'count_within_1_5km_transport_hubs': 'mean',
        'min_distance_km_to_essential_services': 'mean',
        'count_within_1_5km_essential_services': 'mean',
        'pop_density_p_km2': 'mean',
        'Median_tot_hhd_inc_weekly': 'mean',
        'crime_rate_2025': 'mean',
        'lat': 'mean',
        'lon': 'mean'
    }).reset_index()
    
    print(f"Suburb data: {len(suburb_data)} suburbs")
    
    # Normalize all variables to 0-1 scale (higher is better)
    scaler = MinMaxScaler()
    
    # Variables where lower is better (distance, crime rate, school rank)
    lower_better_cols = [
        'nearest_secondary_school_rank_2024',
        'nearest_secondary_school_distance_km',
        'min_distance_km_to_commercial_areas',
        'min_distance_km_to_dining_entertainment',
        'min_distance_km_to_healthcare_facilities',
        'min_distance_km_to_recreation_facilities',
        'min_distance_km_to_transport_hubs',
        'min_distance_km_to_essential_services',
        'crime_rate_2025'
    ]
    
    # Variables where higher is better
    higher_better_cols = [
        'count_secondary_schools_within_1_5km',
        'count_within_1_5km_commercial_areas',
        'count_within_1_5km_dining_entertainment',
        'count_within_1_5km_healthcare_facilities',
        'count_within_1_5km_recreation_facilities',
        'count_within_1_5km_transport_hubs',
        'count_within_1_5km_essential_services',
        'Median_tot_hhd_inc_weekly'
    ]
    
    # Normalize lower-is-better variables (invert them)
    for col in lower_better_cols:
        if col in suburb_data.columns:
            suburb_data[f'{col}_norm'] = 1 - scaler.fit_transform(suburb_data[[col]])
    
    # Normalize higher-is-better variables
    for col in higher_better_cols:
        if col in suburb_data.columns:
            suburb_data[f'{col}_norm'] = scaler.fit_transform(suburb_data[[col]])
    
    # Normalize rent (lower is better, but we want affordable)
    suburb_data['weekly_rent_norm'] = 1 - scaler.fit_transform(suburb_data[['weekly_rent']])
    
    # Normalize population density (moderate density is best)
    suburb_data['pop_density_norm'] = 1 - np.abs(scaler.fit_transform(suburb_data[['pop_density_p_km2']]) - 0.5) * 2
    
    return suburb_data

def calculate_livability_scores(suburb_data):
    """Calculate weighted livability scores for different target audiences"""
    print("Calculating livability scores for different target audiences...")
    
    # Define target audiences and their weights
    target_audiences = {
        'families_with_children': {
            'description': 'Families with school-age children',
            'weights': {
                'nearest_secondary_school_rank_2024_norm': 0.25,  # School quality
                'nearest_secondary_school_distance_km_norm': 0.15,  # School proximity
                'count_secondary_schools_within_1_5km_norm': 0.15,  # School options
                'min_distance_km_to_recreation_facilities_norm': 0.10,  # Parks/playgrounds
                'count_within_1_5km_recreation_facilities_norm': 0.10,  # Recreation options
                'min_distance_km_to_essential_services_norm': 0.10,  # Essential services
                'count_within_1_5km_essential_services_norm': 0.05,  # Service availability
                'crime_rate_2025_norm': 0.15,  # Safety
                'weekly_rent_norm': 0.10,  # Affordability
                'pop_density_norm': 0.05  # Not too crowded
            }
        },
        
        'young_professionals': {
            'description': 'Young professionals and singles',
            'weights': {
                'min_distance_km_to_transport_hubs_norm': 0.20,  # Public transport
                'count_within_1_5km_transport_hubs_norm': 0.15,  # Transport options
                'min_distance_km_to_dining_entertainment_norm': 0.20,  # Nightlife/restaurants
                'count_within_1_5km_dining_entertainment_norm': 0.15,  # Entertainment options
                'min_distance_km_to_commercial_areas_norm': 0.15,  # Shopping/work
                'count_within_1_5km_commercial_areas_norm': 0.10,  # Commercial options
                'crime_rate_2025_norm': 0.10,  # Safety
                'weekly_rent_norm': 0.15,  # Affordability
                'pop_density_norm': 0.10  # Urban lifestyle
            }
        },
        
        'seniors_retirees': {
            'description': 'Seniors and retirees',
            'weights': {
                'min_distance_km_to_healthcare_facilities_norm': 0.25,  # Healthcare access
                'count_within_1_5km_healthcare_facilities_norm': 0.20,  # Healthcare options
                'min_distance_km_to_essential_services_norm': 0.20,  # Essential services
                'count_within_1_5km_essential_services_norm': 0.15,  # Service availability
                'min_distance_km_to_recreation_facilities_norm': 0.10,  # Parks/activities
                'count_within_1_5km_recreation_facilities_norm': 0.05,  # Recreation options
                'crime_rate_2025_norm': 0.20,  # Safety
                'weekly_rent_norm': 0.15,  # Affordability
                'pop_density_norm': 0.10  # Not too crowded
            }
        },
        
        'budget_conscious': {
            'description': 'Budget-conscious renters',
            'weights': {
                'weekly_rent_norm': 0.40,  # Affordability (most important)
                'min_distance_km_to_essential_services_norm': 0.15,  # Essential services
                'count_within_1_5km_essential_services_norm': 0.10,  # Service availability
                'min_distance_km_to_transport_hubs_norm': 0.15,  # Public transport
                'count_within_1_5km_transport_hubs_norm': 0.10,  # Transport options
                'crime_rate_2025_norm': 0.15,  # Safety
                'pop_density_norm': 0.05  # Not too crowded
            }
        },
        
        'luxury_lifestyle': {
            'description': 'Luxury lifestyle seekers',
            'weights': {
                'Median_tot_hhd_inc_weekly_norm': 0.20,  # High-income area
                'nearest_secondary_school_rank_2024_norm': 0.20,  # Good schools
                'min_distance_km_to_dining_entertainment_norm': 0.15,  # Fine dining
                'count_within_1_5km_dining_entertainment_norm': 0.15,  # Entertainment options
                'min_distance_km_to_recreation_facilities_norm': 0.10,  # Recreation
                'count_within_1_5km_recreation_facilities_norm': 0.05,  # Recreation options
                'crime_rate_2025_norm': 0.20,  # Safety
                'pop_density_norm': 0.10  # Not too crowded
            }
        }
    }
    
    # Calculate scores for each target audience
    for audience, config in target_audiences.items():
        print(f"Calculating scores for: {config['description']}")
        
        score = 0
        total_weight = 0
        
        for factor, weight in config['weights'].items():
            if factor in suburb_data.columns:
                score += suburb_data[factor] * weight
                total_weight += weight
        
        suburb_data[f'{audience}_score'] = score / total_weight if total_weight > 0 else 0
    
    return suburb_data, target_audiences

def generate_recommendations(suburb_data, target_audiences, top_n=10):
    """Generate top recommendations for each target audience"""
    print(f"Generating top {top_n} recommendations for each target audience...")
    
    recommendations = {}
    
    for audience, config in target_audiences.items():
        score_col = f'{audience}_score'
        
        # Get top suburbs for this audience
        top_suburbs = suburb_data.nlargest(top_n, score_col)[
            ['suburb', 'weekly_rent', 'nearest_secondary_school_rank_2024', 
             'crime_rate_2025', 'Median_tot_hhd_inc_weekly', score_col]
        ].copy()
        
        # Add key metrics
        top_suburbs['avg_rent'] = top_suburbs['weekly_rent'].round(0)
        top_suburbs['school_rank'] = top_suburbs['nearest_secondary_school_rank_2024'].round(1)
        top_suburbs['crime_rate'] = top_suburbs['crime_rate_2025'].round(0)
        top_suburbs['household_income'] = top_suburbs['Median_tot_hhd_inc_weekly'].round(0)
        top_suburbs['livability_score'] = (top_suburbs[score_col] * 100).round(1)
        
        # Clean up columns
        recommendations[audience] = top_suburbs[[
            'suburb', 'avg_rent', 'school_rank', 'crime_rate', 
            'household_income', 'livability_score'
        ]].copy()
        
        print(f"\n=== TOP {top_n} SUBURBS FOR {config['description'].upper()} ===")
        for idx, row in top_suburbs.iterrows():
            print(f"{row['suburb']:<20} | Rent: ${row['avg_rent']:>6.0f} | School: {row['school_rank']:>5.1f} | Crime: {row['crime_rate']:>6.0f} | Income: ${row['household_income']:>6.0f} | Score: {row['livability_score']:>5.1f}")
    
    return recommendations

def create_detailed_analysis(suburb_data, target_audiences):
    """Create detailed analysis and insights"""
    print("\n=== DETAILED LIVABILITY ANALYSIS ===")
    
    # Overall statistics
    print(f"Total suburbs analyzed: {len(suburb_data)}")
    print(f"Average rent: ${suburb_data['weekly_rent'].median():.0f}")
    print(f"Average school rank: {suburb_data['nearest_secondary_school_rank_2024'].mean():.1f}")
    print(f"Average crime rate: {suburb_data['crime_rate_2025'].mean():.0f}")
    print(f"Average household income: ${suburb_data['Median_tot_hhd_inc_weekly'].mean():.0f}")
    
    # Score distributions
    print("\n=== LIVABILITY SCORE DISTRIBUTIONS ===")
    for audience, config in target_audiences.items():
        score_col = f'{audience}_score'
        scores = suburb_data[score_col]
        print(f"{config['description']:<25}: Min={scores.min():.3f}, Max={scores.max():.3f}, Mean={scores.mean():.3f}")
    
    # Find best overall suburbs
    print("\n=== BEST OVERALL SUBURBS (HIGH SCORES ACROSS ALL AUDIENCES) ===")
    overall_scores = suburb_data[[f'{audience}_score' for audience in target_audiences.keys()]].mean(axis=1)
    suburb_data['overall_score'] = overall_scores
    
    best_overall = suburb_data.nlargest(10, 'overall_score')[
        ['suburb', 'weekly_rent', 'nearest_secondary_school_rank_2024', 
         'crime_rate_2025', 'overall_score']
    ]
    
    for idx, row in best_overall.iterrows():
        print(f"{row['suburb']:<20} | Rent: ${row['weekly_rent']:>6.0f} | School: {row['nearest_secondary_school_rank_2024']:>5.1f} | Crime: {row['crime_rate_2025']:>6.0f} | Overall: {row['overall_score']:>5.3f}")

def main():
    """Main function to run the livability analysis"""
    print("=== LIVABILITY RECOMMENDATIONS SYSTEM ===")
    print()
    
    # Load and clean data
    df = load_and_clean_data()
    
    # Create suburb-level data
    suburb_data = create_livability_scores(df)
    
    # Calculate livability scores
    suburb_data, target_audiences = calculate_livability_scores(suburb_data)
    
    # Generate recommendations
    recommendations = generate_recommendations(suburb_data, target_audiences, top_n=10)
    
    # Create detailed analysis
    create_detailed_analysis(suburb_data, target_audiences)
    
    # Save results
    suburb_data.to_csv('suburb_livability_scores.csv', index=False)
    print(f"\nSaved: suburb_livability_scores.csv")
    
    # Save recommendations
    for audience, recs in recommendations.items():
        recs.to_csv(f'livability_recommendations_{audience}.csv', index=False)
        print(f"Saved: livability_recommendations_{audience}.csv")
    
    print("\n=== ANALYSIS COMPLETE ===")
    print("Created personalized suburb recommendations for 5 target audiences:")
    print("1. Families with children (school-focused)")
    print("2. Young professionals (transport & entertainment)")
    print("3. Seniors/retirees (healthcare & safety)")
    print("4. Budget-conscious (affordability-focused)")
    print("5. Luxury lifestyle (high-end amenities)")

if __name__ == "__main__":
    main()
