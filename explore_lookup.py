import pandas as pd
lookup_path = r"data\2021_GCP_SAL_for_WA_short-header\Metadata\2021Census_geog_desc_1st_2nd_3rd_release.xlsx"
excel_file = pd.ExcelFile(lookup_path)
print("Sheets in this file:", excel_file.sheet_names)
# Go through each sheet, one at a time, and show its first 5 rows
for sheet in excel_file.sheet_names:
    print("\n===== Sheet:", sheet, "=====")
    preview = pd.read_excel(lookup_path, sheet_name=sheet, nrows=5)
    print(preview)