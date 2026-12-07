# Hourly Yellow-Cab Pickups in Manhattan and Brooklyn

This project is part of **ADS-506: Applied Time Series Analysis**, in the Applied Data Science Program at the University of San Diego, Shiley-Marcos School of Engineering.

**Project status:** Completed (course project)  
**Team:** Group 5  
**Instructor:** Professor David Hurst  
**Study period:** January 2024–December 2025

## Installation and reproducibility

Clone the repository and run the following commands from its root directory. Access to the repository is required if it is private.

```bash
git clone https://github.com/amirarsalan4543/ADS_506.git
cd ADS_506
python -m venv .venv
```

Activate the environment on macOS/Linux:

```bash
source .venv/bin/activate
```

On Windows PowerShell, use `.venv\Scripts\Activate.ps1` instead. Install the forecasting dependencies and start JupyterLab:

```bash
python -m pip install numpy pandas matplotlib statsmodels jupyterlab
python -m jupyterlab
```

1. Confirm that `data/taxi_hourly_2024_2025.csv` and `data/taxi_hourly_2024_2025_cleaned.csv` are present.
2. Open `brooklyn_forecast.ipynb` and run all cells in order to reproduce Brooklyn's forecasts, accuracy scores, and holdout visualization.
3. Open `manhattan_forecast.ipynb` and run all cells in order to reproduce Manhattan's forecasts, accuracy scores, recorded-observation validation, residual diagnostics, and STL decomposition.
4. The Manhattan notebook exports `manhattan_forecast_results.csv`, `manhattan_validated_results.csv`, `manhattan_final_forecasts.png`, and `manhattan_stl.png`.

The supplied hourly CSVs allow the forecasting analysis to be run without downloading all original trip-level Parquet files. The earlier data-preparation and EDA materials document how the hourly series was constructed. Rebuilding the dataset from scratch requires the original TLC trip records and taxi-zone lookup. The original R EDA uses R, Quarto, `fpp3`, `arrow`, `tidyverse`, and `lubridate`.

## Project introduction and objective

The project compares hourly yellow-cab pickup patterns in Manhattan and Brooklyn and evaluates whether independently fitted forecasting models improve upon simple daily and weekly seasonal naive benchmarks. A citywide or daily aggregate may obscure differences in peak operating hours, seasonal behavior, and longer-term changes in recorded pickup volumes.

The intended audience is taxi fleet dispatchers and transportation planners. The analysis provides a basis for evaluating borough-specific scheduling and calendar-sensitive forecasting strategies. It forecasts recorded pickups, not unmet passenger demand or the optimal number of vehicles to deploy.

## Contributors

- Amir Badeanlo — Brooklyn forecasting analysis, data preparation and EDA contributions, and report development.
- Paule Audrey Dilgarde — Manhattan forecasting analysis, initial data preparation and EDA, and report development.
- Both team members contributed to the interpretation, presentation, and final written report.

## Methods used

- Exploratory data analysis and descriptive statistics
- Data preparation, hourly aggregation, missing-value assessment and linear interpolation
- Distributional assessment and transformation comparison
- Time series visualization and robust STL decomposition (Manhattan)
- Daily (24-hour) and weekly (168-hour) seasonal naive forecasting
- Additive Holt–Winters exponential smoothing with damped trend and daily or weekly seasonality
- ARIMA(1,1,1) with daily and weekly Fourier regressors
- Chronological holdout evaluation using RMSE and MAPE
- Recorded-observation sensitivity analysis, preprocessing leakage check, and residual diagnostics (Manhattan)

## Technologies

- Python: NumPy, pandas, Matplotlib, statsmodels
- JupyterLab / Jupyter Notebook
- R and Quarto for the initial EDA
- Git and GitHub for collaboration and version control
- CSV and Parquet data formats

## Project description

### Data source and preparation

The data come from the [NYC Taxi and Limousine Commission trip record data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page), using yellow taxi records for all 24 months in 2024–2025 and the TLC taxi-zone lookup. The pickup location determines the borough, rather than the trip destination.

The initial extraction contained 89,892,322 trip records. After filtering to the relevant boroughs and reporting periods, 80,324,016 trips were retained. The aggregation produced 34,887 recorded borough-hour observations: 17,456 for Manhattan and 17,431 for Brooklyn. Reindexing and interpolation produced a complete 17,544-hour series for each borough. Abnormally low month-end observations were flagged before interpolation (fewer than 50 pickups in Manhattan or fewer than 5 in Brooklyn, at 19:00 or later on the last day of a month).

