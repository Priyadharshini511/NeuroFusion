# src\qc_normalized_batch.py

import os
import re
import numpy as np
import pandas as pd
import SimpleITK as sitk


# ================================================================
# NORMALIZED sMRI QUALITY CONTROL
#
# Generic, manifest-driven QC for all 5 normalized echoes.
#
# Expected normalization methodology:
#   1. Brain voxels = masked input > 0
#   2. 1st percentile / 99th percentile
#   3. Clip brain intensities to those limits
#   4. Scale brain intensities to [0, 1]
#   5. Background remains exactly 0
#
# This script verifies the output.
# It does NOT perform normalization and does NOT modify data.
# ================================================================


print("=" * 70)
print("NORMALIZED sMRI QUALITY CONTROL")
print("=" * 70)


# ================================================================
# PATHS
# ================================================================

MASKED_DIR = (
    r"processed_data\smri"
    r"\mprage_5e_masked"
)

NORMALIZED_DIR = (
    r"processed_data\smri"
    r"\mprage_5e_normalized"
)

MANIFEST_PATH = (
    r"processed_data\smri"
    r"\mprage_selection"
    r"\mprage_selection_manifest.csv"
)

QC_DIR = (
    r"processed_data\smri"
    r"\qc_normalized"
)

SUMMARY_CSV = os.path.join(
    QC_DIR,
    "normalized_qc_summary.csv"
)


# ================================================================
# CONFIGURATION
# ================================================================

EXPECTED_ECHOES = [1, 2, 3, 4, 5]

GEOMETRY_ATOL = 1e-5

# Floating-point tolerance for [0, 1].
VALUE_ATOL = 1e-5

# Background should be zero within this tolerance.
BACKGROUND_ATOL = 1e-6

# Minimum number of non-zero voxels required.
MIN_NONZERO_VOXELS = 10


# ================================================================
# HELPERS
# ================================================================

def get_selected_subjects():

    if not os.path.isfile(MANIFEST_PATH):

        raise FileNotFoundError(
            f"Selection manifest not found:\n{MANIFEST_PATH}"
        )

    manifest = pd.read_csv(
        MANIFEST_PATH
    )

    required_columns = {
        "subject_id",
        "selection_status"
    }

    missing = (
        required_columns
        - set(manifest.columns)
    )

    if missing:

        raise ValueError(
            "Manifest is missing required columns: "
            f"{sorted(missing)}"
        )

    selected = manifest[
        manifest["selection_status"]
        .astype(str)
        .str.upper()
        .eq("SELECTED")
    ].copy()

    if selected.empty:

        raise ValueError(
            "No SELECTED subjects found in manifest."
        )

    subjects = (
        selected["subject_id"]
        .astype(str)
        .str.strip()
    )

    if subjects.eq("").any():

        raise ValueError(
            "Manifest contains empty subject IDs."
        )

    if subjects.duplicated().any():

        duplicates = sorted(
            subjects[
                subjects.duplicated()
            ].unique()
        )

        raise ValueError(
            "Duplicate SELECTED subjects found: "
            f"{duplicates}"
        )

    return sorted(
        subjects.unique()
    )


def read_image(path):

    if not os.path.isfile(path):

        raise FileNotFoundError(
            f"File not found: {path}"
        )

    image = sitk.ReadImage(
        path
    )

    data = sitk.GetArrayFromImage(
        image
    ).astype(
        np.float32
    )

    if data.size == 0:

        raise ValueError(
            "Image contains no voxels."
        )

    if not np.all(
        np.isfinite(data)
    ):

        raise ValueError(
            "Image contains NaN or infinite values."
        )

    return image, data


def geometry_matches(
    image_a,
    image_b
):

    return (
        image_a.GetSize()
        == image_b.GetSize()
        and np.allclose(
            image_a.GetSpacing(),
            image_b.GetSpacing(),
            atol=GEOMETRY_ATOL
        )
        and np.allclose(
            image_a.GetOrigin(),
            image_b.GetOrigin(),
            atol=GEOMETRY_ATOL
        )
        and np.allclose(
            image_a.GetDirection(),
            image_b.GetDirection(),
            atol=GEOMETRY_ATOL
        )
    )


