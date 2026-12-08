import pandas as pd
file_path = r"data\2021_GCP_SAL_for_WA_short-header\2021 Census GCP Suburbs and Localities for WA\2021Census_G02_WA_SAL.csv"
df = pd.read_csv(file_path)
print("Table size:", df.shape)
print("Columns:")
print(df.columns.tolist())
print(df.head())