
"""
ISM2411 Capstone - Retail Store Sales Analysis
Author: Dominic Loayza

Business Questions:
1. Which product category generates the most revenue?
2. Which region generates the most revenue?
3. How does revenue change throughout the year?

AI Disclosure:
AI assistance was used to help develop and explain the code.
"""

import os
import pandas as pd
import matplotlib.pyplot as plt

# Create charts folder if it does not exist
os.makedirs("charts", exist_ok=True)

# -----------------------------------------
# 1. LOAD
# -----------------------------------------

df = pd.read_csv("data/capstone_retail.csv")

print("Original dataset shape:", df.shape)

# -----------------------------------------
# 2. CLEAN
# -----------------------------------------

# Standardize column names
df.columns = df.columns.str.lower().str.replace(" ", "_")

# Convert dates and remove rows with invalid dates
df["order_date"] = pd.to_datetime(
    df["order_date"], errors="coerce"
)
df = df.dropna(subset=["order_date"])

# Convert unit prices from text to numbers
df["unit_price"] = (
    df["unit_price"]
    .astype("string")
    .str.replace("$", "", regex=False)
    .str.replace(",", "", regex=False)
)

df["unit_price"] = pd.to_numeric(
    df["unit_price"], errors="coerce"
)

# Remove rows with invalid prices
df = df.dropna(subset=["unit_price"])

# Exclude negative prices from the forward-sales analysis.
# Negative prices are treated as returns and are not
# included in the revenue analysis.
df = df[df["unit_price"] >= 0]

# Convert quantities to numbers
df["quantity_sold"] = pd.to_numeric(
    df["quantity_sold"], errors="coerce"
)

# Replace impossible quantity values with missing values
df.loc[
    df["quantity_sold"] == 9999,
    "quantity_sold"
] = float("nan")

# Fill missing quantities with the median
df["quantity_sold"] = df["quantity_sold"].fillna(
    df["quantity_sold"].median()
)

# Fill missing regions with Unknown
df["region"] = df["region"].fillna("Unknown")

# Standardize product category names
df["product_category"] = (
    df["product_category"].str.strip().str.title()
)

# Correct category misspellings
df["product_category"] = df["product_category"].replace({
    "Electronix": "Electronics",
    "Furnitu Re": "Furniture"
})

# Remove exact duplicate rows
df = df.drop_duplicates()

print("\nClean dataset shape:", df.shape)

# -----------------------------------------
# 3. DERIVED COLUMNS
# -----------------------------------------

# Calculate revenue for each order
df["revenue"] = (
    df["unit_price"] * df["quantity_sold"]
)

# Extract month and quarter
df["month"] = df["order_date"].dt.month
df["quarter"] = df["order_date"].dt.quarter

# Save cleaned dataset
df.to_csv("data/clean_data.csv", index=False)

# -----------------------------------------
# 4. DESCRIPTIVE SUMMARY
# -----------------------------------------

print("\nDESCRIPTIVE STATISTICS:")
print(df.describe())

print("\nTOTAL REVENUE:")
total_revenue = df["revenue"].sum()
print(f"${total_revenue:,.2f}")

# -----------------------------------------
# 5. BUSINESS QUESTION 1
# -----------------------------------------

# Which product category generates the most revenue?

category_revenue = (
    df.groupby("product_category")["revenue"]
    .sum()
    .sort_values(ascending=False)
)

category_percent = (
    category_revenue / total_revenue * 100
)

print("\nBUSINESS QUESTION 1:")
print("Which product category generates the most revenue?")

print("\nRevenue by product category:")
print(category_revenue.round(2))

print("\nPercentage of total revenue:")
print(category_percent.round(2))

top_category = category_revenue.idxmax()
top_category_revenue = category_revenue.max()

print(
    f"\nFinding: {top_category} generated "
    f"${top_category_revenue:,.2f}, representing "
    f"{category_percent[top_category]:.2f}% "
    f"of total revenue."
)


# -----------------------------------------
# 5. PROFESSIONAL CHARTS
# -----------------------------------------

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["font.size"] = 10

# CHART 1: PRODUCT CATEGORY REVENUE

fig, ax = plt.subplots(figsize=(11, 7))
category_sorted = category_revenue.sort_values()

