This directory contains Jupyter notebooks for the SARIMAX-based rent forecasting stage.
Ensure that all required data folders are downloaded and placed correctly before running the notebooks.

Data Setup

The required datasets and shapefiles must be downloaded from the provided Google Drive link:
https://drive.google.com/drive/folders/1rHytfkDTYg5P6Lk8v9pQnm5mfnI-5T-E

After extraction, arrange the directory as follows:

forecast_rent_sarimax/
│
├── data/
├── SAL_2021_AUST_GDA2020_SHP/
├── feature_projection.ipynb
├── forecast_validation.ipynb
├── sarimax_model.ipynb
└── prediction_evaluation.ipynb


All notebooks rely on these folders for data loading and spatial mapping.

Notebook Execution Order
1. feature_projection.ipynb

Description:
Projects crime rate and ICSEA data forward in time and merges them with population and median rent data.
Also adds indicators for COVID-19 lockdown periods.

Inputs:

data/median_rent_by_suburb_cleaned.csv

data/suburb_population_projection_with_density_and_crime.csv

data/Education_Data_Cleaned_V1.csv

data/full_median_rent.csv

SAL_2021_AUST_GDA2020_SHP/SAL_2021_AUST_GDA2020.shp

Output:

data/full_median_rent_with_feature_projections.csv

2. forecast_validation.ipynb

Description:
Performs preliminary analysis and validation to identify potential issues with the model forecast and data consistency.

Input:

data/full_median_rent_with_feature_projections.csv

Outputs:

Validation summaries and plots (not saved as files)

Observations and Limitations:
The model has an MAE of 33.06% for rent growth for validation (predict 2022 to 2024). Predictions are biased toward underestimation, with 85.6% of suburbs underestimated.
A structural break is observed during the COVID-19 period, particularly for inner-city areas such as the CBD, where rents dipped sharply after 2020.
This pattern likely explains the bias, and a lockdown indicator is introduced in later modelling to address it.

3. sarimax_model.ipynb

Description:
Trains and runs SARIMAX models to forecast rent from 2025 Q2 to 2028 Q4, storing results for evaluation.

Input:

data/full_median_rent_with_feature_projections.csv

Output:

data/sarimax_forecast.pkl

4. prediction_evaluation.ipynb

Description:
Generates time series plots and geospatial visualizations comparing SARIMAX and MLP model forecasts.

Inputs:

data/full_median_rent_with_feature_projections.csv

data/sarimax_forecast.pkl

data/mlp_forecast.csv

SAL_2021_AUST_GDA2020_SHP/SAL_2021_AUST_GDA2020.shp

Outputs:
All visualizations are saved to the
forecast_rent_interactive_map/ directory (located at the same level as this folder).

Notes

Run all notebooks from within this directory to maintain relative paths.

Keep the shapefile folder intact for geospatial analysis.