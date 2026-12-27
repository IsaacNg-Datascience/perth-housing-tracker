import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.ensemble import RandomForestRegressor

# ---------- Load the clean data ----------
df = pd.read_csv("data/wa_suburbs_2021_clean.csv")

# ---------- Exclude likely subsidised towns ----------
# Rent under 10% of income is far below normal (most suburbs are 17-22%),
# which usually means company or social housing, not a normal rental market
# Subsidised = rent is a tiny share of income AND the rent itself is low
subsidised = (df["rent_to_income_pct"] < 10) & (df["median_rent_weekly"] < 300)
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

# ---------- Train the linear regression model ----------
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

# ---------- NEW: Random Forest, trained on the SAME split ----------
rf_model = RandomForestRegressor(n_estimators=200, random_state=42)
rf_model.fit(X_train, y_train)
rf_predictions = rf_model.predict(X_test)

print("\n--- Model comparison (on unseen test suburbs) ---")
print("Linear Regression  | error: $", round(mean_absolute_error(y_test, predictions), 1),
      "| R-squared:", round(r2_score(y_test, predictions), 2))
print("Random Forest      | error: $", round(mean_absolute_error(y_test, rf_predictions), 1),
      "| R-squared:", round(r2_score(y_test, rf_predictions), 2))

# Which features did the forest rely on most?
print("\n--- Random Forest feature importance ---")
for feature, importance in zip(features, rf_model.feature_importances_):
    print(feature, ":", round(importance, 2))

# ---------- Compare predicted vs actual rent for every suburb ----------
model_df = model_df.copy()   # fresh copy

# Predict rent for ALL suburbs using the trained model
model_df["predicted_rent"] = model.predict(model_df[features]).round(0)

# Residual = actual - predicted
model_df["difference"] = model_df["median_rent_weekly"] - model_df["predicted_rent"]

columns_to_show = ["suburb", "median_rent_weekly", "predicted_rent", "difference"]

print("\n--- Pricier than expected (actual rent ABOVE prediction) ---")
print(model_df.nlargest(10, "difference")[columns_to_show])

print("\n--- Cheaper than expected (actual rent BELOW prediction) ---")
print(model_df.nsmallest(10, "difference")[columns_to_show])

# Save the results so the web app can use them later
model_df.to_csv("data/wa_suburbs_2021_model.csv", index=False)
print("\nSaved model results to data/wa_suburbs_2021_model.csv")