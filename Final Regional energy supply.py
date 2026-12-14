# -*- coding: utf-8 -*-
"""
Created on Fri Dec 11 08:44:58 2026

@author: Stine
"""
import pandas as pd
import matplotlib.pyplot as plt

# Settings
excel_file = "Energidata2026.xlsx"
regions = ["Total World", "Norway", "China", "Morocco", "Germany"]
energy_unit = "TWh"  # Choose TWh or PWh


#---------------------------------------------------------------------------------------------------
# Total energy supply

df = pd.read_excel(excel_file, sheet_name="Total Energy Supply (TES) -EJ",
                   usecols="A:BJ", skiprows=2, nrows=109)

subset = df.loc[df.iloc[:, 0].isin(regions)]
years = df.columns[1:]

for _, row in subset.iterrows():
    region = row.iloc[0]
    energy = pd.to_numeric(row.iloc[1:], errors="coerce")

    # Convert from EJ to TWh or PWh.
    energy_TWh = energy * 277.8
    energy_PWh = energy_TWh / 1000
    energy_supply = energy_PWh if energy_unit == "PWh" else energy_TWh

    for year in [2025, 2010, 2000]:
        print(f"Energy supply in {region}, {year}: {energy_supply[year]:.3f} {energy_unit}/year")

    plt.figure()
    plt.plot(years, energy_supply)
    plt.xlabel("Year")
    plt.ylabel(f"Energy supply ({energy_unit}/year)")
    plt.grid(True)
    plt.show()
    print()

#---------------------------------------------------------------------------------------------------
# Energy supply per capita

df_pc = pd.read_excel(excel_file, sheet_name="TES per Capita",
                      usecols="A:BJ", skiprows=2, nrows=109)

subset_pc = df_pc.loc[df_pc.iloc[:, 0].isin(regions)]
years_pc = df_pc.columns[1:]

for _, row in subset_pc.iterrows():
    region = row.iloc[0]
    energy_pc = pd.to_numeric(row.iloc[1:], errors="coerce")

    # Convert from GJ to MWh per capita.
    energy_pc_MWh = energy_pc * 277.8 / 1000

    for year in [2025, 2020, 2015, 2010, 2005, 2000]:
        print(f"Energy supply per capita in {region}, {year}: {energy_pc_MWh[year]:.3f} MWh/year")

    plt.figure()
    plt.plot(years_pc, energy_pc_MWh)
    plt.xlabel("Year")
    plt.ylabel("Energy supply per capita (MWh/year)")
    plt.grid(True)
    plt.show()
    print()
