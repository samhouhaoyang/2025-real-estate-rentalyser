# Melbourne Real Estate Data Analysis Project

## Project Overview

This is a comprehensive Melbourne real estate data analysis project that combines OpenStreetMap (OSM) geographic data with real estate rental data to identify key factors affecting rental prices through statistical analysis methods.

## Project Structure

```
Data_collection/
├── README.md                                    # Project documentation
├── anova_analysis.ipynb                        # Main ANOVA analysis program
├── melbourne_osm_data.ipynb                    # OSM data extraction program
├── melbourne_osm_exact.pbf                     # Melbourne OSM raw data file
├── melbourne_rentals_analysis_data.csv         # Real estate rental analysis dataset
├── anova_outputs/                              # ANOVA analysis output results
│   ├── anova_analysis_summary.png             # ANOVA analysis summary charts
│   ├── categorical_boxplots.png               # Categorical variable box plots
│   ├── correlation_scatter_plots.png          # Correlation scatter plots
│   ├── additional_scatter_plots.png           # Additional scatter plot analysis
│   ├── correlation_heatmap.png                # Correlation heatmap
│   └── anova_analysis_summary_all.png         # Comprehensive analysis charts
└── Geospacial_data/                           # OSM extracted real estate feature data
    ├── REAL_ESTATE_FEATURES_README.md         # Feature data documentation
    ├── education_facilities.csv               # Education facilities data
    ├── transport_hubs.csv                     # Transport hubs data
    ├── healthcare_facilities.csv              # Healthcare facilities data
    ├── commercial_areas.csv                   # Commercial areas data
    ├── recreation_facilities.csv              # Recreation facilities data
    ├── dining_entertainment.csv               # Dining and entertainment data
    ├── essential_services.csv                 # Essential services data
    ├── major_roads.csv                        # Major roads data
    ├── water_features.csv                     # Water features data
    └── industrial_areas.csv                   # Industrial areas data
```

## Dataset Description

### Main Dataset
- **melbourne_rentals_analysis_data.csv**: Contains rental data for 12,376 Melbourne properties, including:
  - Basic property information: rent, bedrooms, bathrooms, parking spaces, property type
  - Geographic location: latitude/longitude coordinates, suburb, postcode
  - Distance to surrounding facilities: minimum distance to various amenities
  - School information: nearest secondary school, school rankings, ICSEA scores
  - Demographics: income levels, population density, crime rates

### OSM Feature Data
Ten categories of real estate-related features extracted from OpenStreetMap (stored in `Geospacial_data/` folder):
1. **Education Facilities** - Schools, universities, libraries
2. **Transport Hubs** - Train stations, bus stops, tram stops
3. **Healthcare Facilities** - Hospitals, clinics, pharmacies
4. **Commercial Areas** - Shopping centers, supermarkets, retail stores
5. **Recreation Facilities** - Parks, sports centers, cinemas
6. **Dining & Entertainment** - Restaurants, cafes, bars
7. **Essential Services** - Banks, post offices, police stations
8. **Major Roads** - Highways, arterial roads
9. **Water Features** - Rivers, lakes, beaches
10. **Industrial Areas** - Industrial zones, waste facilities

## Analysis Methods

### Statistical Analysis Methods
1. **Analysis of Variance (ANOVA)** - Analyze the impact of categorical variables on rent
2. **Correlation Analysis** - Analyze the correlation between continuous variables and rent
3. **Effect Size Calculation** - Assess the actual impact of each variable

### Key Findings

#### Most Important Predictive Factors (Ranked by Importance)

**Continuous Variables (Correlation Coefficients):**
1. **Number of Bathrooms** (r=0.399) - Explains 15.9% of variance
2. **Median Personal Income** (r=0.320) - Explains 10.2% of variance
3. **Median Household Income** (r=0.304) - Explains 9.2% of variance
4. **Best Secondary School Ranking** (r=-0.266) - Explains 7.1% of variance
5. **Number of Bedrooms** (r=0.266) - Explains 7.1% of variance

