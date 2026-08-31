import os
import nibabel as nib
import numpy as np
import matplotlib.pyplot as plt

INPUT = "processed_data/smri/hd_bet/subject_001_brain.nii.gz"
OUTPUT_DIR = "processed_data/smri/qc"
OUTPUT = os.path.join(OUTPUT_DIR, "hd_bet_quality_check.png")

os.makedirs(OUTPUT_DIR, exist_ok=True)

print("=" * 70)
print("COBRE HD-BET MRI VISUAL QUALITY CHECK")
print("=" * 70)

print("\nLoading:")
print(os.path.basename(INPUT))

img = nib.load(INPUT)
data = img.get_fdata()

print("Shape:", data.shape)

# Find the middle slices
sagittal = data.shape[0] // 2
coronal = data.shape[1] // 2
axial = data.shape[2] // 2

fig, axes = plt.subplots(1, 3, figsize=(15, 5))

# Sagittal
axes[0].imshow(
    np.rot90(data[sagittal, :, :]),
    cmap="gray"
)
axes[0].set_title("Sagittal")
axes[0].axis("off")

# Coronal
axes[1].imshow(
    np.rot90(data[:, coronal, :]),
    cmap="gray"
)
axes[1].set_title("Coronal")
axes[1].axis("off")

# Axial
axes[2].imshow(
    np.rot90(data[:, :, axial]),
    cmap="gray"
)
axes[2].set_title("Axial")
axes[2].axis("off")

plt.suptitle("HD-BET Brain-Extracted MRI", fontsize=14)
plt.tight_layout()

plt.savefig(OUTPUT, dpi=150, bbox_inches="tight")
plt.close()

print("\nQuality-check image saved to:")
print(OUTPUT)

print("\n" + "=" * 70)
print("Visualization completed.")
print("=" * 70)