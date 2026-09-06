# # # import os
# # # import glob
# # # import nibabel as nib
# # # from nibabel.orientations import (
# # #     io_orientation,
# # #     axcodes2ornt,
# # #     ornt_transform,
# # #     apply_orientation,
# # #     inv_ornt_aff
# # # )

# # # INPUT_DIR = r"processed_data\smri\dicom_nifti"
# # # OUTPUT_DIR = r"processed_data\smri\reoriented"

# # # os.makedirs(OUTPUT_DIR, exist_ok=True)

# # # print("=" * 70)
# # # print("COBRE sMRI BATCH REORIENTATION")
# # # print("=" * 70)

# # # files = sorted(
# # #     glob.glob(os.path.join(INPUT_DIR, "*.nii.gz"))
# # # )

# # # print("Input NIfTI files:", len(files))

# # # successful = []
# # # failed = []

# # # for input_path in files:

# # #     filename = os.path.basename(input_path)
# # #     subject = filename.replace("_mprage.nii.gz", "")

# # #     print("\n" + "-" * 70)
# # #     print("Subject:", subject)

# # #     try:
# # #         img = nib.load(input_path)

# # #         print("Original shape:", img.shape)
# # #         print("Original orientation:",
# # #               nib.aff2axcodes(img.affine))

# # #         # Target orientation: RAS
# # #         current_ornt = io_orientation(img.affine)
# # #         target_ornt = axcodes2ornt(("R", "A", "S"))

# # #         transform = ornt_transform(
# # #             current_ornt,
# # #             target_ornt
# # #         )

# # #         data = img.get_fdata()
# # #         reoriented_data = apply_orientation(
# # #             data,
# # #             transform
# # #         )

# # #         new_affine = img.affine @ inv_ornt_aff(
# # #             transform,
# # #             img.shape
# # #         )

# # #         output_img = nib.Nifti1Image(
# # #             reoriented_data.astype("float32"),
# # #             new_affine,
# # #             img.header
# # #         )

# # #         output_path = os.path.join(
# # #             OUTPUT_DIR,
# # #             f"{subject}_reoriented.nii.gz"
# # #         )

# # #         nib.save(output_img, output_path)

# # #         # Verify
# # #         check = nib.load(output_path)

# # #         print("New shape:", check.shape)
# # #         print("New orientation:",
# # #               nib.aff2axcodes(check.affine))
# # #         print("Saved:", output_path)

# # #         successful.append(subject)

# # #     except Exception as e:

# # #         print("ERROR:", e)
# # #         failed.append(subject)


# # # print("\n" + "=" * 70)
# # # print("REORIENTATION SUMMARY")
# # # print("=" * 70)

# # # print("Total subjects :", len(files))
# # # print("Successful     :", len(successful))
# # # print("Failed         :", len(failed))

# # # if failed:
# # #     print("\nFailed subjects:")
# # #     for subject in failed:
# # #         print(" ", subject)

# # # print("\n" + "=" * 70)
# # # print("BATCH REORIENTATION COMPLETED")
# # # print("=" * 70)


# # # src\batch_reorient_smri.py
# # import os
# # import glob
# # import nibabel as nib

# # from nibabel.orientations import (
# #     io_orientation,
# #     axcodes2ornt,
# #     ornt_transform,
# #     apply_orientation,
# #     inv_ornt_aff
# # )

# # # ================================================================
# # # COBRE sMRI BATCH REORIENTATION
# # # ================================================================

# # INPUT_DIR = r"processed_data\smri\dicom_nifti"
# # OUTPUT_DIR = r"processed_data\smri\reoriented"

# # os.makedirs(OUTPUT_DIR, exist_ok=True)

# # print("=" * 70)
# # print("COBRE sMRI BATCH REORIENTATION")
# # print("=" * 70)

# # # ------------------------------------------------
# # # Find current MPRAGE NIfTI files
# # # ------------------------------------------------

# # files = sorted(
# #     glob.glob(
# #         os.path.join(
# #             INPUT_DIR,
# #             "A*_mprage.nii.gz"
# #         )
# #     )
# # )

# # print("MPRAGE NIfTI files found:", len(files))

# # # ------------------------------------------------
# # # IMPORTANT:
# # # We only process files that do NOT already have
# # # a reoriented output.
# # #
# # # Existing ScanData001 outputs remain untouched.
# # # ------------------------------------------------

# # to_process = []

# # for input_path in files:

# #     filename = os.path.basename(input_path)

# #     subject = filename.replace(
# #         "_mprage.nii.gz",
# #         ""
# #     )

# #     output_path = os.path.join(
# #         OUTPUT_DIR,
# #         f"{subject}_reoriented.nii.gz"
# #     )

# #     if os.path.exists(output_path):

# #         print(
# #             "Already reoriented - skipping:",
# #             subject
# #         )

# #     else:

# #         to_process.append(
# #             (subject, input_path, output_path)
# #         )


# # print("\nNew subjects to process:", len(to_process))

# # if to_process:

# #     for subject, _, _ in to_process:
# #         print("  ", subject)

# # successful = []
# # failed = []

# # # ================================================================
# # # PROCESS
# # # ================================================================

# # for subject, input_path, output_path in to_process:

# #     print("\n" + "-" * 70)
# #     print("Subject:", subject)

# #     try:

# #         # ------------------------------------------------
# #         # Load image
# #         # ------------------------------------------------

# #         img = nib.load(input_path)

# #         print(
# #             "Original shape:",
# #             img.shape
# #         )

# #         original_orientation = nib.aff2axcodes(
# #             img.affine
# #         )

# #         print(
# #             "Original orientation:",
# #             original_orientation
# #         )

# #         # ------------------------------------------------
# #         # Target orientation = RAS
# #         # ------------------------------------------------

# #         current_ornt = io_orientation(
# #             img.affine
# #         )

# #         target_ornt = axcodes2ornt(
# #             ("R", "A", "S")
# #         )

# #         transform = ornt_transform(
# #             current_ornt,
# #             target_ornt
# #         )

# #         # ------------------------------------------------
# #         # Reorient image
# #         # ------------------------------------------------

# #         data = img.get_fdata()

# #         reoriented_data = apply_orientation(
# #             data,
# #             transform
# #         )

