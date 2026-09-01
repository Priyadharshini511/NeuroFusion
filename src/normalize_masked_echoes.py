# src/normalize_masked_echoes.py
from pathlib import Path
import csv

import nibabel as nib
import numpy as np


# ==============================================================
# COBRE MPRAGE 5-ECHO
# INTENSITY NORMALIZATION
#
# INPUT:
#   Masked N4 Echoes 1-5
#
# OUTPUT:
#   Normalized Echoes 1-5
#
# SUBJECT SELECTION:
#   Uses mprage_selection_manifest.csv
#
# NORMALIZATION:
#   1. Select non-zero brain voxels
#   2. Calculate 1st and 99th percentiles
#   3. Clip brain intensities to that range
#   4. Scale brain intensities to [0, 1]
#   5. Preserve background as 0
#
# IMPORTANT:
#   This script does NOT perform global z-score normalization.
#   Each subject/echo is normalized independently.
# ==============================================================


# --------------------------------------------------------------
# PATHS
# --------------------------------------------------------------

INPUT_FOLDER = Path(
    "processed_data/smri/mprage_5e_masked"
)

OUTPUT_FOLDER = Path(
    "processed_data/smri/mprage_5e_normalized"
)

MANIFEST_FILE = Path(
    "processed_data/smri/mprage_selection/"
    "mprage_selection_manifest.csv"
)

OUTPUT_FOLDER.mkdir(
    parents=True,
    exist_ok=True
)


# --------------------------------------------------------------
# SETTINGS
# --------------------------------------------------------------

ECHOES = [1, 2, 3, 4, 5]

VOXEL_TOLERANCE = 0.01

AFFINE_TOLERANCE = 1e-3

LOWER_PERCENTILE = 1.0

UPPER_PERCENTILE = 99.0

RANGE_TOLERANCE = 1e-6


# ==============================================================
# HEADER
# ==============================================================

print("=" * 70)
print("COBRE MPRAGE 5-ECHO INTENSITY NORMALIZATION")
print("=" * 70)

print("\nInput folder:")
print(f"  {INPUT_FOLDER.resolve()}")

print("\nOutput folder:")
print(f"  {OUTPUT_FOLDER.resolve()}")

print("\nSelection manifest:")
print(f"  {MANIFEST_FILE.resolve()}")


# ==============================================================
# REQUIRED PATH CHECKS
# ==============================================================

if not INPUT_FOLDER.exists():
    raise FileNotFoundError(
        f"Masked input folder does not exist:\n"
        f"{INPUT_FOLDER.resolve()}"
    )

if not MANIFEST_FILE.exists():
    raise FileNotFoundError(
        f"Selection manifest does not exist:\n"
        f"{MANIFEST_FILE.resolve()}"
    )


# ==============================================================
# LOAD SELECTED SUBJECTS
# ==============================================================

def load_selected_subjects(manifest_file):
    """
    Load exactly the subjects whose selection_status is SELECTED.
    """

    subjects = []

    with manifest_file.open(
        "r",
        newline="",
        encoding="utf-8-sig"
    ) as f:

        reader = csv.DictReader(f)

        if reader.fieldnames is None:
            raise ValueError(
                "Selection manifest has no header."
            )

        required_columns = {
            "subject",
            "selection_status"
        }

        missing = (
            required_columns -
            set(reader.fieldnames)
        )

        if missing:
            raise ValueError(
                "Selection manifest is missing required "
                "columns: "
                + ", ".join(sorted(missing))
            )

        for row in reader:

            status = str(
                row.get("selection_status", "")
            ).strip().upper()

            if status != "SELECTED":
                continue

            subject = str(
                row.get("subject", "")
            ).strip()

            if not subject:
                raise ValueError(
                    "A SELECTED manifest row has no subject ID."
                )

            subjects.append(subject)

    if not subjects:
        raise ValueError(
            "No SELECTED subjects were found in the manifest."
        )

    if len(subjects) != len(set(subjects)):

        duplicates = sorted(
            {
                subject
                for subject in subjects
                if subjects.count(subject) > 1
            }
        )

        raise ValueError(
            "Duplicate selected subjects found:\n"
            + "\n".join(duplicates)
        )

    return sorted(subjects)


subjects = load_selected_subjects(
    MANIFEST_FILE
)


# ==============================================================
# DISPLAY CURRENT COHORT
# ==============================================================