colors = [
    "#E5A000" if value == category_revenue.max()
    else "#4C91B8"
    for value in category_sorted.values
]

bars = ax.barh(
    category_sorted.index,
    category_sorted.values,
    color=colors,
    edgecolor="white"
)

ax.set_title("Retail Revenue by Product Category",
             fontsize=15, fontweight="bold", pad=18)
ax.set_xlabel("Total Revenue ($)")
ax.set_ylabel("Product Category")
ax.xaxis.set_major_formatter(
    lambda x, pos: f"${x:,.0f}"
)
ax.grid(axis="x", linestyle="--", alpha=0.3)
ax.set_axisbelow(True)

for bar in bars:
    width = bar.get_width()
    ax.text(width, bar.get_y() + bar.get_height() / 2,
            f" ${width:,.0f}", va="center", fontsize=9)

ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
plt.tight_layout()
plt.savefig("charts/question1_category_revenue.png",
            dpi=300, bbox_inches="tight")
plt.close()

# Calculate regional revenue
region_revenue = df.groupby("region")["revenue"].sum()
top_region = region_revenue.idxmax()

# CHART 2: REGIONAL REVENUE

fig, ax = plt.subplots(figsize=(10, 6))
region_sorted = region_revenue.sort_values(ascending=False)

region_colors = [
    "#E5A000" if region == top_region else "#4C91B8"
    for region in region_sorted.index
]

bars = ax.bar(region_sorted.index, region_sorted.values,
              color=region_colors, edgecolor="white")

ax.set_title("Retail Revenue by Region",
             fontsize=15, fontweight="bold", pad=18)
ax.set_xlabel("Region")
ax.set_ylabel("Total Revenue ($)")
ax.yaxis.set_major_formatter(
    lambda y, pos: f"${y:,.0f}"
)
ax.grid(axis="y", linestyle="--", alpha=0.3)
ax.set_axisbelow(True)

for bar in bars:
    height = bar.get_height()
    ax.text(bar.get_x() + bar.get_width() / 2, height,
            f"${height:,.0f}", ha="center",
            va="bottom", fontsize=9)

ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
plt.tight_layout()
plt.savefig("charts/question2_region_revenue.png",
            dpi=300, bbox_inches="tight")
plt.close()

# CHART 3: MONTHLY REVENUE

fig, ax = plt.subplots(figsize=(12, 6))

# Calculate monthly revenue
monthly_revenue = (
    df.groupby(df["order_date"].dt.month)["revenue"]
    .sum()
)

monthly_revenue.index = [
    pd.Timestamp(year=2025, month=int(month), day=1).strftime("%B")
    for month in monthly_revenue.index
]

best_month = monthly_revenue.idxmax()
best_month_revenue = monthly_revenue.max()

ax.plot(monthly_revenue.index, monthly_revenue.values,
        color="#2878A5", linewidth=2.8,
        marker="o", markersize=7,
        markerfacecolor="#E5A000",
        markeredgecolor="#2878A5")

ax.set_title("Monthly Retail Revenue Throughout 2025",
             fontsize=15, fontweight="bold", pad=18)
ax.set_xlabel("Month")
ax.set_ylabel("Total Revenue ($)")
ax.yaxis.set_major_formatter(
    lambda y, pos: f"${y:,.0f}"
)
ax.grid(axis="y", linestyle="--", alpha=0.3)
ax.set_axisbelow(True)

ax.annotate(
    f"Highest: ${best_month_revenue:,.0f}",
    xy=(best_month, best_month_revenue),
    xytext=(0, 22),
    textcoords="offset points",
    ha="center",
    fontweight="bold",
    color="#A66D00",
    arrowprops=dict(arrowstyle="->", color="#A66D00")
)

ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
plt.xticks(rotation=30)
plt.tight_layout()
plt.savefig("charts/question3_monthly_revenue.png",
            dpi=300, bbox_inches="tight")
plt.close()

print("\nAll three professional charts saved successfully!")

# 8. SAVE CLEAN DATA
# -----------------------------------------

df.to_csv("data/clean_data.csv", index=False)

print("\n-----------------------------------")
print("CAPSTONE ANALYSIS COMPLETE!")
print("-----------------------------------")
print("Clean dataset saved.")
print("All three charts saved in the charts folder.")
