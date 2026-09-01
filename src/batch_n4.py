# # src\batch_n4.py
# import os
# import glob
# import SimpleITK as sitk


# # ================================================================
# # COBRE sMRI BATCH N4 BIAS FIELD CORRECTION
# # ================================================================

# INPUT_DIR = r"processed_data\smri\reoriented"
# OUTPUT_DIR = r"processed_data\smri\n4"

# os.makedirs(OUTPUT_DIR, exist_ok=True)

# files = sorted(
#     glob.glob(os.path.join(INPUT_DIR, "*_reoriented.nii.gz"))
# )

# print("=" * 70)
# print("COBRE sMRI BATCH N4 BIAS FIELD CORRECTION")
# print("=" * 70)
# print(f"Input NIfTI files: {len(files)}")

# successful = 0
# skipped = 0
# failed = 0


# for input_path in files:

#     filename = os.path.basename(input_path)
#     subject = filename.replace("_reoriented.nii.gz", "")

#     output_path = os.path.join(
#         OUTPUT_DIR,
#         f"{subject}_n4.nii.gz"
#     )

#     print("\n" + "-" * 70)
#     print(f"Subject: {subject}")

#     # ------------------------------------------------------------
#     # Skip if already processed
#     # ------------------------------------------------------------

#     if os.path.exists(output_path):

#         print("N4 output already exists.")
#         print(f"Skipping: {output_path}")

#         skipped += 1
#         continue

#     try:

#         # --------------------------------------------------------
#         # Load image
#         # --------------------------------------------------------

#         image = sitk.ReadImage(input_path)

#         print(f"Input size: {image.GetSize()}")
#         print(f"Input spacing: {image.GetSpacing()}")

#         # --------------------------------------------------------
#         # Convert to Float32
#         # --------------------------------------------------------

#         image = sitk.Cast(image, sitk.sitkFloat32)

#         # --------------------------------------------------------
#         # Otsu brain/body mask
#         # --------------------------------------------------------

#         mask = sitk.OtsuThreshold(
#             image,
#             0,
#             1,
#             200
#         )

#         # Morphological cleanup
#         mask = sitk.BinaryMorphologicalClosing(
#             mask,
#             [2, 2, 2]
#         )

#         # --------------------------------------------------------
#         # Faster N4 configuration
#         # --------------------------------------------------------

#         corrector = sitk.N4BiasFieldCorrectionImageFilter()

#         # Fewer iterations for practical CPU processing
#         corrector.SetMaximumNumberOfIterations(
#             [30, 20, 10]
#         )

#         # Larger fitting distance = faster processing
#         corrector.SetNumberOfControlPoints(
#             [4, 4, 4]
#         )

#         # --------------------------------------------------------
#         # N4 correction
#         # --------------------------------------------------------

#         print("Running N4 bias correction...")
#         print("CPU processing - please wait...")

#         corrected = corrector.Execute(
#             image,
#             mask
#         )

#         # --------------------------------------------------------
#         # Save
#         # --------------------------------------------------------

#         sitk.WriteImage(
#             corrected,
#             output_path,
#             True
#         )

#         print(f"N4 saved: {output_path}")
#         print(f"Output size: {corrected.GetSize()}")
#         print(f"Output spacing: {corrected.GetSpacing()}")

#         successful += 1

#     except Exception as e:

#         print(f"FAILED: {subject}")
#         print(f"Error: {e}")

#         failed += 1


# # ================================================================
# # SUMMARY
# # ================================================================

# print("\n" + "=" * 70)
# print("N4 CORRECTION SUMMARY")
# print("=" * 70)

# print(f"Total subjects : {len(files)}")
# print(f"Successful     : {successful}")
# print(f"Skipped        : {skipped}")
# print(f"Failed         : {failed}")

# print("\n" + "=" * 70)
# print("BATCH N4 BIAS FIELD CORRECTION COMPLETED")
# print("=" * 70)



# src\batch_n4.py