def affine_from_sitk(image):

    spacing = np.asarray(
        image.GetSpacing(),
        dtype=np.float64
    )

    origin = np.asarray(
        image.GetOrigin(),
        dtype=np.float64
    )

    direction = np.asarray(
        image.GetDirection(),
        dtype=np.float64
    ).reshape(3, 3)

    affine = np.eye(4)

    affine[:3, :3] = (
        direction
        @ np.diag(spacing)
    )

    affine[:3, 3] = origin

    return affine


def check_normalized_values(
    data
):

    nonzero = data[
        np.abs(data) > BACKGROUND_ATOL
    ]

    if nonzero.size == 0:

        return False, None, None

    minimum = float(
        np.min(nonzero)
    )

    maximum = float(
        np.max(nonzero)
    )

    valid = (
        minimum >= -VALUE_ATOL
        and maximum <= 1.0 + VALUE_ATOL
    )

    return (
        valid,
        minimum,
        maximum
    )


# ================================================================
# PATH CHECKS
# ================================================================

for path, description in [
    (
        MASKED_DIR,
        "masked MRI directory"
    ),
    (
        NORMALIZED_DIR,
        "normalized MRI directory"
    )
]:

    if not os.path.isdir(path):

        raise FileNotFoundError(
            f"{description} not found:\n{path}"
        )


os.makedirs(
    QC_DIR,
    exist_ok=True
)


# ================================================================
# CURRENT SUBJECT COHORT
# ================================================================

subjects = get_selected_subjects()

expected_pairs = {
    (
        subject,
        echo
    )
    for subject in subjects
    for echo in EXPECTED_ECHOES
}

expected_count = len(
    expected_pairs
)


print("\n" + "-" * 70)
print("CURRENT COHORT")
print("-" * 70)

print(
    "Selected subjects:",
    len(subjects)
)

print(
    "Expected echoes:",
    EXPECTED_ECHOES
)

print(
    "Expected normalized files:",
    expected_count
)


# ================================================================
# QC LOOP
# ================================================================

results = []

passed = 0
failed = 0


