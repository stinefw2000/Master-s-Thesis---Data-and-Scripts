# -*- coding: utf-8 -*-
"""
Created on Mon Dec  7 14:42:19 2026

@author: Stine
"""

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import curve_fit

#---------------------------------------------------------------------------------------------------
regions = ["Germany", "China", "Morocco", "Norway", "Total World"]

start_year = 2000                 
last_hist_year = 2025             
end_year = 2040                 
min_K_growth = 0.20       # K must be at least 20% above the last observed generation
use_t0_bound = True       
use_K_upper_bound = True


K_op = {"Germany": 2375.742, "China": 98426.370, "Morocco": 6681.574,
        "Norway": 1197.038, "Total World": 1354356.192}
K_op_low = {"Germany": 1657.049, "China": 55161.405, "Morocco": 3377.757,
            "Norway": 661.179, "Total World": 727168.077}
K_op_high = {"Germany": 3231.731, "China": 143972.035, "Morocco": 10163.229,
             "Norway": 1744.223, "Total World": 2015340.778}


K_rp = {"Germany": 302.574, "China": 7282.227, "Morocco": 358.105,
        "Norway": 83.997, "Total World": 88395.279}
K_rp_low = {"Germany": 151.287, "China": 3641.113, "Morocco": 179.052,
            "Norway": 41.998, "Total World": 44197.640}
K_rp_high = {"Germany": 453.861, "China": 10923.340, "Morocco": 537.157,
             "Norway": 125.995, "Total World": 132592.919}

show_K_op = False             # Showing the optimal potential and its range
show_K_rp = True             # Same for realistic potential
zoom_to_projection = True    # False shows the full potential ranges
PWh_regions = ["China", "Total World"]  # Other countries are shown in TWh/year


#---------------------------------------------------------------------------------------------------
# Reading the solar generation data

df = pd.read_excel("Energidata2026.xlsx", 
                   sheet_name="Solar Generation - TWh",
                   usecols="A:BJ", skiprows=2, nrows=109)

years = pd.to_numeric(df.columns[1:], errors="coerce").to_numpy(dtype=float)


#---------------------------------------------------------------------------------------------------
# Calculating R-squared

def r2(y_true, y_pred):
    ss_tot = np.sum((y_true - np.mean(y_true))**2)
    if ss_tot == 0:
        return -np.inf
    return 1 - np.sum((y_true - y_pred)**2) / ss_tot

#---------------------------------------------------------------------------------------------------
# Defining the logistic function

def logistic(t, K, r, t0):
    return K / (1 + np.exp(-r * (t - t0)))

#---------------------------------------------------------------------------------------------------
# Regression and plots for each region

combined_data = {}