"""
======================================================================
COBRE sMRI 5-ECHO BATCH N4 BIAS FIELD CORRECTION
======================================================================

Purpose
-------
Perform N4 bias-field correction on all five reoriented MPRAGE echoes
for the currently selected COBRE subjects.

Pipeline position
-----------------
    check_mprage_sessions.py
              |
              v
    convert_mprage_5e.py
              |
              v
    batch_reorient_smri.py
              |
              v
    THIS SCRIPT
              |
              v
    run_hdbet_echo1.py

Input
-----
    processed_data\smri\reoriented

Expected input
--------------
    Axxxxxxx_echo1_reoriented.nii.gz
    Axxxxxxx_echo2_reoriented.nii.gz
    Axxxxxxx_echo3_reoriented.nii.gz
    Axxxxxxx_echo4_reoriented.nii.gz
    Axxxxxxx_echo5_reoriented.nii.gz

Output
------
    processed_data\smri\n4

Output naming
-------------
    Axxxxxxx_echo1_n4.nii.gz
    Axxxxxxx_echo2_n4.nii.gz
    Axxxxxxx_echo3_n4.nii.gz
    Axxxxxxx_echo4_n4.nii.gz
    Axxxxxxx_echo5_n4.nii.gz

Important
---------
- Generic.
- No hardcoded subject IDs.
- No hardcoded ZIP name.
- No hardcoded session.
- Uses the current MPRAGE selection manifest.
- Processes exactly five echoes per selected subject.
- Resume-safe.
- Existing valid outputs are preserved.
- Original reoriented images are never modified.
- Legacy subjects are ignored.
- N4 is applied independently to each echo.
"""

import os
import csv
import argparse

import numpy as np
import SimpleITK as sitk


# ======================================================================
# ARGUMENTS
# ======================================================================

parser = argparse.ArgumentParser(
    description=(
        "Perform N4 bias-field correction on the current "
        "COBRE 5-echo sMRI dataset."
    )
)

parser.add_argument(
    "--input",
    type=str,
    default=None,
    help="Input directory containing reoriented NIfTI files.",
)

parser.add_argument(
    "--output",
    type=str,
    default=None,
    help="Output directory for N4-corrected NIfTI files.",
)

parser.add_argument(
    "--manifest",
    type=str,
    default=None,
    help="Path to the MPRAGE selection manifest.",
)

args = parser.parse_args()


# ======================================================================
# PATHS
# ======================================================================

INPUT_DIR = os.path.abspath(
    args.input
    if args.input is not None
    else os.path.join(
        "processed_data",
        "smri",
        "reoriented",
    )
)

OUTPUT_DIR = os.path.abspath(
    args.output
    if args.output is not None
    else os.path.join(
        "processed_data",
        "smri",
        "n4",
    )
)

MANIFEST_PATH = os.path.abspath(
    args.manifest
    if args.manifest is not None
    else os.path.join(
        "processed_data",
        "smri",
        "mprage_selection",
        "mprage_selection_manifest.csv",
    )
)


# ======================================================================
# CONSTANTS
# ======================================================================

EXPECTED_ECHOES = (
    1,
    2,
    3,
    4,
    5,
)

EXPECTED_SHAPE = (
    192,
    256,
    256,
)

EXPECTED_VOXEL_SIZE = (
    1.0,
    1.0,
    1.0,
)


# ======================================================================
# HEADER
# ======================================================================

print("=" * 80)
print("COBRE sMRI 5-ECHO N4 BIAS FIELD CORRECTION")
print("=" * 80)

print("\nInput directory:")
print(INPUT_DIR)

print("\nOutput directory:")
print(OUTPUT_DIR)

print("\nSelection manifest:")
print(MANIFEST_PATH)


# ======================================================================
# DIRECTORY CHECKS
# ======================================================================

if not os.path.isdir(INPUT_DIR):

    raise FileNotFoundError(
        f"\nInput directory not found:\n{INPUT_DIR}\n\n"
        "Run batch_reorient_smri.py first."
    )

if not os.path.isfile(MANIFEST_PATH):

    raise FileNotFoundError(
        f"\nSelection manifest not found:\n{MANIFEST_PATH}\n\n"
        "Run check_mprage_sessions.py first."
    )

os.makedirs(
    OUTPUT_DIR,
    exist_ok=True,
)


# ======================================================================
# LOAD SELECTED SUBJECTS
# ======================================================================

selected_subjects = []

with open(
    MANIFEST_PATH,
    "r",
    newline="",
    encoding="utf-8",
) as f:

    reader = csv.DictReader(f)

    if not reader.fieldnames:

        raise RuntimeError(
            "Selection manifest contains no columns."
        )

    required_columns = {
        "subject",
        "selection_status",
    }

    missing = (
        required_columns
        - set(reader.fieldnames)
    )

    if missing:

        raise RuntimeError(
            "Selection manifest is missing columns: "
            + ", ".join(sorted(missing))
        )

    for row in reader:

        status = (
            row.get(
                "selection_status",
                "",
            )
            .strip()
            .upper()
        )

        if status == "SELECTED":

            subject = (
                row.get(
                    "subject",
                    "",
                )
                .strip()
            )

            if subject:

                selected_subjects.append(
                    subject
                )