# #         new_affine = (
# #             img.affine
# #             @ inv_ornt_aff(
# #                 transform,
# #                 img.shape
# #             )
# #         )

# #         output_img = nib.Nifti1Image(
# #             reoriented_data.astype("float32"),
# #             new_affine,
# #             img.header
# #         )

# #         # ------------------------------------------------
# #         # Save
# #         # ------------------------------------------------

# #         nib.save(
# #             output_img,
# #             output_path
# #         )

# #         # ------------------------------------------------
# #         # Verify
# #         # ------------------------------------------------

# #         check = nib.load(
# #             output_path
# #         )

# #         new_orientation = nib.aff2axcodes(
# #             check.affine
# #         )

# #         print(
# #             "New shape:",
# #             check.shape
# #         )

# #         print(
# #             "New orientation:",
# #             new_orientation
# #         )

# #         if new_orientation != ("R", "A", "S"):

# #             raise RuntimeError(
# #                 "Reorientation verification failed: "
# #                 f"expected RAS, got {new_orientation}"
# #             )

# #         print(
# #             "Saved:",
# #             output_path
# #         )

# #         successful.append(subject)

# #     except Exception as e:

# #         print(
# #             "ERROR:",
# #             e
# #         )

# #         failed.append(subject)


# # # ================================================================
# # # SUMMARY
# # # ================================================================

# # print("\n" + "=" * 70)
# # print("REORIENTATION SUMMARY")
# # print("=" * 70)

# # print(
# #     "MPRAGE NIfTIs found :",
# #     len(files)
# # )

# # print(
# #     "Already completed   :",
# #     len(files) - len(to_process)
# # )

# # print(
# #     "Processed now       :",
# #     len(successful)
# # )

# # print(
# #     "Failed              :",
# #     len(failed)
# # )

# # if successful:

# #     print("\nSuccessfully reoriented:")

# #     for subject in successful:
# #         print("  ", subject)

# # if failed:

# #     print("\nFailed subjects:")

# #     for subject in failed:
# #         print("  ", subject)

# # print("\n" + "=" * 70)
# # print("BATCH REORIENTATION COMPLETED")
# # print("=" * 70)


# # src\batch_reorient_smri.py

# """
# ======================================================================
# COBRE sMRI 5-ECHO BATCH REORIENTATION
# ======================================================================

# Purpose
# -------
# Reorient the five NIfTI MPRAGE echo volumes selected and converted by
# the preceding pipeline into canonical RAS orientation.

# Pipeline position
# -----------------
#     check_mprage_sessions.py
#               |
#               v
#     convert_mprage_5e.py
#               |
#               v
#     THIS SCRIPT
#               |
#               v
#     N4 bias correction

# Input
# -----
#     processed_data\smri\mprage_5e

# Expected input naming
# ---------------------
#     Axxxxxxx_echo1.nii.gz
#     Axxxxxxx_echo2.nii.gz
#     Axxxxxxx_echo3.nii.gz
#     Axxxxxxx_echo4.nii.gz
#     Axxxxxxx_echo5.nii.gz

# Output
# ------
#     processed_data\smri\reoriented

# Output naming
# -------------
#     Axxxxxxx_echo1_reoriented.nii.gz
#     Axxxxxxx_echo2_reoriented.nii.gz
#     Axxxxxxx_echo3_reoriented.nii.gz
#     Axxxxxxx_echo4_reoriented.nii.gz
#     Axxxxxxx_echo5_reoriented.nii.gz

# Important
# ---------
# - Generic: no hardcoded subject IDs.
# - Generic: no hardcoded ZIP name.
# - Generic: no hardcoded session.
# - Generic: no hardcoded series number.
# - Uses the MPRAGE selection manifest to define the current subjects.
# - Processes all five echoes.
# - Target orientation is canonical RAS.
# - Existing valid outputs are preserved.
# - Original NIfTI inputs are never modified.
# - Legacy/unrelated files are ignored.
# - No N4, BET, masking, normalization or registration is performed.

# Usage
# -----
#     python src\batch_reorient_smri.py

# Optional:
#     python src\batch_reorient_smri.py --input "path\to\input"
#     python src\batch_reorient_smri.py --output "path\to\output"
#     python src\batch_reorient_smri.py --manifest "path\to\manifest.csv"

# ======================================================================
# """

# import os
# import csv
# import glob
# import argparse

# import numpy as np
# import nibabel as nib

# from nibabel.orientations import (
#     io_orientation,
#     axcodes2ornt,
#     ornt_transform,
#     apply_orientation,
#     inv_ornt_aff,
# )


# # ======================================================================
# # COMMAND-LINE ARGUMENTS
# # ======================================================================

# parser = argparse.ArgumentParser(
#     description=(
#         "Reorient current COBRE 5-echo MPRAGE NIfTI volumes "
#         "to canonical RAS orientation."
#     )
# )

# parser.add_argument(
#     "--input",
#     type=str,
#     default=None,
#     help=(
#         "Input directory containing converted 5-echo MPRAGE NIfTIs."
#     ),
# )

# parser.add_argument(
#     "--output",
#     type=str,
#     default=None,
#     help=(
#         "Output directory for reoriented NIfTIs."
#     ),
# )

# parser.add_argument(
#     "--manifest",
#     type=str,
#     default=None,
#     help=(
#         "Path to mprage_selection_manifest.csv."
#     ),
# )

# args = parser.parse_args()


# # ======================================================================
# # PATHS
# # ======================================================================

# if args.input is not None:

#     INPUT_DIR = os.path.abspath(
#         args.input
#     )

# else:

#     INPUT_DIR = os.path.abspath(
#         os.path.join(
#             "processed_data",
#             "smri",
#             "mprage_5e",
#         )
#     )


# if args.output is not None:

#     OUTPUT_DIR = os.path.abspath(
#         args.output
#     )

# else:

#     OUTPUT_DIR = os.path.abspath(
#         os.path.join(
#             "processed_data",
#             "smri",
#             "reoriented",
#         )
#     )


# if args.manifest is not None:

#     MANIFEST_PATH = os.path.abspath(
#         args.manifest
#     )

# else:

