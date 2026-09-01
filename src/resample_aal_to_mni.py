# src\resample_aal_to_mni.py

import os
import numpy as np
import SimpleITK as sitk


# ================================================================
# AAL ATLAS -> MNI152 2mm RESAMPLING
#
# Generic atlas-level preprocessing step.
#
# Input:
#   Original AAL SPM12 atlas
#
# Output:
#   AAL atlas resampled onto the project's MNI152 2mm grid
#
# Method:
#   Nearest-neighbor interpolation
#
# Important:
#   This script is independent of subject count / dataset ZIP.
# ================================================================


print("=" * 70)
print("AAL ATLAS -> MNI152 2mm RESAMPLING")
print("=" * 70)


# ================================================================
# PATHS
# ================================================================

SOURCE_ATLAS = (
    r"processed_data\smri\atlas\aal_SPM12"
    r"\aal\ROI_MNI_V4.nii"
)

MNI_TEMPLATE = (
    r"processed_data\smri\mni"
    r"\mni152_template_2mm.nii.gz"
)

OUTPUT_DIR = (
    r"processed_data\smri\atlas"
    r"\aal_mni"
)

OUTPUT_ATLAS = os.path.join(
    OUTPUT_DIR,
    "AAL_MNI152_2mm.nii.gz"
)


# ================================================================
# EXPECTED AAL CONFIGURATION
# ================================================================

EXPECTED_ROIS = 116

EXPECTED_LABELS = np.arange(
    1,
    EXPECTED_ROIS + 1,
    dtype=np.int32
)

ATOL = 1e-5


# ================================================================
# HELPERS
# ================================================================

def geometry_matches(image_a, image_b, atol=1e-5):

    return (
        image_a.GetSize() == image_b.GetSize()
        and np.allclose(
            image_a.GetSpacing(),
            image_b.GetSpacing(),
            atol=atol
        )
        and np.allclose(
            image_a.GetOrigin(),
            image_b.GetOrigin(),
            atol=atol
        )
        and np.allclose(
            image_a.GetDirection(),
            image_b.GetDirection(),
            atol=atol
        )
    )


def validate_atlas(
    atlas,
    expected_labels,
    description
):

    print("\n" + "-" * 70)
    print(f"VALIDATING {description}")
    print("-" * 70)

    data = sitk.GetArrayFromImage(atlas)

    if data.size == 0:
        raise ValueError(
            f"{description} contains no voxels."
        )

    if not np.all(np.isfinite(data)):
        raise ValueError(
            f"{description} contains NaN or infinite values."
        )

    rounded = np.rint(data)

    max_error = np.max(
        np.abs(data - rounded)
    )

    print(
        "Maximum integer deviation:",
        max_error
    )

    if max_error > ATOL:
        raise ValueError(
            f"{description} contains non-integer labels."
        )

    positive_labels = np.unique(
        rounded[rounded > 0]
    ).astype(np.int32)

    print(
        "Positive labels:",
        len(positive_labels)
    )

    print(
        "Labels:",
        positive_labels.tolist()
    )

    if not np.array_equal(
        positive_labels,
        expected_labels
    ):
        missing = sorted(
            set(expected_labels.tolist())
            - set(positive_labels.tolist())
        )

        unexpected = sorted(
            set(positive_labels.tolist())
            - set(expected_labels.tolist())
        )

        raise ValueError(
            f"{description} label verification failed.\n"
            f"Missing labels    : {missing}\n"
            f"Unexpected labels : {unexpected}"
        )

    if np.any(data < 0):
        raise ValueError(
            f"{description} contains negative labels."
        )

    print(
        f"{description} validation: PASS"
    )

    return True


def validate_existing_output():

    if not os.path.exists(OUTPUT_ATLAS):
        return False

    print("\nExisting AAL/MNI output detected.")
    print("Validating existing output before reuse...")

    try:

        output_atlas = sitk.ReadImage(
            OUTPUT_ATLAS,
            sitk.sitkUInt16
        )

        if not geometry_matches(
            output_atlas,
            mni_template
        ):
            print(
                "Existing output geometry is invalid."
            )
            return False

        validate_atlas(
            output_atlas,
            EXPECTED_LABELS,
            "EXISTING RESAMPLED AAL ATLAS"
        )

        print(
            "\nExisting valid AAL/MNI atlas will be reused."
        )

        return True

    except Exception as e:

        print(
            "\nExisting output failed validation:"
        )
        print(str(e))

        return False


# ================================================================
# PATH CHECKS
# ================================================================

print("\n" + "-" * 70)
print("PATH CONFIGURATION")
print("-" * 70)

print("Source AAL atlas:")
print(SOURCE_ATLAS)

print("\nMNI template:")
print(MNI_TEMPLATE)

print("\nOutput atlas:")
print(OUTPUT_ATLAS)