print("\n" + "-" * 70)
print("SELECTED SUBJECTS FROM MANIFEST")
print("-" * 70)

for subject in subjects:
    print(f"  {subject}")

print(
    f"\nTotal selected subjects: {len(subjects)}"
)

expected_files = len(subjects) * len(ECHOES)

print(
    f"Expected normalized files: "
    f"{expected_files}"
)


# ==============================================================
# NIFTI VALIDATION
# ==============================================================

def validate_nifti(
    file_path,
    reference_img=None
):
    """
    Validate a NIfTI image.

    Checks:
      - readable
      - non-empty
      - finite
      - RAS orientation
      - 1mm isotropic voxel size
      - optional reference geometry
    """

    try:

        img = nib.load(
            str(file_path)
        )

        data = img.get_fdata(
            dtype=np.float32
        )

        if data.size == 0:
            return (
                False,
                "empty image",
                None,
                None
            )

        if not np.all(
            np.isfinite(data)
        ):
            return (
                False,
                "non-finite voxel values",
                None,
                None
            )

        orientation = nib.aff2axcodes(
            img.affine
        )

        if orientation != ("R", "A", "S"):
            return (
                False,
                f"orientation is {orientation}, "
                f"expected RAS",
                None,
                None
            )

        voxel_size = np.asarray(
            img.header.get_zooms()[:3],
            dtype=float
        )

        if not np.allclose(
            voxel_size,
            [1.0, 1.0, 1.0],
            atol=VOXEL_TOLERANCE
        ):
            return (
                False,
                f"voxel size is {voxel_size}, "
                f"expected 1mm isotropic",
                None,
                None
            )

        if np.count_nonzero(data) == 0:
            return (
                False,
                "all voxels are zero",
                None,
                None
            )

        # ------------------------------------------------------
        # Reference geometry
        # ------------------------------------------------------

        if reference_img is not None:

            if img.shape != reference_img.shape:
                return (
                    False,
                    f"shape mismatch: "
                    f"{img.shape} != "
                    f"{reference_img.shape}",
                    None,
                    None
                )

            reference_voxel_size = np.asarray(
                reference_img.header.get_zooms()[:3],
                dtype=float
            )

            if not np.allclose(
                voxel_size,
                reference_voxel_size,
                atol=VOXEL_TOLERANCE
            ):
                return (
                    False,
                    "voxel size mismatch with reference",
                    None,
                    None
                )

            if not np.allclose(
                img.affine,
                reference_img.affine,
                atol=AFFINE_TOLERANCE
            ):
                return (
                    False,
                    "affine mismatch with reference",
                    None,
                    None
                )

        return (
            True,
            "VALID",
            img,
            data
        )

    except Exception as exc:

        return (
            False,
            f"NIfTI validation error: {exc}",
            None,
            None
        )


# ==============================================================
# NORMALIZED OUTPUT VALIDATION
# ==============================================================

def validate_normalized_output(
    file_path,
    reference_img
):
    """
    Validate an already normalized output.

    Checks:
      - readable
      - geometry
      - finite
      - non-empty brain
      - background is zero
      - brain values remain within [0,1]
    """

    (
        valid,
        reason,
        img,
        data
    ) = validate_nifti(
        file_path,
        reference_img=reference_img
    )

    if not valid:
        return False, reason, None, None

    # ----------------------------------------------------------
    # Brain/background definition
    # ----------------------------------------------------------

    brain_voxels = data > 0

    if not np.any(brain_voxels):
        return (
            False,
            "normalized image has no positive brain voxels",
            None,
            None
        )

    # ----------------------------------------------------------
    # Range validation
    # ----------------------------------------------------------

    brain_values = data[brain_voxels]

    minimum = float(
        np.min(brain_values)
    )

    maximum = float(
        np.max(brain_values)
    )

    if minimum < -RANGE_TOLERANCE:
        return (
            False,
            f"brain minimum {minimum} is below 0",
            None,
            None
        )

    if maximum > 1.0 + RANGE_TOLERANCE:
        return (
            False,
            f"brain maximum {maximum} exceeds 1",
            None,
            None
        )

    # ----------------------------------------------------------
    # Background must remain zero
    # ----------------------------------------------------------

    background = data[~brain_voxels]

    if (
        background.size > 0
        and not np.all(
            background == 0
        )
    ):
        return (
            False,
            "background contains non-zero values",
            None,
            None
        )

    return (
        True,
        "VALID",
        img,
        data
    )


