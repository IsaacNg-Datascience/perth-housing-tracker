import pandas as pd
# Load the CLEAN data we saved in build_dataset.py
df = pd.read_csv("data/wa_suburbs_2021_clean.csv")
print("Number of suburbs:", len(df))

# ---------- Overall summary ----------
print("\n--- Summary statistics ---")
print(df[["median_rent_weekly", "median_household_income_weekly", "rent_to_income_pct"]].describe().round(1))

# ---------- Most and least expensive ----------
print("--- Top 10 most expensive suburbs (weekly rent) ---")
print(df.nlargest(10, "median_rent_weekly")[["suburb", "median_rent_weekly", "rent_to_income_pct"]])

print("\n--- Top 10 cheapest suburbs (weekly rent) ---")
print(df.nsmallest(10, "median_rent_weekly")[["suburb", "median_rent_weekly", "rent_to_income_pct"]])

# ---------- Affordability ----------
print("\n--- Least affordable (highest % of income on rent) ---")
print(df.nlargest(10, "rent_to_income_pct")[["suburb", "median_rent_weekly", "median_household_income_weekly", "rent_to_income_pct"]])

# Rental stress: rent above 30% of household income
stressed = df[df["rent_to_income_pct"] > 30]
print("\nSuburbs where rent is over 30% of income:", len(stressed))
print("That's", round(len(stressed) / len(df) * 100, 1), "% of all suburbs")

# ---------- Relationships (sets up the ML step) ----------
print("\n--- Correlation with rent ---")
print(df[["median_rent_weekly", "median_household_income_weekly",
          "median_mortgage_monthly", "median_age"]].corr()["median_rent_weekly"].round(2))

