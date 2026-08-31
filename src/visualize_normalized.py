from pathlib import Path
import nibabel as nib
import numpy as np
import matplotlib.pyplot as plt


# ============================================================
# COBRE A00028408 NORMALIZED MRI VISUAL QC
# ============================================================

SUBJECT = "A00028408"

INPUT_FILE = Path(
    f"processed_data/smri/normalized/{SUBJECT}_normalized.nii.gz"
)

OUTPUT_DIR = Path("processed_data/smri/qc/normalized")
OUTPUT_FILE = OUTPUT_DIR / f"{SUBJECT}_normalized_quality_check.png"


print("=" * 70)
print("COBRE A00028408 NORMALIZED MRI VISUAL QUALITY CHECK")
print("=" * 70)

print("\nLoading:")
print(INPUT_FILE)


# ------------------------------------------------------------
# CHECK INPUT
# ------------------------------------------------------------

if not INPUT_FILE.exists():
    raise FileNotFoundError(
        f"Normalized image not found:\n{INPUT_FILE}"
    )

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ------------------------------------------------------------
# LOAD IMAGE
# ------------------------------------------------------------

img = nib.load(INPUT_FILE)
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


# ------------------------------------------------------------
# FIND BRAIN REGION
# ------------------------------------------------------------

nonzero = np.abs(data) > 1e-6

if not np.any(nonzero):
    raise ValueError("No non-zero image data found.")

coords = np.argwhere(nonzero)

z_min, y_min, x_min = coords.min(axis=0)
z_max, y_max, x_max = coords.max(axis=0)

print("\nNon-zero bounding box:")
print(f"Z: {z_min} to {z_max}")
print(f"Y: {y_min} to {y_max}")
print(f"X: {x_min} to {x_max}")


# ------------------------------------------------------------
# SELECT CENTER OF BRAIN REGION
# ------------------------------------------------------------

z = int((z_min + z_max) / 2)
y = int((y_min + y_max) / 2)
x = int((x_min + x_max) / 2)

print("\nSelected center:")
print(f"Z = {z}")
print(f"Y = {y}")
print(f"X = {x}")


# ------------------------------------------------------------
# DISPLAY RANGE
# ------------------------------------------------------------

brain_values = data[nonzero]

vmin = np.percentile(brain_values, 1)
vmax = np.percentile(brain_values, 99)

print("\nDisplay intensity range:")
print(f"1st percentile  : {vmin}")
print(f"99th percentile : {vmax}")


# ------------------------------------------------------------
# CREATE VISUAL QC
# ------------------------------------------------------------

print("\n" + "-" * 70)
print("CREATING VISUAL QC")
print("-" * 70)

fig, axes = plt.subplots(
    1,
    3,
    figsize=(15, 5)
)


# Sagittal
axes[0].imshow(
    np.rot90(data[:, :, x]),
    cmap="gray",
    vmin=vmin,
    vmax=vmax
)

axes[0].set_title(
    f"Sagittal\nX = {x}"
)

axes[0].axis("off")


# Coronal
axes[1].imshow(
    np.rot90(data[:, y, :]),
    cmap="gray",
    vmin=vmin,
    vmax=vmax
)

axes[1].set_title(
    f"Coronal\nY = {y}"
)

axes[1].axis("off")


# Axial
axes[2].imshow(
    np.rot90(data[z, :, :]),
    cmap="gray",
    vmin=vmin,
    vmax=vmax
)

axes[2].set_title(
    f"Axial\nZ = {z}"
)

axes[2].axis("off")


fig.suptitle(
    f"{SUBJECT} - Intensity Normalized MRI QC",
    fontsize=14
)

plt.tight_layout()


# ------------------------------------------------------------
# SAVE
# ------------------------------------------------------------

plt.savefig(
    OUTPUT_FILE,
    dpi=150,
    bbox_inches="tight"
)

plt.close()

print("\nQC image saved to:")
print(OUTPUT_FILE)

print("\n" + "=" * 70)
print("A00028408 NORMALIZED MRI VISUAL QC COMPLETED")
print("=" * 70)

print("\nMANUAL CHECK:")
print("1. Brain is clearly visible.")
print("2. Brain is not severely truncated.")
print("3. No major motion/reconstruction artifact.")
print("4. Intensity distribution appears reasonable.")
print("5. No large missing regions.")
print("6. Anatomical structure remains plausible.")
print("7. No obvious abnormal intensity clipping.")

print("\nSTATUS: SUCCESS")

print("\nNEXT STEP:")
print(
    "After visual QC passes, proceed to MNI152 affine registration."
)