#     MANIFEST_PATH = os.path.abspath(
#         os.path.join(
#             "processed_data",
#             "smri",
#             "mprage_selection",
#             "mprage_selection_manifest.csv",
#         )
#     )


# # ======================================================================
# # HEADER
# # ======================================================================

# print("=" * 80)
# print("COBRE sMRI 5-ECHO BATCH REORIENTATION")
# print("=" * 80)

# print("\nInput directory:")
# print(INPUT_DIR)

# print("\nOutput directory:")
# print(OUTPUT_DIR)

# print("\nSelection manifest:")
# print(MANIFEST_PATH)

# print("\nTarget orientation: RAS")


# # ======================================================================
# # VERIFY INPUT
# # ======================================================================

# if not os.path.isdir(INPUT_DIR):

#     raise FileNotFoundError(
#         "\nInput directory not found:\n"
#         f"{INPUT_DIR}\n\n"
#         "Run convert_mprage_5e.py first."
#     )


# # ======================================================================
# # LOAD CURRENT SUBJECTS FROM MANIFEST
# # ======================================================================

# if not os.path.isfile(MANIFEST_PATH):

#     raise FileNotFoundError(
#         "\nSelection manifest not found:\n"
#         f"{MANIFEST_PATH}\n\n"
#         "Run check_mprage_sessions.py first."
#     )


# selected_subjects = []

# with open(
#     MANIFEST_PATH,
#     "r",
#     newline="",
#     encoding="utf-8",
# ) as csv_file:

#     reader = csv.DictReader(
#         csv_file
#     )

#     if not reader.fieldnames:

#         raise RuntimeError(
#             "Selection manifest contains no columns."
#         )

#     required_columns = {
#         "subject",
#         "selection_status",
#     }

#     missing_columns = (
#         required_columns
#         - set(reader.fieldnames)
#     )

#     if missing_columns:

#         raise RuntimeError(
#             "\nSelection manifest is missing columns:\n"
#             + ", ".join(
#                 sorted(missing_columns)
#             )
#         )

#     for row in reader:

#         if (
#             row.get(
#                 "selection_status",
#                 "",
#             )
#             .strip()
#             .upper()
#             == "SELECTED"
#         ):

#             subject = (
#                 row.get(
#                     "subject",
#                     "",
#                 )
#                 .strip()
#             )

#             if subject:

#                 selected_subjects.append(
#                     subject
#                 )


# selected_subjects = sorted(
#     set(selected_subjects)
# )


# if not selected_subjects:

#     raise RuntimeError(
#         "\nNo SELECTED subjects found in the MPRAGE manifest."
#     )


# print(
#     "\nCurrent subjects from manifest:",
#     len(selected_subjects),
# )


# # ======================================================================
# # CREATE OUTPUT DIRECTORY
# # ======================================================================

# os.makedirs(
#     OUTPUT_DIR,
#     exist_ok=True,
# )


# # ======================================================================
# # EXPECTED ECHOES
# # ======================================================================

# EXPECTED_ECHOES = (
#     1,
#     2,
#     3,
#     4,
#     5,
# )


# # ======================================================================
# # EXPECTED ORIGINAL GEOMETRY
# # ======================================================================

# EXPECTED_INPUT_SHAPE = (
#     256,
#     256,
#     192,
# )

# EXPECTED_INPUT_VOXEL_SIZE = (
#     1.0,
#     1.0,
#     1.0,
# )


# # ======================================================================
# # HELPER: VERIFY NIFTI
# # ======================================================================

# def verify_nifti(
#     path,
#     expected_shape=None,
# ):
#     """
#     Verify that a NIfTI can be loaded and contains finite data.
#     """

#     try:

#         img = nib.load(
#             path
#         )

#         data = img.get_fdata(
#             dtype=np.float32
#         )

#         if not np.all(
#             np.isfinite(data)
#         ):

#             return False, "NaN/Inf data"

#         if not np.all(
#             np.isfinite(img.affine)
#         ):

#             return False, "NaN/Inf affine"

#         if expected_shape is not None:

#             if img.shape != expected_shape:

#                 return (
#                     False,
#                     f"Unexpected shape {img.shape}",
#                 )

#         voxel_size = (
#             img.header
#             .get_zooms()[:3]
#         )

#         if not np.all(
#             np.isfinite(voxel_size)
#         ):

#             return False, "Invalid voxel size"

#         return True, "PASS"

#     except Exception as e:

#         return False, str(e)


# # ======================================================================
# # PROCESSING COUNTERS
# # ======================================================================

# successful_subjects = []
# skipped_subjects = []
# failed_subjects = []

# processed_files = 0
# skipped_files = 0


# # ======================================================================
# # PROCESS SUBJECTS
# # ======================================================================

# print("\n" + "=" * 80)
# print("PROCESSING SELECTED SUBJECTS")
# print("=" * 80)


# for subject in selected_subjects:

#     print("\n" + "-" * 80)
#     print("SUBJECT:", subject)
#     print("-" * 80)

#     subject_success = True

#     subject_outputs = []

#     # ------------------------------------------------------------------
#     # Process all five echoes
#     # ------------------------------------------------------------------

#     for echo in EXPECTED_ECHOES:

#         input_path = os.path.join(
#             INPUT_DIR,
#             f"{subject}_echo{echo}.nii.gz",
#         )

#         output_path = os.path.join(
#             OUTPUT_DIR,
#             f"{subject}_echo{echo}_reoriented.nii.gz",
#         )

#         print(
#             f"\nEcho {echo}"
#         )

#         print(
#             "  Input :",
#             input_path,
#         )

#         print(
#             "  Output:",
#             output_path,
#         )

#         # ==============================================================
#         # INPUT CHECK
#         # ==============================================================

#         if not os.path.isfile(
#             input_path
#         ):

#             print(
#                 "  ERROR: Input NIfTI not found."
#             )

#             subject_success = False

#             break

#         # ==============================================================
#         # EXISTING OUTPUT CHECK
#         # ==============================================================

#         if os.path.isfile(
#             output_path
#         ):

#             valid, reason = verify_nifti(
#                 output_path
#             )

#             if valid:

#                 try:

#                     existing = nib.load(
#                         output_path
#                     )

#                     existing_orientation = (
#                         nib.aff2axcodes(
#                             existing.affine
#                         )
#                     )