if not os.path.isfile(SOURCE_ATLAS):

    raise FileNotFoundError(
        f"\nSource AAL atlas not found:\n{SOURCE_ATLAS}"
    )


if not os.path.isfile(MNI_TEMPLATE):

    raise FileNotFoundError(
        f"\nMNI template not found:\n{MNI_TEMPLATE}"
    )


os.makedirs(
    OUTPUT_DIR,
    exist_ok=True
)


# ================================================================
# LOAD MNI TEMPLATE
# ================================================================

print("\n" + "=" * 70)
print("LOADING MNI TEMPLATE")
print("=" * 70)

mni_template = sitk.ReadImage(
    MNI_TEMPLATE,
    sitk.sitkFloat32
)

mni_data = sitk.GetArrayFromImage(
    mni_template
)

if not np.all(np.isfinite(mni_data)):

    raise ValueError(
        "MNI template contains NaN or infinite values."
    )


print("MNI size:")
print(mni_template.GetSize())

print(
    "MNI spacing:",
    mni_template.GetSpacing()
)

print(
    "MNI origin:",
    mni_template.GetOrigin()
)

print(
    "MNI direction:",
    mni_template.GetDirection()
)


# ================================================================
# REUSE VALID EXISTING OUTPUT
# ================================================================

if validate_existing_output():

    print("\n" + "=" * 70)
    print("AAL RESAMPLING STATUS")
    print("=" * 70)
    print("STATUS: SUCCESS")
    print("Existing valid atlas reused.")
    print("=" * 70)

    raise SystemExit(0)


# ================================================================
# LOAD SOURCE AAL ATLAS
# ================================================================

print("\n" + "=" * 70)
print("LOADING SOURCE AAL ATLAS")
print("=" * 70)

source_atlas = sitk.ReadImage(
    SOURCE_ATLAS,
    sitk.sitkFloat32
)

print("Source size:")
print(source_atlas.GetSize())

print(
    "Source spacing:",
    source_atlas.GetSpacing()
)

print(
    "Source origin:",
    source_atlas.GetOrigin()
)

print(
    "Source direction:",
    source_atlas.GetDirection()
)


# ================================================================
# VALIDATE SOURCE ATLAS
# ================================================================

validate_atlas(
    source_atlas,
    EXPECTED_LABELS,
    "SOURCE AAL ATLAS"
)


# ================================================================
# RESAMPLE
# ================================================================

print("\n" + "=" * 70)
print("RESAMPLING AAL ATLAS")
print("=" * 70)

print("Interpolation: NEAREST NEIGHBOR")
print("Reference grid: MNI152 2mm")
print("Expected ROIs:", EXPECTED_ROIS)


resampled_atlas = sitk.Resample(
    source_atlas,
    mni_template,
    sitk.Transform(),
    sitk.sitkNearestNeighbor,
    0,
    sitk.sitkUInt16
)


# ================================================================
# VALIDATE OUTPUT GEOMETRY
# ================================================================

if not geometry_matches(
    resampled_atlas,
    mni_template
):

    raise RuntimeError(
        "Resampled AAL atlas does not match "
        "the MNI template grid."
    )


print("\nResampled geometry:")
print("Size     :", resampled_atlas.GetSize())
print("Spacing  :", resampled_atlas.GetSpacing())
print("Origin   :", resampled_atlas.GetOrigin())
print("Direction:", resampled_atlas.GetDirection())


# ================================================================
# VALIDATE RESAMPLED LABELS
# ================================================================

validate_atlas(
    resampled_atlas,
    EXPECTED_LABELS,
    "RESAMPLED AAL ATLAS"
)


# ================================================================
# SAVE
# ================================================================

print("\n" + "=" * 70)
print("SAVING RESAMPLED AAL ATLAS")
print("=" * 70)

sitk.WriteImage(
    resampled_atlas,
    OUTPUT_ATLAS,
    useCompression=True
)

print(
    "Saved:",
    OUTPUT_ATLAS
)


# ================================================================
# RELOAD AND FINAL VALIDATION
# ================================================================

print("\n" + "=" * 70)
print("FINAL OUTPUT VALIDATION")
print("=" * 70)

final_atlas = sitk.ReadImage(
    OUTPUT_ATLAS,
    sitk.sitkUInt16
)

if not geometry_matches(
    final_atlas,
    mni_template
):

    raise RuntimeError(
        "Saved AAL atlas geometry does not match MNI template."
    )


validate_atlas(
    final_atlas,
    EXPECTED_LABELS,
    "SAVED AAL ATLAS"
)


# ================================================================
# FINAL STATUS
# ================================================================

print("\n" + "=" * 70)
print("AAL RESAMPLING STATUS")
print("=" * 70)

print("STATUS: SUCCESS")
print("AAL labels verified:", EXPECTED_ROIS)
print("MNI grid verified: PASS")
print("Nearest-neighbor interpolation: PASS")
print("Output verified after saving: PASS")

print("=" * 70)