### Data dictionary

| File / field | Description |
| --- | --- |
| `taxi_hourly_2024_2025.csv` | Original aggregated hourly observations before gap filling. |
| `Borough` | Pickup borough: Manhattan or Brooklyn. |
| `Hour` | Hourly timestamp used to index the series. |
| `Trips` | Number of recorded pickups in that borough and hour. |
| `taxi_hourly_2024_2025_cleaned.csv` | Wide-format cleaned hourly series; one row per hour. |
| First column / hourly index | Hourly timestamp. |
| `Manhattan` | Manhattan hourly pickup counts after cleaning. |
| `Brooklyn` | Brooklyn hourly pickup counts after cleaning. |

### Research questions

- How do pickup volume, peak hours, trend, and seasonal patterns differ between Manhattan and Brooklyn?
- Can fitted time series models outperform daily and weekly seasonal naive forecasts in each borough?
- Does relative model performance change between an ordinary operating period and the Christmas holiday period?

The working hypothesis is that differences in historical patterns motivate borough-specific model selection and that weekly patterns may be less reliable during unusual calendar periods.

### Forecasting design

Five candidate methods were evaluated in each borough. The Holt–Winters and ARIMA models use the original scale for Manhattan and a square-root transformation for Brooklyn. Brooklyn's transformed forecasts are squared back to pickup counts before evaluation. Two fixed-origin, 336-hour holdouts were used:

- Ordinary period: November 3–16, 2025.
- Holiday period: December 18–31, 2025.

Each model was fit using observations preceding its holdout. Forecasting accuracy was measured with root mean squared error (RMSE) and mean absolute percentage error (MAPE). Manhattan's primary reported scores exclude missing or flagged holdout observations (336 ordinary hours and 331 holiday hours); Brooklyn's scores use the cleaned holdout series.

### Key findings

| Borough | Holdout | Best method by RMSE and MAPE | RMSE | MAPE |
| --- | --- | --- | ---: | ---: |
| Manhattan | Ordinary | Weekly Holt–Winters | 1,055.24 | 26.75% |
| Manhattan | Holiday | ARIMA with daily and weekly Fourier terms | 1,614.05 | 50.25% |
| Brooklyn | Ordinary | ARIMA with daily and weekly Fourier terms | 80.0 | 34.3% |
| Brooklyn | Holiday | Daily Holt–Winters | 106.4 | 41.2% |

Manhattan's activity generally peaks in the early afternoon, while Brooklyn shows an early-morning peak Monday–Thursday and an evening peak on Fridays and weekends. Brooklyn also experienced substantial growth in recorded monthly pickups during the study period. Both boroughs' best-performing fitted models beat the seasonal naive benchmarks in the respective holdouts. The different winners motivate locally tailored forecasting and further evaluation of calendar effects.

### Limitations and next steps

- The hourly dataset does not preserve pickup-zone identifiers; the geographic origins of Brooklyn's early-morning peak and 2025 growth remain unresolved.
- Timestamp conventions and month-end reporting gaps warrant further investigation.
- Holiday indicators, weather, events, additional model specifications, and taxi-zone-level analysis are useful extensions.

## License

No project-specific software license is specified here.

## Acknowledgments

We acknowledge Professor David Hurst for guidance and feedback throughout ADS-506 and the NYC Taxi and Limousine Commission for making the trip records available. Cursor and OpenAI ChatGPT assisted with aspects of coding. See the final report and Manhattan notebook for the analytical details.

## References

- De Livera, A. M., Hyndman, R. J., & Snyder, R. D. (2011). Forecasting time series with complex seasonal patterns using exponential smoothing. *Journal of the American Statistical Association, 106*(496), 1513–1527. https://doi.org/10.1198/jasa.2011.tm09771
- Hyndman, R. J., & Athanasopoulos, G. (2021). *Forecasting: Principles and practice* (3rd ed.). OTexts. https://otexts.com/fpp3/
- Moreira-Matias, L., Gama, J., Ferreira, M., Mendes-Moreira, J., & Damas, L. (2013). Predicting taxi–passenger demand using streaming data. *IEEE Transactions on Intelligent Transportation Systems, 14*(3), 1393–1402. https://doi.org/10.1109/TITS.2013.2262376
- New York City Taxi and Limousine Commission. (n.d.). *TLC trip record data*. https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page
