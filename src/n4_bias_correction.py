# import os
# import nibabel as nib
# import numpy as np
# import SimpleITK as sitk

# INPUT = "processed_data/smri/hd_bet/subject_001_brain.nii.gz"
# OUTPUT_DIR = "processed_data/smri/n4"
# OUTPUT = os.path.join(OUTPUT_DIR, "subject_001_n4.nii.gz")

# os.makedirs(OUTPUT_DIR, exist_ok=True)

# print("=" * 70)
# print("COBRE N4 BIAS-FIELD CORRECTION")
# print("=" * 70)

# print("\nInput:")
# print(INPUT)

# # Read NIfTI with SimpleITK
# image = sitk.ReadImage(INPUT)

# # Convert to float
# image = sitk.Cast(image, sitk.sitkFloat32)

# # Create mask from non-zero brain region
# mask = sitk.Cast(image > 0, sitk.sitkUInt8)

# print("\nRunning N4 bias-field correction...")
# print("This may take some time on CPU.")

# corrector = sitk.N4BiasFieldCorrectionImageFilter()

# corrected = corrector.Execute(image, mask)

# # Save corrected image
# sitk.WriteImage(corrected, OUTPUT)

# print("\nSaved:")
# print(OUTPUT)

# # Basic verification
# check = nib.load(OUTPUT)
# data = check.get_fdata()

# print("\nVerification:")
# print("Shape:", check.shape)
# print("Voxel size:", check.header.get_zooms()[:3])
# print("Minimum:", data.min())
# print("Maximum:", data.max())
# print("Mean:", data.mean())
# print("Non-zero voxels:", np.count_nonzero(data))

# print("\n" + "=" * 70)
# print("N4 bias-field correction completed.")
# print("=" * 70)

from pathlib import Path
import nibabel as nib
import numpy as np
import SimpleITK as sitk


# ============================================================
# COBRE A00028408 N4 BIAS-FIELD CORRECTION
# ============================================================

SUBJECT = "A00028408"

INPUT = Path(
    r"processed_data\smri\hd_bet\A00028408_brain.nii.gz"
)

OUTPUT_DIR = Path(
    r"processed_data\smri\n4"
)

OUTPUT = OUTPUT_DIR / f"{SUBJECT}_n4.nii.gz"


print("=" * 70)
print("COBRE A00028408 N4 BIAS-FIELD CORRECTION")
print("=" * 70)

print()
print("Input:")
print(INPUT)

print()
print("Output:")
print(OUTPUT)

# ------------------------------------------------------------
# CHECK INPUT
# ------------------------------------------------------------

if not INPUT.exists():
    print()
    print("ERROR: Input file not found.")
    print(INPUT)
    raise SystemExit(1)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ------------------------------------------------------------
# LOAD NIFTI
# ------------------------------------------------------------

print()
print("-" * 70)
print("LOADING HD-BET BRAIN IMAGE")
print("-" * 70)

img = nib.load(INPUT)
data = img.get_fdata(dtype=np.float32)

print("Shape       :", data.shape)
print("Voxel size  :", img.header.get_zooms()[:3])
print("Minimum     :", data.min())
print("Maximum     :", data.max())
print("Mean        :", data.mean())
print("Non-zero    :", np.count_nonzero(data))
print("NaN         :", np.isnan(data).sum())
print("Inf         :", np.isinf(data).sum())

if np.isnan(data).any() or np.isinf(data).any():
    print()
    print("ERROR: Input contains NaN or Inf values.")
    raise SystemExit(1)

if np.count_nonzero(data) == 0:
    print()
    print("ERROR: Input image contains no non-zero voxels.")
    raise SystemExit(1)

# ------------------------------------------------------------
# CONVERT TO SIMPLEITK
# ------------------------------------------------------------

print()
print("-" * 70)
print("PREPARING N4 CORRECTION")
print("-" * 70)

sitk_image = sitk.GetImageFromArray(data)

# Preserve NIfTI physical geometry
spacing = img.header.get_zooms()[:3]
sitk_image.SetSpacing(tuple(float(x) for x in spacing))

# ------------------------------------------------------------
# CREATE MASK
# ------------------------------------------------------------

print("Creating brain mask...")

mask_array = (data > 0).astype(np.uint8)

mask = sitk.GetImageFromArray(mask_array)
mask.SetSpacing(sitk_image.GetSpacing())

print("Mask non-zero voxels:", np.count_nonzero(mask_array))

# ------------------------------------------------------------
# N4 BIAS FIELD CORRECTION
# ------------------------------------------------------------

print()
print("Running N4 bias-field correction...")
print("This may take some time on CPU.")

corrector = sitk.N4BiasFieldCorrectionImageFilter()

corrected = corrector.Execute(sitk_image, mask)

# ------------------------------------------------------------
# CONVERT BACK TO NUMPY
# ------------------------------------------------------------

corrected_data = sitk.GetArrayFromImage(corrected).astype(np.float32)

# Keep background exactly zero
corrected_data[data == 0] = 0.0

# ------------------------------------------------------------
# SAVE
# ------------------------------------------------------------

print()
print("-" * 70)
print("SAVING N4-CORRECTED IMAGE")
print("-" * 70)

output_img = nib.Nifti1Image(
    corrected_data,
    img.affine,
    img.header.copy()
)

output_img.set_data_dtype(np.float32)

nib.save(output_img, OUTPUT)

print("Saved:")
print(OUTPUT)

# ------------------------------------------------------------
# VERIFY
# ------------------------------------------------------------

print()
print("-" * 70)
print("VERIFYING SAVED N4 IMAGE")
print("-" * 70)

verify_img = nib.load(OUTPUT)
verify_data = verify_img.get_fdata(dtype=np.float32)

print("Shape              :", verify_data.shape)
print("Voxel size         :", verify_img.header.get_zooms()[:3])
print("Minimum            :", verify_data.min())
print("Maximum            :", verify_data.max())
print("Mean               :", verify_data.mean())
print("Std                :", verify_data.std())
print("Non-zero voxels    :", np.count_nonzero(verify_data))
print("NaN                :", np.isnan(verify_data).sum())
print("Inf                :", np.isinf(verify_data).sum())

# ------------------------------------------------------------
# FINAL CHECKS
# ------------------------------------------------------------

shape_ok = verify_data.shape == data.shape
voxel_ok = np.allclose(
    verify_img.header.get_zooms()[:3],
    img.header.get_zooms()[:3]
)
finite_ok = (
    not np.isnan(verify_data).any()
    and not np.isinf(verify_data).any()
)
nonzero_ok = np.count_nonzero(verify_data) > 0

print()
print("-" * 70)
print("FINAL N4 VERIFICATION")
print("-" * 70)

print("Shape verification     :", "PASS" if shape_ok else "FAIL")
print("Voxel size verification:", "PASS" if voxel_ok else "FAIL")
print("Finite values          :", "PASS" if finite_ok else "FAIL")
print("Non-zero data          :", "PASS" if nonzero_ok else "FAIL")

if not all([shape_ok, voxel_ok, finite_ok, nonzero_ok]):
    print()
    print("STATUS: FAILED")
    raise SystemExit(1)

print()
print("=" * 70)
print("STATUS: SUCCESS")
print("=" * 70)

print()
print("A00028408 N4 bias-field correction completed successfully.")

print()
print("N4 image:")
print(OUTPUT)

print()
print("NEXT STEP:")
print("Run N4 visual/QC inspection before registration and AAL extraction.")

print("=" * 70)