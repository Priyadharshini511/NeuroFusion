from pathlib import Path

import nibabel as nib
import numpy as np
import matplotlib.pyplot as plt


# ================================================================
# COBRE COMBINED 5-ECHO MPRAGE VISUAL QC
# ================================================================

SUBJECT_ID = "A00028408"

INPUT_FILE = Path(
    f"temp_folder/{SUBJECT_ID}/mprage_5e/"
    f"{SUBJECT_ID}_mprage_5e_combined.nii.gz"
)

OUTPUT_DIR = Path(
    "processed_data/smri/qc_mprage_5e"
)

OUTPUT_FILE = OUTPUT_DIR / (
    f"{SUBJECT_ID}_combined_mprage_qc.png"
)


print("=" * 70)
print("COBRE COMBINED 5-ECHO MPRAGE VISUAL QC")
print("=" * 70)

print("\nSubject:")
print(SUBJECT_ID)

print("\nInput:")
print(INPUT_FILE)


# ----------------------------------------------------------------
# Check input
# ----------------------------------------------------------------

if not INPUT_FILE.exists():
    raise FileNotFoundError(
        f"Combined MPRAGE image not found:\n{INPUT_FILE}"
    )

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# ----------------------------------------------------------------
# Load image
# ----------------------------------------------------------------

print("\n" + "-" * 70)
print("LOADING COMBINED MPRAGE")
print("-" * 70)

img = nib.load(INPUT_FILE)
data = img.get_fdata(dtype=np.float32)

print("Shape      :", data.shape)
print(
    "Voxel size :",
    img.header.get_zooms()[:3]
)
print("Data type  :", data.dtype)
print("Minimum    :", float(data.min()))
print("Maximum    :", float(data.max()))
print("Mean       :", float(data.mean()))
print("Std        :", float(data.std()))
print(
    "Non-zero voxels :",
    int(np.count_nonzero(data))
)


# ----------------------------------------------------------------
# Basic validation
# ----------------------------------------------------------------

if data.ndim != 3:
    raise ValueError(
        f"Expected 3D anatomical image, got {data.ndim}D."
    )

if not np.all(np.isfinite(data)):
    raise ValueError(
        "Image contains NaN or infinite values."
    )

if np.count_nonzero(data) == 0:
    raise ValueError(
        "Image contains no non-zero voxels."
    )


# ----------------------------------------------------------------
# Find useful display range
# ----------------------------------------------------------------

nonzero = data[data > 0]

p1 = np.percentile(nonzero, 1)
p99 = np.percentile(nonzero, 99)

print("\nDisplay intensity range:")
print("1st percentile  :", float(p1))
print("99th percentile :", float(p99))


# ----------------------------------------------------------------
# Select anatomical slices
# ----------------------------------------------------------------

# Use the center of the non-zero bounding box rather than simply
# assuming that the anatomical center is exactly the image center.

coords = np.argwhere(data > 0)

z_min, y_min, x_min = coords.min(axis=0)
z_max, y_max, x_max = coords.max(axis=0)

z_center = (z_min + z_max) // 2
y_center = (y_min + y_max) // 2
x_center = (x_min + x_max) // 2

print("\nNon-zero bounding box:")
print("Z:", z_min, "to", z_max)
print("Y:", y_min, "to", y_max)
print("X:", x_min, "to", x_max)

print("\nSelected center:")
print(
    "Z =", z_center,
    "Y =", y_center,
    "X =", x_center
)


# ----------------------------------------------------------------
# Create visual QC figure
# ----------------------------------------------------------------

print("\n" + "-" * 70)
print("CREATING VISUAL QC")
print("-" * 70)

fig, axes = plt.subplots(
    2,
    3,
    figsize=(15, 10)
)

fig.suptitle(
    f"{SUBJECT_ID} - Combined 5-Echo MPRAGE QC",
    fontsize=16
)


# ----------------------------------------------------------------
# Axial
# ----------------------------------------------------------------

axial = data[:, :, z_center]

axes[0, 0].imshow(
    np.rot90(axial),
    cmap="gray",
    vmin=p1,
    vmax=p99
)

axes[0, 0].set_title(
    f"Axial\nslice {z_center}"
)

axes[0, 0].axis("off")


# ----------------------------------------------------------------
# Coronal
# ----------------------------------------------------------------

coronal = data[:, y_center, :]

axes[0, 1].imshow(
    np.rot90(coronal),
    cmap="gray",
    vmin=p1,
    vmax=p99
)

axes[0, 1].set_title(
    f"Coronal\nslice {y_center}"
)

axes[0, 1].axis("off")


# ----------------------------------------------------------------
# Sagittal
# ----------------------------------------------------------------

sagittal = data[x_center, :, :]

axes[0, 2].imshow(
    np.rot90(sagittal),
    cmap="gray",
    vmin=p1,
    vmax=p99
)

axes[0, 2].set_title(
    f"Sagittal\nslice {x_center}"
)

axes[0, 2].axis("off")


# ----------------------------------------------------------------
# Additional axial slices
# ----------------------------------------------------------------

z_low = int(
    z_min + 0.30 * (z_max - z_min)
)

z_high = int(
    z_min + 0.70 * (z_max - z_min)
)


axes[1, 0].imshow(
    np.rot90(data[:, :, z_low]),
    cmap="gray",
    vmin=p1,
    vmax=p99
)

axes[1, 0].set_title(
    f"Axial lower\nslice {z_low}"
)

axes[1, 0].axis("off")


axes[1, 1].imshow(
    np.rot90(data[:, :, z_high]),
    cmap="gray",
    vmin=p1,
    vmax=p99
)

axes[1, 1].set_title(
    f"Axial upper\nslice {z_high}"
)

axes[1, 1].axis("off")


# ----------------------------------------------------------------
# Intensity histogram
# ----------------------------------------------------------------

axes[1, 2].hist(
    nonzero,
    bins=100
)

axes[1, 2].set_title(
    "Non-zero intensity distribution"
)

axes[1, 2].set_xlabel(
    "Intensity"
)

axes[1, 2].set_ylabel(
    "Voxel count"
)


plt.tight_layout()


# ----------------------------------------------------------------
# Save
# ----------------------------------------------------------------

print("\nSaving QC image:")
print(OUTPUT_FILE)

plt.savefig(
    OUTPUT_FILE,
    dpi=150,
    bbox_inches="tight"
)

plt.close()


# ----------------------------------------------------------------
# Final status
# ----------------------------------------------------------------

print("\n" + "=" * 70)
print("COMBINED MPRAGE VISUAL QC COMPLETED")
print("=" * 70)

print("\nQC image:")
print(OUTPUT_FILE)

print("\nSTATUS: SUCCESS")

print("\nMANUAL VISUAL CHECK REQUIRED:")
print("1. Brain should be clearly visible.")
print("2. Brain should not be severely truncated.")
print("3. No major motion or reconstruction artifact should be present.")
print("4. Cerebral hemispheres should have plausible anatomical appearance.")
print("5. There should not be a large empty/missing region.")
print("6. Image orientation should appear consistent across views.")

print("\nNEXT STEP:")
print("After visual QC passes, proceed to brain extraction.")
print("=" * 70)