selected_subjects = sorted(
    set(selected_subjects)
)


if not selected_subjects:

    raise RuntimeError(
        "No SELECTED subjects found in the manifest."
    )


print(
    "\nSelected subjects:",
    len(selected_subjects),
)


# ======================================================================
# VERIFY COMPLETE REORIENTED INPUT SET
# ======================================================================

print("\n" + "=" * 80)
print("VERIFYING REORIENTED INPUTS")
print("=" * 80)


missing_inputs = []

for subject in selected_subjects:

    for echo in EXPECTED_ECHOES:

        path = os.path.join(
            INPUT_DIR,
            f"{subject}_echo{echo}_reoriented.nii.gz",
        )

        if not os.path.isfile(path):

            missing_inputs.append(
                (
                    subject,
                    echo,
                )
            )


if missing_inputs:

    print(
        "\nERROR: Missing reoriented echo files:"
    )

    for subject, echo in missing_inputs:

        print(
            f"  {subject} - echo{echo}"
        )

    raise RuntimeError(
        "\nN4 processing stopped because the "
        "reoriented input set is incomplete."
    )


expected_input_count = (
    len(selected_subjects)
    * 5
)

print(
    f"Complete input set verified: "
    f"{expected_input_count} echo volumes."
)


# ======================================================================
# NIFTI VERIFICATION FUNCTION
# ======================================================================

def verify_nifti(
    path,
    expected_shape=None,
    require_ras=False,
):

    try:

        image = sitk.ReadImage(
            path
        )

        size = image.GetSize()

        spacing = image.GetSpacing()

        array = sitk.GetArrayViewFromImage(
            image
        )

        if expected_shape is not None:

            # SimpleITK size is X,Y,Z.
            # Expected shape is Z,Y,X.
            expected_size = (
                expected_shape[2],
                expected_shape[1],
                expected_shape[0],
            )

            if size != expected_size:

                return (
                    False,
                    f"Unexpected size {size}",
                )

        if not np.allclose(
            spacing,
            EXPECTED_VOXEL_SIZE,
            atol=0.01,
        ):

            return (
                False,
                f"Unexpected spacing {spacing}",
            )

        if not np.all(
            np.isfinite(array)
        ):

            return (
                False,
                "NaN/Inf values",
            )

        if array.size == 0:

            return (
                False,
                "Empty image",
            )

        if require_ras:

            # SimpleITK uses LPS internally. For this step we verify
            # the input geometry through the NIfTI using nibabel.
            import nibabel as nib

            nii = nib.load(
                path
            )

            orientation = nib.aff2axcodes(
                nii.affine
            )

            if orientation != (
                "R",
                "A",
                "S",
            ):

                return (
                    False,
                    f"Orientation is {orientation}",
                )

        return (
            True,
            "PASS",
        )

    except Exception as e:

        return (
            False,
            str(e),
        )


# ======================================================================
# COUNTERS
# ======================================================================

processed = 0
skipped = 0
failed = 0

successful_subjects = []
failed_subjects = []


# ======================================================================
# PROCESS
# ======================================================================

