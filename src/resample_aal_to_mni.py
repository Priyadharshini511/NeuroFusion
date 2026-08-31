# import os
# import SimpleITK as sitk


# # ================================================================
# # RESAMPLE AAL ATLAS TO MNI152 2mm TEMPLATE
# # ================================================================

# print("=" * 70)
# print("AAL ATLAS -> MNI152 2mm RESAMPLING")
# print("=" * 70)


# # ------------------------------------------------
# # Paths
# # ------------------------------------------------

# atlas_path = (
#     r"processed_data\smri\atlas\aal_SPM12"
#     r"\aal\ROI_MNI_V4.nii"
# )

# mni_path = (
#     r"processed_data\smri\mni"
#     r"\mni152_template_2mm.nii.gz"
# )

# output_dir = r"processed_data\smri\atlas\aal_mni"

# output_path = os.path.join(
#     output_dir,
#     "AAL_MNI152_2mm.nii.gz"
# )

# os.makedirs(output_dir, exist_ok=True)


# # ------------------------------------------------
# # Check files
# # ------------------------------------------------

# if not os.path.exists(atlas_path):
#     raise FileNotFoundError(
#         f"AAL atlas not found:\n{atlas_path}"
#     )

# if not os.path.exists(mni_path):
#     raise FileNotFoundError(
#         f"MNI template not found:\n{mni_path}"
#     )


# # ------------------------------------------------
# # Load images
# # ------------------------------------------------

# print("\nLoading MNI template...")

# mni = sitk.ReadImage(
#     mni_path,
#     sitk.sitkFloat32
# )

# print("MNI size     :", mni.GetSize())
# print("MNI spacing  :", mni.GetSpacing())
# print("MNI origin   :", mni.GetOrigin())
# print("MNI direction:", mni.GetDirection())


# print("\nLoading AAL atlas...")

# atlas = sitk.ReadImage(
#     atlas_path,
#     sitk.sitkUInt16
# )

# print("AAL size     :", atlas.GetSize())
# print("AAL spacing  :", atlas.GetSpacing())
# print("AAL origin   :", atlas.GetOrigin())
# print("AAL direction:", atlas.GetDirection())


# # ------------------------------------------------
# # Resample AAL atlas
# # ------------------------------------------------

# print("\nResampling AAL atlas to exact MNI grid...")
# print("Interpolation: NEAREST NEIGHBOR")

# resampled_atlas = sitk.Resample(
#     atlas,
#     mni,
#     sitk.Transform(),
#     sitk.sitkNearestNeighbor,
#     0,
#     sitk.sitkUInt16
# )


# # ------------------------------------------------
# # Save
# # ------------------------------------------------

# sitk.WriteImage(
#     resampled_atlas,
#     output_path,
#     useCompression=True
# )

# print("\nResampled atlas saved:")
# print(output_path)


# # ------------------------------------------------
# # Verification
# # ------------------------------------------------

# check = sitk.ReadImage(
#     output_path,
#     sitk.sitkUInt16
# )

# print("\n" + "-" * 70)
# print("RESAMPLED ATLAS VERIFICATION")
# print("-" * 70)

# print("Size      :", check.GetSize())
# print("Spacing   :", check.GetSpacing())
# print("Origin    :", check.GetOrigin())
# print("Direction :", check.GetDirection())


# # ------------------------------------------------
# # Geometry verification
# # ------------------------------------------------

# size_ok = check.GetSize() == mni.GetSize()

# spacing_ok = all(
#     abs(a - b) < 1e-5
#     for a, b in zip(
#         check.GetSpacing(),
#         mni.GetSpacing()
#     )
# )

# origin_ok = all(
#     abs(a - b) < 1e-3
#     for a, b in zip(
#         check.GetOrigin(),
#         mni.GetOrigin()
#     )
# )

# direction_ok = all(
#     abs(a - b) < 1e-5
#     for a, b in zip(
#         check.GetDirection(),
#         mni.GetDirection()
#     )
# )


# print("\nGeometry checks:")

# print("Size      :", "PASS" if size_ok else "FAIL")
# print("Spacing   :", "PASS" if spacing_ok else "FAIL")
# print("Origin    :", "PASS" if origin_ok else "FAIL")
# print("Direction :", "PASS" if direction_ok else "FAIL")


# # ------------------------------------------------
# # Verify labels
# # ------------------------------------------------