for index, subject_id in enumerate(
    subjects,
    start=1
):

    print("\n" + "=" * 70)
    print(
        f"QC {index}/{len(subjects)} — {subject_id}"
    )
    print("=" * 70)

    subject_errors = []

    subject_checks = {
        "all_masked_inputs_valid": False,
        "all_normalized_outputs_valid": False,
        "all_geometry_match": False,
        "all_affines_match": False,
        "all_background_zero": False,
        "all_normalized_range_valid": False,
        "all_nonempty": False
    }

    masked_images = {}
    masked_data = {}

    normalized_images = {}
    normalized_data = {}

    all_inputs_valid = True
    all_outputs_valid = True
    all_geometry_valid = True
    all_affines_valid = True
    all_background_valid = True
    all_range_valid = True
    all_nonempty = True

    reference_masked = None
    reference_normalized = None

    reference_affine = None


    # ============================================================
    # PROCESS EACH ECHO
    # ============================================================

    for echo in EXPECTED_ECHOES:

        print(
            f"\nEcho {echo}"
        )

        masked_path = os.path.join(
            MASKED_DIR,
            f"{subject_id}_echo{echo}_masked.nii.gz"
        )

        normalized_path = os.path.join(
            NORMALIZED_DIR,
            f"{subject_id}_echo{echo}_normalized.nii.gz"
        )

        # --------------------------------------------------------
        # Load masked input
        # --------------------------------------------------------

        try:

            masked_image, masked_array = (
                read_image(
                    masked_path
                )
            )

            masked_images[echo] = masked_image
            masked_data[echo] = masked_array

            print(
                "  Masked input: PASS"
            )

        except Exception as e:

            all_inputs_valid = False
            all_geometry_valid = False
            all_affines_valid = False

            subject_errors.append(
                f"Echo {echo}: masked input failed: {e}"
            )

            print(
                "  Masked input: FAIL"
            )

            continue


        # --------------------------------------------------------
        # Load normalized output
        # --------------------------------------------------------

        try:

            normalized_image, normalized_array = (
                read_image(
                    normalized_path
                )
            )

            normalized_images[echo] = (
                normalized_image
            )

            normalized_data[echo] = (
                normalized_array
            )

            print(
                "  Normalized output: PASS"
            )

        except Exception as e:

            all_outputs_valid = False
            all_geometry_valid = False
            all_affines_valid = False
            all_background_valid = False
            all_range_valid = False

            subject_errors.append(
                f"Echo {echo}: normalized output failed: {e}"
            )

            print(
                "  Normalized output: FAIL"
            )

            continue


        # --------------------------------------------------------
        # Non-empty check
        # --------------------------------------------------------

        nonzero_count = np.count_nonzero(
            np.abs(normalized_array)
            > BACKGROUND_ATOL
        )

        if nonzero_count < MIN_NONZERO_VOXELS:

            all_nonempty = False
            all_outputs_valid = False

            subject_errors.append(
                f"Echo {echo}: normalized image is empty "
                f"or nearly empty ({nonzero_count} voxels)."
            )

            print(
                "  Non-empty: FAIL"
            )

        else:

            print(
                "  Non-empty: PASS"
            )


        # --------------------------------------------------------
        # Geometry: normalized vs masked
        # --------------------------------------------------------

        if geometry_matches(
            normalized_image,
            masked_image
        ):

            print(
                "  Geometry vs masked input: PASS"
            )

        else:

            all_geometry_valid = False
            all_outputs_valid = False

            subject_errors.append(
                f"Echo {echo}: normalized geometry "
                "does not match masked input."
            )

            print(
                "  Geometry vs masked input: FAIL"
            )


        # --------------------------------------------------------
        # Affine consistency
        # --------------------------------------------------------

        normalized_affine = affine_from_sitk(
            normalized_image
        )

        if reference_affine is None:

            reference_affine = normalized_affine

        else:

            if np.allclose(
                normalized_affine,
                reference_affine,
                atol=GEOMETRY_ATOL
            ):

                print(
                    "  Echo affine consistency: PASS"
                )

            else:

                all_affines_valid = False
                all_outputs_valid = False

                subject_errors.append(
                    f"Echo {echo}: normalized affine "
                    "differs from other echoes."
                )

                print(
                    "  Echo affine consistency: FAIL"
                )


        # --------------------------------------------------------
        # Background preservation
        #
        # The masked input has background == 0.
        # The normalized output must also remain 0 there.
        # --------------------------------------------------------

        if masked_array.shape != normalized_array.shape:

            all_background_valid = False
            all_outputs_valid = False

            subject_errors.append(
                f"Echo {echo}: masked and normalized "
                "array shapes differ."
            )

        else:

            background_values = normalized_array[
                masked_array == 0
            ]

            if background_values.size == 0:

                background_ok = True

            else:

                background_ok = np.allclose(
                    background_values,
                    0,
                    atol=BACKGROUND_ATOL
                )

            if background_ok:

                print(
                    "  Background zero: PASS"
                )

            else:

                all_background_valid = False
                all_outputs_valid = False

                subject_errors.append(
                    f"Echo {echo}: normalized output "
                    "contains non-zero background."
                )

                print(
                    "  Background zero: FAIL"
                )


        # --------------------------------------------------------
        # Normalized [0,1] range
        # --------------------------------------------------------

        range_valid, minimum, maximum = (
            check_normalized_values(
                normalized_array
            )
        )

        if range_valid:

            print(
                "  Normalized range: PASS "
                f"[{minimum:.6f}, {maximum:.6f}]"
            )

        else:

            all_range_valid = False
            all_outputs_valid = False

            if minimum is None:

                subject_errors.append(
                    f"Echo {echo}: no non-zero "
                    "normalized brain voxels."
                )

            else:

                subject_errors.append(
                    f"Echo {echo}: normalized values "
                    f"outside [0,1]: "
                    f"[{minimum:.6f}, {maximum:.6f}]"
                )

            print(
                "  Normalized range: FAIL"
            )


        # --------------------------------------------------------
        # Keep reference geometry
        # --------------------------------------------------------

        if reference_masked is None:
            reference_masked = masked_image

        if reference_normalized is None:
            reference_normalized = normalized_image


    # ============================================================
    # FINAL SUBJECT CHECKS
    # ============================================================

    subject_checks[
        "all_masked_inputs_valid"
    ] = (
        all_inputs_valid
        and len(masked_images)
        == len(EXPECTED_ECHOES)
    )

    subject_checks[
        "all_normalized_outputs_valid"
    ] = (
        all_outputs_valid
        and len(normalized_images)
        == len(EXPECTED_ECHOES)
    )

    subject_checks[
        "all_geometry_match"
    ] = all_geometry_valid

    subject_checks[
        "all_affines_match"
    ] = all_affines_valid

    subject_checks[
        "all_background_zero"
    ] = all_background_valid

    subject_checks[
        "all_normalized_range_valid"
    ] = all_range_valid

    subject_checks[
        "all_nonempty"
    ] = all_nonempty


    # ============================================================
    # STATUS
    # ============================================================

    if len(subject_errors) == 0:

        status = "PASS"
        passed += 1

    else:

        status = "FAIL"
        failed += 1


    results.append(
        {
            "subject_id": subject_id,
            "status": status,
            "error_count": len(subject_errors),
            "errors": " | ".join(
                subject_errors
            ),
            **subject_checks
        }
    )


    print(
        "\nSUBJECT STATUS:",
        status
    )

    if subject_errors:

        for error in subject_errors:

            print(
                " -",
                error
            )


