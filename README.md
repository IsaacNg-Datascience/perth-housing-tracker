# WA Housing & Rent Affordability Tracker

An interactive web app that explores weekly rents and rent affordability across Western Australian suburbs, and uses a machine learning model to find suburbs that are more or less expensive than their profile suggests.

**Live app:** https://perth-housing-tracker-tt348hgscqh8fkd32xaslo.streamlit.app/
![App screenshot](app_screenshot.png)
Built with Python, pandas, scikit-learn and Streamlit, using public data from the ABS 2021 Census.

---

## What the app does

- **Suburb lookup:** pick any suburb to see its median weekly rent, the model's predicted rent and its rent-to-income ratio.
- **Most expensive suburbs:** a chart of the top 10 suburbs by weekly rent.
- **Pricier or cheaper than expected:** suburbs whose actual rent differs most from the model's prediction.
- **Affordability calculator:** enter a weekly household income and a rent limit (% of income) to see which suburbs fit the budget.

## Key findings

- **Most expensive:** Perth's western coastal and riverside suburbs lead, with Dalkeith ($802/week) and City Beach ($750/week) at the top.
- **Pricier than expected:** Gwelup, Brigadoon and City Beach have the highest price different than expected
- **Cheapest:** Pilbara mining towns such as Paraburdoo, Tom Price and Newman show very low rents, which reflects company-subsidised housing rather than a normal rental market.
- **Least affordable:** South West coastal towns such as Busselton, Augusta and Mandurah have the highest rent-to-income ratios (over 30%). Many residents are retirees on lower incomes, which pulls the median household income down.
- Mortgage repayments (correlation 0.74) and household income (0.60) are the strongest predictors of rent; median age has almost no relationship (0.03).

## How it works

```
ABS Census files → build_dataset.py → clean CSV → model.py → model CSV → app.py
```

1. **Data preparation (`build_dataset.py`)**
   - Loads Census table G02 (median rent, income, mortgage, age) and G01 (population) for all 1,701 WA suburbs and localities.
   - Joins suburb names from the ABS geography lookup file using the suburb code.
   - Cleans the data: removes suburbs with missing names or zero rent or income, and strips "(WA)" from names.
   - Keeps only suburbs with at least 1,000 residents, because medians from very small areas are unreliable (one locality showed rent at 155% of income). This leaves 438 suburbs.
   - Adds a rent-to-income column: median weekly rent ÷ median weekly household income × 100.

2. **Analysis (`analysis.py`)**
   - Summary statistics, most and least expensive suburbs, affordability rankings and correlations with rent.

3. **Machine learning (`model.py`)**
   - Excludes likely subsidised towns from the model (rent under 10% of income and under $300/week), leaving 427 suburbs.
   - Splits the data 80/20 into training and test sets.
   - Trains a **linear regression** model to predict median weekly rent from household income, mortgage repayments and median age.
   - Compares predicted and actual rent for every suburb (the residual) to find suburbs priced above or below expectations.

4. **Web app (`app.py`)**
   - A Streamlit app that loads the model results and presents them interactively.

## Model results

| Metric | Result |
|---|---|
| Average error on unseen suburbs (MAE) | about $33/week |
| R² on unseen suburbs | 0.64 |

The model explains about 64% of the variation in rent between suburbs using only three features.

### Linear regression vs Random Forest

I also trained a Random Forest (200 trees) on the same train/test split:

| Model | Average error | R² |
|---|---|---|
| Linear regression | $33.30/week | 0.64 |
| Random Forest | $33.50/week | 0.63 |

Both models performed almost identically, so the app uses linear regression because it is simpler and easier to explain. This suggests that improving accuracy needs better features (such as location or dwelling type) rather than a more complex model.

## Limitations

- **The data is from 2021.** All rents are 2021 Census medians, and current rents are higher. The app labels this clearly.
- **Rent-to-income is an indicator, not an exact measure of rental stress.** It compares median rent with the median income of all households, including owners.
- **The model has no location features.** It does not know about distance to the coast or the CBD, so it tends to underestimate rents in the most expensive suburbs and overestimate them in the cheapest.
- **Small and subsidised areas are filtered out**, so the app does not cover every WA locality.

## Future improvements

- Compare linear regression with a Random Forest model.
- Add more Census features, such as dwelling type and household size.
- Add location data, such as distance to the Perth CBD or the coast.
- Add 2016 and 2026 Census data to show rent growth over time.
- Add a map of suburbs.

## Tech stack

- **Python:** pandas, scikit-learn
- **Web app:** Streamlit, deployed on Streamlit Community Cloud
- **Version control:** Git and GitHub

## Project structure

```
├── app.py               # Streamlit web app
├── build_dataset.py     # Loads, joins and cleans the Census data
├── analysis.py          # Exploratory analysis
├── model.py             # Linear regression model and residuals
├── explore_data.py      # First look at the Census data
├── explore_lookup.py    # First look at the geography lookup file
├── requirements.txt     # Libraries needed to run the app
└── data/
    └── wa_suburbs_2021_model.csv   # Final dataset used by the app
```

## Run it locally

```bash
git clone https://github.com/IsaacNg-Datascience/perth-housing-tracker.git
cd perth-housing-tracker
pip install -r requirements.txt
streamlit run app.py
```

To rebuild the dataset from scratch, download the 2021 Census General Community Profile DataPack for WA Suburbs and Localities from the ABS website into `data/`, then run `build_dataset.py` followed by `model.py` (this also needs `scikit-learn` and `openpyxl`).

## Data source

Australian Bureau of Statistics, 2021 Census of Population and Housing, General Community Profile DataPack (Suburbs and Localities, Western Australia). ABS data is used under the Creative Commons Attribution 4.0 licence.

## Author

**Isaac Nguyen**, Data Science student at the University of Western Australia
[LinkedIn](https://www.linkedin.com/in/minh-n-3546a6377) · [GitHub](https://github.com/IsaacNg-Datascience)