for subject in selected_subjects:

    print("\n" + "-" * 80)
    print("SUBJECT:", subject)
    print("-" * 80)

    subject_success = True

    for echo in EXPECTED_ECHOES:

        input_path = os.path.join(
            INPUT_DIR,
            f"{subject}_echo{echo}_reoriented.nii.gz",
        )

        output_path = os.path.join(
            OUTPUT_DIR,
            f"{subject}_echo{echo}_n4.nii.gz",
        )

        print(
            f"\nEcho {echo}"
        )

        # ==============================================================
        # EXISTING OUTPUT
        # ==============================================================

        if os.path.isfile(
            output_path
        ):

            valid, reason = verify_nifti(
                output_path,
                EXPECTED_SHAPE,
                require_ras=True,
            )

            if valid:

                print(
                    "  Existing N4 output verified: PASS"
                )

                skipped += 1

                continue

            print(
                "  Existing output invalid:",
                reason,
            )

            print(
                "  Regenerating."
            )

            try:

                os.remove(
                    output_path
                )

            except Exception as e:

                print(
                    "  ERROR removing invalid output:",
                    e,
                )

                subject_success = False

                break

        # ==============================================================
        # VERIFY INPUT
        # ==============================================================

        valid, reason = verify_nifti(
            input_path,
            EXPECTED_SHAPE,
            require_ras=True,
        )

        if not valid:

            print(
                "  Input verification FAILED:",
                reason,
            )

            subject_success = False

            break

        # ==============================================================
        # LOAD IMAGE
        # ==============================================================

        try:

            image = sitk.ReadImage(
                input_path
            )

            print(
                "  Input size:",
                image.GetSize(),
            )

            print(
                "  Input spacing:",
                image.GetSpacing(),
            )

            # ==========================================================
            # FLOAT32
            # ==========================================================

            image = sitk.Cast(
                image,
                sitk.sitkFloat32,
            )

            # ==========================================================
            # OTSU MASK
            # ==========================================================

            mask = sitk.OtsuThreshold(
                image,
                0,
                1,
                200,
            )

            mask = sitk.BinaryMorphologicalClosing(
                mask,
                [2, 2, 2],
            )

            # ==========================================================
            # N4
            # ==========================================================

            corrector = (
                sitk.N4BiasFieldCorrectionImageFilter()
            )

            corrector.SetMaximumNumberOfIterations(
                [30, 20, 10]
            )

            corrector.SetNumberOfControlPoints(
                [4, 4, 4]
            )

            print(
                "  Running N4 bias correction..."
            )

            corrected = corrector.Execute(
                image,
                mask,
            )

            # ==========================================================
            # OUTPUT METADATA
            # ==========================================================

            corrected = sitk.Cast(
                corrected,
                sitk.sitkFloat32,
            )

            # Preserve input spatial metadata.
            corrected.CopyInformation(
                image
            )

            # ==========================================================
            # SAVE
            # ==========================================================

            sitk.WriteImage(
                corrected,
                output_path,
                True,
            )

            # ==========================================================
            # VERIFY OUTPUT
            # ==============================================================

            valid, reason = verify_nifti(
                output_path,
                EXPECTED_SHAPE,
                require_ras=True,
            )

            if not valid:

                print(
                    "  Output verification FAILED:",
                    reason,
                )

                try:

                    os.remove(
                        output_path
                    )

                except Exception:
                    pass

                subject_success = False

                break

            print(
                "  N4 output verified: PASS"
            )

            processed += 1

        except Exception as e:

            print(
                "  FAILED:",
                e,
            )

            subject_success = False

            break

    # ==================================================================
    # SUBJECT STATUS
    # ==================================================================

    if subject_success:

        successful_subjects.append(
            subject
        )

        print(
            "\nSUBJECT STATUS: PASS"
        )

    else:

        failed_subjects.append(
            subject
        )

        print(
            "\nSUBJECT STATUS: FAILED"
        )

        failed += 1


# ======================================================================
# FINAL OUTPUT COUNT
# ======================================================================

present_outputs = 0

for subject in selected_subjects:

    for echo in EXPECTED_ECHOES:

        path = os.path.join(
            OUTPUT_DIR,
            f"{subject}_echo{echo}_n4.nii.gz",
        )

        if os.path.isfile(path):

            valid, _ = verify_nifti(
                path,
                EXPECTED_SHAPE,
                require_ras=True,
            )

            if valid:

                present_outputs += 1


expected_outputs = (
    len(selected_subjects)
    * 5
)


# ======================================================================
# SUMMARY
# ======================================================================

print("\n" + "=" * 80)
print("N4 CORRECTION SUMMARY")
print("=" * 80)

print(
    "Selected subjects       :",
    len(selected_subjects),
)

print(
    "Expected echo volumes   :",
    expected_outputs,
)

print(
    "Newly processed         :",
    processed,
)

print(
    "Existing valid skipped  :",
    skipped,
)

print(
    "Valid outputs present   :",
    present_outputs,
)

print(
    "Failed subjects         :",
    len(failed_subjects),
)


if failed_subjects:

    print(
        "\nFailed subjects:"
    )

    for subject in failed_subjects:

        print(
            "  ",
            subject,
        )


# ======================================================================
# FINAL STATUS
# ======================================================================

print("\n" + "=" * 80)

if (
    not failed_subjects
    and present_outputs == expected_outputs
):

    print(
        "STATUS: N4 COMPLETED SUCCESSFULLY"
    )

elif failed_subjects:

    print(
        "STATUS: N4 COMPLETED WITH FAILURES"
    )

else:

    print(
        "STATUS: N4 OUTPUT COUNT REQUIRES REVIEW"
    )

print("=" * 80)