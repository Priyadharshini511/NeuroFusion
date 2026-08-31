# # import os
# # import SimpleITK as sitk
# # import numpy as np


# # # ================================================================
# # # AAL ATLAS VERIFICATION
# # # ================================================================

# # MNI_PATH = r"processed_data\smri\mni\mni152_template_2mm.nii.gz"

# # AAL_FILES = [
# #     r"processed_data\smri\atlas\aal_SPM12\aal\ROI_MNI_V4.nii",
# #     r"processed_data\smri\atlas\aal_SPM12\aal\atlas\AAL.nii"
# # ]


# # print("=" * 70)
# # print("AAL ATLAS / MNI GEOMETRY VERIFICATION")
# # print("=" * 70)


# # # ------------------------------------------------
# # # Load MNI template
# # # ------------------------------------------------

# # mni = sitk.ReadImage(MNI_PATH)

# # print("\nMNI TEMPLATE")
# # print("-" * 70)
# # print("Size      :", mni.GetSize())
# # print("Spacing   :", mni.GetSpacing())
# # print("Origin    :", mni.GetOrigin())
# # print("Direction :", mni.GetDirection())


# # # ------------------------------------------------
# # # Check each atlas
# # # ------------------------------------------------

# # for atlas_path in AAL_FILES:

# #     print("\n" + "=" * 70)
# #     print("ATLAS:", os.path.basename(atlas_path))
# #     print("=" * 70)

# #     if not os.path.exists(atlas_path):
# #         print("FILE NOT FOUND")
# #         continue

# #     atlas = sitk.ReadImage(
# #         atlas_path,
# #         sitk.sitkInt32
# #     )

# #     print("Size      :", atlas.GetSize())
# #     print("Spacing   :", atlas.GetSpacing())
# #     print("Origin    :", atlas.GetOrigin())
# #     print("Direction :", atlas.GetDirection())

# #     # --------------------------------------------
# #     # Geometry comparison
# #     # --------------------------------------------

# #     size_match = atlas.GetSize() == mni.GetSize()

# #     spacing_match = np.allclose(
# #         atlas.GetSpacing(),
# #         mni.GetSpacing(),
# #         atol=1e-5
# #     )

# #     origin_match = np.allclose(
# #         atlas.GetOrigin(),
# #         mni.GetOrigin(),
# #         atol=1e-3
# #     )

# #     direction_match = np.allclose(
# #         atlas.GetDirection(),
# #         mni.GetDirection(),
# #         atol=1e-5
# #     )

# #     print("\nGeometry comparison:")
# #     print("Size      :", "MATCH" if size_match else "DIFFERENT")
# #     print("Spacing   :", "MATCH" if spacing_match else "DIFFERENT")
# #     print("Origin    :", "MATCH" if origin_match else "DIFFERENT")
# #     print("Direction :", "MATCH" if direction_match else "DIFFERENT")

# #     # --------------------------------------------
# #     # Label information
# #     # --------------------------------------------

# #     arr = sitk.GetArrayFromImage(atlas)

# #     labels = np.unique(arr)

# #     labels = labels[labels != 0]

# #     print("\nAtlas label information:")
# #     print("Number of non-zero labels:", len(labels))

# #     if len(labels) > 0:
# #         print("Minimum label:", int(labels.min()))
# #         print("Maximum label:", int(labels.max()))

# #         print("First labels:", labels[:10])
# #         print("Last labels :", labels[-10:])

# #     # --------------------------------------------
# #     # Final status
# #     # --------------------------------------------

# #     if (
# #         size_match
# #         and spacing_match
# #         and origin_match
# #         and direction_match
# #     ):
# #         print("\n>>> STATUS: AAL IS ALREADY IN MNI TEMPLATE GEOMETRY")
# #     else:
# #         print("\n>>> STATUS: AAL GEOMETRY DOES NOT MATCH MNI")
# #         print(">>> DO NOT extract features yet.")


# # print("\n" + "=" * 70)
# # print("AAL VERIFICATION COMPLETED")
# # print("=" * 70)

# from pathlib import Path

# import nibabel as nib
# import numpy as np


# # ============================================================
# # PATHS
# # ============================================================

# MNI_TEMPLATE = Path(
#     r"processed_data\smri\mni\mni152_template_2mm.nii.gz"
# )

