# -*- coding: utf-8 -*-
"""
Created on Tue Dec  8 01:58:49 2026

@author: Stine
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Settings
excel_file = "Land use distribution10.xlsx"
sheet_name = "Comparison w existing projects"

LUC_1 = 0.061  # kWp/m2
LUC_2 = 0.043  # kWp/m2
hours_year = 8760
plot_country_comparison = True

#---------------------------------------------------------------------------------------------------
# Reading the project data

data = pd.read_excel(excel_file, sheet_name=sheet_name, header=None)

names = data.iloc[4, 1:18]
capacity = pd.to_numeric(data.iloc[5, 1:18], errors="coerce")  # MW
reported = pd.to_numeric(data.iloc[6, 1:18], errors="coerce")  # GWh/year
area = pd.to_numeric(data.iloc[7, 1:18], errors="coerce")  # km2

# Use project PVOUT, country PVOUT or PVOUT calculated from the capacity factor.
pvout_project = pd.to_numeric(data.iloc[11, 1:18], errors="coerce")
pvout_country = pd.to_numeric(data.iloc[12, 1:18], errors="coerce")
pvout_cf_excel = pd.to_numeric(data.iloc[13, 1:18], errors="coerce")
pvout = pvout_project.fillna(pvout_country)
pvout = pvout.fillna(pvout_cf_excel * hours_year)  # kWh/kWp/year

# Exclude projects with missing generation, area or PVOUT values.
valid = names.notna() & reported.notna() & area.notna() & pvout.notna()
names = names[valid].astype(str)
capacity = capacity[valid]
reported = reported[valid]
area = area[valid]
pvout = pvout[valid]

# Adjust project names for the figures.
names = names.str.replace("Mohammed bin Rashid Al Maktoum", "MBR Solar Park", regex=False)

#---------------------------------------------------------------------------------------------------
# Figure 1: Comparison of estimated and reported generation

# Area (km2) * LUC (kWp/m2) * PVOUT (kWh/kWp/year) gives GWh/year.
estimated_1 = area * LUC_1 * pvout
estimated_2 = area * LUC_2 * pvout

ratio_1 = estimated_1 / reported
ratio_2 = estimated_2 / reported

# Sort the projects by the generation ratio for LUC_1.
order = np.argsort(-ratio_1.to_numpy())
name_plot = names.iloc[order]
ratio_1_plot = ratio_1.iloc[order]
ratio_2_plot = ratio_2.iloc[order]
y = np.arange(len(name_plot))

fig, ax = plt.subplots(figsize=(10, 8.5))
ax.scatter(ratio_1_plot, y, s=60, color="tab:blue",
           label="LUC = 0.061 kWp/m²", zorder=3)
ax.scatter(ratio_2_plot, y, s=60, marker="x", color="tab:orange",
           label="LUC = 0.043 kWp/m²", zorder=3)
ax.axvline(1, color="tab:red", linestyle="--", linewidth=1.2)
ax.axvline(ratio_1.mean(), color="tab:blue", linestyle="--", linewidth=1.2)
ax.axvline(ratio_2.mean(), color="tab:orange", linestyle="--", linewidth=1.2)

ax.set_yticks(y)
ax.set_yticklabels(name_plot)
ax.invert_yaxis()
ax.set_xlim(0.2, 2.05)
ax.set_xlabel("Estimated / reported annual generation")
ax.grid(axis="x", alpha=0.2)
ax.set_axisbelow(True)
ax.legend(loc="lower right", frameon=False)
fig.tight_layout()

#---------------------------------------------------------------------------------------------------
# Figure 2: Comparison of project capacity factors

cf_pvout = pvout / hours_year
cf_reported = reported * 1000 / (capacity * hours_year)

# Exclude projects without a valid installed capacity.
valid_cf = capacity.notna() & (capacity > 0)
cf_pvout = cf_pvout[valid_cf]
cf_reported = cf_reported[valid_cf]
names_cf = names[valid_cf]

# Sort by reported capacity factor and convert to percentages.
order_cf = np.argsort(-cf_reported.to_numpy())
names_cf = names_cf.iloc[order_cf]
cf_pvout_plot = cf_pvout.iloc[order_cf] * 100
cf_reported_plot = cf_reported.iloc[order_cf] * 100

y = np.arange(len(names_cf))
fig, ax = plt.subplots(figsize=(10, 8))

# Connect the two capacity factors for each project.
for i in range(len(y)):
    ax.plot([cf_pvout_plot.iloc[i], cf_reported_plot.iloc[i]], [y[i], y[i]],
            color="0.8", linewidth=1.5, zorder=1)

ax.scatter(cf_pvout_plot, y, s=60, color="tab:blue",
           label="PVOUT capacity factor", zorder=3)
ax.scatter(cf_reported_plot, y, s=60, marker="x", color="tab:orange",
           label="Reported capacity factor", zorder=3)
ax.axvline(cf_pvout.mean() * 100, color="tab:blue", linestyle="--", linewidth=1.2)
ax.axvline(cf_reported.mean() * 100, color="tab:orange", linestyle="--", linewidth=1.2)

ax.set_yticks(y)
ax.set_yticklabels(names_cf)
ax.invert_yaxis()
ax.set_xlim(8, 28)
ax.set_xlabel("Capacity factor (%)")
ax.grid(axis="x", alpha=0.2)
ax.set_axisbelow(True)
ax.legend(loc="lower right", frameon=False)
fig.tight_layout()

#---------------------------------------------------------------------------------------------------
# Figure 3: Comparison of country capacity factors

if plot_country_comparison:
    land_use = pd.read_excel(excel_file, sheet_name="Land use", header=None)
    countries = ["Germany", "China", "Morocco", "Norway"]

    # Read the PVOUT and EI capacity factors from column Q.
    cf_pvout_countries = land_use.iloc[[8, 31, 54, 79], 16].astype(float) * 100
    cf_ei_countries = land_use.iloc[[9, 32, 55, 80], 16].astype(float) * 100

    # Sort by highest PVOUT capacity factor
    order_cf = np.argsort(-cf_pvout_countries.to_numpy())
    countries = np.array(countries)[order_cf]
    cf_pvout_countries = cf_pvout_countries.iloc[order_cf]
    cf_ei_countries = cf_ei_countries.iloc[order_cf]

    y = np.arange(len(countries))
    fig, ax = plt.subplots(figsize=(8, 3.5))

    for i in range(len(countries)):
        ax.plot([cf_pvout_countries.iloc[i], cf_ei_countries.iloc[i]],
                [y[i], y[i]], color="0.8", linewidth=1.5, zorder=1)

    ax.scatter(cf_pvout_countries, y, s=65, color="tab:blue",
               label="PVOUT CF", zorder=3)
    ax.scatter(cf_ei_countries, y, s=65, marker="x", color="tab:orange",
               label="EI-based CF", zorder=3)
    ax.axvline(cf_pvout_countries.mean(), color="tab:blue", linestyle="--", linewidth=1.2)
    ax.axvline(cf_ei_countries.mean(), color="tab:orange", linestyle="--", linewidth=1.2)

    ax.set_yticks(y)
    ax.set_yticklabels(countries)
    ax.invert_yaxis()
    ax.set_xlim(7, 23)
    ax.set_xlabel("Capacity factor (%)")
    ax.grid(axis="x", alpha=0.2)
    ax.set_axisbelow(True)
    ax.legend(loc="lower right", frameon=False)
    fig.tight_layout()

#---------------------------------------------------------------------------------------------------
# Summary of results

better_1 = (abs(ratio_1 - 1) < abs(ratio_2 - 1)).sum()
cf_ratio = cf_pvout / cf_reported
power_density = capacity * 1000 / (area * 10**6)  # kW/m2

print("\nGeneration comparison")
print("Number of projects:", len(ratio_1))
print(f"Mean ratio, LUC = 0.061: {ratio_1.mean():.3f}")
print(f"Mean ratio, LUC = 0.043: {ratio_2.mean():.3f}")
print(f"LUC = 0.061 closest to reported generation: {better_1} of {len(ratio_1)} projects")
print(f"Mean installed power density: {power_density.mean():.3f} kW/m2")

print("\nProject capacity factors")
print("Number of projects:", len(cf_pvout))
print(f"Mean PVOUT CF: {cf_pvout.mean() * 100:.2f} %")
print(f"Mean reported CF: {cf_reported.mean() * 100:.2f} %")
print(f"Mean ratio: {cf_ratio.mean():.3f}")
print(f"Difference between means: {(cf_reported.mean() - cf_pvout.mean()) * 100:.2f} percentage points")

if plot_country_comparison:
    print("\nCountry capacity factors")
    print(f"Mean PVOUT CF: {cf_pvout_countries.mean():.2f} %")
    print(f"Mean EI CF: {cf_ei_countries.mean():.2f} %")

plt.show()
