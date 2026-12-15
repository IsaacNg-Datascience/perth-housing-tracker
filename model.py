import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score

# ---------- Load the clean data ----------
df = pd.read_csv("data/wa_suburbs_2021_clean.csv")

# ---------- Exclude likely subsidised towns ----------
# Rent under 10% of income is far below normal (most suburbs are 17-22%),
# which usually means company or social housing, not a normal rental market
subsidised = df["rent_to_income_pct"] < 10
print("Excluded from the model:", df[subsidised]["suburb"].tolist())
model_df = df[~subsidised]
print("Suburbs used for the model:", len(model_df))

# ---------- Choose inputs (X) and the target (y) ----------
features = ["median_household_income_weekly", "median_mortgage_monthly", "median_age"]
X = model_df[features]                  # what the model learns FROM
y = model_df["median_rent_weekly"]      # what the model learns to PREDICT

# ---------- Split into training and testing sets ----------
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# ---------- Train the model ----------
model = LinearRegression()
model.fit(X_train, y_train)

# ---------- Test it on suburbs it has never seen ----------
predictions = model.predict(X_test)
print("\n--- How good is the model? ---")
print("Average error ($/week):", round(mean_absolute_error(y_test, predictions), 1))
print("R-squared:", round(r2_score(y_test, predictions), 2))

# ---------- What did the model learn? ----------
print("\n--- What the model learned ---")
print("Starting value (intercept):", round(model.intercept_, 1))
for feature, coef in zip(features, model.coef_):
    print(feature, ":", round(coef, 3))