import SimpleITK as sitk
import numpy as np
import matplotlib.pyplot as plt
import os

subject = "A00000300"

brain_path = f"processed_data/smri/hd_bet/{subject}_brain.nii.gz"
mask_path = f"processed_data/smri/hd_bet/{subject}_brain_bet.nii.gz"

brain = sitk.GetArrayFromImage(sitk.ReadImage(brain_path))
mask = sitk.GetArrayFromImage(sitk.ReadImage(mask_path))

# Choose middle slices
z = brain.shape[0] // 2
y = brain.shape[1] // 2
x = brain.shape[2] // 2

os.makedirs("processed_data/smri/qc", exist_ok=True)

fig, axes = plt.subplots(1, 3, figsize=(15, 5))

# Axial
axes[0].imshow(brain[z], cmap="gray")
axes[0].set_title(f"Axial slice {z}")
axes[0].axis("off")

# Coronal
axes[1].imshow(brain[:, y, :], cmap="gray")
axes[1].set_title(f"Coronal slice {y}")
axes[1].axis("off")

# Sagittal
axes[2].imshow(brain[:, :, x], cmap="gray")
axes[2].set_title(f"Sagittal slice {x}")
axes[2].axis("off")

plt.tight_layout()

output = f"processed_data/smri/qc/{subject}_hdbet_qc.png"
plt.savefig(output, dpi=150, bbox_inches="tight")
plt.close()

print("QC image saved:")
print(output)