"""
Test script to verify the transformation output
"""
import pandas as pd

# Read the parquet file to verify content
df = pd.read_parquet('data/processed/vacancies.parquet')

print(f"Dataset shape: {df.shape}")
print(f"Columns: {list(df.columns)}")

print("\nFirst few rows:")
print(df.head())

print("\nSample normalized location:")
sample_area = df.iloc[0]['area'] if len(df) > 0 else "No data"
sample_area_normalized = df.iloc[0]['area_normalized'] if len(df) > 0 else "No data"
print(f"Original area: {sample_area}")
print(f"Normalized area: {sample_area_normalized}")

print("\nSample skills:")
sample_skills = df.iloc[0]['skills_normalized'] if len(df) > 0 else "No data"
print(f"Normalized skills: {sample_skills}")

print("\nData types:")
print(df.dtypes)