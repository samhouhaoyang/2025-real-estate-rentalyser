"""
Livability Recommendations System - Updated Logic
Creates personalized suburb recommendations for different target audiences
based on weighted scoring of various factors with penalty systems.
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler
import warnings
warnings.filterwarnings('ignore')

def load_and_clean_data():
    """Load and clean the property data"""
    print("Loading and cleaning data...")
    
    df = pd.read_csv('All Scores Final.csv')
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
    
    # Use the data as is (already aggregated by suburb)
    suburb_data = df.copy()
    
    print(f"Suburb data: {len(suburb_data)} suburbs")
    
    # Normalize all variables to 0-1 scale (higher is better)
    scaler = MinMaxScaler()
    
    # Variables where lower is better (distance, crime rate, school rank)
    lower_better_cols = [
        'nearest_secondary_school_rank_2024',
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
    
    # Create specific normalized columns for the new logic
    suburb_data['school_quality_norm'] = suburb_data['nearest_secondary_school_rank_2024_norm']
    suburb_data['safety_norm'] = suburb_data['crime_rate_2025_norm']
    suburb_data['school_access_norm'] = suburb_data['count_secondary_schools_within_1_5km_norm']
    suburb_data['healthcare_norm'] = suburb_data['count_within_1_5km_healthcare_facilities_norm']
    suburb_data['commercial_norm'] = suburb_data['count_within_1_5km_commercial_areas_norm']
    suburb_data['recreation_norm'] = suburb_data['count_within_1_5km_recreation_facilities_norm']
    suburb_data['transport_norm'] = suburb_data['count_within_1_5km_transport_hubs_norm']
    suburb_data['entertainment_norm'] = suburb_data['count_within_1_5km_dining_entertainment_norm']
    suburb_data['essential_norm'] = suburb_data['count_within_1_5km_essential_services_norm']
    suburb_data['rent_norm'] = suburb_data['weekly_rent_norm']
    
    # Healthcare corrected normalization (0 healthcare = 0 score)
    def healthcare_corrected_norm(x):
        if x == 0:
            return 0
        else:
            return np.log10(x + 1) / np.log10(25000)
    
    suburb_data['healthcare_corrected_norm'] = suburb_data['count_within_1_5km_healthcare_facilities'].apply(healthcare_corrected_norm)
    
    # Convenience score (commercial + entertainment + transport + essential)
    suburb_data['convenience_norm'] = np.minimum(1, (
        suburb_data['count_within_1_5km_commercial_areas'] + 
        suburb_data['count_within_1_5km_dining_entertainment'] + 
        suburb_data['count_within_1_5km_transport_hubs'] + 
        suburb_data['count_within_1_5km_essential_services']
    ) / 700000)
    
    # Population density for seniors (quiet living)
    def density_quiet_norm(x):
        if x <= 500:
            return 1.0
        elif x <= 1000:
            return 0.8
        elif x <= 2000:
            return 0.6
        else:
            return 0.2
    
    suburb_data['density_quiet_norm'] = suburb_data['pop_density_p_km2'].apply(density_quiet_norm)
    
    return suburb_data

def calculate_penalties(suburb_data):
    """Calculate penalty scores for families and young professionals"""
    print("Calculating penalty scores...")
    
    # Families penalty system
    families_penalty = np.zeros(len(suburb_data))
    
    # No schools penalty (30%)
    no_schools = suburb_data['count_secondary_schools_within_1_5km'] == 0
    families_penalty[no_schools] += 0.30
    
    # No healthcare penalty (20%)
    no_healthcare = suburb_data['count_within_1_5km_healthcare_facilities'] == 0
    families_penalty[no_healthcare] += 0.20
    
    # No commercial penalty (15%)
    no_commercial = suburb_data['count_within_1_5km_commercial_areas'] == 0
    families_penalty[no_commercial] += 0.15
    
    # No recreation penalty (10%)
    no_recreation = suburb_data['count_within_1_5km_recreation_facilities'] == 0
    families_penalty[no_recreation] += 0.10
    
    # Cap at 50% maximum
    families_penalty = np.minimum(families_penalty, 0.50)
    
    # Young professionals penalty system
    young_prof_penalty = np.zeros(len(suburb_data))
    
    # No transport penalty (50%)
    no_transport = suburb_data['count_within_1_5km_transport_hubs'] == 0
    young_prof_penalty[no_transport] += 0.50
    
    # Low transport penalty (30%)
    low_transport = (suburb_data['count_within_1_5km_transport_hubs'] > 0) & (suburb_data['count_within_1_5km_transport_hubs'] < 100)
    young_prof_penalty[low_transport] += 0.30
    
    # No entertainment penalty (40%)
    no_entertainment = suburb_data['count_within_1_5km_dining_entertainment'] == 0
    young_prof_penalty[no_entertainment] += 0.40
    
    # Low entertainment penalty (20%)
    low_entertainment = (suburb_data['count_within_1_5km_dining_entertainment'] > 0) & (suburb_data['count_within_1_5km_dining_entertainment'] < 50)
    young_prof_penalty[low_entertainment] += 0.20
    
    # No commercial penalty (20%)
    no_commercial = suburb_data['count_within_1_5km_commercial_areas'] == 0
    young_prof_penalty[no_commercial] += 0.20
    
    # Cap at 80% maximum
    young_prof_penalty = np.minimum(young_prof_penalty, 0.80)
    
    suburb_data['families_penalty'] = families_penalty
    suburb_data['young_prof_penalty'] = young_prof_penalty
    
    return suburb_data

def calculate_livability_scores(suburb_data):
    """Calculate weighted livability scores for different target audiences"""
    print("Calculating livability scores for different target audiences...")
    
    # Calculate scores for each target audience
    scores = {}
    
    # Families with Children Score
    print("Calculating scores for: Families with Children")
    families_score = (
        suburb_data['rent_norm'] * 0.15 +
        suburb_data['school_quality_norm'] * 0.30 +
        suburb_data['safety_norm'] * 0.15 +
        suburb_data['school_access_norm'] * 0.10 +
        suburb_data['healthcare_norm'] * 0.08 +
        suburb_data['commercial_norm'] * 0.08 +
        suburb_data['recreation_norm'] * 0.06 +
        suburb_data['transport_norm'] * 0.04 +
        suburb_data['essential_norm'] * 0.04
    ) * (1 - suburb_data['families_penalty']) * 100
    
    scores['families_with_children'] = families_score
    
    # Young Professionals Score
    print("Calculating scores for: Young Professionals")
    young_score = (
        suburb_data['rent_norm'] * 0.45 +
        suburb_data['transport_norm'] * 0.25 +
        suburb_data['entertainment_norm'] * 0.20 +
        suburb_data['commercial_norm'] * 0.10
    ) * (1 - suburb_data['young_prof_penalty']) * 100
    
    scores['young_professionals'] = young_score
    
    # Seniors Score
    print("Calculating scores for: Seniors & Retirees")
    seniors_score = (
        suburb_data['healthcare_corrected_norm'] * 0.35 +
        suburb_data['convenience_norm'] * 0.20 +
        suburb_data['density_quiet_norm'] * 0.25 +
        suburb_data['rent_norm'] * 0.20
    ) * 100
    
    scores['seniors_retirees'] = seniors_score
    
    # Add scores to dataframe
    for audience, score in scores.items():
        suburb_data[f'{audience}_score'] = score
    
    return suburb_data

def generate_recommendations(suburb_data):
    """Generate top 10 recommendations for each audience"""
    print("Generating top 10 recommendations...")
    
    audiences = {
        'families_with_children': 'Family with Children',
        'young_professionals': 'Young residents',
        'seniors_retirees': 'Seniors'
    }
    
    for audience_key, filename in audiences.items():
        print(f"Generating recommendations for: {filename}")
        
        # Get top 10 suburbs for this audience
        top_10 = suburb_data.nlargest(10, f'{audience_key}_score')[
            ['suburb', f'{audience_key}_score', 'weekly_rent', 'nearest_secondary_school_rank_2024', 
             'crime_rate_2025', 'count_within_1_5km_healthcare_facilities', 
             'count_secondary_schools_within_1_5km', 'count_within_1_5km_transport_hubs',
             'count_within_1_5km_dining_entertainment', 'count_within_1_5km_commercial_areas']
        ].copy()
        
        # Add rank
        top_10['rank'] = range(1, 11)
        
        # Reorder columns
        cols = ['rank', 'suburb', f'{audience_key}_score'] + [col for col in top_10.columns if col not in ['rank', 'suburb', f'{audience_key}_score']]
        top_10 = top_10[cols]
        
        # Save to CSV
        top_10.to_csv(f'{filename}.csv', index=False)
        print(f"Saved {filename}.csv with {len(top_10)} recommendations")
        
        # Print top 3 for verification
        print(f"Top 3 for {filename}:")
        for i, row in top_10.head(3).iterrows():
            print(f"  {row['rank']}. {row['suburb']} (Score: {row[f'{audience_key}_score']:.1f})")
        print()

def main():
    """Main function to run the livability recommendations system"""
    print("=== Livability Recommendations System - Updated Logic ===")
    
    # Load and clean data
    df = load_and_clean_data()
    
    # Create normalized scores
    suburb_data = create_livability_scores(df)
    
    # Calculate penalties
    suburb_data = calculate_penalties(suburb_data)
    
    # Calculate livability scores
    suburb_data = calculate_livability_scores(suburb_data)
    
    # Generate recommendations
    generate_recommendations(suburb_data)
    
    print("=== Recommendations Complete ===")
    print("Files generated:")
    print("- Family with Children.csv")
    print("- Young residents.csv") 
    print("- Seniors.csv")

if __name__ == "__main__":
    main()


