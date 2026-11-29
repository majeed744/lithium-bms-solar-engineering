import csv
import matplotlib.pyplot as plt

module_cols = ["M1_V", "M2_V", "M3_V", "M4_V", "M5_V", "M6_V", "M7_V", "M8_V"]

times = []
currents = []
temps = []
voltages_by_mod = {col: [] for col in module_cols}
fault_count = 0
peak_delta_mv = 0
lowest_overall_v = 99.0

print("=== BMS DISCHARGE LOG ANALYSIS REPORT ===")
print(f"{'Time(m)':<8} {'Curr(A)':<8} {'Temp(C)':<8} {'Min_V':<8} {'Delta(mV)':<10} {'Weakest'}")
print("-" * 55)

# 1. Read the CSV file using Python's built-in csv module
with open("bms_discharge_log.csv", mode="r", newline="") as file:
    reader = csv.DictReader(file)
    for row in reader:
        t = int(row["Time_Min"])
        curr = float(row["Current_A"])
        temp = float(row["Temp_C"])
        
        times.append(t)
        currents.append(curr)
        temps.append(temp)
        
        # Extract all 8 module voltages for this timestamp
        row_vols = {col: float(row[col]) for col in module_cols}
        for col, v in row_vols.items():
            voltages_by_mod[col].append(v)
            
        max_v = max(row_vols.values())
        min_v = min(row_vols.values())
        weakest_mod = min(row_vols, key=row_vols.get)
        delta_mv = (max_v - min_v) * 1000
        
        if delta_mv > 50:
            fault_count += 1
        if delta_mv > peak_delta_mv:
            peak_delta_mv = delta_mv
        if min_v < lowest_overall_v:
            lowest_overall_v = min_v
            
        print(f"{t:<8} {curr:<8.1f} {temp:<8.1f} {min_v:<8.2f} {delta_mv:<10.0f} {weakest_mod}")

print("-" * 55)
print(f"[ALERT] Imbalance exceeded 50 mV at {fault_count} timestamps!")
print(f"Peak Imbalance: {peak_delta_mv:.0f} mV (Lowest Cell: {lowest_overall_v:.2f}V)")

# 2. Plot Multi-Module Discharge Curves
plt.figure(figsize=(9, 5))
for col in module_cols:
    if col == "M5_V":
        plt.plot(times, voltages_by_mod[col], marker="o", linewidth=2.5, color="red", label=f"{col} (Faulty)")
    else:
        plt.plot(times, voltages_by_mod[col], marker="o", alpha=0.65, label=col)

plt.axhline(y=3.0, color="darkorange", linestyle="--", linewidth=1.5, label="BMS Low-Voltage Cutoff (3.0V)")
plt.title("8S Lithium Pack Discharge Curve & Weak Cell Isolation")
plt.xlabel("Discharge Time (Minutes)")
plt.ylabel("Module Voltage (V)")
plt.legend(loc="lower left", ncol=3, fontsize=8)
plt.grid(True, linestyle=":", alpha=0.6)
plt.tight_layout()
plt.savefig("discharge_curve.png", dpi=150)
print("Saved multi-cell discharge curve to: discharge_curve.png")
plt.show()
# Estimate Module 5 DC Internal Resistance (DCIR) from load-to-rest voltage rebound
v_under_load = voltages_by_mod["M5_V"][-2]   # Minute 60 (47A load)
v_at_rest = voltages_by_mod["M5_V"][-1]      # Minute 70 (0A rest)
load_current = currents[-2]
dcir_mohm = ((v_at_rest - v_under_load) / load_current) * 1000
print(f"Estimated M5 Internal Resistance (DCIR): {dcir_mohm:.2f} mOhm")