# ==============================================================
# PROCESSING COUNTERS
# ==============================================================

processed = 0
skipped = 0
failed = 0

failure_details = []


# ==============================================================
# PROCESS EACH SUBJECT
# ==============================================================

for subject_index, subject_id in enumerate(
    subjects,
    start=1
):

    print("\n" + "=" * 70)
    print(
        f"SUBJECT {subject_index}/{len(subjects)}: "
        f"{subject_id}"
    )
    print("=" * 70)

    subject_failed = False

    # ----------------------------------------------------------
    # Process five echoes
    # ----------------------------------------------------------

    for echo in ECHOES:

        print("\n" + "-" * 70)
        print(f"ECHO {echo}")
        print("-" * 70)

        input_file = (
            INPUT_FOLDER /
            f"{subject_id}_echo{echo}_n4_masked.nii.gz"
        )

        output_file = (
            OUTPUT_FOLDER /
            f"{subject_id}_echo{echo}_n4_normalized.nii.gz"
        )

        print("Input:")
        print(f"  {input_file}")

        print("Output:")
        print(f"  {output_file}")

        # ------------------------------------------------------
        # Input existence
        # ------------------------------------------------------

        if not input_file.exists():

            print(
                "ERROR: Masked input is missing."
            )

            failed += 1
            subject_failed = True

            failure_details.append(
                (
                    f"{subject_id}_echo{echo}",
                    "missing masked input"
                )
            )

            continue

        # ------------------------------------------------------
        # Validate masked input
        # ------------------------------------------------------

        (
            input_valid,
            input_reason,
            input_img,
            data
        ) = validate_nifti(
            input_file
        )

        if not input_valid:

            print(
                "ERROR: Masked input validation failed:"
            )
            print(f"  {input_reason}")

            failed += 1
            subject_failed = True

            failure_details.append(
                (
                    f"{subject_id}_echo{echo}",
                    f"invalid masked input: "
                    f"{input_reason}"
                )
            )

            continue

        # ------------------------------------------------------
        # Verify input is actually masked
        #
        # Background must be zero.
        # Since the masked images are expected to contain
        # positive brain intensities, use data > 0 as brain.
        # ------------------------------------------------------

        positive_voxels = data > 0

        if not np.any(positive_voxels):

            print(
                "ERROR: Masked input contains no "
                "positive brain voxels."
            )

            failed += 1
            subject_failed = True

            failure_details.append(
                (
                    f"{subject_id}_echo{echo}",
                    "masked input has no positive voxels"
                )
            )

            continue

        # ------------------------------------------------------
        # Resume-safe existing output
        # ------------------------------------------------------

        if output_file.exists():

            (
                existing_valid,
                existing_reason,
                _,
                _
            ) = validate_normalized_output(
                output_file,
                reference_img=input_img
            )

            if existing_valid:

                print(
                    "Existing normalized output is valid."
                )
                print(
                    "Skipping this echo."
                )

                skipped += 1
                continue

            print(
                "Existing normalized output is invalid:"
            )
            print(
                f"  {existing_reason}"
            )

            print(
                "It will be recreated."
            )

            try:

                output_file.unlink()

                print(
                    "Removed invalid existing output."
                )

            except Exception as exc:

                print(
                    "ERROR: Could not remove "
                    "invalid existing output:"
                )
                print(f"  {exc}")

                failed += 1
                subject_failed = True

                failure_details.append(
                    (
                        f"{subject_id}_echo{echo}",
                        "could not remove invalid output"
                    )
                )

                continue

        # ------------------------------------------------------
        # Extract brain voxels
        # ------------------------------------------------------

        brain_voxels = data > 0

        brain_values = data[
            brain_voxels
        ]

        # ------------------------------------------------------
        # Robust percentile normalization
        #
        # IMPORTANT:
        # Preserve the established project methodology.
        # ------------------------------------------------------

        lower = np.percentile(
            brain_values,
            LOWER_PERCENTILE
        )

        upper = np.percentile(
            brain_values,
            UPPER_PERCENTILE
        )

        print(
            f"{LOWER_PERCENTILE:g}th percentile : "
            f"{float(lower)}"
        )

        print(
            f"{UPPER_PERCENTILE:g}th percentile: "
            f"{float(upper)}"
        )

        if not np.isfinite(lower):
            print(
                "ERROR: Lower percentile is not finite."
            )

            failed += 1
            subject_failed = True

            failure_details.append(
                (
                    f"{subject_id}_echo{echo}",
                    "lower percentile is non-finite"
                )
            )

            continue

        if not np.isfinite(upper):
            print(
                "ERROR: Upper percentile is not finite."
            )

            failed += 1
            subject_failed = True

            failure_details.append(
                (
                    f"{subject_id}_echo{echo}",
                    "upper percentile is non-finite"
                )
            )

            continue

        if upper <= lower:

            print(
                "ERROR: Invalid intensity range "
                "for normalization."
            )

            failed += 1
            subject_failed = True

            failure_details.append(
                (
                    f"{subject_id}_echo{echo}",
                    "upper percentile <= lower percentile"
                )
            )

            continue

        # ------------------------------------------------------
        # Clip only brain voxels
        # ------------------------------------------------------

        brain_clipped = np.clip(
            brain_values,
            lower,
            upper
        )

        # ------------------------------------------------------
        # Scale brain intensities to [0,1]
        # ------------------------------------------------------

        brain_normalized = (
            (brain_clipped - lower)
            / (upper - lower)
        )

        # ------------------------------------------------------
        # Create output with background = 0
        # ------------------------------------------------------

        normalized = np.zeros_like(
            data,
            dtype=np.float32
        )

        normalized[
            brain_voxels
        ] = brain_normalized.astype(
            np.float32
        )

        # ------------------------------------------------------
        # Verify generated values
        # ------------------------------------------------------

        normalized_brain = normalized[
            brain_voxels
        ]

        if not np.all(
            np.isfinite(normalized_brain)
        ):

            print(
                "ERROR: Normalized brain contains "
                "non-finite values."
            )

            failed += 1
            subject_failed = True

            failure_details.append(
                (
                    f"{subject_id}_echo{echo}",
                    "generated non-finite normalized values"
                )
            )

            continue

        generated_min = float(
            np.min(normalized_brain)
        )

        generated_max = float(
            np.max(normalized_brain)
        )

        if (
            generated_min < -RANGE_TOLERANCE
            or
            generated_max >
            1.0 + RANGE_TOLERANCE
        ):

            print(
                "ERROR: Generated normalized values "
                "are outside [0,1]."
            )

            failed += 1
            subject_failed = True

            failure_details.append(
                (
                    f"{subject_id}_echo{echo}",
                    "generated values outside [0,1]"
                )
            )

            continue

        # ------------------------------------------------------
        # Preserve image geometry
        # ------------------------------------------------------

        output_img = nib.Nifti1Image(
            normalized,
            input_img.affine,
            input_img.header.copy()
        )

        output_img.set_data_dtype(
            np.float32
        )

        # ------------------------------------------------------
        # Save
        # ------------------------------------------------------

        try:

            nib.save(
                output_img,
                output_file
            )

        except Exception as exc:

            print(
                "ERROR saving normalized output:"
            )
            print(f"  {exc}")

            failed += 1
            subject_failed = True

            failure_details.append(
                (
                    f"{subject_id}_echo{echo}",
                    f"save error: {exc}"
                )
            )

            continue

        # ------------------------------------------------------
        # Validate saved output
        # ------------------------------------------------------

        (
            saved_valid,
            saved_reason,
            _,
            saved_data
        ) = validate_normalized_output(
            output_file,
            reference_img=input_img
        )

        if not saved_valid:

            print(
                "ERROR: Saved normalized output "
                "failed validation:"
            )
            print(
                f"  {saved_reason}"
            )

            failed += 1
            subject_failed = True

            failure_details.append(
                (
                    f"{subject_id}_echo{echo}",
                    f"saved output invalid: "
                    f"{saved_reason}"
                )
            )

            continue

        # ------------------------------------------------------
        # Display statistics
        # ------------------------------------------------------

        print(
            "Original brain minimum:",
            float(np.min(brain_values))
        )

        print(
            "Original brain maximum:",
            float(np.max(brain_values))
        )

        print(
            "Normalized brain minimum:",
            float(
                np.min(
                    saved_data[
                        saved_data > 0
                    ]
                )
            )
        )

        print(
            "Normalized brain maximum:",
            float(
                np.max(
                    saved_data[
                        saved_data > 0
                    ]
                )
            )
        )

        print(
            "Saved:"
        )
        print(
            f"  {output_file}"
        )

        print(
            "Output validation: PASS"
        )

        processed += 1

    # ----------------------------------------------------------
    # Subject result
    # ----------------------------------------------------------

    if not subject_failed:

        print()
        print(
            f"SUCCESS: {subject_id} "
            "— all five echoes processed/validated."
        )

    else:

        print()
        print(
            f"FAILED/PARTIAL: {subject_id}"
        )


