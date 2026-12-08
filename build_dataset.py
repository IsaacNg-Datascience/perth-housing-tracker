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