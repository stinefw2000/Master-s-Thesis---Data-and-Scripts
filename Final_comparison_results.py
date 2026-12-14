# -*- coding: utf-8 -*-
"""
Created on Sat Dec 12 22:09:04 2026

@author: Stine
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Settings
excel_file = "Land use distribution10.xlsx"
sheet_name = "Comparison of global estimates"
log_scale = False

#---------------------------------------------------------------------------------------------------
# Reading the generation estimates

data = pd.read_excel(excel_file, sheet_name=sheet_name, header=None)

comparison = data.iloc[5:13, [0, 1, 2, 3, 5]].copy()
comparison.columns = ["Potential", "Low", "Mid", "High", "Source"]

# Sort by central estimate, or midpoint if no central estimate is reported.
comparison["Sort"] = comparison["Mid"].fillna(
    (comparison["Low"] + comparison["High"]) / 2)

comparison = comparison.sort_values("Sort", ascending=False)

#---------------------------------------------------------------------------------------------------
# Comparison of global solar PV generation potentials

fig, ax = plt.subplots(figsize=(10, 6))

y = np.arange(len(comparison))
labels = comparison["Potential"] + "\n" + comparison["Source"]

for i, (_, row) in enumerate(comparison.iterrows()):

    color = "tab:blue" if row["Source"] == "This thesis" else "tab:orange"

    # Plot the potential range.
    if pd.notna(row["Low"]) and pd.notna(row["High"]):
        ax.hlines(y[i], row["Low"], row["High"],
                  color=color, linewidth=7, alpha=0.65, zorder=2)

    # Plot the central or single estimate.
    if pd.notna(row["Mid"]):
        ax.scatter(row["Mid"], y[i], s=65, color=color,
                   edgecolor="white", linewidth=0.8, zorder=3)

ax.set_yticks(y)
ax.set_yticklabels(labels)
ax.invert_yaxis()

if log_scale:
    ax.set_xscale("log")
else:
    ax.set_xlim(left=0)

ax.set_xlabel("Annual solar PV generation potential (PWh/year)")
ax.grid(axis="x", alpha=0.2)
ax.set_axisbelow(True)

fig.tight_layout()
plt.show()