# AAL_ATLAS = Path(
#     r"processed_data\smri\atlas\aal_mni\AAL_MNI152_2mm.nii.gz"
# )

# REGISTERED_MRI = Path(
#     r"processed_data\smri\registered\A00028408_mni.nii.gz"
# )


# print("=" * 70)
# print("COBRE AAL MNI152 2mm ATLAS VERIFICATION")
# print("=" * 70)


# # ============================================================
# # CHECK FILES
# # ============================================================

# print("\n" + "-" * 70)
# print("CHECKING INPUT FILES")
# print("-" * 70)

# for name, path in [
#     ("MNI template", MNI_TEMPLATE),
#     ("AAL atlas", AAL_ATLAS),
#     ("Registered MRI", REGISTERED_MRI),
# ]:

#     if path.exists():
#         print(f"{name:20s}: FOUND")
#         print(f"  {path}")
#     else:
#         print(f"{name:20s}: NOT FOUND")
#         print(f"  {path}")
#         raise FileNotFoundError(path)


# # ============================================================
# # LOAD IMAGES
# # ============================================================

# print("\n" + "-" * 70)
# print("LOADING IMAGES")
# print("-" * 70)

# mni_img = nib.load(MNI_TEMPLATE)
# aal_img = nib.load(AAL_ATLAS)
# mri_img = nib.load(REGISTERED_MRI)

# mni = mni_img.get_fdata()
# aal = aal_img.get_fdata()
# mri = mri_img.get_fdata()

# print("\nMNI template:")
# print("  Shape      :", mni.shape)
# print("  Voxel size :", mni_img.header.get_zooms()[:3])

# print("\nAAL atlas:")
# print("  Shape      :", aal.shape)
# print("  Voxel size :", aal_img.header.get_zooms()[:3])

# print("\nRegistered MRI:")
# print("  Shape      :", mri.shape)
# print("  Voxel size :", mri_img.header.get_zooms()[:3])


# # ============================================================
# # GEOMETRY CHECK
# # ============================================================

# print("\n" + "=" * 70)
# print("GEOMETRY VERIFICATION")
# print("=" * 70)


# shape_mni_aal = mni.shape == aal.shape
# spacing_mni_aal = np.allclose(
#     mni_img.header.get_zooms()[:3],
#     aal_img.header.get_zooms()[:3],
#     atol=1e-5
# )

# affine_mni_aal = np.allclose(
#     mni_img.affine,
#     aal_img.affine,
#     atol=1e-4
# )


# shape_mni_mri = mni.shape == mri.shape
# spacing_mni_mri = np.allclose(
#     mni_img.header.get_zooms()[:3],
#     mri_img.header.get_zooms()[:3],
#     atol=1e-5
# )

# affine_mni_mri = np.allclose(
#     mni_img.affine,
#     mri_img.affine,
#     atol=1e-4
# )


# print("\nMNI vs AAL:")
# print("  Shape match     :", "PASS" if shape_mni_aal else "FAIL")
# print("  Voxel size match:", "PASS" if spacing_mni_aal else "FAIL")
# print("  Affine match    :", "PASS" if affine_mni_aal else "FAIL")


# print("\nMNI vs Registered MRI:")
# print("  Shape match     :", "PASS" if shape_mni_mri else "FAIL")
# print("  Voxel size match:", "PASS" if spacing_mni_mri else "FAIL")
# print("  Affine match    :", "PASS" if affine_mni_mri else "FAIL")


# # ============================================================
# # AAL LABEL CHECK
# # ============================================================

# print("\n" + "=" * 70)
# print("AAL LABEL VERIFICATION")
# print("=" * 70)

# finite = np.isfinite(aal)

# print("\nNaN values :", np.isnan(aal).sum())
# print("Inf values :", np.isinf(aal).sum())

# if not finite.all():
#     print("\nSTATUS: FAIL")
#     print("AAL atlas contains NaN or Inf values.")
#     raise ValueError("Invalid AAL atlas values.")


# # Atlas labels should be integer-valued.
# rounded = np.rint(aal)

# integer_difference = np.abs(aal - rounded)

# max_integer_error = integer_difference.max()

# print("\nMaximum deviation from integer:",
#       max_integer_error)

# integer_labels = max_integer_error < 1e-5

# print(
#     "Integer label check:",
#     "PASS" if integer_labels else "FAIL"
# )


# # ============================================================
# # LABEL STATISTICS
# # ============================================================

