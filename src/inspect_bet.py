from pathlib import Path

import nibabel as nib
import numpy as np
import matplotlib.pyplot as plt


# ================================================================
# HD-BET VISUAL INSPECTION
# ================================================================

BET_FOLDER = Path("processed_data/smri/mprage_5e_bet")

BRAIN_FILE = (
    BET_FOLDER /
    "A00028408_echo1_bet.nii.gz"
)

MASK_FILE = (
    BET_FOLDER /
    "A00028408_echo1_bet_bet.nii.gz"
)


print("=" * 70)
print("COBRE HD-BET RESULT INSPECTION")
print("=" * 70)


# ================================================================
# CHECK FILES
# ================================================================

print("\n" + "-" * 70)
print("CHECKING HD-BET OUTPUT")
print("-" * 70)

if not BRAIN_FILE.exists():
    raise FileNotFoundError(
        f"Brain-extracted file not found:\n{BRAIN_FILE}"
    )

if not MASK_FILE.exists():
    raise FileNotFoundError(
        f"Brain mask file not found:\n{MASK_FILE}"
    )

print("Brain-extracted image:")
print(BRAIN_FILE)

print("\nBrain mask:")
print(MASK_FILE)


# ================================================================
# LOAD FILES
# ================================================================

print("\n" + "-" * 70)
print("LOADING HD-BET RESULTS")
print("-" * 70)

brain_img = nib.load(BRAIN_FILE)
mask_img = nib.load(MASK_FILE)

brain = brain_img.get_fdata(dtype=np.float32)
mask = mask_img.get_fdata(dtype=np.float32)

print("Brain shape:", brain.shape)
print("Mask shape :", mask.shape)

print(
    "Brain voxel size:",
    brain_img.header.get_zooms()[:3]
)

print(
    "Mask voxel size :",
    mask_img.header.get_zooms()[:3]
)

print(
    "Brain data type:",
    brain_img.get_data_dtype()
)

print(
    "Mask data type:",
    mask_img.get_data_dtype()
)


# ================================================================
# VERIFY SHAPE
# ================================================================

expected_shape = (256, 256, 192)

if brain.shape != expected_shape:
    raise RuntimeError(
        f"Unexpected brain shape: {brain.shape}"
    )

if mask.shape != expected_shape:
    raise RuntimeError(
        f"Unexpected mask shape: {mask.shape}"
    )


# ================================================================
# VERIFY MASK
# ================================================================

print("\n" + "-" * 70)
print("MASK VERIFICATION")
print("-" * 70)

unique_mask_values = np.unique(mask)

print(
    "Unique mask values:",
    unique_mask_values
)

mask_voxels = np.count_nonzero(mask > 0)

total_voxels = mask.size

mask_percentage = (
    mask_voxels /
    total_voxels
) * 100

print(
    f"Brain-mask voxels: {mask_voxels:,}"
)

print(
    f"Total voxels     : {total_voxels:,}"
)

print(
    f"Mask coverage    : {mask_percentage:.2f}%"
)

if mask_voxels == 0:
    raise RuntimeError(
        "HD-BET mask is empty."
    )


# ================================================================
# VERIFY BRAIN IMAGE
# ================================================================

print("\n" + "-" * 70)
print("BRAIN IMAGE VERIFICATION")
print("-" * 70)

print(
    "Minimum intensity:",
    float(brain.min())
)

print(
    "Maximum intensity:",
    float(brain.max())
)

print(
    "Mean intensity:",
    float(brain.mean())
)

print(
    "Non-zero voxels:",
    np.count_nonzero(brain)
)

if not np.all(np.isfinite(brain)):
    raise RuntimeError(
        "Brain-extracted image contains NaN or infinite values."
    )


# ================================================================
# VERIFY AFFINE
# ================================================================

print("\n" + "-" * 70)
print("AFFINE VERIFICATION")
print("-" * 70)

print("Brain affine:")
print(brain_img.affine)

print("\nMask affine:")
print(mask_img.affine)

if not np.allclose(
    brain_img.affine,
    mask_img.affine,
    atol=1e-4
):
    raise RuntimeError(
        "Brain image and mask have different affine matrices."
    )

print("\nBrain image and mask geometry: PASS")


# ================================================================
# PREPARE VISUALIZATION
# ================================================================

axial_index = brain.shape[2] // 2
coronal_index = brain.shape[1] // 2
sagittal_index = brain.shape[0] // 2

print("\n" + "-" * 70)
print("INSPECTION SLICES")
print("-" * 70)

print("Axial slice   :", axial_index)
print("Coronal slice :", coronal_index)
print("Sagittal slice:", sagittal_index)