#                     if (
#                         existing_orientation
#                         == ("R", "A", "S")
#                     ):

#                         print(
#                             "  Existing output verified: PASS"
#                         )

#                         skipped_files += 1

#                         subject_outputs.append(
#                             output_path
#                         )

#                         continue

#                 except Exception:

#                     pass

#             print(
#                 "  Existing output is invalid "
#                 "or not RAS."
#             )

#             print(
#                 "  It will be regenerated."
#             )

#             try:

#                 os.remove(
#                     output_path
#                 )

#             except Exception as e:

#                 print(
#                     "  ERROR removing invalid output:",
#                     e,
#                 )

#                 subject_success = False

#                 break

#         # ==============================================================
#         # LOAD INPUT
#         # ==============================================================

#         try:

#             img = nib.load(
#                 input_path
#             )

#         except Exception as e:

#             print(
#                 "  ERROR loading input:",
#                 e,
#             )

#             subject_success = False

#             break

#         # ==============================================================
#         # INPUT VALIDATION
#         # ==============================================================

#         print(
#             "  Input shape:",
#             img.shape,
#         )

#         print(
#             "  Input orientation:",
#             nib.aff2axcodes(
#                 img.affine
#             ),
#         )

#         print(
#             "  Input voxel size:",
#             img.header.get_zooms()[:3],
#         )

#         input_valid, reason = verify_nifti(
#             input_path,
#             EXPECTED_INPUT_SHAPE,
#         )

#         if not input_valid:

#             print(
#                 "  ERROR: Input verification failed:",
#                 reason,
#             )

#             subject_success = False

#             break

#         input_voxel_size = (
#             img.header
#             .get_zooms()[:3]
#         )

#         if not np.allclose(
#             input_voxel_size,
#             EXPECTED_INPUT_VOXEL_SIZE,
#             atol=0.01,
#         ):

#             print(
#                 "  ERROR: Input voxel size is not 1 mm."
#             )

#             subject_success = False

#             break

#         # ==============================================================
#         # CURRENT ORIENTATION
#         # ==============================================================

#         current_ornt = io_orientation(
#             img.affine
#         )

#         target_ornt = axcodes2ornt(
#             ("R", "A", "S")
#         )

#         transform = ornt_transform(
#             current_ornt,
#             target_ornt,
#         )

#         # ==============================================================
#         # REORIENT
#         # ==============================================================

#         try:

#             data = img.get_fdata(
#                 dtype=np.float32
#             )

#             reoriented_data = (
#                 apply_orientation(
#                     data,
#                     transform,
#                 )
#             )

#             new_affine = (
#                 img.affine
#                 @
#                 inv_ornt_aff(
#                     transform,
#                     img.shape,
#                 )
#             )

#         except Exception as e:

#             print(
#                 "  ERROR during reorientation:",
#                 e,
#             )

#             subject_success = False

#             break

#         # ==============================================================
#         # CREATE OUTPUT
#         # ==============================================================

#         output_img = nib.Nifti1Image(
#             reoriented_data.astype(
#                 np.float32
#             ),
#             new_affine,
#         )

#         # Preserve useful header information while allowing nibabel
#         # to update geometry-dependent fields correctly.

#         output_img.header.set_xyzt_units(
#             "mm"
#         )

#         output_img.header["descrip"] = (
#             f"COBRE sMRI MPRAGE "
#             f"Subject={subject} "
#             f"Echo={echo} "
#             f"Canonical=RAS"
#         )

#         # ==============================================================
#         # SAVE
#         # ==============================================================

#         try:

#             nib.save(
#                 output_img,
#                 output_path,
#             )

#         except Exception as e:

#             print(
#                 "  ERROR saving output:",
#                 e,
#             )

#             subject_success = False

#             break

#         # ==============================================================
#         # RELOAD + VERIFY
#         # ==============================================================

#         try:

#             check = nib.load(
#                 output_path
#             )

#             check_data = check.get_fdata(
#                 dtype=np.float32
#             )

#             new_orientation = (
#                 nib.aff2axcodes(
#                     check.affine
#                 )
#             )

#             new_shape = check.shape

#             new_voxel_size = (
#                 check.header
#                 .get_zooms()[:3]
#             )

#         except Exception as e:

#             print(
#                 "  ERROR verifying output:",
#                 e,
#             )

#             subject_success = False

#             break

#         print(
#             "  Output shape:",
#             new_shape,
#         )

#         print(
#             "  Output orientation:",
#             new_orientation,
#         )

#         print(
#             "  Output voxel size:",
#             new_voxel_size,
#         )

#         # ==============================================================
#         # OUTPUT CHECKS
#         # ==============================================================

#         if new_orientation != (
#             "R",
#             "A",
#             "S",
#         ):

#             print(
#                 "  ERROR: Output is not canonical RAS."
#             )

#             subject_success = False

#             break

#         if new_shape != img.shape:

#             print(
#                 "  ERROR: Shape changed unexpectedly."
#             )

#             subject_success = False

#             break

#         if not np.allclose(
#             new_voxel_size,
#             input_voxel_size,
#             atol=0.01,
#         ):

#             print(
#                 "  ERROR: Voxel size changed unexpectedly."
#             )

#             subject_success = False

#             break

#         if not np.all(
#             np.isfinite(check_data)
#         ):

#             print(
#                 "  ERROR: Output contains NaN/Inf."
#             )

#             subject_success = False

#             break

#         if not np.all(
#             np.isfinite(check.affine)
#         ):

#             print(
#                 "  ERROR: Output affine contains NaN/Inf."
#             )

#             subject_success = False

#             break

#         print(
#             "  STATUS: PASS"
#         )

#         subject_outputs.append(
#             output_path
#         )

#         processed_files += 1

#     # ==================================================================
#     # SUBJECT FAILURE
#     # ==================================================================

#     if not subject_success:

#         print(
#             "\nSUBJECT STATUS: FAILED"
#         )

#         # Remove outputs generated during an incomplete subject run.
#         for path in subject_outputs:

#             try:

#                 if os.path.exists(path):

#                     os.remove(
#                         path
#                     )

#                     print(
#                         "Removed incomplete output:",
#                         os.path.basename(path),
#                     )

#             except Exception as e:

