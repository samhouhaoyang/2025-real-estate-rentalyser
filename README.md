## Real Estate Industry Project 2 (Group 8) (2025)


# 🏙️ Melbourne Rent Price Forecasting Project

The **Melbourne Rent Forecasting Project** is an end-to-end data-driven initiative designed to **analyze and predict residential rent trends across Melbourne suburbs**. With the rapid growth of urban populations, changing housing markets, and socio-economic disparities, accurate rent forecasting has become critical for **investors, policymakers, and urban planners**.

This project leverages **public datasets, geospatial information, and advanced machine learning techniques** to understand the drivers of rent changes, including:

* Socio-economic factors (e.g., ICSEA scores, population density)
* Crime statistics
* Historical rental prices
* Geospatial and satellite-derived features

The repository integrates **data collection, preprocessing, feature engineering, and predictive modeling** (including SARIMAX and MLP models), along with **interactive geospatial visualizations** for suburb-level insights.

By combining **statistical time-series modeling**, **neural network predictions**, and **geo-visual analysis**, this project aims to provide **reliable forecasts of rent growth** and highlight **spatial disparities** across Melbourne.


## ⚙️ Quick Start

Clone the repository and install all dependencies from the combined requirements file:

```bash
# Clone the repository
git clone https://github.com/<your-username>/melbourne_rent_forecasting.git
cd melbourne_rent_forecasting

# (Optional) Create and activate a virtual environment
python -m venv venv
source venv/bin/activate    # On Windows: venv\Scripts\activate

# Install all dependencies
pip install -r Requirements_Combined_Final.txt
```


## 🚀 Getting Started

1. Access the **Google Drive link** provided with this project and **download all required files**.
   - https://drive.google.com/drive/folders/1ADGGsyQeS4CNIh8Wci8nYDyMLHUlBGvd
2. Place each file into the **corresponding folder with the same name** in your local GitHub repository.
3. Once all files are correctly placed, you can run the following scripts locally **in the order specified below**.

---

## 📊 Data Collection

**Run these files in order:**

1. **`melbourne_osm_data.ipynb`**

   * Extracts features from OSM (OpenStreetMap) data.
   * **Outputs:** 10 CSV files in `melbourne_real_estate_features/`

2. **`anova_analysis.ipynb`**

   * Performs statistical analysis on rental data.
   * **Outputs:** Charts and analysis in `anova_outputs/`

---

## 🧩 Data Engineering Pipeline

**Run these files in order:**

1. **`complete_data_pipeline.py`**

   * Processes raw rental data.
   * **Output:** `merged_rental.csv`

2. **`spatial_join_crime_data.py`**

   * Adds crime data to property records.
   * **Output:** `rentals_with_sa2_jason_crime_2025_clean.csv`

3. **`stage_C_emb_merge.ipynb`**

   * Merges satellite features.
   * **Output:** `rentals_with_sa2_satellite_features_stageC_merged.csv`

---

## 📈 Preliminary Analysis

**Run these files in order:**

1. **`extra_trees_feature_importance.py`**

   * Analyzes feature importance using the ExtraTrees model.
   * **Output:** `extra_trees_top20_importance.png`

2. **`pearson_stageC_correlations.py`**

   * Performs Pearson correlation analysis.
   * **Output:** `pearson_stageC_top20_correlations.png`

3. **`spearman_stageC_correlations.py`**

   * Performs Spearman correlation analysis.
   * **Output:** `spearman_stageC_top20_correlations.png`

---

## 🏘️ Livability Analysis

**Run these files in order:**

1. **`livability_recommendations.py`**

   * Creates suburb-level livability scores.
   * **Outputs:** `suburb_livability_scores.csv` and recommendation files.

2. **`generate_interactive_html.py`**

   * Generates an interactive web application for livability results.
   * **Output:** `interactive_livability_complete.html`

---

## 🧠 MLP Model and Demographic Data Processing

**Run these files in order:**

1. **`demographic_data_preprocessing.ipynb`**

   * Processes demographic rental data.
   * **Output:** `rentals_with_sa2_demo.csv`

2. **`population_projection_data_preprocessing.ipynb`**

   * Processes population projection data.
   * **Output:** `suburb_population_projection_with_density_and_crime.csv`

3. **`mlp_model.ipynb`**

   * Trains and evaluates the MLP model.
   * **Output:** `artifact/` folder (contains results, images, model, and processed data)

---

## 🛰️ Vision Feature Extraction

**Run these files in order:**

1. **`geo_visual/src/geo/run_vision_extraction.py`** *(Plan B default)*

   * Runs CLIP feature extraction + PCA to 64D.
   * **Outputs:**

     * `data/analysis/vision/vision_embeddings_min.parquet`
     * `models/vision/sat_pca.joblib`, `models/vision/sv_pca.joblib`

