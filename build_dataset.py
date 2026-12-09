import pandas as pd
g02_path = r"data/2021_GCP_SAL_for_WA_short-header/2021 Census GCP Suburbs and Localities for WA/2021Census_G02_WA_SAL.csv"
lookup_path = r"data/2021_GCP_SAL_for_WA_short-header/Metadata/2021Census_geog_desc_1st_2nd_3rd_release.xlsx"

census = pd.read_csv(g02_path)
lookup = pd.read_excel(lookup_path, sheet_name="2021_ASGS_Non_ABS_Structures")

# ---------- Keep only the suburb rows ----------
suburbs = lookup[lookup["ASGS_Structure"] == "SAL"]

# Keep only the two columns we need: the code and the name
suburbs = suburbs[["Census_Code_2021", "Census_Name_2021"]]

# Rename them so they're clearer, and so the code column
# has the SAME name as in the census table (needed for joining)
suburbs = suburbs.rename(columns={
    "Census_Code_2021": "SAL_CODE_2021",
    "Census_Name_2021": "suburb"
})

merged = census.merge(suburbs, on="SAL_CODE_2021", how="left")

print("Merged table size:", merged.shape)
print(merged[["SAL_CODE_2021", "suburb", "Median_rent_weekly", "Median_tot_hhd_inc_weekly"]].head(10))

#Checking for problem
print("\n--- Checking for problems ---")
# How many suburbs didn't get a name from the merge?
print("Missing suburb names:", merged["suburb"].isna().sum())

# How many suburbs have a rent of 0 (which really means "no data")?
print("Suburbs with rent = 0:", (merged["Median_rent_weekly"] == 0).sum())

# How many have a household income of 0?
print("Suburbs with income = 0:", (merged["Median_tot_hhd_inc_weekly"] == 0).sum())

# How many names have "(WA)" stuck on the end?
has_wa = merged["suburb"].str.contains("(WA)", regex=False)
print("Names containing '(WA)':", has_wa.sum())

# Show a few examples of those names
print(merged[has_wa]["suburb"].head(10))

# ---------- Clean the data ----------
# Work on a copy, so the original merged table stays untouched
clean = merged.copy()
 
# Remove " (WA)" from the end of suburb names, e.g. "Perth (WA)" -> "Perth"
clean["suburb"] = clean["suburb"].str.replace(" (WA)", "", regex=False)

# Drop suburbs with no name
clean = clean.dropna(subset=["suburb"])

# Keep only suburbs where rent AND income are above 0 (0 means "no data")
clean = clean[(clean["Median_rent_weekly"] > 0) & (clean["Median_tot_hhd_inc_weekly"] > 0)]

# ----------  Add the affordability column ----------
# What % of a typical household's weekly income goes on rent?
clean["rent_to_income_pct"] = (
    clean["Median_rent_weekly"] / clean["Median_tot_hhd_inc_weekly"] * 100
).round(1)

# ----------  Keep and rename the useful columns ----------
clean = clean[[
    "SAL_CODE_2021", "suburb", "Median_rent_weekly",
    "Median_tot_hhd_inc_weekly", "Median_mortgage_repay_monthly",
    "Median_age_persons", "rent_to_income_pct"
]]
clean = clean.rename(columns={
    "SAL_CODE_2021": "sal_code",
    "Median_rent_weekly": "median_rent_weekly",
    "Median_tot_hhd_inc_weekly": "median_household_income_weekly",
    "Median_mortgage_repay_monthly": "median_mortgage_monthly",
    "Median_age_persons": "median_age"})

# ---------- Report and save ----------
print("\n--- Cleaning results ---")
print("Rows before cleaning:", len(merged))
print("Rows after cleaning:", len(clean))
print("Rows removed:", len(merged) - len(clean))

print("\nTop 5 most expensive suburbs by rent:")
print(clean.nlargest(5, "median_rent_weekly")[["suburb", "median_rent_weekly", "rent_to_income_pct"]])

# Save the clean table
clean.to_csv("data/wa_suburbs_2021_clean.csv", index=False)
print("\nSaved clean data to data/wa_suburbs_2021_clean.csv")