# atlas_array = sitk.GetArrayViewFromImage(check)

# unique_labels = sorted(
#     int(x)
#     for x in set(atlas_array.flatten())
#     if x > 0
# )

# print("\nAtlas label verification:")
# print("Non-zero ROI labels:", len(unique_labels))

# if unique_labels:
#     print("Minimum label:", unique_labels[0])
#     print("Maximum label:", unique_labels[-1])


# # ------------------------------------------------
# # Final status
# # ------------------------------------------------

# print("\n" + "=" * 70)

# if size_ok and spacing_ok and origin_ok and direction_ok:
#     print("STATUS: AAL ATLAS SUCCESSFULLY MATCHES MNI GRID")
#     print("Safe to proceed to ROI feature extraction.")
# else:
#     print("STATUS: GEOMETRY VERIFICATION FAILED")
#     print("DO NOT extract features yet.")

# print("=" * 70)


import os
import SimpleITK as sitk
import numpy as np


# ================================================================
# RESAMPLE AAL ATLAS TO EXACT MNI152 2mm GRID
# ================================================================

print("=" * 70)
print("AAL ATLAS -> MNI152 2mm RESAMPLING")
print("=" * 70)


# ----------------------------------------------------------------
# Paths
# ----------------------------------------------------------------

ATLAS_PATH = (
    r"processed_data\smri\atlas\aal_SPM12"
    r"\aal\ROI_MNI_V4.nii"
)

MNI_PATH = (
    r"processed_data\smri\mni"
    r"\mni152_template_2mm.nii.gz"
)

OUTPUT_DIR = (
    r"processed_data\smri\atlas\aal_mni"
)

OUTPUT_PATH = os.path.join(
    OUTPUT_DIR,
    "AAL_MNI152_2mm.nii.gz"
)


# ----------------------------------------------------------------
# Create output directory
# ----------------------------------------------------------------

os.makedirs(
    OUTPUT_DIR,
    exist_ok=True
)


# ----------------------------------------------------------------
# Check input files
# ----------------------------------------------------------------

print("\nChecking input files...")

if not os.path.exists(ATLAS_PATH):
    raise FileNotFoundError(
        f"AAL atlas not found:\n{ATLAS_PATH}"
    )

if not os.path.exists(MNI_PATH):
    raise FileNotFoundError(
        f"MNI template not found:\n{MNI_PATH}"
    )

print("AAL atlas found:")
print(ATLAS_PATH)

print("\nMNI template found:")
print(MNI_PATH)


# ----------------------------------------------------------------
# Load MNI template
# ----------------------------------------------------------------

print("\n" + "-" * 70)
print("LOADING MNI152 TEMPLATE")
print("-" * 70)

mni = sitk.ReadImage(
    MNI_PATH,
    sitk.sitkFloat32
)

print("MNI size      :", mni.GetSize())
print("MNI spacing   :", mni.GetSpacing())
print("MNI origin    :", mni.GetOrigin())
print("MNI direction :", mni.GetDirection())


# ----------------------------------------------------------------
# Load AAL atlas
# ----------------------------------------------------------------

print("\n" + "-" * 70)
print("LOADING AAL ATLAS")
print("-" * 70)

atlas = sitk.ReadImage(
    ATLAS_PATH,
    sitk.sitkUInt16
)

print("AAL size      :", atlas.GetSize())
print("AAL spacing   :", atlas.GetSpacing())
print("AAL origin    :", atlas.GetOrigin())
print("AAL direction :", atlas.GetDirection())


# ----------------------------------------------------------------
# Inspect original labels
# ----------------------------------------------------------------

atlas_array = sitk.GetArrayFromImage(atlas)

original_labels = np.unique(atlas_array)

original_labels = original_labels[
    original_labels > 0
]

print("\nOriginal AAL labels:")
print("Non-zero labels:", len(original_labels))

if len(original_labels) > 0:
    print("Minimum label :", int(original_labels.min()))
    print("Maximum label :", int(original_labels.max()))
    print("First labels  :", original_labels[:10])
    print("Last labels   :", original_labels[-10:])


# ----------------------------------------------------------------
# Resample atlas
# ----------------------------------------------------------------

print("\n" + "-" * 70)
print("RESAMPLING AAL ATLAS")
print("-" * 70)

print("Target grid:")
print("Size      :", mni.GetSize())
print("Spacing   :", mni.GetSpacing())
print("Origin    :", mni.GetOrigin())
print("Direction :", mni.GetDirection())

