# src/run_hdbet_echo1.py
from pathlib import Path
import csv
import subprocess
import sys

import nibabel as nib
import numpy as np


# ==============================================================
# COBRE MPRAGE 5-ECHO
# HD-BET BRAIN EXTRACTION - ECHO 1
#
# INPUT:
#   N4-corrected Echo 1 volumes
#
# OUTPUT:
#   Echo 1 brain-extracted image
#   Echo 1 brain mask
#
# SUBJECT SELECTION:
#   Uses the MPRAGE selection manifest.
#
# IMPORTANT:
#   Only Echo 1 is processed by HD-BET.
#   The resulting Echo 1 mask is later applied to
#   Echoes 1-5 using apply_echo1_mask.py.
#
# GPU:
#   HD-BET runs using CUDA.
# ==============================================================


# --------------------------------------------------------------
# PATHS
# --------------------------------------------------------------

NIFTI_FOLDER = Path("processed_data/smri/n4")

BET_FOLDER = Path("processed_data/smri/mprage_5e_bet")

MANIFEST_FILE = Path(
    "processed_data/smri/mprage_selection/mprage_selection_manifest.csv"
)

BET_FOLDER.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------------------
# SETTINGS
# --------------------------------------------------------------

EXPECTED_ECHO = 1

EXPECTED_VOXEL_SIZE = np.array([1.0, 1.0, 1.0])

VOXEL_TOLERANCE = 0.01

EXPECTED_SUFFIX = "_echo1_n4.nii.gz"


# --------------------------------------------------------------
# HEADER
# --------------------------------------------------------------

print("=" * 70)
print("COBRE MPRAGE 5-ECHO HD-BET BRAIN EXTRACTION")
print("ECHO 1 ONLY - N4 INPUT - GPU")
print("=" * 70)

print()
print("N4 input folder:")
print(f"  {NIFTI_FOLDER.resolve()}")

print()
print("HD-BET output folder:")
print(f"  {BET_FOLDER.resolve()}")

print()
print("Selection manifest:")
print(f"  {MANIFEST_FILE.resolve()}")


# --------------------------------------------------------------
# VALIDATE REQUIRED PATHS
# --------------------------------------------------------------

if not NIFTI_FOLDER.exists():
    raise FileNotFoundError(
        f"N4 input folder does not exist:\n"
        f"{NIFTI_FOLDER.resolve()}"
    )

if not MANIFEST_FILE.exists():
    raise FileNotFoundError(
        f"MPRAGE selection manifest does not exist:\n"
        f"{MANIFEST_FILE.resolve()}"
    )


# --------------------------------------------------------------
# LOAD SELECTED SUBJECTS FROM MANIFEST
# --------------------------------------------------------------