for region in regions:

    # Using the same unit for the data, projections and potentials.
    unit_factor = 1000 if region in PWh_regions else 1
    unit = "PWh" if region in PWh_regions else "TWh"
    potential_format = ",.2f" if unit == "PWh" else ",.0f"

    subset = df.loc[df.iloc[:, 0] == region]
    row = subset.iloc[0]

    energy = pd.to_numeric(row.iloc[1:], errors="coerce").to_numpy(dtype=float)
    power_TWh = energy / unit_factor  


    mask = ((years >= 2015) & (years <= last_hist_year)
            & np.isfinite(years) & np.isfinite(power_TWh) & (power_TWh > 0))

    x = years[mask]    
    y = power_TWh[mask] 

    t = x - x.min() + 1  # Years since the first data point, starting at 1
    r2_values = {}                
    parameters = {}               

    # Linear model
    a, b = np.polyfit(t, y, 1)
    y_lin = a * t + b
    r2_lin = r2(y, y_lin)

    # Exponential model
    # Using ln(y) to estimate A and B with polyfit.
    B, log_A = np.polyfit(t, np.log(y), 1)
    A = np.exp(log_A)
    y_exp = A * np.exp(B * t)
    r2_exp = r2(y, y_exp)

    r2_values = {"Linear": r2_lin, "Exponential": r2_exp}
    

    # Setting the bounds for the inflection point.
    if use_t0_bound:
        t0_min_year = x.max() + 10  # At least 10 years after the last observation
    else:
        t0_min_year = x.max() - 5   # At most five years before the last observation

    t0_min = t0_min_year - x.min() + 1
    t0_max = 2100 - x.min() + 1  # Latest inflection point in 2100
    
    
    # Fit the logistic model with different upper bounds for K.
    K_lower = max(y[-1] * (1 + min_K_growth), y.max() * 1.001)
    logistic_parameters = {}

    if use_K_upper_bound:
        K_bounds = {"Base": K_op[region] / unit_factor,
                    "Lower": K_op_low[region] / unit_factor,
                    "Upper": K_op_high[region] / unit_factor}
    else:
        K_bounds = {"Base": np.inf}

    for case, K_upper in K_bounds.items():
        if K_lower >= K_upper:
            print(f"{region}: {case} case has incompatible K bounds.")
            continue

        K0 = (K_lower + K_upper) / 2 if use_K_upper_bound else K_lower * 1.5
        r0 = 0.15
        t00 = max(t.mean(), t0_min + 1)

        # Use the base fit as the initial guess when it is within the bounds.
        p0 = [K0, r0, t00]
        if "Base" in logistic_parameters:
            base = logistic_parameters["Base"]
            if K_lower <= base[0] <= K_upper:
                p0 = base

        try:
            popt, _ = curve_fit(
                logistic, t, y, p0=p0,
                bounds=([K_lower, 0.0001, t0_min],
                        [K_upper, 2, t0_max]),
                maxfev=30000)

            logistic_parameters[case] = popt
            if case == "Base":
                parameters["Logistic"] = popt
                r2_values["Logistic"] = r2(y, logistic(t, *popt))

        except (RuntimeError, ValueError, OverflowError) as error:
            print(f"{region}: {case} logistic fit failed: {error}")


    # Selecting the model with the highest R2.
    best_model = max(r2_values, key=r2_values.get)

    # Years after the last historical observation
    future_years = np.arange(int(x.max()) + 1, end_year + 1)
    t_future = future_years - x.min() + 1

    # All projections follow their respective fitted regression curves.
    if best_model == "Linear":
        future_power = a * t_future + b
        projection_function = f"P(x) = {y_lin[-1]:.2f} + {a:.2f}(x - {int(x[-1])})"
        print_function = f"y = {a:.6f}*t + {b:.6f}"

    elif best_model == "Exponential":
        future_power = A * np.exp(B * t_future)
        projection_function = f"P(x) = {y_exp[-1]:.3f} * exp({B:.3f}(x - {int(x[-1])}))"
        print_function = f"y = {A:.6f}*exp({B:.6f}*t)"
    
    elif best_model == "Logistic": #K / (1 + np.exp(-r * (t - t0)))
        K, r, t0 = parameters["Logistic"]
        future_power = logistic(t_future, K, r, t0)
        t0_year = x.min() + t0 - 1
        projection_function = f"P(x) = {K:.0f} / (1 + exp(-{r:.2f}(x - {t0_year:.0f})))"
        print_function = (f"  K = {K:.3f} {unit}/year, r = {r:.3f}, inflection point = {x.min() + t0 - 1:.0f}")


    # Start the projection at the fitted value in the last historical year.
    x_future_plot = np.concatenate(([x[-1]], future_years))

    if best_model == "Linear":
        y_start = y_lin[-1]
    elif best_model == "Exponential":
        y_start = y_exp[-1]
    elif best_model == "Logistic":
        y_start = logistic(t[-1], *parameters["Logistic"])

    y_start = max(y_start, 0)
    y_future_plot = np.concatenate(([y_start], future_power))
    combined_data[region] = {"last_TWh": y[-1] * unit_factor, "future_TWh": future_power[-1] * unit_factor,
                             "model": best_model, "r2": r2_values[best_model]}

    print(f"\n Regression analysis for solar power in {region}:")
    print(f"  Historical period: {int(x.min())}–{int(x.max())} ({len(y)} data points)")
    print(f"  Current production: {y[-1]:.3f} {unit}/year")
    for model, value in r2_values.items():
        print(f"  {model}: R2 = {value:.4f}")
    print(f"  Selected model: {best_model}")
    print(f"  Historical regression function: {print_function}")
    print(f"  Projection in {end_year}: {future_power[-1]:.3f} {unit}/year")

    # Plotting the projection and potential ranges.
    plt.figure(figsize=(9, 5))

    # Converting the potentials to the same unit as the projection.
    op_low, op_base, op_high = (K_op_low[region] / unit_factor,
                                K_op[region] / unit_factor,
                                K_op_high[region] / unit_factor)
    rp_low, rp_base, rp_high = (K_rp_low[region] / unit_factor,
                                K_rp[region] / unit_factor,
                                K_rp_high[region] / unit_factor)

    # Calculate logistic sensitivity projections
    logistic_cases = {}
    if best_model == "Logistic":
        t_plot = np.concatenate(([t[-1]], t_future))
        logistic_cases = {case: logistic(t_plot, *popt)
                          for case, popt in logistic_parameters.items()}

    # Set the y-axis limits.
    max_generation = max(y.max(), future_power.max(),
                         *(values.max() for values in logistic_cases.values()))
    y_max = max_generation * 1.1
    if zoom_to_projection:
        if show_K_rp and rp_low <= max_generation * 1.25:
            y_max = max(y_max, rp_high * 1.1)
        if show_K_op and op_low <= max_generation * 1.25:
            y_max = max(y_max, op_high * 1.1)
    else:
        if show_K_rp:
            y_max = max(y_max, rp_high * 1.1)
        if show_K_op:
            y_max = max(y_max, op_high * 1.1)

    # Lines show the base cases and shaded areas show the potential ranges.
    if show_K_op:
        if op_low <= y_max:
            plt.axhspan(op_low, op_high, color="gray", alpha=0.15,
                        label="Optimal potential range", zorder=0)
            plt.axhline(op_base, color="gray", linestyle=":",
                        label=f"Optimal potential (base): {op_base:{potential_format}} {unit}")
        else:
            print("  Optimal potential is above the figure's y-axis.")

    if show_K_rp:
        if rp_low <= y_max:
            plt.axhspan(rp_low, rp_high, color="orange", alpha=0.18,
                        label="Realistic potential range", zorder=0)
            plt.axhline(rp_base, color="orange", linestyle="-.",
                        label=f"Realistic potential (base): {rp_base:{potential_format}} {unit}")
        else:
            print("  Realistic potential is above the figure's y-axis.")

    plt.ylim(0, y_max)
    plt.plot(x, y, linewidth=2, label="Historic Generation")
    plt.plot(x_future_plot, y_future_plot, "--", linewidth=2,
             label=f"Trend Projection: {best_model}\n{projection_function}")
    

    if all(case in logistic_cases for case in ("Lower", "Base", "Upper")):
        curves = np.array(list(logistic_cases.values()))
        plt.fill_between(x_future_plot, curves.min(axis=0), curves.max(axis=0),
                         color="tab:green", alpha=0.20,
                         label="Logistic sensitivity range")

    plt.xlabel("Year")
    plt.ylabel(f"Annual Solar Generation [{unit}/year]")
    plt.grid(True)
    plt.legend(loc='upper left')
    plt.tight_layout()
    plt.show()