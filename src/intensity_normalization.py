# import os
# import nibabel as nib
# import numpy as np

# INPUT = "processed_data/smri/n4/subject_001_n4.nii.gz"
# MASK = "processed_data/smri/hd_bet/subject_001_brain_bet.nii.gz"

# OUTPUT_DIR = "processed_data/smri/normalized"
# OUTPUT = os.path.join(OUTPUT_DIR, "subject_001_normalized.nii.gz")

# os.makedirs(OUTPUT_DIR, exist_ok=True)

# print("=" * 70)
# print("COBRE MRI INTENSITY NORMALIZATION")
# print("=" * 70)

# # Load N4 corrected MRI
# img = nib.load(INPUT)
# data = img.get_fdata(dtype=np.float32)

# # Load HD-BET mask
# mask_img = nib.load(MASK)
# mask = mask_img.get_fdata() > 0

# print("\nInput:")
# print(INPUT)

# print("\nMask:")
# print(MASK)

# print("\nShape:", data.shape)
# print("Mask shape:", mask.shape)

# # Check dimensions
# if data.shape != mask.shape:
#     raise ValueError("MRI and mask shapes do not match.")

# # Extract brain intensities
# brain_values = data[mask]

# if brain_values.size == 0:
#     raise ValueError("Brain mask contains no non-zero voxels.")

# # Calculate robust statistics
# mean = np.mean(brain_values)
# std = np.std(brain_values)

# print("\nBrain intensity statistics BEFORE normalization:")
# print("Mean:", mean)
# print("Standard deviation:", std)
# print("Minimum:", brain_values.min())
# print("Maximum:", brain_values.max())
# print("Brain voxels:", brain_values.size)

# if std == 0:
#     raise ValueError("Brain intensity standard deviation is zero.")

# # Z-score normalization inside brain
# normalized = np.zeros_like(data, dtype=np.float32)
# normalized[mask] = (data[mask] - mean) / std

# # Preserve original NIfTI spatial information
# header = img.header.copy()
# header.set_data_dtype(np.float32)

# normalized_img = nib.Nifti1Image(
#     normalized,
#     img.affine,
#     header
# )

# nib.save(normalized_img, OUTPUT)

# # Verification
# check = nib.load(OUTPUT)
# check_data = check.get_fdata()

# normalized_brain = check_data[mask]

# print("\nAFTER normalization:")
# print("Minimum:", check_data.min())
# print("Maximum:", check_data.max())
# print("Mean inside brain:", normalized_brain.mean())
# print("Std inside brain:", normalized_brain.std())
# print("Non-zero voxels:", np.count_nonzero(check_data))

# print("\nSaved:")
# print(OUTPUT)

# print("\n" + "=" * 70)
# print("Intensity normalization completed.")
# print("=" * 70)

from pathlib import Path
import nibabel as nib
import numpy as np


# ============================================================
# COBRE A00028408 INTENSITY NORMALIZATION
# ============================================================

SUBJECT = "A00028408"

INPUT_FILE = Path(
    f"processed_data/smri/n4/{SUBJECT}_n4.nii.gz"
)

MASK_FILE = Path(
    f"processed_data/smri/hd_bet/{SUBJECT}_brain_bet.nii.gz"
)

OUTPUT_DIR = Path("processed_data/smri/normalized")
OUTPUT_FILE = OUTPUT_DIR / f"{SUBJECT}_normalized.nii.gz"


print("=" * 70)
print("COBRE A00028408 MRI INTENSITY NORMALIZATION")
print("=" * 70)

print("\nInput:")
print(INPUT_FILE)

print("\nMask:")
print(MASK_FILE)

print("\nOutput:")
print(OUTPUT_FILE)


# ------------------------------------------------------------
# CHECK INPUTS
# ------------------------------------------------------------

if not INPUT_FILE.exists():
    raise FileNotFoundError(
        f"N4 input not found:\n{INPUT_FILE}"
    )

if not MASK_FILE.exists():
    raise FileNotFoundError(
        f"HD-BET mask not found:\n{MASK_FILE}"
    )

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ------------------------------------------------------------
# LOAD N4 IMAGE
# ------------------------------------------------------------

print("\n" + "-" * 70)
print("LOADING N4-CORRECTED IMAGE")
print("-" * 70)

img = nib.load(INPUT_FILE)
data = img.get_fdata(dtype=np.float32)

print("Shape       :", data.shape)
print("Voxel size  :", img.header.get_zooms()[:3])
print("Minimum     :", data.min())
print("Maximum     :", data.max())
print("Mean        :", data.mean())
print("Std         :", data.std())
print("Non-zero    :", np.count_nonzero(data))
print("NaN         :", np.isnan(data).sum())
print("Inf         :", np.isinf(data).sum())


# ------------------------------------------------------------
# LOAD BRAIN MASK
# ------------------------------------------------------------

print("\n" + "-" * 70)
print("LOADING HD-BET BRAIN MASK")
print("-" * 70)

mask_img = nib.load(MASK_FILE)
mask = mask_img.get_fdata()

print("Mask shape  :", mask.shape)
print("Mask voxels :", np.count_nonzero(mask))


# ------------------------------------------------------------
# VERIFY GEOMETRY
# ------------------------------------------------------------

if data.shape != mask.shape:
    raise ValueError(
        f"Image and mask shapes do not match:\n"
        f"Image: {data.shape}\n"
        f"Mask : {mask.shape}"
    )

if not np.allclose(img.affine, mask_img.affine):
    raise ValueError(
        "Image and mask affines do not match."
    )