def load_selected_subjects(manifest_file):
    """
    Load exactly the subjects selected by check_mprage_sessions.py.

    Only rows with selection_status == SELECTED are accepted.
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

        missing = required_columns - set(reader.fieldnames)

        if missing:
            raise ValueError(
                "Selection manifest is missing required columns: "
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
                    "Manifest contains a SELECTED row "
                    "without a subject ID."
                )

            subjects.append(subject)

    if not subjects:
        raise ValueError(
            "No SELECTED subjects were found in the manifest."
        )

    duplicates = sorted(
        {
            subject
            for subject in subjects
            if subjects.count(subject) > 1
        }
    )

    if duplicates:
        raise ValueError(
            "Duplicate selected subjects found in manifest:\n"
            + "\n".join(duplicates)
        )

    return sorted(subjects)


selected_subjects = load_selected_subjects(
    MANIFEST_FILE
)


# --------------------------------------------------------------
# DISPLAY SELECTED SUBJECTS
# --------------------------------------------------------------

print()
print("-" * 70)
print("SELECTED SUBJECTS FROM MANIFEST")
print("-" * 70)

for subject in selected_subjects:
    print(f"  {subject}")

print()
print(
    f"Total selected subjects: "
    f"{len(selected_subjects)}"
)


# --------------------------------------------------------------
# NIFTI VALIDATION
# --------------------------------------------------------------

def validate_nifti(
    file_path,
    expected_reference=None,
    require_nonempty=True
):
    """
    Validate a NIfTI image.

    Returns:
        (True, "VALID")
        or
        (False, "reason")
    """

    try:
        img = nib.load(str(file_path))

        data = np.asanyarray(img.dataobj)

        if data.size == 0:
            return False, "empty image"

        if not np.all(np.isfinite(data)):
            return False, "non-finite voxel values"

        if expected_reference is not None:

            ref_img = expected_reference

            if img.shape != ref_img.shape:
                return (
                    False,
                    f"shape mismatch: "
                    f"{img.shape} != {ref_img.shape}"
                )

            voxel_size = np.asarray(
                img.header.get_zooms()[:3],
                dtype=float
            )

            ref_voxel_size = np.asarray(
                ref_img.header.get_zooms()[:3],
                dtype=float
            )

            if not np.allclose(
                voxel_size,
                ref_voxel_size,
                atol=VOXEL_TOLERANCE
            ):
                return (
                    False,
                    f"voxel size mismatch: "
                    f"{voxel_size} != {ref_voxel_size}"
                )

            if not np.allclose(
                img.affine,
                ref_img.affine,
                atol=1e-3
            ):
                return False, "affine mismatch"

        else:

            voxel_size = np.asarray(
                img.header.get_zooms()[:3],
                dtype=float
            )

            if not np.allclose(
                voxel_size,
                EXPECTED_VOXEL_SIZE,
                atol=VOXEL_TOLERANCE
            ):
                return (
                    False,
                    f"unexpected voxel size: "
                    f"{voxel_size}"
                )

        # ------------------------------------------------------
        # Check canonical RAS orientation
        # ------------------------------------------------------

        orientation = nib.aff2axcodes(img.affine)

        if orientation != ("R", "A", "S"):
            return (
                False,
                f"orientation is {orientation}, "
                f"expected ('R', 'A', 'S')"
            )

        # ------------------------------------------------------
        # Check non-empty image
        # ------------------------------------------------------

        if require_nonempty:

            nonzero = np.count_nonzero(data)

            if nonzero == 0:
                return False, "all voxels are zero"

        return True, "VALID"

    except Exception as exc:

        return False, f"read/validation error: {exc}"


# --------------------------------------------------------------
# MASK VALIDATION
# --------------------------------------------------------------

def validate_mask(
    mask_file,
    reference_img
):
    """
    Validate HD-BET mask against the N4 Echo 1 reference.
    """

    try:

        mask_img = nib.load(str(mask_file))

        mask_data = np.asanyarray(
            mask_img.dataobj
        )

        if mask_data.size == 0:
            return False, "empty mask"

        if not np.all(np.isfinite(mask_data)):
            return False, "mask contains non-finite values"

        # ------------------------------------------------------
        # Geometry
        # ------------------------------------------------------

        if mask_img.shape != reference_img.shape:
            return (
                False,
                f"shape mismatch: "
                f"{mask_img.shape} != "
                f"{reference_img.shape}"
            )

        if not np.allclose(
            mask_img.affine,
            reference_img.affine,
            atol=1e-3
        ):
            return False, "mask affine mismatch"

        mask_voxel_size = np.asarray(
            mask_img.header.get_zooms()[:3],
            dtype=float
        )

        ref_voxel_size = np.asarray(
            reference_img.header.get_zooms()[:3],
            dtype=float
        )

        if not np.allclose(
            mask_voxel_size,
            ref_voxel_size,
            atol=VOXEL_TOLERANCE
        ):
            return (
                False,
                f"mask voxel size mismatch: "
                f"{mask_voxel_size} != "
                f"{ref_voxel_size}"
            )

        # ------------------------------------------------------
        # Orientation
        # ------------------------------------------------------

        orientation = nib.aff2axcodes(
            mask_img.affine
        )

        if orientation != ("R", "A", "S"):
            return (
                False,
                f"mask orientation is {orientation}"
            )

        # ------------------------------------------------------
        # Binary mask check
        # ------------------------------------------------------

        unique_values = np.unique(mask_data)

        if unique_values.size == 0:
            return False, "mask has no values"

        if not np.all(
            np.isin(unique_values, [0, 1])
        ):
            return (
                False,
                "mask is not binary"
            )

        # ------------------------------------------------------
        # Non-empty mask
        # ------------------------------------------------------

        mask_voxels = np.count_nonzero(mask_data)

        if mask_voxels == 0:
            return False, "mask is completely empty"

        # ------------------------------------------------------
        # Reasonable mask coverage
        # ------------------------------------------------------

        total_voxels = mask_data.size

        coverage = mask_voxels / total_voxels

        if coverage <= 0 or coverage >= 1:
            return (
                False,
                f"invalid mask coverage: "
                f"{coverage:.6f}"
            )

        return True, "VALID"

    except Exception as exc:

        return False, f"mask validation error: {exc}"


# --------------------------------------------------------------
# TRACKERS
# --------------------------------------------------------------

processed = []
skipped = []
failed = []


# --------------------------------------------------------------
# PROCESS EACH SELECTED SUBJECT
# --------------------------------------------------------------

for index, subject in enumerate(
    selected_subjects,
    start=1
):

    input_file = (
        NIFTI_FOLDER /
        f"{subject}_echo1_n4.nii.gz"
    )

    output_file = (
        BET_FOLDER /
        f"{subject}_echo1_n4_bet.nii.gz"
    )

    mask_file = (
        BET_FOLDER /
        f"{subject}_echo1_n4_bet_bet.nii.gz"
    )


    print()
    print("=" * 70)
    print(
        f"SUBJECT {index}/{len(selected_subjects)}: "
        f"{subject}"
    )
    print("=" * 70)

    print("Input:")
    print(f"  {input_file}")

    print("Brain-extracted output:")
    print(f"  {output_file}")

    print("Brain mask:")
    print(f"  {mask_file}")


    # ----------------------------------------------------------
    # INPUT CHECK
    # ----------------------------------------------------------

    if not input_file.exists():

        print()
        print("ERROR: N4 Echo 1 input is missing.")

        failed.append(
            (subject, "missing N4 Echo 1 input")
        )

        continue


    # ----------------------------------------------------------
    # VALIDATE INPUT
    # ----------------------------------------------------------

    input_valid, input_reason = validate_nifti(
        input_file
    )

    if not input_valid:

        print()
        print(
            "ERROR: N4 Echo 1 input validation failed:"
        )
        print(f"  {input_reason}")

        failed.append(
            (subject, f"invalid N4 input: {input_reason}")
        )

        continue


    # ----------------------------------------------------------
    # LOAD INPUT FOR GEOMETRY REFERENCE
    # ----------------------------------------------------------

    try:
        input_img = nib.load(str(input_file))
    except Exception as exc:

        print()
        print(
            "ERROR: Could not load N4 Echo 1 input:"
        )
        print(f"  {exc}")

        failed.append(
            (subject, f"cannot load input: {exc}")
        )

        continue


    # ----------------------------------------------------------
    # RESUME-SAFE VALIDATION
    #
    # If BOTH outputs exist, validate them before skipping.
    # ----------------------------------------------------------

    if output_file.exists() and mask_file.exists():

        print()
        print(
            "Existing HD-BET brain image and mask found."
        )

        brain_valid, brain_reason = validate_nifti(
            output_file,
            expected_reference=input_img
        )

        mask_valid, mask_reason = validate_mask(
            mask_file,
            input_img
        )

        if brain_valid and mask_valid:

            print("Existing outputs are valid.")
            print(
                "SKIPPING - no additional HD-BET "
                "processing required."
            )

            skipped.append(subject)

            continue

        print()
        print(
            "Existing HD-BET outputs failed validation."
        )

        print(
            f"  Brain image: "
            f"{brain_reason}"
        )

        print(
            f"  Brain mask: "
            f"{mask_reason}"
        )

        print(
            "HD-BET will be rerun."
        )


    # ----------------------------------------------------------
    # HANDLE PARTIAL / INVALID OUTPUTS
    # ----------------------------------------------------------

    if output_file.exists():
        try:
            output_file.unlink()
            print()
            print(
                "Removed existing invalid/partial "
                "brain-extracted output."
            )
        except Exception as exc:

            print()
            print(
                "ERROR: Could not remove existing "
                "brain-extracted output:"
            )
            print(f"  {exc}")

            failed.append(
                (
                    subject,
                    "cannot remove invalid brain output"
                )
            )

            continue


    if mask_file.exists():
        try:
            mask_file.unlink()
            print(
                "Removed existing invalid/partial "
                "brain mask."
            )
        except Exception as exc:

            print()
            print(
                "ERROR: Could not remove existing "
                "brain mask:"
            )
            print(f"  {exc}")

            failed.append(
                (
                    subject,
                    "cannot remove invalid mask"
                )
            )

            continue


    # ----------------------------------------------------------
    # RUN HD-BET
    # ----------------------------------------------------------

    command = [
        "hd-bet",
        "-i",
        str(input_file),
        "-o",
        str(output_file),
        "-device",
        "cuda",
        "--save_bet_mask",
        "--verbose",
    ]


    print()
    print("Running HD-BET on GPU...")

    print("Command:")
    print(" ".join(command))


    try:

        result = subprocess.run(
            command,
            check=False
        )

    except FileNotFoundError:

        print()
        print(
            "ERROR: 'hd-bet' command was not found."
        )

        print(
            "Make sure the .venv is activated and "
            "HD-BET is installed."
        )

        sys.exit(1)

    except Exception as exc:

        print()
        print(
            f"ERROR while starting HD-BET: {exc}"
        )

        failed.append(
            (subject, f"HD-BET launch error: {exc}")
        )

        continue


    # ----------------------------------------------------------
    # RETURN CODE
    # ----------------------------------------------------------

    if result.returncode != 0:

        print()
        print(
            f"HD-BET FAILED for {subject}"
        )

        print(
            f"Return code: {result.returncode}"
        )

        failed.append(
            (
                subject,
                f"HD-BET return code {result.returncode}"
            )
        )

        continue


    # ----------------------------------------------------------
    # VERIFY OUTPUT EXISTENCE
    # ----------------------------------------------------------

    print()
    print("Verifying HD-BET outputs...")

    if output_file.exists():
        print(
            "  Brain-extracted image: FOUND"
        )
    else:
        print(
            "  Brain-extracted image: MISSING"
        )

    if mask_file.exists():
        print(
            "  Brain mask: FOUND"
        )
    else:
        print(
            "  Brain mask: MISSING"
        )


    if not output_file.exists():

        failed.append(
            (subject, "brain-extracted output missing")
        )

        continue


    if not mask_file.exists():

        failed.append(
            (subject, "brain mask missing")
        )

        continue


    # ----------------------------------------------------------
    # FULL OUTPUT VALIDATION
    # ----------------------------------------------------------

    brain_valid, brain_reason = validate_nifti(
        output_file,
        expected_reference=input_img
    )

    mask_valid, mask_reason = validate_mask(
        mask_file,
        input_img
    )


    print()
    print("Output validation:")

    print(
        f"  Brain image: "
        f"{'PASS' if brain_valid else 'FAIL'}"
    )

    if not brain_valid:
        print(
            f"    Reason: {brain_reason}"
        )

    print(
        f"  Brain mask: "
        f"{'PASS' if mask_valid else 'FAIL'}"
    )

    if not mask_valid:
        print(
            f"    Reason: {mask_reason}"
        )


    # ----------------------------------------------------------
    # FINAL SUBJECT RESULT
    # ----------------------------------------------------------

    if brain_valid and mask_valid:

        print()
        print(
            f"HD-BET completed successfully: "
            f"{subject}"
        )

        processed.append(subject)

    else:

        print()
        print(
            f"HD-BET output verification FAILED: "
            f"{subject}"
        )

        failed.append(
            (
                subject,
                f"brain={brain_reason}; "
                f"mask={mask_reason}"
            )
        )


# ==============================================================
# FINAL BATCH VALIDATION
# ==============================================================

print()
print()
print("=" * 70)
print("FINAL HD-BET ECHO 1 VALIDATION")
print("=" * 70)

final_valid = []
final_invalid = []


for subject in selected_subjects:

    input_file = (
        NIFTI_FOLDER /
        f"{subject}_echo1_n4.nii.gz"
    )

    output_file = (
        BET_FOLDER /
        f"{subject}_echo1_n4_bet.nii.gz"
    )

    mask_file = (
        BET_FOLDER /
        f"{subject}_echo1_n4_bet_bet.nii.gz"
    )

    if not input_file.exists():

        final_invalid.append(
            (subject, "missing input")
        )

        continue

    if not output_file.exists():

        final_invalid.append(
            (subject, "missing brain output")
        )

        continue

    if not mask_file.exists():

        final_invalid.append(
            (subject, "missing mask")
        )

        continue

    try:
        input_img = nib.load(str(input_file))
    except Exception as exc:

        final_invalid.append(
            (subject, f"input unreadable: {exc}")
        )

        continue

    brain_valid, brain_reason = validate_nifti(
        output_file,
        expected_reference=input_img
    )

    mask_valid, mask_reason = validate_mask(
        mask_file,
        input_img
    )

    if brain_valid and mask_valid:

        final_valid.append(subject)

    else:

        final_invalid.append(
            (
                subject,
                f"brain={brain_reason}; "
                f"mask={mask_reason}"
            )
        )


expected_count = len(selected_subjects)

print(
    f"Expected selected subjects : "
    f"{expected_count}"
)

print(
    f"Valid HD-BET subjects       : "
    f"{len(final_valid)}"
)

print(
    f"Invalid HD-BET subjects     : "
    f"{len(final_invalid)}"
)


# --------------------------------------------------------------
# FINAL INVALID LIST
# --------------------------------------------------------------

if final_invalid:

    print()
    print("FINAL INVALID SUBJECTS:")

    for subject, reason in final_invalid:
        print(f"  {subject}: {reason}")


# ==============================================================
# FINAL STATUS
# ==============================================================

print()
print("=" * 70)

if (
    len(final_valid) == expected_count
    and not final_invalid
):

    print(
        "STATUS: HD-BET ECHO 1 "
        "VALIDATION PASSED"
    )

else:

    print(
        "STATUS: HD-BET ECHO 1 "
        "VALIDATION FAILED"
    )

print("=" * 70)


# --------------------------------------------------------------
# PROCESSING SUMMARY
# --------------------------------------------------------------

print()
print("Processing summary:")
print(
    f"  Newly processed : {len(processed)}"
)
print(
    f"  Skipped valid   : {len(skipped)}"
)
print(
    f"  Failed          : {len(failed)}"
)

print()
print("Output directory:")
print(f"  {BET_FOLDER.resolve()}")


# --------------------------------------------------------------
# FAILED PROCESSING DETAILS
# --------------------------------------------------------------

if failed:

    print()
    print("PROCESSING FAILURES:")

    for subject, reason in failed:
        print(f"  {subject}: {reason}")


print()
print("=" * 70)