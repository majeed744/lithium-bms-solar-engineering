import matplotlib.pyplot as plt

# 1. Historical Lithium Cell Aging Dataset (DC Internal Resistance vs. State of Health)
dcir_mohm = [1.20, 1.35, 1.50, 1.72, 1.95, 2.20, 2.48, 2.75, 3.10, 3.45]
soh_percent = [100.0, 97.5, 95.0, 91.2, 87.5, 83.0, 78.5, 74.0, 68.0, 62.5]

def train_linear_model(x_values, y_values):
    """Trains an Ordinary Least Squares (OLS) linear regression model from scratch."""
    n = len(x_values)
    mean_x = sum(x_values) / n
    mean_y = sum(y_values) / n

    numerator = sum((x_values[i] - mean_x) * (y_values[i] - mean_y) for i in range(n))
    denominator = sum((x_values[i] - mean_x) ** 2 for i in range(n))

    slope = numerator / denominator
    intercept = mean_y - (slope * mean_x)
    return slope, intercept

def predict_soh(dcir, slope, intercept):
    """Uses learned model parameters (y = mx + b) to predict battery SoH %."""
    predicted = (slope * dcir) + intercept
    return max(0.0, min(100.0, predicted))

# 2. Train the AI Model on the Aging Dataset
m, b = train_linear_model(dcir_mohm, soh_percent)

print("=== LITHIUM BATTERY AI STATE-OF-HEALTH (SoH) PREDICTOR ===")
print(f"Learned Degradation Model: SoH = ({m:.2f} * DCIR_mOhm) + {b:.2f}")
print("-" * 58)

# 3. Predict Health on Workshop Modules (Including Day 4's Faulty 2.98 mOhm Module 5)
workshop_modules = {
    "Module 1 (Healthy)": 1.48,
    "Module 5 (Day 4 Fault)": 2.98,
    "Spare Salvage Cell": 2.35
}

for name, res in workshop_modules.items():
    est_soh = predict_soh(res, m, b)
    status = "REPLACE (<80% SoH)" if est_soh < 80.0 else "HEALTHY (>=80% SoH)"
    print(f"{name:<24} | DCIR: {res:.2f} mOhm | Predicted SoH: {est_soh:.1f}% --> [{status}]")

# 4. Plot Training Data + Regression Line + Workshop Predictions
plt.figure(figsize=(8.5, 4.8))
plt.scatter(dcir_mohm, soh_percent, color="navy", label="Historical Lab Aging Data")

line_x = [1.1, 3.6]
line_y = [predict_soh(x, m, b) for x in line_x]
plt.plot(line_x, line_y, color="teal", linestyle="--", linewidth=2, label="Trained AI Regression Model")

# Highlight Module 5 prediction
m5_soh = predict_soh(2.98, m, b)
plt.scatter([2.98], [m5_soh], color="red", s=100, zorder=5, label=f"Module 5 Prediction ({m5_soh:.1f}% SoH)")

plt.axhline(y=80.0, color="darkorange", linestyle=":", linewidth=1.5, label="End-of-Life Threshold (80% SoH)")
plt.title("AI Battery State-of-Health (SoH) Prediction from Internal Resistance")
plt.xlabel("DC Internal Resistance - DCIR (mOhm)")
plt.ylabel("Battery State of Health - SoH (%)")
plt.legend()
plt.grid(True, linestyle=":", alpha=0.6)
plt.tight_layout()
plt.savefig("soh_prediction.png", dpi=150)
print("-" * 58)
print("Saved AI prediction chart to: soh_prediction.png")