#                 print(
#                     "WARNING: Could not remove:",
#                     path,
#                     e,
#                 )

#         failed_subjects.append(
#             subject
#         )

#         continue

#     # ==================================================================
#     # FINAL SUBJECT CHECK
#     # ==================================================================

#     if len(subject_outputs) != 5:

#         print(
#             "\nERROR: Subject does not have all five echoes."
#         )

#         failed_subjects.append(
#             subject
#         )

#         continue

#     all_valid = True

#     for path in subject_outputs:

#         valid, reason = verify_nifti(
#             path
#         )

#         if not valid:

#             print(
#                 "Final verification failed:",
#                 os.path.basename(path),
#                 reason,
#             )

#             all_valid = False

#             break

#         try:

#             check = nib.load(
#                 path
#             )

#             if nib.aff2axcodes(
#                 check.affine
#             ) != (
#                 "R",
#                 "A",
#                 "S",
#             ):

#                 all_valid = False

#                 break

#         except Exception:

#             all_valid = False

#             break

#     if not all_valid:

#         print(
#             "SUBJECT STATUS: FAILED FINAL VERIFICATION"
#         )

#         failed_subjects.append(
#             subject
#         )

#         continue

#     # ==================================================================
#     # SUCCESS
#     # ==================================================================

#     successful_subjects.append(
#         subject
#     )

#     print(
#         "\nSUBJECT STATUS: PASS"
#     )

#     print(
#         "All five echoes are present and RAS."
#     )


# # ======================================================================
# # FINAL OUTPUT INVENTORY
# # ======================================================================

# print("\n" + "=" * 80)
# print("REORIENTATION OUTPUT INVENTORY")
# print("=" * 80)


# current_output_files = []

# for subject in selected_subjects:

#     for echo in EXPECTED_ECHOES:

#         path = os.path.join(
#             OUTPUT_DIR,
#             f"{subject}_echo{echo}_reoriented.nii.gz",
#         )

#         if os.path.isfile(path):

#             current_output_files.append(
#                 path
#             )


# print(
#     "Current selected subjects:",
#     len(selected_subjects),
# )

# print(
#     "Expected echo volumes:",
#     len(selected_subjects) * 5,
# )

# print(
#     "Reoriented echo volumes present:",
#     len(current_output_files),
# )


# # ======================================================================
# # FINAL SUMMARY
# # ======================================================================

# print("\n" + "=" * 80)
# print("REORIENTATION SUMMARY")
# print("=" * 80)

# print(
#     "Selected subjects          :",
#     len(selected_subjects),
# )

# print(
#     "Subjects passed            :",
#     len(successful_subjects),
# )

# print(
#     "Subjects failed            :",
#     len(failed_subjects),
# )

# print(
#     "New echo files processed   :",
#     processed_files,
# )

# print(
#     "Existing echo files skipped:",
#     skipped_files,
# )


# if successful_subjects:

#     print(
#         "\nSuccessful subjects:"
#     )

#     for subject in successful_subjects:

#         print(
#             "  ",
#             subject,
#         )


# if failed_subjects:

#     print(
#         "\nFailed subjects:"
#     )

#     for subject in failed_subjects:

#         print(
#             "  ",
#             subject,
#         )


# # ======================================================================
# # FINAL STATUS
# # ======================================================================

# print("\n" + "=" * 80)

# if failed_subjects:

#     print(
#         "STATUS: REORIENTATION COMPLETED WITH FAILURES"
#     )

# else:

#     expected_files = (
#         len(selected_subjects)
#         * 5
#     )

#     if len(current_output_files) == expected_files:

#         print(
#             "STATUS: REORIENTATION COMPLETED SUCCESSFULLY"
#         )

#     else:

#         print(
#             "STATUS: OUTPUT COUNT REQUIRES REVIEW"
#         )

# print("=" * 80)

# print(
#     "\nOriginal converted NIfTIs were not modified."
# )

# print(
#     "Target orientation: canonical RAS."
# )

# print(
#     "\nReoriented files are located under:"
# )

# print(
#     OUTPUT_DIR
# )

# print(
#     "\nDo NOT run N4 until this reorientation step "
#     "has been verified."
# )

# print("=" * 80)



"""
======================================================================
COBRE sMRI BATCH REORIENTATION
======================================================================

Purpose
-------
Reorient the currently selected COBRE sMRI MPRAGE NIfTI volumes into
canonical RAS orientation.

Supports
--------
1. 5ECHO MPRAGE
   subject_echo1.nii.gz ... subject_echo5.nii.gz

2. RMS MPRAGE
   subject_rms.nii.gz

Pipeline position
-----------------
    check_mprage_sessions.py
              |
              v
    convert_mprage_5e.py
              |
              v
    THIS SCRIPT
              |
              v
    N4 bias correction

Important
---------
- Generic across all COBRE ZIP datasets.
- Uses mprage_selection_manifest.csv.
- Does not hardcode subject IDs.
- Does not hardcode ZIP names.
- Does not hardcode sessions.
- Does not hardcode series numbers.
- Supports both 5ECHO and RMS acquisitions.
- Processes exactly the acquisition selected in the manifest.
- Existing valid outputs are preserved.
- Invalid existing outputs are regenerated.
- Legacy/unrelated files are ignored.
- Original converted NIfTI files are never modified.
- Reorientation only changes image orientation/array ordering.
- It does NOT perform resampling to a new voxel size.
- Do NOT run N4 until this step passes verification.

======================================================================
"""

import os
import csv
import argparse

import numpy as np
import nibabel as nib

from nibabel.orientations import (
    io_orientation,
    axcodes2ornt,
    ornt_transform,
    apply_orientation,
    inv_ornt_aff,
)


# ======================================================================
# COMMAND-LINE ARGUMENTS
# ======================================================================

parser = argparse.ArgumentParser(
    description=(
        "Reorient current COBRE sMRI MPRAGE NIfTI volumes "
        "to canonical RAS orientation."
    )
)

parser.add_argument(
    "--input",
    type=str,
    default=None,
    help="Input directory containing converted MPRAGE NIfTIs.",
)

parser.add_argument(
    "--output",
    type=str,
    default=None,
    help="Output directory for reoriented NIfTIs.",
)

