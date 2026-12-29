# You can download the dataset from here:
#  https://www.kaggle.com/datasets/ahmedmohamed2003/cafe-sales-dirty-data-for-cleaning-training

import pandas as pd
import numpy as np
from pathlib import Path

# --------------------------------------------------
# Load raw data
# --------------------------------------------------

input_path = Path("C:/Users/ertan/Downloads/retail_data/coffee_sales_data/raw_data/dirty_cafe_sales.csv")
output_dir = Path("C:/Users/ertan/Downloads/retail_data/coffee_sales_data/cleaned_data")
output_dir.mkdir(parents=True, exist_ok=True)

raw_data = pd.read_csv(input_path)

df = raw_data.copy()
print("Source records:", len(df))


# --------------------------------------------------
# Standartise col names and text values
# --------------------------------------------------

df.columns = df.columns.str.strip()

# Clean whitespace in string columns
for col in df.select_dtypes(include="object").columns:
    df[col] = df[col].astype("string").str.strip()

# Replace invalid placeholder values with NA
invalid_values = ["", "ERROR", "UNKNOWN", "N/A", "NULL"]

for col in df.select_dtypes(include="object").columns:
    df[col] = df[col].replace(invalid_values, pd.NA)

# --------------------------------------------------
# Convert numeric columns
# --------------------------------------------------

numeric_columns = ["Quantity", "Price Per Unit", "Total Spent"]

for col in numeric_columns:
    # Remove currency symbols and thousands separators if present
    cleaned = (
        df[col]
        .astype("string")
        .str.replace(r"[$,]", "", regex=True)
    )

    df[col] = pd.to_numeric(cleaned, errors="coerce")

# Keep the original parsed total for auditing
df["Total Spent Original"] = df["Total Spent"]


# --------------------------------------------------
# Convert date column
# --------------------------------------------------

df["Transaction Date"] = pd.to_datetime(df["Transaction Date"], errors="coerce")

# --------------------------------------------------
# Standardise categorial columns
# --------------------------------------------------

categorical_columns = ["Item", "Payment Method", "Location"]

for col in categorical_columns:
    df[col] = df[col].fillna("Unknown").str.strip()

# --------------------------------------------------
# Validate data quality
# --------------------------------------------------

# Identify missing transaction IDs
missing_id = (
    df["Transaction ID"].isna()
    | df["Transaction ID"].astype("string").str.strip().eq("")
)

# Validate quantity
invalid_quantity = (
    df["Quantity"].isna()
    | (df["Quantity"] <= 0)
    | (df["Quantity"] % 1 != 0)
)

# Validate price
invalid_price = (
    df["Price Per Unit"].isna()
    | (df["Price Per Unit"] < 0)
)

# Validate transaction date
invalid_date = df["Transaction Date"].isna()

# Identify duplicate transaction IDs
duplicate_id = (
    df["Transaction ID"].notna()
    & df["Transaction ID"].duplicated(keep="first")
)

# --------------------------------------------------
# Add rejection reasons
# --------------------------------------------------

df["Rejection Reason"] = ""

validation_rules = {
    "Missing transaction ID": missing_id,
    "Invalid quantity": invalid_quantity,
    "Invalid price": invalid_price,
    "Invalid transaction date": invalid_date,
    "Duplicate transaction ID": duplicate_id
}

for reason, condition in validation_rules.items():
    df.loc[condition, "Rejection Reason"] += reason + "; "

# Separate valid and rejected records
rejected_df = df[df["Rejection Reason"] != ""].copy()

clean_df = df[df["Rejection Reason"] == ""].copy()

# --------------------------------------------------
# Recalculate total spent
# --------------------------------------------------

# Calculate the transaction value using quantity and unit price
clean_df["Total Spent"] = (clean_df["Quantity"] * clean_df["Price Per Unit"]).round(2)

# Flag discrepancies between the supplied and calculated totals
clean_df["Total Spent Mismatch"] = ~np.isclose(
    clean_df["Total Spent Original"],
    clean_df["Total Spent"],
    rtol=0.0001,
    atol=0.01,
    equal_nan=False
)

# --------------------------------------------------
# Final data types
# --------------------------------------------------

clean_df["Quantity"] = clean_df["Quantity"].astype("int64")
clean_df["Price Per Unit"] = clean_df["Price Per Unit"].astype("float64")
clean_df["Total Spent"] = clean_df["Total Spent"].astype("float64")

