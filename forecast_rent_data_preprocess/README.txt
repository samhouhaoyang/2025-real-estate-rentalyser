This directory contains Jupyter notebooks for downloading and preprocessing datasets used in the rent forecasting project.
Run the notebooks in the following order to ensure correct data preparation.

1. download_education_data.ipynb

Description:
Downloads data for Victorian schools, including ICSEA (Index of Community Socio-Educational Advantage) and VCE rankings.

Outputs:

data/School_Profile_2008-2024_DataDictionary.xlsx

data/School_Location_2024_DataDictionary.xlsx

data/vce_ranks_<year>.csv

2. download_quarterly_rent.ipynb

Description:
Downloads median rent data from the Victorian Government’s Rental Report (https://www.dffh.vic.gov.au/publications/rental-report)
 and performs basic cleaning.

Outputs:

data/Moving annual median rent by suburb and town - March quarter 2025.xlsx

data/median_rent_by_suburb_cleaned.csv

3. preprocess_education_data.ipynb

Description:
Merges and cleans VCE ranking and ICSEA datasets.

Inputs:

data/School_Profile_2008-2024_DataDictionary.xlsx

data/School_Location_2024_DataDictionary.xlsx

Output:

data/Education_Data_Cleaned.csv

4. merge_median_rent.ipynb

Description:
Combines crime rate, ICSEA, population, and median rent datasets into a unified dataset for analysis.

Inputs:

data/median_rent_by_suburb_cleaned.csv

data/suburb_population_projection_with_density_and_crime.csv

data/Education_Data_Cleaned_V1.csv

Output:

data/full_median_rent.csv

Alternative Option

If you prefer not to run the download notebooks:

Download the complete data package from the provided Google Drive link:
https://drive.google.com/drive/folders/1GfEGdzpsLFTIoH6y9mRsnx8NWU-T4r1x

Place the extracted data folder inside this directory:

forecast_rent_data_preprocess/
│
├── data/
├── download_education_data.ipynb
├── download_quarterly_rent.ipynb
├── preprocess_education_data.ipynb
└── merge_median_rent.ipynb


This allows all notebooks to access the required data directly.

Data Preprocessing Notes

School Names: Standardized to lowercase, punctuation removed, and denominational terms omitted to ensure consistent merging. Some campuses may merge under a single school name, and minor naming variations may require manual review.

ICSEA Imputation: Missing ICSEA values filled using each school’s mean across available years; 12 schools without data were excluded. This assumes ICSEA is relatively stable over time.

Note:
Run all notebooks from this directory to maintain relative paths.