# ==============================================================
# FINAL BATCH VALIDATION
# ==============================================================

print("\n" + "=" * 70)
print("FINAL NORMALIZED-ECHO BATCH VALIDATION")
print("=" * 70)

final_valid_subjects = []
final_invalid_entries = []

actual_output_files = 0


for subject_id in subjects:

    # ----------------------------------------------------------
    # Echo-1 masked input is the geometry reference.
    # ----------------------------------------------------------

    reference_file = (
        INPUT_FOLDER /
        f"{subject_id}_echo1_n4_masked.nii.gz"
    )

    if not reference_file.exists():

        final_invalid_entries.append(
            (
                subject_id,
                "missing Echo-1 masked reference"
            )
        )

        continue

    (
        reference_valid,
        reference_reason,
        reference_img,
        _
    ) = validate_nifti(
        reference_file
    )

    if not reference_valid:

        final_invalid_entries.append(
            (
                subject_id,
                f"invalid Echo-1 reference: "
                f"{reference_reason}"
            )
        )

        continue

    subject_complete = True

    for echo in ECHOES:

        output_file = (
            OUTPUT_FOLDER /
            f"{subject_id}_echo{echo}_n4_normalized.nii.gz"
        )

        if output_file.exists():
            actual_output_files += 1

        else:

            subject_complete = False

            final_invalid_entries.append(
                (
                    f"{subject_id}_echo{echo}",
                    "missing normalized output"
                )
            )

            continue

        (
            output_valid,
            output_reason,
            _,
            _
        ) = validate_normalized_output(
            output_file,
            reference_img=reference_img
        )

        if not output_valid:

            subject_complete = False

            final_invalid_entries.append(
                (
                    f"{subject_id}_echo{echo}",
                    f"invalid normalized output: "
                    f"{output_reason}"
                )
            )

    if subject_complete:
        final_valid_subjects.append(
            subject_id
        )


