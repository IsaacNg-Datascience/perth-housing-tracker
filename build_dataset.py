import pandas as pd

# ---------- 1. File locations ----------
g02_path = "data/2021_GCP_SAL_for_WA_short-header/2021 Census GCP Suburbs and Localities for WA/2021Census_G02_WA_SAL.csv"
g01_path = "data/2021_GCP_SAL_for_WA_short-header/2021 Census GCP Suburbs and Localities for WA/2021Census_G01_WA_SAL.csv" 
lookup_path = "data/2021_GCP_SAL_for_WA_short-header/Metadata/2021Census_geog_desc_1st_2nd_3rd_release.xlsx"

# ---------- 2. Load the files ----------
census = pd.read_csv(g02_path)
lookup = pd.read_excel(lookup_path, sheet_name="2021_ASGS_Non_ABS_Structures")
population = pd.read_csv(g01_path, usecols=["SAL_CODE_2021", "Tot_P_P"])

# ---------- 3. Keep only the suburb rows ----------
suburbs = lookup[lookup["ASGS_Structure"] == "SAL"]
suburbs = suburbs[["Census_Code_2021", "Census_Name_2021"]]
suburbs = suburbs.rename(columns={
    "Census_Code_2021": "SAL_CODE_2021",
    "Census_Name_2021": "suburb"
})

# ---------- 4. Join everything together ----------
merged = census.merge(suburbs, on="SAL_CODE_2021", how="left")     
merged = merged.merge(population, on="SAL_CODE_2021", how="left")   

print("Merged table size:", merged.shape)
print(merged[["SAL_CODE_2021", "suburb", "Median_rent_weekly", "Tot_P_P"]].head(10))

# ---------- 5. Check for problems ----------
print("\n--- Checking for problems ---")
print("Missing suburb names:", merged["suburb"].isna().sum())
print("Suburbs with rent = 0:", (merged["Median_rent_weekly"] == 0).sum())
print("Suburbs with income = 0:", (merged["Median_tot_hhd_inc_weekly"] == 0).sum())
print("Suburbs with under 1,000 people:", (merged["Tot_P_P"] < 1000).sum())

has_wa = merged["suburb"].str.contains("(WA)", regex=False)
print("Names containing '(WA)':", has_wa.sum())

# ---------- 6. Clean the data ----------
clean = merged.copy()   # the photocopy is taken AFTER population was added

clean["suburb"] = clean["suburb"].str.replace(" (WA)", "", regex=False)
clean = clean.dropna(subset=["suburb"])
clean = clean[(clean["Median_rent_weekly"] > 0) & (clean["Median_tot_hhd_inc_weekly"] > 0)]
clean = clean[clean["Tot_P_P"] >= 1000]

# ---------- 7. Add the affordability column ----------
clean["rent_to_income_pct"] = (
    clean["Median_rent_weekly"] / clean["Median_tot_hhd_inc_weekly"] * 100
).round(1)

# ---------- 8. Keep and rename the useful columns ----------
clean = clean[[
    "SAL_CODE_2021", "suburb", "Median_rent_weekly",
    "Median_tot_hhd_inc_weekly", "Median_mortgage_repay_monthly",
    "Median_age_persons", "rent_to_income_pct", "Tot_P_P"
]]
clean = clean.rename(columns={
    "SAL_CODE_2021": "sal_code",
    "Median_rent_weekly": "median_rent_weekly",
    "Median_tot_hhd_inc_weekly": "median_household_income_weekly",
    "Median_mortgage_repay_monthly": "median_mortgage_monthly",
    "Median_age_persons": "median_age",
    "Tot_P_P": "population"
})

# ---------- 9. Report and save (always LAST) ----------
print("\n--- Cleaning results ---")
print("Rows before cleaning:", len(merged))
print("Rows after cleaning:", len(clean))
print("Rows removed:", len(merged) - len(clean))

print("\nTop 5 most expensive suburbs by rent:")
print(clean.nlargest(5, "median_rent_weekly")[["suburb", "median_rent_weekly", "rent_to_income_pct"]])

clean.to_csv("data/wa_suburbs_2021_clean.csv", index=False)
print("\nSaved clean data to data/wa_suburbs_2021_clean.csv")