print("\nInterpolation:")
print("NEAREST NEIGHBOR")

print("\nResampling...")

resampled_atlas = sitk.Resample(
    atlas,
    mni,
    sitk.Transform(),
    sitk.sitkNearestNeighbor,
    0,
    sitk.sitkUInt16
)

print("Resampling completed.")


# ----------------------------------------------------------------
# Save resampled atlas
# ----------------------------------------------------------------

sitk.WriteImage(
    resampled_atlas,
    OUTPUT_PATH,
    useCompression=True
)

print("\nResampled atlas saved:")
print(OUTPUT_PATH)


# ----------------------------------------------------------------
# Reload for verification
# ----------------------------------------------------------------

print("\n" + "-" * 70)
print("VERIFYING RESAMPLED ATLAS")
print("-" * 70)

check = sitk.ReadImage(
    OUTPUT_PATH,
    sitk.sitkUInt16
)

print("Output size      :", check.GetSize())
print("Output spacing   :", check.GetSpacing())
print("Output origin    :", check.GetOrigin())
print("Output direction :", check.GetDirection())


# ----------------------------------------------------------------
# Geometry checks
# ----------------------------------------------------------------

size_ok = (
    check.GetSize()
    == mni.GetSize()
)

spacing_ok = np.allclose(
    check.GetSpacing(),
    mni.GetSpacing(),
    atol=1e-5
)

origin_ok = np.allclose(
    check.GetOrigin(),
    mni.GetOrigin(),
    atol=1e-3
)

direction_ok = np.allclose(
    check.GetDirection(),
    mni.GetDirection(),
    atol=1e-5
)


print("\nGeometry checks:")

print(
    "Size      :",
    "PASS" if size_ok else "FAIL"
)

print(
    "Spacing   :",
    "PASS" if spacing_ok else "FAIL"
)

print(
    "Origin    :",
    "PASS" if origin_ok else "FAIL"
)

print(
    "Direction :",
    "PASS" if direction_ok else "FAIL"
)


# ----------------------------------------------------------------
# Verify labels after resampling
# ----------------------------------------------------------------

print("\n" + "-" * 70)
print("VERIFYING ROI LABELS")
print("-" * 70)

resampled_array = sitk.GetArrayFromImage(
    check
)

resampled_labels = np.unique(
    resampled_array
)

resampled_labels = resampled_labels[
    resampled_labels > 0
]

print(
    "Non-zero labels after resampling:",
    len(resampled_labels)
)

if len(resampled_labels) > 0:

    print(
        "Minimum label:",
        int(resampled_labels.min())
    )

    print(
        "Maximum label:",
        int(resampled_labels.max())
    )

    print(
        "First labels:",
        resampled_labels[:10]
    )

    print(
        "Last labels :",
        resampled_labels[-10:]
    )


# ----------------------------------------------------------------
# Compare original and resampled labels
# ----------------------------------------------------------------

original_set = set(
    int(x)
    for x in original_labels
)

resampled_set = set(
    int(x)
    for x in resampled_labels
)

missing_labels = sorted(
    original_set - resampled_set
)

preserved_labels = sorted(
    original_set & resampled_set
)


print("\nLabel preservation:")

print(
    "Original ROI labels  :",
    len(original_set)
)

print(
    "Preserved ROI labels :",
    len(preserved_labels)
)

print(
    "Missing ROI labels   :",
    len(missing_labels)
)

if missing_labels:
    print(
        "Missing labels:",
        missing_labels
    )
else:
    print(
        "All original ROI labels were preserved."
    )


# ----------------------------------------------------------------
# Final status
# ----------------------------------------------------------------

print("\n" + "=" * 70)
print("FINAL AAL RESAMPLING STATUS")
print("=" * 70)

if (
    size_ok
    and spacing_ok
    and origin_ok
    and direction_ok
    and len(resampled_labels) > 0
    and len(missing_labels) == 0
):

    print(
        "STATUS: SUCCESS"
    )

    print(
        "AAL atlas now matches the exact MNI152 2mm grid."
    )

    print(
        "All original non-zero ROI labels were preserved."
    )

    print(
        "\nSafe to proceed to AAL ROI feature extraction."
    )

else:

    print(
        "STATUS: VERIFICATION FAILED"
    )

    print(
        "DO NOT extract ROI features yet."
    )

print("=" * 70)