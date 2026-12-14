# -*- coding: utf-8 -*-
"""
Created on Thu Dec 10 23:54:19 2026

@author: Stine
"""

import pandas as pd
import matplotlib.pyplot as plt

# Settings
excel_file = "Energidata2026.xlsx"
region = "Morocco"        #Change to wanted region

#---------------------------------------------------------------------------------------------------
# Reading the energy data

data = {
    "Oil": pd.read_excel(excel_file, sheet_name="Oil Consumption - EJ",
                         usecols="A:BJ", skiprows=2, nrows=111),
    "Gas": pd.read_excel(excel_file, sheet_name="Gas Consumption - EJ",
                         usecols="A:BJ", skiprows=2, nrows=111),
    "Coal": pd.read_excel(excel_file, sheet_name="Coal Consumption - EJ",
                          usecols="A:BJ", skiprows=2, nrows=111),
    "Biofuel": pd.read_excel(excel_file, sheet_name="Biofuels consumption - PJ",
                             usecols="A:AK", skiprows=2, nrows=77),
    "Nuclear": pd.read_excel(excel_file, sheet_name="Nuclear Consumption - EJ",
                             usecols="A:BJ", skiprows=2, nrows=109),
    "Hydro": pd.read_excel(excel_file, sheet_name="Hydro Consumption - EJ",
                           usecols="A:BJ", skiprows=2, nrows=109),
    "Solar": pd.read_excel(excel_file, sheet_name="Solar Consumption - EJ",
                           usecols="A:BJ", skiprows=2, nrows=109),
    "Wind": pd.read_excel(excel_file, sheet_name="Wind Consumption - EJ",
                          usecols="A:BJ", skiprows=2, nrows=109),
    "Other": pd.read_excel(excel_file, sheet_name="Geo Biomass Other - EJ",
                           usecols="A:BJ", skiprows=2, nrows=109)}

#---------------------------------------------------------------------------------------------------
# Figure 1: Energy consumption by source

energy_data = {}
plt.figure()
print(f"Energy consumption by source: {region}")

for name, df in data.items():
    years = df.columns[1:]

    # Set consumption to zero if the region is not listed.
    if (df.iloc[:, 0] == region).any():
        energy = df.loc[df.iloc[:, 0] == region].iloc[0, 1:]
        energy = pd.to_numeric(energy, errors="coerce")
    else:
        energy = pd.Series(0.0, index=years)

    # Convert from EJ or PJ to TWh, PWh or GWh.
    if name == "Biofuel":
        energy_TWh = energy * 31.7 * 8760 / 1e6
        energy_PWh = energy_TWh/1000 
        energy_GWh = energy_TWh*1000 
    else:
        energy_TWh = energy * 31.7 * 8760 / 1000
        energy_PWh = energy_TWh/1000 
        energy_GWh = energy_TWh*1000 

    energy_data[name] = energy_TWh
    plt.plot(years, energy_TWh, label=name) #change energy_TWh with energy_PWh for e.g "Total World",  remember to also change y-label

    print(f"{name} in 2025: {energy_TWh[2025]:.3f} TWh")


plt.xlabel("Year")
plt.ylabel("Energy Consumption (TWh/year)")
plt.grid(True)
plt.legend(loc="upper left")

#---------------------------------------------------------------------------------------------------
# Figure 2: Energy consumption from low-carbon sources

plt.figure()

for name, energy_TWh in energy_data.items():
    if name in ["Oil", "Gas", "Coal"]: #add  "Nuclear" or "Hydro" for Germany and Norway
        continue

    plt.plot(energy_TWh.index, energy_TWh, label=name)

plt.xlabel("Year")
plt.ylabel("Energy Consumption (TWh/year)")
plt.grid(True)
plt.legend(loc="upper left")
plt.show()