# ================================================================
# CREATE MASKED IMAGE
# ================================================================

masked = brain * (mask > 0)


# ================================================================
# VISUAL INSPECTION
# ================================================================

print("\n" + "=" * 70)
print("DISPLAYING HD-BET RESULTS")
print("=" * 70)

print("\nThe following views will be displayed:")

print("  1. Original Echo 1")
print("  2. HD-BET brain-extracted image")
print("  3. HD-BET mask")
print("  4. Original + mask overlay")


# ----------------------------------------------------------------
# Axial
# ----------------------------------------------------------------

plt.figure(figsize=(16, 4))

plt.subplot(1, 4, 1)

plt.imshow(
    brain[:, :, axial_index].T,
    cmap="gray",
    origin="lower"
)

plt.title("Original / HD-BET Input")
plt.axis("off")


plt.subplot(1, 4, 2)

plt.imshow(
    masked[:, :, axial_index].T,
    cmap="gray",
    origin="lower"
)

plt.title("Brain Extracted")
plt.axis("off")


plt.subplot(1, 4, 3)

plt.imshow(
    mask[:, :, axial_index].T,
    cmap="gray",
    origin="lower"
)

plt.title("Brain Mask")
plt.axis("off")


plt.subplot(1, 4, 4)

plt.imshow(
    brain[:, :, axial_index].T,
    cmap="gray",
    origin="lower"
)

plt.imshow(
    mask[:, :, axial_index].T,
    cmap="gray",
    alpha=0.35,
    origin="lower"
)

plt.title("Mask Overlay")
plt.axis("off")

plt.tight_layout()
plt.show()


# ----------------------------------------------------------------
# Coronal
# ----------------------------------------------------------------

plt.figure(figsize=(16, 4))

plt.subplot(1, 4, 1)

plt.imshow(
    brain[:, coronal_index, :].T,
    cmap="gray",
    origin="lower"
)

plt.title("Original / HD-BET Input")
plt.axis("off")


plt.subplot(1, 4, 2)

plt.imshow(
    masked[:, coronal_index, :].T,
    cmap="gray",
    origin="lower"
)

plt.title("Brain Extracted")
plt.axis("off")


plt.subplot(1, 4, 3)

plt.imshow(
    mask[:, coronal_index, :].T,
    cmap="gray",
    origin="lower"
)

plt.title("Brain Mask")
plt.axis("off")


plt.subplot(1, 4, 4)

plt.imshow(
    brain[:, coronal_index, :].T,
    cmap="gray",
    origin="lower"
)

plt.imshow(
    mask[:, coronal_index, :].T,
    cmap="gray",
    alpha=0.35,
    origin="lower"
)

plt.title("Mask Overlay")
plt.axis("off")

plt.tight_layout()
plt.show()


# ----------------------------------------------------------------
# Sagittal
# ----------------------------------------------------------------

plt.figure(figsize=(16, 4))

plt.subplot(1, 4, 1)

plt.imshow(
    brain[sagittal_index, :, :].T,
    cmap="gray",
    origin="lower"
)

plt.title("Original / HD-BET Input")
plt.axis("off")


plt.subplot(1, 4, 2)

plt.imshow(
    masked[sagittal_index, :, :].T,
    cmap="gray",
    origin="lower"
)

plt.title("Brain Extracted")
plt.axis("off")


plt.subplot(1, 4, 3)

plt.imshow(
    mask[sagittal_index, :, :].T,
    cmap="gray",
    origin="lower"
)

plt.title("Brain Mask")
plt.axis("off")


plt.subplot(1, 4, 4)

plt.imshow(
    brain[sagittal_index, :, :].T,
    cmap="gray",
    origin="lower"
)

plt.imshow(
    mask[sagittal_index, :, :].T,
    cmap="gray",
    alpha=0.35,
    origin="lower"
)

plt.title("Mask Overlay")
plt.axis("off")

plt.tight_layout()
plt.show()


# ================================================================
# FINAL STATUS
# ================================================================

print("\n" + "=" * 70)
print("HD-BET VISUAL INSPECTION COMPLETED")
print("=" * 70)

print("\nNo NIfTI files were modified.")
print("No additional processed files were created.")
print("\nReview the three displayed orientations carefully.")
print("Pay particular attention to:")
print("  - Whether the entire brain is retained")
print("  - Whether skull/scalp are removed")
print("  - Whether cerebellum is retained")
print("  - Whether frontal/temporal cortex is retained")
print("  - Whether any obvious brain tissue is missing")
print("=" * 70)