# ==============================================================
# FINAL COUNTS
# ==============================================================

print()
print(
    f"Expected subjects       : "
    f"{len(subjects)}"
)

print(
    f"Expected normalized files: "
    f"{expected_files}"
)

print(
    f"Existing output files   : "
    f"{actual_output_files}"
)

print(
    f"Valid complete subjects : "
    f"{len(final_valid_subjects)}"
)

print(
    f"Invalid/missing entries : "
    f"{len(final_invalid_entries)}"
)


# ==============================================================
# INVALID DETAILS
# ==============================================================

if final_invalid_entries:

    print()
    print("FINAL INVALID/MISSING ENTRIES:")

    for subject, reason in final_invalid_entries:
        print(
            f"  {subject}: {reason}"
        )


# ==============================================================
# PROCESSING SUMMARY
# ==============================================================

print()
print("Processing summary:")

print(
    f"  Newly processed echoes : "
    f"{processed}"
)

print(
    f"  Skipped valid echoes   : "
    f"{skipped}"
)

print(
    f"  Failed echoes          : "
    f"{failed}"
)


if failure_details:

    print()
    print("PROCESSING FAILURE DETAILS:")

    for subject, reason in failure_details:
        print(
            f"  {subject}: {reason}"
        )


# ==============================================================
# OUTPUT
# ==============================================================

print()
print("Output folder:")
print(
    f"  {OUTPUT_FOLDER.resolve()}"
)


# ==============================================================
# FINAL STATUS
# ==============================================================

print()
print("=" * 70)

if (
    len(final_valid_subjects) == len(subjects)
    and actual_output_files == expected_files
    and not final_invalid_entries
):

    print(
        "STATUS: NORMALIZATION "
        "VALIDATION PASSED"
    )

else:

    print(
        "STATUS: NORMALIZATION "
        "VALIDATION FAILED"
    )

print("=" * 70)