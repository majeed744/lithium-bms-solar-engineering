import matplotlib.pyplot as plt
module_voltages = [3.67, 3.68, 3.72, 3.70, 2.84, 3.69, 3.71, 3.73]

print("=== 8S BATTERY MODULE DIAGNOSTIC REPORT ===")

for mod_num, v in enumerate(module_voltages, start=1):
    if v < 3.0:
        print(f"Module {mod_num}: {v:.2f}V  --> [FAULT: Below 3.0V!]")
    else:
        print(f"Module {mod_num}: {v:.2f}V  --> [OK]")

total_pack_v = sum(module_voltages)
lowest_v = min(module_voltages)
highest_v = max(module_voltages)
imbalance_mv = (highest_v - lowest_v) * 1000  # Convert Volts to millivolts

print("-" * 44)
print(f"Total Pack Voltage:  {total_pack_v:.2f} V")
print(f"Highest / Lowest:    {highest_v:.2f} V / {lowest_v:.2f} V")
print(f"Pack Imbalance:      {imbalance_mv:.0f} mV")

# --- Generate Visual Diagnostic Bar Chart ---
labels = [f"M{i}" for i in range(1, len(module_voltages) + 1)]
colors = ["red" if v < 3.0 else "seagreen" for v in module_voltages]

plt.figure(figsize=(8, 4.5))
plt.bar(labels, module_voltages, color=colors)
plt.axhline(y=3.0, color="darkorange", linestyle="--", label="BMS Low-Voltage Cutoff (3.0V)")
plt.ylim(0, 4.5)
plt.title(f"8S Lithium Pack Module Voltages (Imbalance: {imbalance_mv:.0f} mV)")
plt.xlabel("Battery Module")
plt.ylabel("Voltage (V)")
plt.legend()
plt.tight_layout()
plt.savefig("module_voltages.png", dpi=150)
print("Saved visual chart to: module_voltages.png")