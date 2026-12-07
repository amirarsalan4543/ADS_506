"""Exploratory Data Analysis: Manhattan vs. Brooklyn Yellow Taxi Pickups (2024-2025)

ADS-506 Applied Time Series Analysis
Simple, beginner-friendly script using pandas, numpy, and matplotlib.
"""

from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# Paths
ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
FIG = ROOT / "figures"
DATA.mkdir(exist_ok=True)
FIG.mkdir(exist_ok=True)

SRC = DATA / "taxi_hourly_2024_2025.csv"


def main():
    print("1. Loading raw taxi data...")
    df = pd.read_csv(SRC)
    df["Hour"] = pd.to_datetime(df["Hour"].str.replace("Z", ""))
    print(f"Loaded {len(df):,} rows.")

    print("\n2. Aligning to complete 2-year hourly timeline (17,544 hours)...")
    full_timeline = pd.date_range("2024-01-01 00:00:00", "2025-12-31 23:00:00", freq="h")
    df_hourly = df.pivot(index="Hour", columns="Borough", values="Trips").reindex(full_timeline)

    print("Missing hours before cleaning:")
    print(df_hourly.isna().sum())

    # Handle end-of-month file cutoffs (evening hours < 50 trips in Manhattan)
    is_month_end = (df_hourly.index.day == df_hourly.index.days_in_month) & (df_hourly.index.hour >= 19)
    df_hourly.loc[is_month_end & (df_hourly["Manhattan"] < 50), "Manhattan"] = np.nan
    df_hourly.loc[is_month_end & (df_hourly["Brooklyn"] < 5), "Brooklyn"] = np.nan

    # Fill missing values with simple linear interpolation
    df_clean = df_hourly.interpolate(method="linear").round()

    print("\nMissing hours after cleaning:")
    print(df_clean.isna().sum())

    # Save cleaned data to CSV
    cleaned_dest = DATA / "taxi_hourly_2024_2025_cleaned.csv"
    df_clean.to_csv(cleaned_dest)
    print(f"\nSaved cleaned hourly data to {cleaned_dest}")

    # Summary statistics
    print("\n--- Summary Statistics ---")
    summary = pd.DataFrame({
        "Total Pickups": df_clean.sum(),
        "Mean": df_clean.mean(),
        "Median": df_clean.median(),
        "Std Dev": df_clean.std(),
        "Min": df_clean.min(),
        "Max": df_clean.max(),
    })
    print(summary.round(1))

    # Skewness
    print("\n--- Skewness Comparison ---")
    skew_table = pd.DataFrame({
        "Raw": [df_clean["Manhattan"].skew(), df_clean["Brooklyn"].skew()],
        "Square Root": [np.sqrt(df_clean["Manhattan"]).skew(), np.sqrt(df_clean["Brooklyn"]).skew()],
        "Log(1+x)": [np.log1p(df_clean["Manhattan"]).skew(), np.log1p(df_clean["Brooklyn"]).skew()],
    }, index=["Manhattan", "Brooklyn"])
    print(skew_table.round(2))

    # Generate plots
    print("\n3. Generating and saving plots...")
    plot_figures(df_clean)
    print("Done! All figures saved to figures/")


def plot_figures(df_clean):
    # Plot 1: Monthly pickups
    monthly = df_clean.resample("ME").sum()
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 6), sharex=True)

    ax1.plot(monthly.index, monthly["Manhattan"] / 1e6, color="darkred", marker="o", linewidth=2)
    ax1.set_title("Manhattan: Monthly Pickups (2024–2025)", fontsize=12)
    ax1.set_ylabel("Trips (Millions)")
    ax1.grid(True, linestyle="--", alpha=0.5)

    ax2.plot(monthly.index, monthly["Brooklyn"] / 1e3, color="steelblue", marker="o", linewidth=2)
    ax2.set_title("Brooklyn: Monthly Pickups (2024–2025)", fontsize=12)
    ax2.set_ylabel("Trips (Thousands)")
    ax2.set_xlabel("Date")
    ax2.grid(True, linestyle="--", alpha=0.5)

    plt.tight_layout()
    fig.savefig(FIG / "monthly_totals.png", dpi=150)
    plt.close()

    # Plot 2: Hourly profile (Weekday vs Weekend)
    df_clean["HourOfDay"] = df_clean.index.hour
    df_clean["IsWeekend"] = df_clean.index.day_of_week >= 5
    hourly_profile = df_clean.groupby(["HourOfDay", "IsWeekend"])[["Manhattan", "Brooklyn"]].mean().unstack()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))

    ax1.plot(hourly_profile.index, hourly_profile[("Manhattan", False)], label="Weekday", color="darkred", marker="o", markersize=4)
    ax1.plot(hourly_profile.index, hourly_profile[("Manhattan", True)], label="Weekend", color="salmon", linestyle="--", marker="s", markersize=4)
    ax1.set_title("Manhattan: Average Pickups by Hour")
    ax1.set_xlabel("Hour of Day (0–23)")
    ax1.set_ylabel("Average Hourly Pickups")
    ax1.set_xticks(range(0, 24, 3))
    ax1.legend()
    ax1.grid(True, linestyle="--", alpha=0.5)

    ax2.plot(hourly_profile.index, hourly_profile[("Brooklyn", False)], label="Weekday", color="steelblue", marker="o", markersize=4)
    ax2.plot(hourly_profile.index, hourly_profile[("Brooklyn", True)], label="Weekend", color="skyblue", linestyle="--", marker="s", markersize=4)
    ax2.set_title("Brooklyn: Average Pickups by Hour")
    ax2.set_xlabel("Hour of Day (0–23)")
    ax2.set_ylabel("Average Hourly Pickups")
    ax2.set_xticks(range(0, 24, 3))
    ax2.legend()
    ax2.grid(True, linestyle="--", alpha=0.5)

    plt.tight_layout()
    fig.savefig(FIG / "hourly_profile_weekday_weekend.png", dpi=150)
    plt.close()

    # Plot 3: Skewness histograms
    fig, axes = plt.subplots(2, 3, figsize=(12, 6))
    for i, borough in enumerate(["Manhattan", "Brooklyn"]):
        data = df_clean[borough]
        color = "darkred" if borough == "Manhattan" else "steelblue"
        transforms = [
            ("Raw Trips", data),
            ("Square Root", np.sqrt(data)),
            ("Log(1 + Trips)", np.log1p(data)),
        ]
        for j, (name, values) in enumerate(transforms):
            ax = axes[i, j]
            ax.hist(values, bins=35, color=color, edgecolor="black", alpha=0.7)
            ax.set_title(f"{borough}: {name}\nSkew = {values.skew():.2f}")
            ax.grid(True, linestyle="--", alpha=0.3)
            if j == 0:
                ax.set_ylabel("Frequency")

    plt.tight_layout()
    fig.savefig(FIG / "transform_skew.png", dpi=150)
    plt.close()


if __name__ == "__main__":
    main()