print("\nImage/mask geometry: PASS")


# ------------------------------------------------------------
# CREATE BRAIN MASK
# ------------------------------------------------------------

brain_mask = mask > 0

brain_voxels = data[brain_mask]

if brain_voxels.size == 0:
    raise ValueError("Brain mask contains no voxels.")

if np.isnan(brain_voxels).any():
    raise ValueError("Brain contains NaN values.")

if np.isinf(brain_voxels).any():
    raise ValueError("Brain contains Inf values.")


# ------------------------------------------------------------
# BEFORE NORMALIZATION
# ------------------------------------------------------------

print("\n" + "-" * 70)
print("BRAIN INTENSITY STATISTICS BEFORE NORMALIZATION")
print("-" * 70)

mean_before = np.mean(brain_voxels)
std_before = np.std(brain_voxels)
min_before = np.min(brain_voxels)
max_before = np.max(brain_voxels)

print("Mean             :", mean_before)
print("Standard deviation:", std_before)
print("Minimum          :", min_before)
print("Maximum          :", max_before)
print("Brain voxels     :", brain_voxels.size)


# ------------------------------------------------------------
# Z-SCORE NORMALIZATION
# ------------------------------------------------------------

print("\n" + "-" * 70)
print("PERFORMING Z-SCORE INTENSITY NORMALIZATION")
print("-" * 70)

if std_before == 0:
    raise ValueError(
        "Brain intensity standard deviation is zero."
    )

normalized = np.zeros_like(data, dtype=np.float32)

normalized[brain_mask] = (
    (data[brain_mask] - mean_before) / std_before
)


# ------------------------------------------------------------
# AFTER NORMALIZATION
# ------------------------------------------------------------

brain_normalized = normalized[brain_mask]

print("\nAFTER NORMALIZATION")

print("Minimum inside brain :", np.min(brain_normalized))
print("Maximum inside brain :", np.max(brain_normalized))
print("Mean inside brain    :", np.mean(brain_normalized))
print("Std inside brain     :", np.std(brain_normalized))
print("Non-zero voxels      :", np.count_nonzero(normalized))

print(
    "\nExpected normalized mean ≈ 0"
)

print(
    "Expected normalized std  ≈ 1"
)


# ------------------------------------------------------------
# SAVE
# ------------------------------------------------------------

print("\n" + "-" * 70)
print("SAVING NORMALIZED IMAGE")
print("-" * 70)

header = img.header.copy()
header.set_data_dtype(np.float32)

normalized_img = nib.Nifti1Image(
    normalized,
    img.affine,
    header
)

nib.save(normalized_img, OUTPUT_FILE)

print("Saved:")
print(OUTPUT_FILE)


# ------------------------------------------------------------
# VERIFY SAVED IMAGE
# ------------------------------------------------------------

print("\n" + "-" * 70)
print("VERIFYING SAVED NORMALIZED IMAGE")
print("-" * 70)

check_img = nib.load(OUTPUT_FILE)
check_data = check_img.get_fdata(dtype=np.float32)

check_brain = check_data[brain_mask]

print("Shape              :", check_data.shape)
print("Voxel size         :", check_img.header.get_zooms()[:3])
print("Minimum            :", check_data.min())
print("Maximum            :", check_data.max())
print("Mean               :", check_data.mean())
print("Std                :", check_data.std())
print("Brain mean         :", check_brain.mean())
print("Brain std          :", check_brain.std())
print("Non-zero voxels    :", np.count_nonzero(check_data))
print("NaN                :", np.isnan(check_data).sum())
print("Inf                :", np.isinf(check_data).sum())


# ------------------------------------------------------------
# FINAL VERIFICATION
# ------------------------------------------------------------

shape_ok = check_data.shape == data.shape
voxel_ok = np.allclose(
    check_img.header.get_zooms()[:3],
    img.header.get_zooms()[:3]
)
finite_ok = (
    np.isnan(check_data).sum() == 0
    and np.isinf(check_data).sum() == 0
)
mean_ok = abs(float(check_brain.mean())) < 1e-5
std_ok = abs(float(check_brain.std()) - 1.0) < 1e-5
nonzero_ok = np.count_nonzero(check_data) > 0

print("\n" + "-" * 70)
print("FINAL NORMALIZATION VERIFICATION")
print("-" * 70)

print(
    "Shape verification     :",
    "PASS" if shape_ok else "FAIL"
)

print(
    "Voxel size verification:",
    "PASS" if voxel_ok else "FAIL"
)

print(
    "Finite values          :",
    "PASS" if finite_ok else "FAIL"
)

print(
    "Mean ≈ 0 verification  :",
    "PASS" if mean_ok else "FAIL"
)

print(
    "Std ≈ 1 verification   :",
    "PASS" if std_ok else "FAIL"
)

print(
    "Non-zero data          :",
    "PASS" if nonzero_ok else "FAIL"
)


all_ok = (
    shape_ok
    and voxel_ok
    and finite_ok
    and mean_ok
    and std_ok
    and nonzero_ok
)


print("\n" + "=" * 70)

if all_ok:
    print("STATUS: SUCCESS")
    print("=" * 70)

    print(
        f"\nA00028408 intensity normalization completed successfully."
    )

    print("\nNormalized image:")
    print(OUTPUT_FILE)

    print("\nNEXT STEP:")
    print(
        "Run visual/QC inspection of the normalized image "
        "before MNI registration."
    )

else:
    print("STATUS: FAILED")
    print("=" * 70)

    raise RuntimeError(
        "Normalized image failed final verification."
    )