# print("\n" + "-" * 70)
# print("AAL LABEL STATISTICS")
# print("-" * 70)

# aal_int = rounded.astype(np.int32)

# unique_labels, counts = np.unique(aal_int, return_counts=True)

# print("\nTotal unique values:", len(unique_labels))

# print("Minimum label:", unique_labels.min())
# print("Maximum label:", unique_labels.max())

# print("\nFirst 20 labels:")
# print(unique_labels[:20])

# print("\nLast 20 labels:")
# print(unique_labels[-20:])


# # Background
# background_voxels = np.count_nonzero(aal_int == 0)

# # Non-background
# atlas_voxels = np.count_nonzero(aal_int > 0)

# print("\nBackground voxels :", f"{background_voxels:,}")
# print("Atlas voxels      :", f"{atlas_voxels:,}")


# # ============================================================
# # NON-ZERO LABEL CHECK
# # ============================================================

# positive_labels = unique_labels[unique_labels > 0]

# if len(positive_labels) > 0:

#     print("\nNumber of positive labels:",
#           len(positive_labels))

#     print(
#         "Positive label range:",
#         positive_labels.min(),
#         "to",
#         positive_labels.max()
#     )

# else:

#     print("\nWARNING: No positive AAL labels found.")


# # ============================================================
# # MRI / AAL OVERLAP CHECK
# # ============================================================

# print("\n" + "=" * 70)
# print("MRI / AAL SPACE OVERLAP CHECK")
# print("=" * 70)

# mri_nonzero = mri != 0
# aal_nonzero = aal_int > 0

# overlap = np.count_nonzero(
#     mri_nonzero & aal_nonzero
# )

# print("\nMRI non-zero voxels:",
#       f"{np.count_nonzero(mri_nonzero):,}")

# print("AAL non-background voxels:",
#       f"{np.count_nonzero(aal_nonzero):,}")

# print("MRI/AAL overlapping voxels:",
#       f"{overlap:,}")


# if overlap > 0:
#     overlap_status = "PASS"
# else:
#     overlap_status = "FAIL"

# print("\nMRI/AAL overlap check:", overlap_status)


# # ============================================================
# # FINAL STATUS
# # ============================================================

# print("\n" + "=" * 70)
# print("FINAL AAL ATLAS VERIFICATION")
# print("=" * 70)


# all_pass = (
#     shape_mni_aal
#     and spacing_mni_aal
#     and affine_mni_aal
#     and shape_mni_mri
#     and spacing_mni_mri
#     and affine_mni_mri
#     and finite.all()
#     and integer_labels
#     and overlap > 0
# )


# print("\nGeometry MNI/AAL       :",
#       "PASS" if shape_mni_aal
#       and spacing_mni_aal
#       and affine_mni_aal
#       else "FAIL")

# print("Geometry MNI/MRI       :",
#       "PASS" if shape_mni_mri
#       and spacing_mni_mri
#       and affine_mni_mri
#       else "FAIL")

# print("AAL finite values      :",
#       "PASS" if finite.all() else "FAIL")

# print("Integer labels         :",
#       "PASS" if integer_labels else "FAIL")

# print("MRI/AAL overlap        :",
#       "PASS" if overlap > 0 else "FAIL")


# print("\n" + "=" * 70)

# if all_pass:
#     print("STATUS: SUCCESS")
#     print("=" * 70)
#     print("\nThe AAL atlas is geometrically compatible")
#     print("with the MNI template and registered MRI.")
#     print("\nThe atlas is ready for:")
#     print("  1. AAL visual QC")
#     print("  2. ROI-wise sMRI feature extraction")
# else:
#     print("STATUS: REVIEW REQUIRED")
#     print("=" * 70)
#     print("\nDo NOT extract ROI features yet.")
#     print("Resolve the failed verification first.")

# print("\n" + "=" * 70)
# print("AAL ATLAS VERIFICATION COMPLETED")
# print("=" * 70)

from pathlib import Path

import nibabel as nib
import numpy as np


# ============================================================
# COBRE AAL MNI152 2mm ATLAS VERIFICATION
# ============================================================
#
# This script verifies that:
#
#   1. MNI template and AAL atlas have identical geometry
#   2. MNI template and registered MPRAGE have identical geometry
#   3. AAL atlas contains valid integer labels
#   4. AAL atlas contains non-background regions
#   5. Registered MRI overlaps the AAL atlas
#
# CURRENT PIPELINE:
#
# Normalized 5 echoes
#        ↓
# Affine MNI registration using SimpleITK
#        ↓
# mprage_5e_registered
#        ↓
# AAL atlas verification
#
# ============================================================