# Add useful reporting columns
clean_df["Transaction Year"] = clean_df["Transaction Date"].dt.year
clean_df["Transaction Month"] = clean_df["Transaction Date"].dt.month
clean_df["Transaction Month Name"] = clean_df["Transaction Date"].dt.strftime("%B")
clean_df["Transaction Day"] = clean_df["Transaction Date"].dt.day
clean_df["Transaction Weekday"] = clean_df["Transaction Date"].dt.day_name()

# --------------------------------------------------
# Select final power_bi_columns
# --------------------------------------------------

power_bi_columns = [
    "Transaction ID",
    "Item",
    "Quantity",
    "Price Per Unit",
    "Total Spent",
    "Payment Method",
    "Location",
    "Transaction Date",
    "Transaction Year",
    "Transaction Month",
    "Transaction Month Name",
    "Transaction Day",
    "Transaction Weekday",
    "Total Spent Mismatch"
]

power_bi_df = clean_df[power_bi_columns].copy()

# --------------------------------------------------
# Data quality summary
# --------------------------------------------------

quality_summary = pd.DataFrame({
    "Metric": [
        "Source records",
        "Clean records",
        "Rejected records",
        "Duplicate transaction IDs",
        "Invalid quantities",
        "Invalid prices",
        "Invalid transaction dates",
        "Total spent mismatches"
    ],
    "Count": [
        len(raw_data),
        len(clean_df),
        len(rejected_df),
        int(duplicate_id.sum()),
        int(invalid_quantity.sum()),
        int(invalid_price.sum()),
        int(invalid_date.sum()),
        int(clean_df["Total Spent Mismatch"].sum())
    ]
})

# --------------------------------------------------
# Save to csv file rejected + cleaned
# --------------------------------------------------

power_bi_df.to_csv(
    output_dir / "cafe_sales_cleaned.csv",
    index=False,
    encoding="utf-8-sig"
)

rejected_df.to_csv(
    output_dir / "cafe_sales_rejected.csv",
    index=False,
    encoding="utf-8-sig"
)

quality_summary.to_csv(
    output_dir / "cafe_sales_quality_summary.csv",
    index=False,
    encoding="utf-8-sig"
)

# --------------------------------------------------
# FINAL VALIDATION
# --------------------------------------------------

print("\n========== DATA QUALITY SUMMARY ==========")
print(quality_summary.to_string(index=False))

print("\n========== FINAL SCHEMA ==========")
print(power_bi_df.dtypes)

print("\n========== FINAL VALIDATION ==========")
print("Clean records:", len(power_bi_df))
print("Rejected records:", len(rejected_df))
print("Null values in final dataset:")
print(power_bi_df.isnull().sum())

print("\nExport completed successfully!")
print("Output directory:", output_dir)


# ========== Example of the final output: ==========
# Source records: 10000
#
# ========== DATA QUALITY SUMMARY ==========
#                    Metric  Count
#            Source records  10000
#             Clean records   8596
#          Rejected records   1404
# Duplicate transaction IDs      0
#        Invalid quantities    479
#            Invalid prices    533
# Invalid transaction dates    460
#    Total spent mismatches    437
#
# ========== FINAL SCHEMA ==========
# Transaction ID            string[python]
# Item                      string[python]
# Quantity                           int64
# Price Per Unit                   float64
# Total Spent                      float64
# Payment Method            string[python]
# Location                  string[python]
# Transaction Date          datetime64[ns]
# Transaction Year                   int32
# Transaction Month                  int32
# Transaction Month Name            object
# Transaction Day                    int32
# Transaction Weekday               object
# Total Spent Mismatch                bool
# dtype: object
#
# ========== FINAL VALIDATION ==========
# Clean records: 8596
# Rejected records: 1404
# Null values in final dataset:
# Transaction ID            0
# Item                      0
# Quantity                  0
# Price Per Unit            0
# Total Spent               0
# Payment Method            0
# Location                  0
# Transaction Date          0
# Transaction Year          0
# Transaction Month         0
# Transaction Month Name    0
# Transaction Day           0
# Transaction Weekday       0
# Total Spent Mismatch      0
# dtype: int64
#
# Export completed successfully!
# Output directory: C:\Users\ertan\Downloads\retail_data\coffee_sales_data\cleaned_data