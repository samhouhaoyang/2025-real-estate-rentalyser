# Livability Recommendations

This folder contains livability analysis scripts and interactive applications for property recommendations.

## 📁 Required Files to Add

To run the livability analysis scripts in this folder, you need to add the following files:

### **Core Data Files:**
- `All Scores Final.csv` - **Main dataset** (already present)
- `suburb_livability_scores.csv` - **Livability scores** (already present)

### **External Dependencies:**
- `rentals_with_sa2_jason_crime_2025_clean.csv` - **Property data with crime rates** (from Data Engineering folder)
- `rentals_with_sa2_satellite_features_stageC_merged.csv` - **Stage C dataset with satellite features** (from Preliminary Analysis folder)

## 🔧 Analysis Scripts

### **Livability Scoring:**
- `livability_recommendations.py` - Original livability scoring algorithm
- `livability_recommendations_updated.py` - Updated livability scoring with improvements

### **Interactive Applications:**
- `generate_interactive_html.py` - Generates the interactive HTML application
- `interactive_livability_complete.html` - **Main interactive app** (649 suburbs, full functionality)

### **Output Files:**
- `Family with Children.csv` - Top 10 suburbs for families
- `Seniors.csv` - Top 10 suburbs for seniors & retirees
- `Young residents.csv` - Top 10 suburbs for young professionals

## 🚀 Running the Analysis

### **Prerequisites:**
```bash
pip install pandas numpy matplotlib seaborn plotly streamlit
```

### **Generate Livability Scores:**
```bash
# Run original livability analysis
python livability_recommendations.py

# Run updated livability analysis
python livability_recommendations_updated.py
```

### **Generate Interactive App:**
```bash
# Generate interactive HTML application
python generate_interactive_html.py
```

### **View Results:**
- **CSV files**: Top recommendations for each target audience
- **HTML file**: Interactive application (open in web browser)

## 🎯 Target Audiences

### **👨‍👩‍👧‍👦 Families with Children**
- **Weighting**: School Quality (30%), Safety (15%), Affordability (15%)
- **Focus**: Education, safety, family amenities

### **👴👵 Seniors & Retirees**
- **Weighting**: Healthcare (35%), Convenience (20%), Quiet Living (25%)
- **Focus**: Medical access, low-density areas, convenience

### **👨‍💼👩‍💼 Young Professionals**
- **Weighting**: Affordability (45%), Transport (25%), Entertainment (20%)
- **Focus**: Budget-friendly, urban amenities, connectivity

## 🌐 Interactive Features

### **Main HTML App:**
- **Real-time Sliders** - Adjust weightings dynamically
- **Live Updates** - Top 20 changes as you adjust weights
- **Visual Charts** - Score and weight distributions
- **Full Dataset** - All 649 suburbs included
- **No Server Required** - Works offline

## 📊 Output Files

The analysis generates:
- **Target audience CSV files** with top 10 recommendations
- **Interactive HTML application** for dynamic exploration
- **Comprehensive scoring** across all suburbs

## ⚠️ Missing Files

If you encounter errors, ensure you have:
1. **`rentals_with_sa2_jason_crime_2025_clean.csv`** - Property data with crime rates
2. **`rentals_with_sa2_satellite_features_stageC_merged.csv`** - Stage C dataset with satellite features
3. **All required Python packages** installed
4. **Proper file paths** in the scripts (may need adjustment based on your setup)

## 📈 Analysis Overview

This livability analysis provides:
- **Personalized recommendations** for different life stages
- **Interactive exploration** of weighting systems
- **Comprehensive scoring** across multiple factors
- **Real-time customization** of recommendation criteria

The analysis uses advanced scoring algorithms to balance multiple livability factors and provide tailored recommendations for different user groups.