# ============================================================
# PATHS
# ============================================================

# ------------------------------------------------------------
# MNI152 2 mm template
# ------------------------------------------------------------

MNI_TEMPLATE = Path(
    r"processed_data\smri\mni\mni152_template_2mm.nii.gz"
)


# ------------------------------------------------------------
# AAL MNI152 2 mm atlas
# ------------------------------------------------------------

AAL_ATLAS = Path(
    r"processed_data\smri\atlas\aal_mni\AAL_MNI152_2mm.nii.gz"
)


# ------------------------------------------------------------
# Registered MRI
#
# IMPORTANT:
# This uses the CURRENT 5-ECHO registration pipeline.
#
# We use Echo 1 as the representative registered MRI
# for geometry and overlap verification.
# ------------------------------------------------------------

REGISTERED_MRI = Path(
    r"processed_data\smri\mprage_5e_registered\A00028408_echo1_registered.nii.gz"
)


# ============================================================
# HEADER
# ============================================================

print("=" * 70)
print("COBRE AAL MNI152 2mm ATLAS VERIFICATION")
print("=" * 70)


# ============================================================
# CHECK INPUT FILES
# ============================================================

print("\n" + "-" * 70)
print("CHECKING INPUT FILES")
print("-" * 70)


input_files = [
    ("MNI template", MNI_TEMPLATE),
    ("AAL atlas", AAL_ATLAS),
    ("Registered MRI", REGISTERED_MRI),
]


for name, path in input_files:

    if path.exists():

        print(f"{name:20s}: FOUND")
        print(f"  {path}")

    else:

        print(f"{name:20s}: NOT FOUND")
        print(f"  {path}")

        raise FileNotFoundError(
            f"{name} not found:\n{path}"
        )


# ============================================================
# LOAD IMAGES
# ============================================================

print("\n" + "-" * 70)
print("LOADING IMAGES")
print("-" * 70)


print("\nLoading MNI template...")

mni_img = nib.load(
    str(MNI_TEMPLATE)
)


print("Loading AAL atlas...")

aal_img = nib.load(
    str(AAL_ATLAS)
)


print("Loading registered MRI...")

mri_img = nib.load(
    str(REGISTERED_MRI)
)


# ============================================================
# GET DATA
# ============================================================

mni = mni_img.get_fdata()
aal = aal_img.get_fdata()
mri = mri_img.get_fdata()


# ============================================================
# BASIC IMAGE INFORMATION
# ============================================================

print("\nMNI template:")
print("  Shape      :", mni.shape)
print(
    "  Voxel size :",
    mni_img.header.get_zooms()[:3]
)
print("  Affine:")
print(mni_img.affine)


print("\nAAL atlas:")
print("  Shape      :", aal.shape)
print(
    "  Voxel size :",
    aal_img.header.get_zooms()[:3]
)
print("  Affine:")
print(aal_img.affine)


print("\nRegistered MRI:")
print("  Shape      :", mri.shape)
print(
    "  Voxel size :",
    mri_img.header.get_zooms()[:3]
)
print("  Affine:")
print(mri_img.affine)


# ============================================================
# GEOMETRY VERIFICATION
# ============================================================

print("\n" + "=" * 70)
print("GEOMETRY VERIFICATION")
print("=" * 70)


# ------------------------------------------------------------
# MNI vs AAL
# ------------------------------------------------------------

shape_mni_aal = (
    mni.shape == aal.shape
)


spacing_mni_aal = np.allclose(
    mni_img.header.get_zooms()[:3],
    aal_img.header.get_zooms()[:3],
    atol=1e-5
)


affine_mni_aal = np.allclose(
    mni_img.affine,
    aal_img.affine,
    atol=1e-4
)


print("\nMNI vs AAL:")

print(
    "  Shape match     :",
    "PASS" if shape_mni_aal else "FAIL"
)

print(
    "  Voxel size match:",
    "PASS" if spacing_mni_aal else "FAIL"
)

print(
    "  Affine match    :",
    "PASS" if affine_mni_aal else "FAIL"
)