# ================================================================
# COHORT-LEVEL FILE COMPLETENESS
# ================================================================

print("\n" + "=" * 70)
print("COHORT-LEVEL FILE COMPLETENESS")
print("=" * 70)


actual_pairs = set()

pattern = re.compile(
    r"^(A\d+)_echo([1-5])_normalized\.nii\.gz$"
)


for filename in os.listdir(
    NORMALIZED_DIR
):

    match = pattern.match(
        filename
    )

    if match is None:
        continue

    subject_id = match.group(1)
    echo = int(
        match.group(2)
    )

    if subject_id in subjects:

        actual_pairs.add(
            (
                subject_id,
                echo
            )
        )


missing_pairs = sorted(
    expected_pairs
    - actual_pairs
)

unexpected_pairs = sorted(
    actual_pairs
    - expected_pairs
)


print(
    "Expected current files:",
    expected_count
)

print(
    "Found current files:",
    len(actual_pairs)
)

print(
    "Missing pairs:",
    len(missing_pairs)
)

print(
    "Unexpected pairs:",
    len(unexpected_pairs)
)


if missing_pairs:

    print("\nMissing:")

    for subject, echo in missing_pairs:

        print(
            f"  {subject} Echo {echo}"
        )


if unexpected_pairs:

    print("\nUnexpected:")

    for subject, echo in unexpected_pairs:

        print(
            f"  {subject} Echo {echo}"
        )


# ================================================================
# SAVE SUMMARY
# ================================================================

summary_df = pd.DataFrame(
    results
)

summary_df.to_csv(
    SUMMARY_CSV,
    index=False
)


# ================================================================
# FINAL STATUS
# ================================================================

print("\n" + "=" * 70)
print("NORMALIZED sMRI QC SUMMARY")
print("=" * 70)

print(
    "Selected subjects:",
    len(subjects)
)

print(
    "Expected files:",
    expected_count
)

print(
    "Found current files:",
    len(actual_pairs)
)

print(
    "Subjects PASS:",
    passed
)

print(
    "Subjects FAIL:",
    failed
)

print(
    "Summary CSV:",
    SUMMARY_CSV
)


cohort_pass = (
    len(missing_pairs) == 0
    and len(unexpected_pairs) == 0
    and failed == 0
)


if cohort_pass:

    print(
        "\nSTATUS: AUTOMATED QC PASS"
    )

else:

    print(
        "\nSTATUS: QC FAILED"
    )


print("=" * 70)