parser.add_argument(
    "--manifest",
    type=str,
    default=None,
    help="Path to mprage_selection_manifest.csv.",
)

args = parser.parse_args()


# ======================================================================
# PATHS
# ======================================================================

if args.input is not None:
    INPUT_DIR = os.path.abspath(args.input)
else:
    INPUT_DIR = os.path.abspath(
        os.path.join(
            "processed_data",
            "smri",
            "mprage_5e",
        )
    )


if args.output is not None:
    OUTPUT_DIR = os.path.abspath(args.output)
else:
    OUTPUT_DIR = os.path.abspath(
        os.path.join(
            "processed_data",
            "smri",
            "reoriented",
        )
    )


if args.manifest is not None:
    MANIFEST_PATH = os.path.abspath(args.manifest)
else:
    MANIFEST_PATH = os.path.abspath(
        os.path.join(
            "processed_data",
            "smri",
            "mprage_selection",
            "mprage_selection_manifest.csv",
        )
    )


# ======================================================================
# EXPECTED INPUT GEOMETRY
# ======================================================================

EXPECTED_INPUT_SHAPE = (
    256,
    256,
    192,
)

EXPECTED_INPUT_VOXEL_SIZE = (
    1.0,
    1.0,
    1.0,
)

EXPECTED_ECHOES = (
    1,
    2,
    3,
    4,
    5,
)

VALID_ACQUISITION_TYPES = {
    "5ECHO",
    "RMS",
}


# ======================================================================
# HEADER
# ======================================================================

print("=" * 80)
print("COBRE sMRI BATCH REORIENTATION")
print("=" * 80)

print("\nInput directory:")
print(INPUT_DIR)

print("\nOutput directory:")
print(OUTPUT_DIR)

print("\nSelection manifest:")
print(MANIFEST_PATH)

print("\nTarget orientation: canonical RAS")


# ======================================================================
# VERIFY DIRECTORIES / MANIFEST
# ======================================================================

if not os.path.isdir(INPUT_DIR):
    raise FileNotFoundError(
        "\nInput directory not found:\n"
        f"{INPUT_DIR}\n\n"
        "Run convert_mprage_5e.py first."
    )


if not os.path.isfile(MANIFEST_PATH):
    raise FileNotFoundError(
        "\nSelection manifest not found:\n"
        f"{MANIFEST_PATH}\n\n"
        "Run check_mprage_sessions.py first."
    )


os.makedirs(
    OUTPUT_DIR,
    exist_ok=True,
)


# ======================================================================
# LOAD SELECTED ACQUISITIONS FROM MANIFEST
# ======================================================================

selected_acquisitions = []