# ------------------------------------------------------------
# MNI vs Registered MRI
# ------------------------------------------------------------

shape_mni_mri = (
    mni.shape == mri.shape
)


spacing_mni_mri = np.allclose(
    mni_img.header.get_zooms()[:3],
    mri_img.header.get_zooms()[:3],
    atol=1e-5
)


affine_mni_mri = np.allclose(
    mni_img.affine,
    mri_img.affine,
    atol=1e-4
)


print("\nMNI vs Registered MRI:")

print(
    "  Shape match     :",
    "PASS" if shape_mni_mri else "FAIL"
)

print(
    "  Voxel size match:",
    "PASS" if spacing_mni_mri else "FAIL"
)

print(
    "  Affine match    :",
    "PASS" if affine_mni_mri else "FAIL"
)


# ============================================================
# AAL LABEL VERIFICATION
# ============================================================

print("\n" + "=" * 70)
print("AAL LABEL VERIFICATION")
print("=" * 70)


# ------------------------------------------------------------
# Check finite values
# ------------------------------------------------------------

finite = np.isfinite(aal)


nan_count = np.isnan(aal).sum()
inf_count = np.isinf(aal).sum()


print("\nNaN values :", nan_count)
print("Inf values :", inf_count)


if not finite.all():

    print("\nSTATUS: FAIL")
    print("AAL atlas contains NaN or Inf values.")

    raise ValueError(
        "Invalid AAL atlas values."
    )


# ------------------------------------------------------------
# Check integer-valued labels
# ------------------------------------------------------------

rounded = np.rint(aal)


integer_difference = np.abs(
    aal - rounded
)


max_integer_error = (
    integer_difference.max()
)


print(
    "\nMaximum deviation from integer:",
    max_integer_error
)


integer_labels = (
    max_integer_error < 1e-5
)


print(
    "Integer label check:",
    "PASS" if integer_labels else "FAIL"
)


# ============================================================
# AAL LABEL STATISTICS
# ============================================================

print("\n" + "-" * 70)
print("AAL LABEL STATISTICS")
print("-" * 70)


aal_int = rounded.astype(
    np.int32
)


unique_labels, counts = np.unique(
    aal_int,
    return_counts=True
)


print(
    "\nTotal unique values:",
    len(unique_labels)
)


print(
    "Minimum label:",
    unique_labels.min()
)


print(
    "Maximum label:",
    unique_labels.max()
)


print("\nFirst 20 labels:")

print(
    unique_labels[:20]
)


print("\nLast 20 labels:")

print(
    unique_labels[-20:]
)


# ============================================================
# BACKGROUND / ATLAS VOXELS
# ============================================================

background_voxels = np.count_nonzero(
    aal_int == 0
)


atlas_voxels = np.count_nonzero(
    aal_int > 0
)


print(
    "\nBackground voxels :",
    f"{background_voxels:,}"
)


print(
    "Atlas voxels      :",
    f"{atlas_voxels:,}"
)


# ============================================================
# POSITIVE LABEL CHECK
# ============================================================

positive_labels = (
    unique_labels[
        unique_labels > 0
    ]
)


if len(positive_labels) > 0:

    print(
        "\nNumber of positive labels:",
        len(positive_labels)
    )

    print(
        "Positive label range:",
        positive_labels.min(),
        "to",
        positive_labels.max()
    )

    positive_label_check = True

else:

    print(
        "\nWARNING: No positive AAL labels found."
    )

    positive_label_check = False


# ============================================================
# MRI / AAL OVERLAP CHECK
# ============================================================

print("\n" + "=" * 70)
print("MRI / AAL SPACE OVERLAP CHECK")
print("=" * 70)


# ------------------------------------------------------------
# Registered MRI non-zero mask
# ------------------------------------------------------------

mri_nonzero = (
    mri != 0
)


# ------------------------------------------------------------
# AAL non-background mask
# ------------------------------------------------------------

aal_nonzero = (
    aal_int > 0
)


# ------------------------------------------------------------
# Check overlap
# ------------------------------------------------------------

overlap = np.count_nonzero(
    mri_nonzero & aal_nonzero
)


print(
    "\nMRI non-zero voxels:",
    f"{np.count_nonzero(mri_nonzero):,}"
)


print(
    "AAL non-background voxels:",
    f"{np.count_nonzero(aal_nonzero):,}"
)