**Categorical Variables (Effect Sizes):**
1. **Property Type** (η²=0.031) - Explains 3.1% of variance
2. **Nearest Secondary School Type** (η²=0.007) - Explains 0.7% of variance
3. **Best Secondary School Type** (η²=0.007) - Explains 0.7% of variance

#### Key Insights
- **Number of bathrooms** is the strongest predictor, more important than bedrooms
- **Income levels** show strong positive correlation with rent, reflecting affordability
- **School rankings** show negative correlation with rent (lower ranking = higher rent)
- **Property type** significantly affects rent
- **Transport accessibility** (number of transport hubs within 1.5km) is an important factor

## Quick Start

### Step 1: Download Data
1. Visit [Google Drive Data Folder](https://drive.google.com/drive/folders/1FP5WH2mTfijzKFbg3n8uXaTz8-aK3Hk0)
2. Download `melbourne_osm_exact.pbf` (62.2 MB) and `melbourne_rentals_analysis_data.csv` (10.6 MB)
3. Drag and drop files directly into the `Data_collection` folder

### Step 2: Install Dependencies
```bash
pip install pandas numpy scipy matplotlib seaborn statsmodels scikit-learn osmium-tool
```

### Step 3: Run Analysis
```bash
jupyter notebook anova_analysis.ipynb
```

## Data Acquisition and Usage

### Data Download
1. **Access Data Source**:
   - Open [Google Drive Data Folder](https://drive.google.com/drive/folders/1FP5WH2mTfijzKFbg3n8uXaTz8-aK3Hk0)
   - Download the following files to your local `Data_collection` folder:

2. **Required Files**:
   ```
   Data_collection/
   ├── melbourne_osm_exact.pbf                    # OSM raw data (62.2 MB)
   ├── melbourne_rentals_analysis_data.csv       # Real estate analysis data (10.6 MB)
   └── [other project files...]
   ```

3. **File Structure Confirmation**:
   Ensure downloaded files are placed directly in the `Data_collection` folder root directory, forming the following structure:
   ```
   Data_collection/
   ├── melbourne_osm_exact.pbf                    # Downloaded from Google Drive (62.2 MB)
   ├── melbourne_rentals_analysis_data.csv       # Downloaded from Google Drive (10.6 MB)
   ├── anova_analysis.ipynb                      # Project file
   ├── melbourne_osm_data.ipynb                  # Project file
   └── README.md                                  # Documentation
   ```

### ⚠️ Important Notes
- **File Size**: OSM file is large (62.2 MB), download may take several minutes
- **Storage Space**: Ensure sufficient disk space (recommend at least 100MB available)
- **Network Requirements**: Recommend stable internet connection for download

### Environment Setup
```bash
# Install Python dependencies
pip install pandas numpy scipy matplotlib seaborn statsmodels scikit-learn
pip install osmium-tool  # For OSM data processing

# Or use requirements.txt (if provided)
pip install -r requirements.txt
```

### Running Analysis
1. **ANOVA Analysis**:
   ```bash
   jupyter notebook anova_analysis.ipynb
   ```

2. **OSM Data Extraction**:
   ```bash
   jupyter notebook melbourne_osm_data.ipynb
   ```

### Data Preprocessing
- Rent range filtering: $100-$5000/week
- Outlier handling: Remove extreme values
- Missing value handling: Remove records with missing key variables

## Technical Features

### Data Visualization
- **Box Plots**: Show the impact of categorical variables on rent distribution
- **Scatter Plots**: Display linear relationships between continuous variables and rent
- **Heatmaps**: Show correlation relationships between variables
- **Effect Size Plots**: Visually display the importance of each variable

### Statistical Modeling
- F-tests for ANOVA analysis
- Pearson and Spearman correlation coefficients
- Effect size calculations (η² and r²)
- Multiple comparison corrections

## Application Value

### Real Estate Investment
- Identify key factors affecting rent
- Predict rental levels for properties in different locations
- Assess investment return potential

### Urban Planning
- Understand the impact of infrastructure on property prices
- Guide public service facility layout
- Optimize urban development planning

### Academic Research
- Empirical research in real estate economics
- Urban geography analysis
- Statistical methodology application cases
