# import os
# import nibabel as nib
# import numpy as np
# import matplotlib.pyplot as plt

# INPUT = "processed_data/smri/n4/subject_001_n4.nii.gz"
# OUTPUT_DIR = "processed_data/smri/qc"
# OUTPUT = os.path.join(OUTPUT_DIR, "n4_quality_check.png")

# os.makedirs(OUTPUT_DIR, exist_ok=True)

# print("=" * 70)
# print("COBRE N4 MRI VISUAL QUALITY CHECK")
# print("=" * 70)

# img = nib.load(INPUT)
# data = img.get_fdata()

# print("\nLoading:")
# print(os.path.basename(INPUT))
# print("Shape:", data.shape)

# # Use middle slices
# sagittal = data.shape[0] // 2
# coronal = data.shape[1] // 2
# axial = data.shape[2] // 2

# fig, axes = plt.subplots(1, 3, figsize=(15, 5))

# axes[0].imshow(np.rot90(data[sagittal, :, :]), cmap="gray")
# axes[0].set_title("Sagittal")
# axes[0].axis("off")

# axes[1].imshow(np.rot90(data[:, coronal, :]), cmap="gray")
# axes[1].set_title("Coronal")
# axes[1].axis("off")

# axes[2].imshow(np.rot90(data[:, :, axial]), cmap="gray")
# axes[2].set_title("Axial")
# axes[2].axis("off")

# plt.suptitle("N4 Bias-Field Corrected MRI", fontsize=14)
# plt.tight_layout()

# plt.savefig(OUTPUT, dpi=150, bbox_inches="tight")
# plt.close()

# print("\nQuality-check image saved to:")
# print(OUTPUT)

# print("\n" + "=" * 70)
# print("Visualization completed.")
# print("=" * 70)

from pathlib import Path
import nibabel as nib
import numpy as np
import matplotlib.pyplot as plt


# ============================================================
# COBRE A00028408 N4 VISUAL QUALITY CHECK
# ============================================================

SUBJECT = "A00028408"

INPUT = Path(
    r"processed_data\smri\n4\A00028408_n4.nii.gz"
)

OUTPUT_DIR = Path(
    r"processed_data\smri\qc\n4"
)

OUTPUT = OUTPUT_DIR / f"{SUBJECT}_n4_quality_check.png"


print("=" * 70)
print("COBRE A00028408 N4 MRI VISUAL QUALITY CHECK")
print("=" * 70)

print()
print("Loading:")
print(INPUT)

if not INPUT.exists():
    print()
    print("ERROR: N4 image not found.")
    print(INPUT)
    raise SystemExit(1)

img = nib.load(INPUT)
data = img.get_fdata(dtype=np.float32)

print("Shape      :", data.shape)
print("Voxel size :", img.header.get_zooms()[:3])
print("Minimum    :", data.min())
print("Maximum    :", data.max())
print("Mean       :", data.mean())
print("Std        :", data.std())
print("Non-zero   :", np.count_nonzero(data))
print("NaN        :", np.isnan(data).sum())
print("Inf        :", np.isinf(data).sum())

if np.isnan(data).any() or np.isinf(data).any():
    print("ERROR: Image contains NaN or Inf values.")
    raise SystemExit(1)

# ------------------------------------------------------------
# DISPLAY RANGE
# ------------------------------------------------------------

nonzero = data[data > 0]

if len(nonzero) == 0:
    print("ERROR: No non-zero voxels.")
    raise SystemExit(1)

vmin = np.percentile(nonzero, 1)
vmax = np.percentile(nonzero, 99)

# ------------------------------------------------------------
# CENTER SLICES
# ------------------------------------------------------------

center_x = data.shape[0] // 2
center_y = data.shape[1] // 2
center_z = data.shape[2] // 2

sagittal = data[center_x, :, :]
coronal = data[:, center_y, :]
axial = data[:, :, center_z]

# ------------------------------------------------------------
# CREATE QC FIGURE
# ------------------------------------------------------------

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

fig = plt.figure(figsize=(15, 5))

ax1 = fig.add_subplot(1, 3, 1)
ax1.imshow(
    np.rot90(sagittal),
    cmap="gray",
    vmin=vmin,
    vmax=vmax
)
ax1.set_title(f"Sagittal\nX = {center_x}")
ax1.axis("off")

ax2 = fig.add_subplot(1, 3, 2)
ax2.imshow(
    np.rot90(coronal),
    cmap="gray",
    vmin=vmin,
    vmax=vmax
)
ax2.set_title(f"Coronal\nY = {center_y}")
ax2.axis("off")

ax3 = fig.add_subplot(1, 3, 3)
ax3.imshow(
    np.rot90(axial),
    cmap="gray",
    vmin=vmin,
    vmax=vmax
)
ax3.set_title(f"Axial\nZ = {center_z}")
ax3.axis("off")

fig.suptitle(
    f"{SUBJECT} - N4 Bias-Corrected MRI QC",
    fontsize=14
)

plt.tight_layout()

fig.savefig(
    OUTPUT,
    dpi=150,
    bbox_inches="tight"
)

plt.close(fig)

print()
print("QC image saved to:")
print(OUTPUT)

print()
print("=" * 70)
print("A00028408 N4 VISUAL QC COMPLETED")
print("=" * 70)

print()
print("MANUAL CHECK:")
print("1. Brain is clearly visible.")
print("2. Brain is not severely truncated.")
print("3. No major motion/reconstruction artifact.")
print("4. Intensity appears reasonably uniform.")
print("5. No large missing regions.")
print("6. Anatomical structure looks plausible.")

print()
print("STATUS: SUCCESS")