print(
    "MRI/AAL overlapping voxels:",
    f"{overlap:,}"
)


if overlap > 0:

    overlap_status = "PASS"

else:

    overlap_status = "FAIL"


print(
    "\nMRI/AAL overlap check:",
    overlap_status
)


# ============================================================
# OVERLAP PERCENTAGES
# ============================================================

print("\n" + "-" * 70)
print("OVERLAP STATISTICS")
print("-" * 70)


mri_voxel_count = np.count_nonzero(
    mri_nonzero
)


aal_voxel_count = np.count_nonzero(
    aal_nonzero
)


if mri_voxel_count > 0:

    overlap_of_mri = (
        100.0 * overlap / mri_voxel_count
    )

else:

    overlap_of_mri = 0.0


if aal_voxel_count > 0:

    overlap_of_aal = (
        100.0 * overlap / aal_voxel_count
    )

else:

    overlap_of_aal = 0.0


print(
    "AAL voxels overlapping MRI:",
    f"{overlap_of_aal:.2f}%"
)


print(
    "MRI voxels overlapping AAL:",
    f"{overlap_of_mri:.2f}%"
)


# ============================================================
# ADDITIONAL DATA VALIDITY CHECK
# ============================================================

print("\n" + "=" * 70)
print("REGISTERED MRI DATA VALIDATION")
print("=" * 70)


mri_finite = np.isfinite(mri).all()


mri_nonzero_count = np.count_nonzero(
    mri
)


mri_has_data = (
    mri_nonzero_count > 0
)


print(
    "\nFinite MRI values:",
    "PASS" if mri_finite else "FAIL"
)


print(
    "MRI contains non-zero data:",
    "PASS" if mri_has_data else "FAIL"
)


if mri.size > 0:

    print(
        "MRI minimum:",
        np.min(mri)
    )

    print(
        "MRI maximum:",
        np.max(mri)
    )


# ============================================================
# FINAL STATUS
# ============================================================

print("\n" + "=" * 70)
print("FINAL AAL ATLAS VERIFICATION")
print("=" * 70)


geometry_mni_aal = (
    shape_mni_aal
    and spacing_mni_aal
    and affine_mni_aal
)


geometry_mni_mri = (
    shape_mni_mri
    and spacing_mni_mri
    and affine_mni_mri
)


all_pass = (
    geometry_mni_aal
    and geometry_mni_mri
    and finite.all()
    and integer_labels
    and positive_label_check
    and mri_finite
    and mri_has_data
    and overlap > 0
)


print(
    "\nGeometry MNI/AAL       :",
    "PASS" if geometry_mni_aal else "FAIL"
)


print(
    "Geometry MNI/MRI       :",
    "PASS" if geometry_mni_mri else "FAIL"
)


print(
    "AAL finite values      :",
    "PASS" if finite.all() else "FAIL"
)


print(
    "Integer labels         :",
    "PASS" if integer_labels else "FAIL"
)


print(
    "Positive AAL labels    :",
    "PASS" if positive_label_check else "FAIL"
)


print(
    "MRI finite values      :",
    "PASS" if mri_finite else "FAIL"
)


print(
    "MRI contains data      :",
    "PASS" if mri_has_data else "FAIL"
)


print(
    "MRI/AAL overlap        :",
    "PASS" if overlap > 0 else "FAIL"
)


# ============================================================
# FINAL RESULT
# ============================================================

print("\n" + "=" * 70)


if all_pass:

    print("STATUS: SUCCESS")

    print("=" * 70)

    print(
        "\nThe AAL atlas is geometrically compatible"
    )

    print(
        "with the MNI template and registered MRI."
    )

    print(
        "\nThe AAL atlas is ready for:"
    )

    print(
        "  1. AAL visual QC"
    )

    print(
        "  2. ROI-wise sMRI feature extraction"
    )

    print(
        "\nRegistered MRI used for verification:"
    )

    print(
        f"  {REGISTERED_MRI}"
    )

    print(
        "\nAAL atlas:"
    )

    print(
        f"  {AAL_ATLAS}"
    )


else:

    print("STATUS: REVIEW REQUIRED")

    print("=" * 70)

    print(
        "\nDo NOT extract ROI features yet."
    )

    print(
        "Resolve the failed verification first."
    )


print("\n" + "=" * 70)
print("AAL ATLAS VERIFICATION COMPLETED")
print("=" * 70)