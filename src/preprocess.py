import os
import pandas as pd

df = pd.read_csv("data/sales.csv")
print("Diagnostico Inicial")
print(df.head())
print(df.shape)
print(df.dtypes)

df["data"] = pd.to_datetime(df["data"], errors="coerce")
df["mes"] = df["data"].dt.to_period("M").where(df["data"].notna()).astype(str)
df.loc[df["data"].isna(), "mes"] = pd.NA
df["status"] = df["status"].str.strip().str.lower()

print(df.isnull().sum())
df = df.drop_duplicates()

df["receita"] = df["quantidade"] * df["preco_unitario"]

os.makedirs("data_processed", exist_ok=True)
df.to_csv("data_processed/sales_clean.csv", index=False, sep=",")
print("\n[Sucesso] o dado foi limpo e salvo em data_processed/sales_clean.csv")
