# Preliminary Analysis

This folder contains analysis scripts and results for the preliminary data exploration phase.

## 📁 Required Files to Add

To run the analysis scripts in this folder, you need to add the following files:

### **Core Data Files:**
- `rentals_with_sa2_satellite_features_stageC_merged.csv` - **Main dataset** (already present)
- `rentals_with_sa2_jason_crime_2025_clean.csv` - **Alternative dataset** (already present)
- `external_sa2_satellite_features_stageC.csv` - **Satellite features data** (already present)

### **External Dependencies:**
- **NONE** - All required files are already present in this folder

## 🔧 Analysis Scripts

### **Feature Importance Analysis:**
- `extra_trees_feature_importance.py` - Extra Trees feature importance analysis
- `pearson_stageC_correlations.py` - Pearson correlation analysis with Stage C data
- `spearman_stageC_correlations.py` - Spearman correlation analysis with Stage C data

### **Interactive Maps:**
- `interactive_map_selector.html` - Interactive map selector
- Various `victoria_*.html` files - Interactive maps for different variables

## 🚀 Running the Analysis

### **Prerequisites:**
```bash
pip install pandas numpy scikit-learn matplotlib seaborn scipy
```

### **Run Analysis:**
```bash
# Feature importance analysis
python extra_trees_feature_importance.py

# Correlation analysis
python pearson_stageC_correlations.py
python spearman_stageC_correlations.py
```

### **View Results:**
- **PNG files**: Generated plots and visualizations
- **HTML files**: Interactive maps (open in web browser)

## 📊 Output Files

The analysis generates:
- `extra_trees_top20_importance.png` - Feature importance plot
- `pearson_stageC_top20_correlations.png` - Pearson correlations plot
- `spearman_stageC_top20_correlations.png` - Spearman correlations plot
- Various CSV files with detailed results

## ✅ All Files Present

This folder is fully self-contained with all required files:
1. **`external_sa2_satellite_features_stageC.csv`** - Satellite features data ✅
2. **`rentals_with_sa2_satellite_features_stageC_merged.csv`** - Main Stage C dataset ✅
3. **`rentals_with_sa2_jason_crime_2025_clean.csv`** - Alternative dataset ✅
4. **All required Python packages** - Standard data science stack

## 📈 Analysis Overview

This preliminary analysis focuses on:
- **Feature importance** using Extra Trees regressor
- **Correlation analysis** between variables and rental prices
- **Interactive mapping** of key variables across Victoria
- **Statistical relationships** in the property market data

The analysis uses the Stage C dataset which includes satellite-derived features for comprehensive property market analysis.