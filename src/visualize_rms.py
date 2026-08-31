from pathlib import Path

import nibabel as nib
import numpy as np
import matplotlib.pyplot as plt


RMS_FOLDER = Path("processed_data/smri/rms")
OUTPUT_FOLDER = Path("processed_data/smri/qc")

OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

nii_files = list(RMS_FOLDER.glob("*.nii.gz"))

if not nii_files:
    print("ERROR: No RMS NIfTI file found.")
    exit()

nii_file = nii_files[0]

print("=" * 70)
print("COBRE RMS MRI VISUAL QUALITY CHECK")
print("=" * 70)

print("\nLoading:")
print(nii_file.name)

img = nib.load(nii_file)
data = img.get_fdata()

print("Shape:", data.shape)

# Normalize only for visualization
data = np.asarray(data)

if data.max() > 0:
    data = data / data.max()

# Middle slices
axial_index = data.shape[2] // 2
coronal_index = data.shape[1] // 2
sagittal_index = data.shape[0] // 2

axial = data[:, :, axial_index]
coronal = data[:, coronal_index, :]
sagittal = data[sagittal_index, :, :]

fig, axes = plt.subplots(1, 3, figsize=(15, 5))

axes[0].imshow(np.rot90(axial), cmap="gray")
axes[0].set_title("Axial")
axes[0].axis("off")

axes[1].imshow(np.rot90(coronal), cmap="gray")
axes[1].set_title("Coronal")
axes[1].axis("off")

axes[2].imshow(np.rot90(sagittal), cmap="gray")
axes[2].set_title("Sagittal")
axes[2].axis("off")

plt.tight_layout()

output_file = OUTPUT_FOLDER / "rms_quality_check.png"

plt.savefig(output_file, dpi=150, bbox_inches="tight")
plt.close()

print("\nQuality-check image saved to:")
print(output_file)

print("\n" + "=" * 70)
print("Visualization completed.")
print("=" * 70)