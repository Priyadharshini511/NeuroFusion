import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt


# ==============================================================
# COBRE AAL sMRI FEATURE VISUALIZATION
# ==============================================================

print("=" * 70)
print("COBRE AAL sMRI FEATURE VISUALIZATION")
print("=" * 70)


# --------------------------------------------------------------
# Paths
# --------------------------------------------------------------

input_file = "processed_data/smri/features/subject_001_aal_features.csv"

qc_dir = "processed_data/smri/qc"
output_file = os.path.join(
    qc_dir,
    "aal_features_quality_check.png"
)

os.makedirs(qc_dir, exist_ok=True)


# --------------------------------------------------------------
# Load features
# --------------------------------------------------------------

print("\nLoading:")
print(input_file)

df = pd.read_csv(input_file)

subject_id = df.iloc[0, 0]
features = df.iloc[0, 1:].astype(float)

print("\nSubject ID:", subject_id)
print("Number of AAL features:", len(features))


# --------------------------------------------------------------
# Feature statistics
# --------------------------------------------------------------

print("\nFeature statistics:")
print("Minimum:", features.min())
print("Maximum:", features.max())
print("Mean:", features.mean())
print("Standard deviation:", features.std())


# --------------------------------------------------------------
# Create visualization
# --------------------------------------------------------------

plt.figure(figsize=(16, 7))

plt.bar(
    range(len(features)),
    features.values
)

plt.axhline(
    y=0,
    linewidth=1
)

plt.xlabel("AAL ROI")
plt.ylabel("Normalized Mean Intensity")

plt.title(
    "AAL-Based sMRI Features - Subject 001"
)

# Show every 10th ROI label to avoid overcrowding
tick_positions = range(0, len(features), 10)

plt.xticks(
    tick_positions,
    features.index[tick_positions],
    rotation=90,
    fontsize=8
)

plt.grid(
    axis="y",
    alpha=0.3
)

plt.tight_layout()


# --------------------------------------------------------------
# Save figure
# --------------------------------------------------------------

plt.savefig(
    output_file,
    dpi=200,
    bbox_inches="tight"
)

plt.close()


# --------------------------------------------------------------
# Completion
# --------------------------------------------------------------

print("\nQuality-check image saved to:")
print(output_file)

print("\n" + "=" * 70)
print("AAL FEATURE VISUALIZATION COMPLETED")
print("=" * 70)