with open(
    MANIFEST_PATH,
    "r",
    newline="",
    encoding="utf-8",
) as csv_file:

    reader = csv.DictReader(csv_file)

    if not reader.fieldnames:
        raise RuntimeError(
            "Selection manifest contains no columns."
        )

    required_columns = {
        "subject",
        "selection_status",
        "acquisition_type",
    }

    missing_columns = (
        required_columns
        - set(reader.fieldnames)
    )

    if missing_columns:
        raise RuntimeError(
            "\nSelection manifest is missing required columns:\n"
            + ", ".join(sorted(missing_columns))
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

        if status != "SELECTED":
            continue

        subject = (
            row.get(
                "subject",
                "",
            )
            .strip()
        )

        acquisition_type = (
            row.get(
                "acquisition_type",
                "",
            )
            .strip()
            .upper()
        )

        if not subject:
            raise RuntimeError(
                "A SELECTED manifest row has an empty subject."
            )

        if acquisition_type not in VALID_ACQUISITION_TYPES:
            raise RuntimeError(
                f"Invalid acquisition_type for {subject}: "
                f"{acquisition_type!r}. "
                f"Expected one of {sorted(VALID_ACQUISITION_TYPES)}."
            )

        selected_acquisitions.append(
            (
                subject,
                acquisition_type,
            )
        )


# ======================================================================
# VALIDATE ONE SELECTION PER SUBJECT
# ======================================================================

subject_types = {}

for subject, acquisition_type in selected_acquisitions:

    if subject in subject_types:

        raise RuntimeError(
            "\nMultiple SELECTED acquisitions found for subject:\n"
            f"{subject}\n"
            f"Existing type: {subject_types[subject]}\n"
            f"New type: {acquisition_type}\n\n"
            "The manifest must contain exactly one selected "
            "acquisition per subject."
        )

    subject_types[subject] = acquisition_type


selected_acquisitions = sorted(
    selected_acquisitions,
    key=lambda x: x[0],
)


if not selected_acquisitions:
    raise RuntimeError(
        "\nNo SELECTED acquisitions found in the MPRAGE manifest."
    )


print(
    "\nCurrent selected acquisitions:",
    len(selected_acquisitions),
)


type_counts = {}

for _, acquisition_type in selected_acquisitions:
    type_counts[acquisition_type] = (
        type_counts.get(acquisition_type, 0) + 1
    )


print("\nAcquisition types:")

for acquisition_type in sorted(type_counts):
    print(
        f"  {acquisition_type}:",
        type_counts[acquisition_type],
    )


# ======================================================================
# HELPER: LOAD + VERIFY NIFTI
# ======================================================================

def load_and_verify_input(path):
    """
    Load an input NIfTI and verify:

    - readable
    - 3D
    - expected original dimensions
    - 1 mm voxel size
    - finite affine
    - finite voxel data
    - non-empty data
    """

    try:

        img = nib.load(path)

        if len(img.shape) != 3:
            return (
                None,
                False,
                f"Expected 3D image, got shape {img.shape}",
            )

        if img.shape != EXPECTED_INPUT_SHAPE:
            return (
                None,
                False,
                f"Expected input shape "
                f"{EXPECTED_INPUT_SHAPE}, got {img.shape}",
            )

        voxel_size = img.header.get_zooms()[:3]

        if not np.all(
            np.isfinite(voxel_size)
        ):
            return (
                None,
                False,
                "Invalid voxel size",
            )

        if not np.allclose(
            voxel_size,
            EXPECTED_INPUT_VOXEL_SIZE,
            atol=0.01,
        ):
            return (
                None,
                False,
                f"Expected 1 mm voxel size, got {voxel_size}",
            )

        if not np.all(
            np.isfinite(img.affine)
        ):
            return (
                None,
                False,
                "Input affine contains NaN/Inf",
            )

        data = img.get_fdata(
            dtype=np.float32
        )

        if not np.all(
            np.isfinite(data)
        ):
            return (
                None,
                False,
                "Input contains NaN/Inf",
            )

        if data.size == 0:
            return (
                None,
                False,
                "Input contains no voxels",
            )

        if not np.any(
            data != 0
        ):
            return (
                None,
                False,
                "Input contains only zeros",
            )

        return (
            img,
            True,
            "PASS",
        )

    except Exception as e:

        return (
            None,
            False,
            str(e),
        )


# ======================================================================
# HELPER: VERIFY RAS OUTPUT
# ======================================================================

def verify_ras_output(path):
    """
    Verify an existing/generated output.

    Important:
    Reorientation can change array shape because axes may be permuted.
    Therefore output shape is NOT required to equal the original shape.

    The output must:
    - be readable
    - be 3D
    - have canonical RAS orientation
    - retain 1 mm voxel spacing
    - contain finite data
    - contain non-zero voxels
    """

    try:

        img = nib.load(path)

        if len(img.shape) != 3:
            return (
                False,
                f"Output is not 3D: {img.shape}",
            )

        orientation = nib.aff2axcodes(
            img.affine
        )

        if orientation != (
            "R",
            "A",
            "S",
        ):
            return (
                False,
                f"Output orientation is {orientation}, "
                "expected ('R', 'A', 'S')",
            )

        voxel_size = img.header.get_zooms()[:3]

        if not np.allclose(
            voxel_size,
            EXPECTED_INPUT_VOXEL_SIZE,
            atol=0.01,
        ):
            return (
                False,
                f"Output voxel size is {voxel_size}, "
                "expected 1 mm",
            )

        if not np.all(
            np.isfinite(img.affine)
        ):
            return (
                False,
                "Output affine contains NaN/Inf",
            )

        data = img.get_fdata(
            dtype=np.float32
        )

        if not np.all(
            np.isfinite(data)
        ):
            return (
                False,
                "Output contains NaN/Inf",
            )

        if data.size == 0:
            return (
                False,
                "Output contains no voxels",
            )

        if not np.any(
            data != 0
        ):
            return (
                False,
                "Output contains only zeros",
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
# HELPER: REORIENT ONE NIFTI
# ======================================================================

def reorient_one(
    subject,
    input_path,
    output_path,
    label,
):
    """
    Reorient one NIfTI to canonical RAS.
    """

    print(
        f"\n{label}"
    )

    print(
        "  Input :",
        input_path,
    )

    print(
        "  Output:",
        output_path,
    )

    # ------------------------------------------------------------------
    # Existing output
    # ------------------------------------------------------------------

    if os.path.isfile(output_path):

        valid, reason = verify_ras_output(
            output_path
        )

        if valid:

            print(
                "  Existing output verified: PASS"
            )

            return (
                "SKIPPED",
                output_path,
            )

        print(
            "  Existing output invalid:",
            reason,
        )

        print(
            "  Regenerating output."
        )

        try:

            os.remove(
                output_path
            )

        except Exception as e:

            raise RuntimeError(
                "Could not remove invalid existing output: "
                f"{e}"
            )

    # ------------------------------------------------------------------
    # Input
    # ------------------------------------------------------------------

    img, valid, reason = load_and_verify_input(
        input_path
    )

    if not valid:

        raise RuntimeError(
            f"Input verification failed: {reason}"
        )

    print(
        "  Input shape:",
        img.shape,
    )

    print(
        "  Input orientation:",
        nib.aff2axcodes(img.affine),
    )

    print(
        "  Input voxel size:",
        img.header.get_zooms()[:3],
    )

    # ------------------------------------------------------------------
    # Determine orientation transform
    # ------------------------------------------------------------------

    current_ornt = io_orientation(
        img.affine
    )

    target_ornt = axcodes2ornt(
        ("R", "A", "S")
    )

    transform = ornt_transform(
        current_ornt,
        target_ornt,
    )

    # ------------------------------------------------------------------
    # Apply orientation
    # ------------------------------------------------------------------

    data = img.get_fdata(
        dtype=np.float32
    )

    reoriented_data = apply_orientation(
        data,
        transform,
    )

    new_affine = (
        img.affine
        @ inv_ornt_aff(
            transform,
            img.shape,
        )
    )

    # ------------------------------------------------------------------
    # Create output
    # ------------------------------------------------------------------

    output_img = nib.Nifti1Image(
        reoriented_data.astype(
            np.float32
        ),
        new_affine,
    )

    output_img.header.set_xyzt_units(
        "mm"
    )

    output_img.header["descrip"] = (
        f"COBRE sMRI "
        f"Subject={subject} "
        f"{label} "
        f"Canonical=RAS"
    )

    # ------------------------------------------------------------------
    # Save
    # ------------------------------------------------------------------

    try:

        nib.save(
            output_img,
            output_path,
        )

    except Exception as e:

        raise RuntimeError(
            f"Failed to save output: {e}"
        )

    # ------------------------------------------------------------------
    # Verify
    # ------------------------------------------------------------------

    valid, reason = verify_ras_output(
        output_path
    )

    if not valid:

        try:

            os.remove(
                output_path
            )

        except Exception:
            pass

        raise RuntimeError(
            f"Output verification failed: {reason}"
        )

    check = nib.load(
        output_path
    )

    print(
        "  Output shape:",
        check.shape,
    )

    print(
        "  Output orientation:",
        nib.aff2axcodes(
            check.affine
        ),
    )

    print(
        "  Output voxel size:",
        check.header.get_zooms()[:3],
    )

    print(
        "  STATUS: PASS"
    )

    return (
        "PROCESSED",
        output_path,
    )


# ======================================================================
# PROCESSING COUNTERS
# ======================================================================

processed_files = 0
skipped_files = 0

successful_subjects = []
failed_subjects = []


# ======================================================================
# PROCESS SELECTED ACQUISITIONS
# ======================================================================

print("\n" + "=" * 80)
print("PROCESSING SELECTED ACQUISITIONS")
print("=" * 80)


for subject, acquisition_type in selected_acquisitions:

    print("\n" + "-" * 80)
    print(
        "SUBJECT:",
        subject,
    )
    print(
        "ACQUISITION TYPE:",
        acquisition_type,
    )
    print("-" * 80)

    subject_outputs = []
    subject_success = True

    try:

        # ==============================================================
        # 5ECHO
        # ==============================================================

        if acquisition_type == "5ECHO":

            for echo in EXPECTED_ECHOES:

                input_path = os.path.join(
                    INPUT_DIR,
                    f"{subject}_echo{echo}.nii.gz",
                )

                output_path = os.path.join(
                    OUTPUT_DIR,
                    f"{subject}_echo{echo}_reoriented.nii.gz",
                )

                status, output = reorient_one(
                    subject=subject,
                    input_path=input_path,
                    output_path=output_path,
                    label=f"Echo {echo}",
                )

                subject_outputs.append(
                    output
                )

                if status == "PROCESSED":
                    processed_files += 1
                elif status == "SKIPPED":
                    skipped_files += 1

        # ==============================================================
        # RMS
        # ==============================================================

        elif acquisition_type == "RMS":

            input_path = os.path.join(
                INPUT_DIR,
                f"{subject}_rms.nii.gz",
            )

            output_path = os.path.join(
                OUTPUT_DIR,
                f"{subject}_rms_reoriented.nii.gz",
            )

            status, output = reorient_one(
                subject=subject,
                input_path=input_path,
                output_path=output_path,
                label="RMS",
            )

            subject_outputs.append(
                output
            )

            if status == "PROCESSED":
                processed_files += 1
            elif status == "SKIPPED":
                skipped_files += 1

        else:

            raise RuntimeError(
                f"Unsupported acquisition type: "
                f"{acquisition_type}"
            )

    except Exception as e:

        print(
            "\nERROR:",
            e,
        )

        subject_success = False

    # ==================================================================
    # HANDLE SUBJECT FAILURE
    # ==================================================================

    if not subject_success:

        print(
            "\nSUBJECT STATUS: FAILED"
        )

        # Remove outputs generated during this incomplete subject run.
        for path in subject_outputs:

            try:

                if os.path.isfile(path):

                    os.remove(
                        path
                    )

                    print(
                        "Removed incomplete output:",
                        os.path.basename(path),
                    )

            except Exception as cleanup_error:

                print(
                    "WARNING: Could not remove:",
                    path,
                    cleanup_error,
                )

        failed_subjects.append(
            subject
        )

        continue

    # ==================================================================
    # FINAL SUBJECT CHECK
    # ==================================================================

    expected_subject_files = (
        5
        if acquisition_type == "5ECHO"
        else 1
    )

    if len(subject_outputs) != expected_subject_files:

        print(
            "\nSUBJECT STATUS: FAILED"
        )

        print(
            "Expected files:",
            expected_subject_files,
        )

        print(
            "Obtained files:",
            len(subject_outputs),
        )

        failed_subjects.append(
            subject
        )

        continue

    all_valid = True

    for path in subject_outputs:

        valid, reason = verify_ras_output(
            path
        )

        if not valid:

            print(
                "Final verification failed:",
                os.path.basename(path),
                reason,
            )

            all_valid = False
            break

    if not all_valid:

        print(
            "\nSUBJECT STATUS: FAILED FINAL VERIFICATION"
        )

        failed_subjects.append(
            subject
        )

        continue

    # ==================================================================
    # SUCCESS
    # ==================================================================

    successful_subjects.append(
        subject
    )

    print(
        "\nSUBJECT STATUS: PASS"
    )

    if acquisition_type == "5ECHO":

        print(
            "All five echoes are present and canonical RAS."
        )

    else:

        print(
            "RMS structural volume is canonical RAS."
        )


# ======================================================================
# FINAL OUTPUT INVENTORY
# ======================================================================

print("\n" + "=" * 80)
print("REORIENTATION OUTPUT INVENTORY")
print("=" * 80)


expected_output_files = 0
current_output_files = 0

for subject, acquisition_type in selected_acquisitions:

    if acquisition_type == "5ECHO":

        expected_output_files += 5

        for echo in EXPECTED_ECHOES:

            path = os.path.join(
                OUTPUT_DIR,
                f"{subject}_echo{echo}_reoriented.nii.gz",
            )

            if os.path.isfile(path):

                valid, _ = verify_ras_output(
                    path
                )

                if valid:
                    current_output_files += 1

    elif acquisition_type == "RMS":

        expected_output_files += 1

        path = os.path.join(
            OUTPUT_DIR,
            f"{subject}_rms_reoriented.nii.gz",
        )

        if os.path.isfile(path):

            valid, _ = verify_ras_output(
                path
            )

            if valid:
                current_output_files += 1


print(
    "Selected subjects:",
    len(selected_acquisitions),
)

print(
    "Expected current outputs:",
    expected_output_files,
)

print(
    "Valid current outputs present:",
    current_output_files,
)


# ======================================================================
# FINAL SUMMARY
# ======================================================================

print("\n" + "=" * 80)
print("REORIENTATION SUMMARY")
print("=" * 80)

print(
    "Selected subjects          :",
    len(selected_acquisitions),
)

print(
    "Subjects passed            :",
    len(successful_subjects),
)

print(
    "Subjects failed            :",
    len(failed_subjects),
)

print(
    "New files processed        :",
    processed_files,
)

print(
    "Existing files skipped     :",
    skipped_files,
)

print(
    "Expected current outputs   :",
    expected_output_files,
)

print(
    "Valid current outputs      :",
    current_output_files,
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
    and current_output_files == expected_output_files
):

    print(
        "STATUS: REORIENTATION COMPLETED SUCCESSFULLY"
    )

else:

    print(
        "STATUS: OUTPUT COUNT REQUIRES REVIEW"
    )

print("=" * 80)

print(
    "\nOriginal converted NIfTIs were not modified."
)

print(
    "Target orientation: canonical RAS."
)

print(
    "\nReoriented files are located under:"
)

print(
    OUTPUT_DIR
)

print(
    "\nDo NOT run N4 until this reorientation step "
    "has been verified."
)

print("=" * 80)