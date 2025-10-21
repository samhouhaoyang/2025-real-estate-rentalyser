# Data Engineering Pipeline

This folder contains the complete data engineering pipeline that transforms raw property data into a comprehensive livability dataset with engineered features.

## 📊 Pipeline Overview

### **Stage 1: Raw Data Sources**
- **Property Data**: `rentals_with_sa2_Jason.csv` - Base property dataset with coordinates
- **Crime Data**: `CI_LGAb.xlsx` - Multi-year crime statistics by LGA
- **School Rankings**: `VIC_2017_2024_School_Profile_Merged_WithRanks.csv` - School performance data
- **Facility Data**: Various CSV files for different facility types

### **Stage 2: Feature Engineering**
- **Distance Calculations**: Nearest facilities to each property
- **Count Aggregations**: Number of facilities within 1.5km radius
- **Spatial Joins**: Crime data mapped to property locations
- **School Rankings**: Best school rankings within proximity

### **Stage 3: Data Integration**
- **Spatial Joins**: Crime rates joined to properties via LGA boundaries
- **School Data**: School rankings and distances calculated
- **Facility Proximity**: All amenity distances and counts computed

## 🔧 Key Scripts

### **1. Complete Data Pipeline** (`complete_data_pipeline.py`)
- **Purpose**: End-to-end data processing from raw sources to final dataset
- **Features**: 
  - Loads all raw data sources
  - Calculates distances to all facility types
  - Counts facilities within 1.5km radius
  - Joins crime data spatially
  - Aggregates by suburb for final analysis

### **2. Spatial Join Crime Data** (`spatial_join_crime_data.py`)
- **Purpose**: Joins crime data to property locations
- **Process**:
  - Loads LGA shapefile boundaries
  - Performs spatial join between properties and LGA boundaries
  - Maps crime rates from LGA level to individual properties
  - Handles data type conversions and missing values

### **3. Multi-Year Crime Analysis** (`create_multi_year_sa2_crime_maps.py`)
- **Purpose**: Processes multi-year crime data and creates SA2-level maps
- **Features**:
  - Cleans multi-year crime data from Excel
  - Converts LGA crime rates to SA2 level
  - Generates individual maps for each year (2016-2025)
  - Creates trend analysis across years

### **4. SA2 Map Creation** (`create_sa2_maps.py`)
- **Purpose**: Creates maps using official SA2 boundaries
- **Features**:
  - Downloads and processes ABS SA2 shapefile
  - Creates boundary-style maps with official administrative areas
  - Handles coordinate system transformations

## 📁 Key Data Files

### **Input Data**
- `rentals_with_sa2_Jason.csv` - Base property dataset (11M+ rows)
- `CI_LGAb.xlsx` - Crime data by LGA (2016-2025)
- `VIC_2017_2024_School_Profile_Merged_WithRanks.csv` - School rankings
- `LGA_2025_AUST_GDA2020/` - LGA boundary shapefiles

### **Facility Data**
- `commercial_areas.csv` - Commercial facilities
- `dining_entertainment.csv` - Restaurants and entertainment venues
- `education_facilities.csv` - Schools and educational institutions
- `essential_services.csv` - Essential services (banks, post offices, etc.)
- `healthcare_facilities.csv` - Medical facilities
- `recreation_facilities.csv` - Parks and recreational facilities
- `transport_hubs.csv` - Public transport stations

### **Intermediate Files**
- `rentals_with_sa2_jason_crime_2025_clean.csv` - Cleaned final dataset with all features

### **Final Output**
- `All Scores Final.csv` - Complete dataset with all engineered features (649 suburbs)

## 🎯 Engineered Features

### **Distance Features**
- `min_distance_km_to_commercial_areas` - Nearest commercial facility
- `min_distance_km_to_healthcare_facilities` - Nearest healthcare facility
- `min_distance_km_to_recreation_facilities` - Nearest park/recreation
- `min_distance_km_to_transport_hubs` - Nearest transport station
- `min_distance_km_to_dining_entertainment` - Nearest restaurant/entertainment
- `min_distance_km_to_essential_services` - Nearest essential service
- `nearest_secondary_school_distance_km` - Nearest secondary school

### **Count Features**
- `count_within_1_5km_commercial_areas` - Commercial facilities within 1.5km
- `count_within_1_5km_healthcare_facilities` - Healthcare facilities within 1.5km
- `count_within_1_5km_recreation_facilities` - Recreation facilities within 1.5km
- `count_within_1_5km_transport_hubs` - Transport stations within 1.5km
- `count_within_1_5km_dining_entertainment` - Restaurants/entertainment within 1.5km
- `count_within_1_5km_essential_services` - Essential services within 1.5km
- `count_secondary_schools_within_1_5km` - Secondary schools within 1.5km

### **Quality Features**
- `nearest_secondary_school_rank_2024` - Best school ranking nearby
- `best_secondary_school_within_1_5km_icsea_2024` - ISCEA index of best school
- `crime_rate_2025` - Crime rate for the area

### **Demographic Features**
- `Median_tot_hhd_inc_weekly` - Median household income
- `pop_density_p_km2` - Population density
- `weekly_rent` - Rental prices

## 🚀 Usage

### **Run Complete Pipeline**
```bash
python complete_data_pipeline.py
```

### **Run Individual Components**
```bash
# Spatial join crime data
python spatial_join_crime_data.py

# Multi-year crime analysis
python create_multi_year_sa2_crime_maps.py

# Create SA2 maps
python create_sa2_maps.py
```

## 📈 Data Flow

```
Raw Property Data → Feature Engineering → Spatial Joins → Final Dataset
     ↓                    ↓                    ↓              ↓
Coordinates        Distance/Count        Crime/School    All Scores
                   Calculations          Data Joins      Final.csv
```

## 🔍 Quality Assurance

- **Data Validation**: Checks for missing values and outliers
- **Spatial Accuracy**: Validates coordinate systems and projections
- **Feature Completeness**: Ensures all engineered features are calculated
- **Data Consistency**: Maintains data types and formats across joins

## 📊 Output Statistics

- **Final Dataset**: 649 suburbs with 50+ engineered features
- **Coverage**: All of Victoria with comprehensive amenity data
- **Temporal Range**: Multi-year crime data (2016-2025)
- **Spatial Resolution**: SA2 level (suburb-level) analysis

This pipeline transforms raw property data into a comprehensive livability dataset ready for analysis and recommendations.