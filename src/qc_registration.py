import SimpleITK as sitk
import numpy as np
import matplotlib.pyplot as plt
import os

subject = "A00000300"

mni_path = "processed_data/smri/mni/mni152_template_2mm.nii.gz"
registered_path = f"processed_data/smri/registered/{subject}_mni.nii.gz"

mni = sitk.GetArrayFromImage(
    sitk.ReadImage(mni_path, sitk.sitkFloat32)
)

registered = sitk.GetArrayFromImage(
    sitk.ReadImage(registered_path, sitk.sitkFloat32)
)

# Normalize intensities for visualization
def normalize(image):
    image = image.astype(np.float32)
    nonzero = image[image > 0]

    if len(nonzero) == 0:
        return image

    low = np.percentile(nonzero, 1)
    high = np.percentile(nonzero, 99)

    image = (image - low) / (high - low + 1e-8)
    return np.clip(image, 0, 1)


mni = normalize(mni)
registered = normalize(registered)

# Middle slices
z = mni.shape[0] // 2
y = mni.shape[1] // 2
x = mni.shape[2] // 2

os.makedirs("processed_data/smri/qc", exist_ok=True)

fig, axes = plt.subplots(3, 3, figsize=(12, 12))

# -----------------------------
# Axial
# -----------------------------
axes[0, 0].imshow(mni[z], cmap="gray")
axes[0, 0].set_title("MNI - Axial")

axes[0, 1].imshow(registered[z], cmap="gray")
axes[0, 1].set_title("Registered - Axial")

axes[0, 2].imshow(mni[z], cmap="gray")
axes[0, 2].imshow(
    registered[z],
    cmap="jet",
    alpha=0.35
)
axes[0, 2].set_title("Overlay - Axial")

# -----------------------------
# Coronal
# -----------------------------
axes[1, 0].imshow(mni[:, y, :], cmap="gray")
axes[1, 0].set_title("MNI - Coronal")

axes[1, 1].imshow(registered[:, y, :], cmap="gray")
axes[1, 1].set_title("Registered - Coronal")

axes[1, 2].imshow(mni[:, y, :], cmap="gray")
axes[1, 2].imshow(
    registered[:, y, :],
    cmap="jet",
    alpha=0.35
)
axes[1, 2].set_title("Overlay - Coronal")

# -----------------------------
# Sagittal
# -----------------------------
axes[2, 0].imshow(mni[:, :, x], cmap="gray")
axes[2, 0].set_title("MNI - Sagittal")

axes[2, 1].imshow(registered[:, :, x], cmap="gray")
axes[2, 1].set_title("Registered - Sagittal")

axes[2, 2].imshow(mni[:, :, x], cmap="gray")
axes[2, 2].imshow(
    registered[:, :, x],
    cmap="jet",
    alpha=0.35
)
axes[2, 2].set_title("Overlay - Sagittal")

for ax in axes.flat:
    ax.axis("off")

plt.tight_layout()

output = (
    f"processed_data/smri/qc/"
    f"{subject}_registration_qc.png"
)

plt.savefig(output, dpi=150, bbox_inches="tight")
plt.close()

print("=" * 70)
print("REGISTRATION QC")
print("=" * 70)
print("Subject:", subject)
print("MNI shape:", mni.shape)
print("Registered shape:", registered.shape)
print("QC image saved:")
print(output)