2. *(Optional)* **`geo_visual/src/geo/vision_segmentation.py`**

   * Extracts coarse scene ratios via DeepLabV3.
   * **Output:** `data/analysis/vision/seg/*`

3. *(Optional)* **`geo_visual/src/geo/street_view_coverage_analysis.py`**

   * Summarizes street-view coverage and generates plots.
   * **Output:** `data/analysis/coverage/*`

4. *(Optional)* **`geo_visual/src/geo/analyze_coverage.py`**

   * Generates SA2-level coverage text summary.
   * **Output:** Console/text summary.

---

## 🏫 forecast_rent_data_preprocess

**Run these notebooks in order:**

1. **`download_education_data.ipynb`**

   * Downloads Victorian school data, including ICSEA and VCE rankings.
   * **Outputs:**

     * `data/School_Profile_2008-2024_DataDictionary.xlsx`
     * `data/School_Location_2024_DataDictionary.xlsx`
     * `data/vce_ranks_<year>.csv`

2. **`download_quarterly_rent.ipynb`**

   * Downloads and cleans median rent data from the Victorian Government’s Rental Report.
   * **Outputs:**

     * `data/Moving annual median rent by suburb and town - March quarter 2025.xlsx`
     * `data/median_rent_by_suburb_cleaned.csv`

3. **`preprocess_education_data.ipynb`**

   * Merges and cleans VCE ranking and ICSEA datasets.
   * **Inputs:**

     * `data/School_Profile_2008-2024_DataDictionary.xlsx`
     * `data/School_Location_2024_DataDictionary.xlsx`
   * **Output:** `data/Education_Data_Cleaned.csv`

4. **`merge_median_rent.ipynb`**

   * Combines crime rate, ICSEA, population, and rent datasets into a unified dataset.
   * **Inputs:**

     * `data/median_rent_by_suburb_cleaned.csv`
     * `data/suburb_population_projection_with_density_and_crime.csv`
     * `data/Education_Data_Cleaned_V1.csv`
   * **Output:** `data/full_median_rent.csv`

---

## 📉 forecast_rent_sarimax

**Run these notebooks in order:**

1. **`feature_projection.ipynb`**

   * Projects ICSEA and crime rate data forward and merges with rent and population data.
   * Adds COVID-19 lockdown indicators.
   * **Inputs:**

     * `data/median_rent_by_suburb_cleaned.csv`
     * `data/suburb_population_projection_with_density_and_crime.csv`
     * `data/Education_Data_Cleaned_V1.csv`
     * `data/full_median_rent.csv`
     * `SAL_2021_AUST_GDA2020_SHP/SAL_2021_AUST_GDA2020.shp`
   * **Output:** `data/full_median_rent_with_feature_projections.csv`

2. **`forecast_validation.ipynb`**

   * Validates forecasts and identifies structural issues.
   * **Input:** `data/full_median_rent_with_feature_projections.csv`
   * **Outputs:** Validation summaries and plots (not saved).
   * **Key Observations:**

     * Model MAE: **33.06%** (2022–2024 validation).
     * **85.6%** of suburbs underestimated.
     * Structural break during **COVID-19**, especially in inner-city areas.
     * Lockdown indicator later added to mitigate bias.

3. **`sarimax_model.ipynb`**

   * Trains and runs **SARIMAX models** for forecasting rent (2025 Q2–2028 Q4).
   * **Input:** `data/full_median_rent_with_feature_projections.csv`
   * **Output:** `data/sarimax_forecast.pkl`

4. **`prediction_evaluation.ipynb`**

   * Generates time-series plots and geospatial visualizations comparing **SARIMAX** and **MLP** forecasts.
   * **Inputs:**

     * `data/full_median_rent_with_feature_projections.csv`
     * `data/sarimax_forecast.pkl`
     * `data/mlp_forecast.csv`
     * `SAL_2021_AUST_GDA2020_SHP/SAL_2021_AUST_GDA2020.shp`
   * **Output:** All visualizations saved to the `forecast_rent_interactive_map/` directory.

---

## 🌏 forecast_rent_interactive_map

1. **`interactive_growth_rate_map.html`**

   * Interactive geospatial visualization of **forecasted rent growth rates**.
   * Enables comparison of **historical vs. predicted rent trends** across suburbs.
   * Generated from the `prediction_evaluation.ipynb` notebook in `forecast_rent_sarimax/`.
   * **How to Use:**

     * Open the file in your web browser.
     * No Python environment required; works fully offline.

---

✅ **Tip:** Run all notebooks **from within their respective directories** to maintain correct relative paths.

---
