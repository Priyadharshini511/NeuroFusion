# # src\extract_aal_features.py

# import os
# import re
# import numpy as np
# import pandas as pd
# import nibabel as nib
# from nilearn.maskers import NiftiLabelsMasker


# # ================================================================
# # COBRE MPRAGE 5-ECHO AAL sMRI ROI FEATURE EXTRACTION
# #
# # Generic downstream sMRI feature extraction.
# #
# # Subject cohort is obtained ONLY from:
# #   mprage_selection_manifest.csv
# #
# # One row:
# #   subject × echo
# #
# # Features:
# #   116 AAL ROI mean intensities
# #
# # No echo averaging is performed.
# # No feature standardization is performed here.
# # ================================================================


# print("=" * 70)
# print("COBRE MPRAGE 5-ECHO AAL sMRI ROI FEATURE EXTRACTION")
# print("=" * 70)


# # ================================================================
# # PATHS
# # ================================================================

# MRI_DIR = (
#     r"processed_data\smri"
#     r"\registered"
# )

# ATLAS_PATH = (
#     r"processed_data\smri\atlas"
#     r"\aal_mni\AAL_MNI152_2mm.nii.gz"
# )

# MANIFEST_PATH = (
#     r"processed_data\smri\mprage_selection"
#     r"\mprage_selection_manifest.csv"
# )

# OUTPUT_DIR = (
#     r"processed_data\smri\features"
#     r"\aal_5e"
# )

# COMBINED_OUTPUT = os.path.join(
#     OUTPUT_DIR,
#     "COBRE_MPRAGE_5E_AAL_sMRI_features.csv"
# )


# # ================================================================
# # CONFIGURATION
# # ================================================================

# EXPECTED_ECHOES = [1, 2, 3, 4, 5]
# EXPECTED_ROIS = 116

# FILE_PATTERN = re.compile(
#     r"^(A\d+)_echo([1-5])_mni\.nii\.gz$"
# )

# OUTPUT_PATTERN = re.compile(
#     r"^(A\d+)_echo([1-5])_aal_features\.csv$"
# )

# GEOMETRY_ATOL = 1e-5
# AFFINE_ATOL = 1e-3


# # ================================================================
# # HELPERS
# # ================================================================

# def fail(message):
#     raise RuntimeError(message)


# def load_manifest_subjects():

#     if not os.path.isfile(MANIFEST_PATH):
#         raise FileNotFoundError(
#             f"Selection manifest not found:\n{MANIFEST_PATH}"
#         )

#     manifest = pd.read_csv(
#         MANIFEST_PATH
#     )

#     required_columns = {
#         "subject_id",
#         "selection_status"
#     }

#     missing_columns = (
#         required_columns
#         - set(manifest.columns)
#     )

#     if missing_columns:
#         raise ValueError(
#             "Selection manifest is missing required columns: "
#             f"{sorted(missing_columns)}"
#         )

#     selected = manifest[
#         manifest["selection_status"]
#         .astype(str)
#         .str.upper()
#         .eq("SELECTED")
#     ].copy()

#     if selected.empty:
#         raise ValueError(
#             "No SELECTED subjects found in selection manifest."
#         )

#     selected_subjects = (
#         selected["subject_id"]
#         .astype(str)
#         .str.strip()
#     )

#     if selected_subjects.eq("").any():
#         raise ValueError(
#             "Selection manifest contains empty subject IDs."
#         )

#     if selected_subjects.duplicated().any():
#         duplicates = sorted(
#             selected_subjects[
#                 selected_subjects.duplicated()
#             ].unique()
#         )

#         raise ValueError(
#             "Multiple SELECTED rows found for subject(s): "
#             f"{duplicates}"
#         )

#     subjects = sorted(
#         selected_subjects.unique()
#     )

#     return subjects


# def validate_nifti_geometry(
#     mri_img,
#     atlas_img,
#     subject_id,
#     echo
# ):

#     if mri_img.shape != atlas_img.shape:

#         raise ValueError(
#             f"{subject_id} Echo {echo}: "
#             "MRI/AAL shape mismatch. "
#             f"MRI={mri_img.shape}, "
#             f"AAL={atlas_img.shape}"
#         )

#     mri_spacing = (
#         mri_img.header.get_zooms()[:3]
#     )

#     atlas_spacing = (
#         atlas_img.header.get_zooms()[:3]
#     )

#     if not np.allclose(
#         mri_spacing,
#         atlas_spacing,
#         atol=GEOMETRY_ATOL
#     ):

#         raise ValueError(
#             f"{subject_id} Echo {echo}: "
#             "MRI/AAL spacing mismatch."
#         )

#     if not np.allclose(
#         mri_img.affine,
#         atlas_img.affine,
#         atol=AFFINE_ATOL
#     ):

#         raise ValueError(
#             f"{subject_id} Echo {echo}: "
#             "MRI/AAL affine mismatch."
#         )


# def validate_existing_feature_csv(
#     csv_path,
#     subject_id,
#     echo,
#     feature_names
# ):

#     if not os.path.isfile(csv_path):
#         return None

#     try:

#         df = pd.read_csv(
#             csv_path
#         )

#         expected_columns = [
#             "subject_id",
#             "echo"
#         ] + feature_names

#         if list(df.columns) != expected_columns:
#             return None

#         if df.shape != (
#             1,
#             len(expected_columns)
#         ):
#             return None

#         if str(df.iloc[0]["subject_id"]) != subject_id:
#             return None

#         if int(df.iloc[0]["echo"]) != echo:
#             return None

#         values = df[
#             feature_names
#         ].to_numpy(
#             dtype=np.float64
#         )

#         if not np.all(
#             np.isfinite(values)
#         ):
#             return None

#         return df

#     except Exception:
#         return None


# def validate_atlas(atlas_img):

#     atlas_data = atlas_img.get_fdata(
#         dtype=np.float32
#     )

#     if atlas_data.size == 0:
#         raise ValueError(
#             "AAL atlas is empty."
#         )

#     if not np.all(
#         np.isfinite(atlas_data)
#     ):
#         raise ValueError(
#             "AAL atlas contains NaN or infinite values."
#         )

#     rounded = np.rint(
#         atlas_data
#     )

#     max_error = np.max(
#         np.abs(
#             atlas_data - rounded
#         )
#     )

#     if max_error > 1e-5:

#         raise ValueError(
#             "AAL atlas contains non-integer labels."
#         )

#     positive_labels = np.unique(
#         rounded[rounded > 0]
#     ).astype(np.int32)

#     expected_labels = np.arange(
#         1,
#         EXPECTED_ROIS + 1,
#         dtype=np.int32
#     )

#     if not np.array_equal(
#         positive_labels,
#         expected_labels
#     ):

#         missing = sorted(
#             set(expected_labels.tolist())
#             - set(positive_labels.tolist())
#         )

#         unexpected = sorted(
#             set(positive_labels.tolist())
#             - set(expected_labels.tolist())
#         )

#         raise ValueError(
#             "AAL label validation failed.\n"
#             f"Missing labels    : {missing}\n"
#             f"Unexpected labels : {unexpected}"
#         )

#     if np.any(
#         atlas_data < 0
#     ):
#         raise ValueError(
#             "AAL atlas contains negative labels."
#         )

#     return expected_labels


# # ================================================================
# # PATH CHECKS
# # ================================================================

# print("\n" + "-" * 70)
# print("PIPELINE CONFIGURATION")
# print("-" * 70)

# print("MRI directory:")
# print(MRI_DIR)

# print("\nAAL atlas:")
# print(ATLAS_PATH)

# print("\nSelection manifest:")
# print(MANIFEST_PATH)

# print("\nOutput directory:")
# print(OUTPUT_DIR)


# if not os.path.isdir(MRI_DIR):

#     raise FileNotFoundError(
#         f"MNI MRI directory not found:\n{MRI_DIR}"
#     )


# if not os.path.isfile(ATLAS_PATH):

#     raise FileNotFoundError(
#         f"AAL atlas not found:\n{ATLAS_PATH}"
#     )


# os.makedirs(
#     OUTPUT_DIR,
#     exist_ok=True
# )


# # ================================================================
# # LOAD CURRENT SUBJECT COHORT FROM MANIFEST
# # ================================================================

# print("\n" + "=" * 70)
# print("LOADING CURRENT SUBJECT COHORT")
# print("=" * 70)

# subjects = load_manifest_subjects()

# EXPECTED_SUBJECTS = len(
#     subjects
# )

# EXPECTED_FILES = (
#     EXPECTED_SUBJECTS
#     * len(EXPECTED_ECHOES)
# )

# print(
#     "Selected subjects:",
#     EXPECTED_SUBJECTS
# )

# print(
#     "Expected echoes:",
#     EXPECTED_ECHOES
# )

# print(
#     "Expected MRI files:",
#     EXPECTED_FILES
# )


# # ================================================================
# # LOAD AND VERIFY AAL ATLAS
# # ================================================================

# print("\n" + "=" * 70)
# print("LOADING VERIFIED AAL ATLAS")
# print("=" * 70)

# atlas_img = nib.load(
#     ATLAS_PATH
# )

# roi_labels = validate_atlas(
#     atlas_img
# )

# print(
#     "Atlas shape:",
#     atlas_img.shape
# )

# print(
#     "Atlas voxel size:",
#     atlas_img.header.get_zooms()[:3]
# )

# print(
#     "AAL ROIs:",
#     len(roi_labels)
# )

# print(
#     "AAL label verification: PASS"
# )


# # ================================================================
# # CREATE MASKER
# # ================================================================

# print("\n" + "-" * 70)
# print("CREATING AAL ROI MASKER")
# print("-" * 70)

# masker = NiftiLabelsMasker(
#     labels_img=atlas_img,
#     standardize=False,
#     resampling_target=None,
#     background_label=0
# )

# print("Standardization : DISABLED")
# print("Resampling      : DISABLED")
# print("Background      : 0")


# # ================================================================
# # FEATURE NAMES
# # ================================================================

# feature_names = [
#     f"sMRI_AAL_{label}"
#     for label in roi_labels
# ]

# if len(
#     set(feature_names)
# ) != EXPECTED_ROIS:

#     raise RuntimeError(
#         "AAL feature names are not unique."
#     )


# if not all(
#     name.startswith("sMRI_AAL_")
#     for name in feature_names
# ):

#     raise RuntimeError(
#         "Invalid AAL feature naming."
#     )


# # ================================================================
# # DISCOVER CURRENT MNI FILES
# # ================================================================

# print("\n" + "=" * 70)
# print("DISCOVERING CURRENT MNI MRI FILES")
# print("=" * 70)

# all_mri_files = sorted(
#     [
#         os.path.join(
#             MRI_DIR,
#             filename
#         )
#         for filename in os.listdir(MRI_DIR)
#         if os.path.isfile(
#             os.path.join(
#                 MRI_DIR,
#                 filename
#             )
#         )
#     ]
# )

# current_mri_files = []
# unexpected_current_files = []

# for path in all_mri_files:

#     filename = os.path.basename(
#         path
#     )

#     match = FILE_PATTERN.match(
#         filename
#     )

#     if match is None:
#         continue

#     subject_id = match.group(1)
#     echo = int(
#         match.group(2)
#     )

#     if subject_id in subjects:

#         current_mri_files.append(
#             path
#         )

#     else:

#         unexpected_current_files.append(
#             filename
#         )


# print(
#     "Current-cohort MRI files:",
#     len(current_mri_files)
# )

# print(
#     "Legacy/unrelated MRI files ignored:",
#     len(unexpected_current_files)
# )


# # ================================================================
# # EXACT SUBJECT/ECHO FILE VALIDATION
# # ================================================================

# expected_pairs = {
#     (subject, echo)
#     for subject in subjects
#     for echo in EXPECTED_ECHOES
# }

# actual_pairs = set()

# for path in current_mri_files:

#     filename = os.path.basename(
#         path
#     )

#     match = FILE_PATTERN.match(
#         filename
#     )

#     if match is None:
#         continue

#     actual_pairs.add(
#         (
#             match.group(1),
#             int(match.group(2))
#         )
#     )


# missing_pairs = sorted(
#     expected_pairs - actual_pairs
# )

# unexpected_pairs = sorted(
#     actual_pairs - expected_pairs
# )

# if missing_pairs:

#     raise RuntimeError(
#         "Missing expected MNI MRI files:\n"
#         + "\n".join(
#             f"{s} Echo {e}"
#             for s, e in missing_pairs
#         )
#     )

# if unexpected_pairs:

#     raise RuntimeError(
#         "Unexpected subject/echo pairs found:\n"
#         + "\n".join(
#             f"{s} Echo {e}"
#             for s, e in unexpected_pairs
#         )
#     )


# if len(current_mri_files) != EXPECTED_FILES:

#     raise RuntimeError(
#         "Incorrect current MNI MRI file count.\n"
#         f"Expected: {EXPECTED_FILES}\n"
#         f"Found   : {len(current_mri_files)}"
#     )


# print(
#     "Subject/echo file organization: PASS"
# )


# # ================================================================
# # EXTRACTION
# # ================================================================

# print("\n" + "=" * 70)
# print("STARTING AAL ROI EXTRACTION")
# print("=" * 70)

# successful = 0
# failed = 0

# all_feature_rows = []

# failed_files = []


# for index, mri_path in enumerate(
#     sorted(current_mri_files),
#     start=1
# ):

#     filename = os.path.basename(
#         mri_path
#     )

#     match = FILE_PATTERN.match(
#         filename
#     )

#     subject_id = match.group(1)
#     echo_number = int(
#         match.group(2)
#     )

#     print("\n" + "-" * 70)
#     print(
#         f"FILE {index}/{EXPECTED_FILES}"
#     )
#     print("-" * 70)

#     print(
#         "Subject:",
#         subject_id
#     )

#     print(
#         "Echo:",
#         echo_number
#     )

#     try:

#         # --------------------------------------------------------
#         # OUTPUT PATH
#         # --------------------------------------------------------

#         output_csv = os.path.join(
#             OUTPUT_DIR,
#             f"{subject_id}_echo{echo_number}_aal_features.csv"
#         )


#         # --------------------------------------------------------
#         # REUSE VALID EXISTING FEATURE FILE
#         # --------------------------------------------------------

#         existing_df = (
#             validate_existing_feature_csv(
#                 output_csv,
#                 subject_id,
#                 echo_number,
#                 feature_names
#             )
#         )

#         if existing_df is not None:

#             print(
#                 "Existing valid feature file: REUSED"
#             )

#             all_feature_rows.append(
#                 existing_df
#             )

#             successful += 1

#             continue


#         # --------------------------------------------------------
#         # LOAD MRI
#         # --------------------------------------------------------

#         mri = nib.load(
#             mri_path
#         )

#         print(
#             "MRI shape:",
#             mri.shape
#         )

#         print(
#             "MRI voxel size:",
#             mri.header.get_zooms()[:3]
#         )


#         # --------------------------------------------------------
#         # VERIFY RAS
#         # --------------------------------------------------------

#         orientation = (
#             nib.aff2axcodes(
#                 mri.affine
#             )
#         )

#         if orientation != (
#             "R",
#             "A",
#             "S"
#         ):

#             raise ValueError(
#                 f"MRI is not RAS oriented: "
#                 f"{orientation}"
#             )


#         # --------------------------------------------------------
#         # VERIFY MRI/AAL GEOMETRY
#         # --------------------------------------------------------

#         validate_nifti_geometry(
#             mri,
#             atlas_img,
#             subject_id,
#             echo_number
#         )

#         print(
#             "MRI/AAL geometry: PASS"
#         )


#         # --------------------------------------------------------
#         # MRI DATA VALIDATION
#         # --------------------------------------------------------

#         mri_data = mri.get_fdata(
#             dtype=np.float32
#         )

#         if not np.all(
#             np.isfinite(mri_data)
#         ):

#             raise ValueError(
#                 "MRI contains NaN or infinite values."
#             )


#         nonzero_voxels = np.count_nonzero(
#             mri_data
#         )

#         print(
#             "Non-zero MRI voxels:",
#             f"{nonzero_voxels:,}"
#         )

#         if nonzero_voxels == 0:

#             raise ValueError(
#                 "MRI contains no non-zero data."
#             )


#         # --------------------------------------------------------
#         # EXTRACT AAL MEANS
#         # --------------------------------------------------------

#         features = masker.fit_transform(
#             mri
#         )

#         if features.ndim != 2:

#             raise ValueError(
#                 f"Unexpected masker output dimensions: "
#                 f"{features.shape}"
#             )

#         if features.shape != (
#             1,
#             EXPECTED_ROIS
#         ):

#             raise ValueError(
#                 "Unexpected ROI feature shape: "
#                 f"{features.shape}"
#             )

#         feature_vector = (
#             features[0]
#         )


#         if not np.all(
#             np.isfinite(feature_vector)
#         ):

#             raise ValueError(
#                 "Feature vector contains "
#                 "NaN or infinite values."
#             )


#         # --------------------------------------------------------
#         # CREATE FEATURE ROW
#         # --------------------------------------------------------

#         row = {
#             "subject_id": subject_id,
#             "echo": echo_number
#         }

#         for feature_name, value in zip(
#             feature_names,
#             feature_vector
#         ):

#             row[feature_name] = float(
#                 value
#             )


#         df = pd.DataFrame(
#             [row],
#             columns=[
#                 "subject_id",
#                 "echo"
#             ] + feature_names
#         )


#         # --------------------------------------------------------
#         # VERIFY ROW
#         # --------------------------------------------------------

#         expected_columns = (
#             2 + EXPECTED_ROIS
#         )

#         if df.shape != (
#             1,
#             expected_columns
#         ):

#             raise ValueError(
#                 f"Unexpected feature row shape: "
#                 f"{df.shape}"
#             )


#         if not np.all(
#             np.isfinite(
#                 df[feature_names]
#                 .to_numpy(
#                     dtype=np.float64
#                 )
#             )
#         ):

#             raise ValueError(
#                 "Saved feature row contains "
#                 "non-finite values."
#             )


#         # --------------------------------------------------------
#         # SAVE INDIVIDUAL CSV
#         # --------------------------------------------------------

#         df.to_csv(
#             output_csv,
#             index=False
#         )

#         print(
#             "Feature file saved:",
#             output_csv
#         )

#         all_feature_rows.append(
#             df
#         )

#         successful += 1

#         print(
#             "Status: SUCCESS"
#         )


#     except Exception as e:

#         failed += 1

#         failed_files.append(
#             (
#                 subject_id,
#                 echo_number,
#                 str(e)
#             )
#         )

#         print(
#             "Status: FAILED"
#         )

#         print(
#             "Error:",
#             str(e)
#         )


# # ================================================================
# # EXTRACTION RESULT CHECK
# # ================================================================

# print("\n" + "=" * 70)
# print("EXTRACTION RESULT")
# print("=" * 70)

# print(
#     "Successful:",
#     successful
# )

# print(
#     "Failed:",
#     failed
# )


# if failed != 0:

#     print("\nFailed files:")

#     for subject_id, echo, error in failed_files:

#         print(
#             f"{subject_id} Echo {echo}: {error}"
#         )

#     raise RuntimeError(
#         f"AAL extraction failed for {failed} file(s)."
#     )


# if successful != EXPECTED_FILES:

#     raise RuntimeError(
#         "Successful extraction count does not match "
#         f"expected {EXPECTED_FILES}."
#     )


# # ================================================================
# # COMBINE FEATURE MATRIX
# # ================================================================

# print("\n" + "=" * 70)
# print("CREATING COMBINED FEATURE MATRIX")
# print("=" * 70)

# combined_df = pd.concat(
#     all_feature_rows,
#     ignore_index=True
# )

# combined_df = combined_df.sort_values(
#     by=[
#         "subject_id",
#         "echo"
#     ]
# ).reset_index(
#     drop=True
# )


# # ================================================================
# # FINAL MATRIX STRUCTURE
# # ================================================================

# expected_columns = [
#     "subject_id",
#     "echo"
# ] + feature_names

# if list(
#     combined_df.columns
# ) != expected_columns:

#     raise RuntimeError(
#         "Final feature column structure is incorrect."
#     )


# expected_shape = (
#     EXPECTED_FILES,
#     2 + EXPECTED_ROIS
# )

# if combined_df.shape != expected_shape:

#     raise RuntimeError(
#         "Unexpected final matrix shape.\n"
#         f"Expected: {expected_shape}\n"
#         f"Found   : {combined_df.shape}"
#     )


# # ================================================================
# # FINAL SUBJECT / ECHO CHECKS
# # ================================================================

# matrix_subjects = set(
#     combined_df[
#         "subject_id"
#     ].astype(str)
# )

# if matrix_subjects != set(subjects):

#     missing_subjects = sorted(
#         set(subjects)
#         - matrix_subjects
#     )

#     unexpected_subjects = sorted(
#         matrix_subjects
#         - set(subjects)
#     )

#     raise RuntimeError(
#         "Final matrix subject mismatch.\n"
#         f"Missing subjects    : {missing_subjects}\n"
#         f"Unexpected subjects : {unexpected_subjects}"
#     )


# matrix_echoes = sorted(
#     combined_df[
#         "echo"
#     ].astype(int).unique()
# )

# if matrix_echoes != EXPECTED_ECHOES:

#     raise RuntimeError(
#         "Final matrix does not contain "
#         "exactly echoes 1-5."
#     )


# expected_pairs = {
#     (subject, echo)
#     for subject in subjects
#     for echo in EXPECTED_ECHOES
# }

# actual_pairs = set(
#     zip(
#         combined_df[
#             "subject_id"
#         ].astype(str),

#         combined_df[
#             "echo"
#         ].astype(int)
#     )
# )

# if actual_pairs != expected_pairs:

#     missing_pairs = sorted(
#         expected_pairs
#         - actual_pairs
#     )

#     unexpected_pairs = sorted(
#         actual_pairs
#         - expected_pairs
#     )

#     raise RuntimeError(
#         "Final subject/echo matrix mismatch.\n"
#         f"Missing pairs    : {missing_pairs}\n"
#         f"Unexpected pairs : {unexpected_pairs}"
#     )


# duplicate_pairs = combined_df.duplicated(
#     subset=[
#         "subject_id",
#         "echo"
#     ]
# ).sum()

# if duplicate_pairs != 0:

#     raise RuntimeError(
#         "Duplicate subject/echo pairs detected."
#     )


# # ================================================================
# # FINAL FEATURE VALIDATION
# # ================================================================

# feature_matrix = combined_df[
#     feature_names
# ].to_numpy(
#     dtype=np.float64
# )

# if not np.all(
#     np.isfinite(feature_matrix)
# ):

#     raise RuntimeError(
#         "Final feature matrix contains "
#         "NaN or infinite values."
#     )


# missing_values = (
#     combined_df.isna()
#     .sum()
#     .sum()
# )

# if missing_values != 0:

#     raise RuntimeError(
#         f"Final matrix contains {missing_values} missing values."
#     )


# # ================================================================
# # SAVE COMBINED MATRIX
# # ================================================================

# combined_df.to_csv(
#     COMBINED_OUTPUT,
#     index=False
# )


# print(
#     "\nCombined feature matrix saved:"
# )

# print(
#     COMBINED_OUTPUT
# )


# # ================================================================
# # RELOAD COMBINED MATRIX
# # ================================================================

# print("\n" + "=" * 70)
# print("RELOADING FINAL FEATURE MATRIX")
# print("=" * 70)

# final_df = pd.read_csv(
#     COMBINED_OUTPUT
# )

# if final_df.shape != expected_shape:

#     raise RuntimeError(
#         "Reloaded feature matrix has "
#         f"unexpected shape: {final_df.shape}"
#     )


# if list(
#     final_df.columns
# ) != expected_columns:

#     raise RuntimeError(
#         "Reloaded feature matrix has "
#         "incorrect columns."
#     )


# final_feature_matrix = (
#     final_df[
#         feature_names
#     ].to_numpy(
#         dtype=np.float64
#     )
# )

# if not np.all(
#     np.isfinite(
#         final_feature_matrix
#     )
# ):

#     raise RuntimeError(
#         "Reloaded feature matrix contains "
#         "non-finite values."
#     )


# # ================================================================
# # FINAL STATUS
# # ================================================================

# print("\n" + "=" * 70)
# print("AAL FEATURE EXTRACTION STATUS")
# print("=" * 70)

# print("STATUS: SUCCESS")

# print(
#     f"Subjects : {EXPECTED_SUBJECTS}"
# )

# print(
#     "Echoes   : 1, 2, 3, 4, 5"
# )

# print(
#     f"AAL ROIs : {EXPECTED_ROIS}"
# )

# print(
#     f"Rows     : {EXPECTED_FILES}"
# )

# print(
#     f"Columns  : {EXPECTED_ROIS + 2}"
# )

# print(
#     "Duplicate subject/echo pairs: 0"
# )

# print(
#     "Missing values: 0"
# )

# print(
#     "Finite feature values: PASS"
# )

# print(
#     "\nAAL ROI extraction completed successfully."
# )

# print("=" * 70)




# src/extract_aal_features.py

from pathlib import Path
import re

import numpy as np
import pandas as pd
import nibabel as nib
from nilearn.maskers import NiftiLabelsMasker


# ================================================================
# GENERIC AAL sMRI ROI FEATURE EXTRACTION
#
# Supports:
#
#   RMS:
#       A000XXXXX_rms_n4_mni.nii.gz
#
#   5ECHO:
#       A000XXXXX_echo1_mni.nii.gz
#       A000XXXXX_echo2_mni.nii.gz
#       A000XXXXX_echo3_mni.nii.gz
#       A000XXXXX_echo4_mni.nii.gz
#       A000XXXXX_echo5_mni.nii.gz
#
# Cohort source:
#   mprage_selection_manifest.csv
#
# Only:
#   selection_status = SELECTED
#
# Manifest subject column:
#   subject
#
# Features:
#   Mean intensity of each of the 116 AAL ROIs.
#
# Important:
#   The actual integer ROI IDs stored in the atlas are preserved.
#
# No echo averaging.
# No feature standardization.
# No atlas relabeling.
# ================================================================


print("=" * 70)
print("GENERIC AAL sMRI ROI FEATURE EXTRACTION")
print("=" * 70)


# ================================================================
# PATHS
# ================================================================

MRI_DIR = Path(
    r"processed_data\smri\registered"
)

ATLAS_PATH = Path(
    r"processed_data\smri\atlas\aal_mni"
    r"\AAL_MNI152_2mm.nii.gz"
)

MANIFEST_PATH = Path(
    r"processed_data\smri\mprage_selection"
    r"\mprage_selection_manifest.csv"
)

OUTPUT_DIR = Path(
    r"processed_data\smri\features\aal"
)

COMBINED_OUTPUT = (
    OUTPUT_DIR
    / "COBRE_AAL_sMRI_features.csv"
)


# ================================================================
# CONFIGURATION
# ================================================================

EXPECTED_ROIS = 116

ECHOES = [1, 2, 3, 4, 5]

GEOMETRY_ATOL = 1e-5
AFFINE_ATOL = 1e-3


RMS_PATTERN = re.compile(
    r"^(A\d+)_rms_n4_mni\.nii\.gz$"
)

ECHO_PATTERN = re.compile(
    r"^(A\d+)_echo([1-5])_mni\.nii\.gz$"
)


# ================================================================
# ACQUISITION TYPE NORMALIZATION
# ================================================================

def normalize_acquisition_type(value):

    value = str(value).strip().upper()

    if value == "RMS":
        return "RMS"

    if value in {
        "5ECHO",
        "5-ECHO",
        "5 ECHO",
        "5_ECHO"
    }:
        return "5ECHO"

    raise ValueError(
        f"Unknown acquisition type in manifest: {value}"
    )


# ================================================================
# LOAD SELECTION MANIFEST
# ================================================================

def load_manifest():

    if not MANIFEST_PATH.is_file():

        raise FileNotFoundError(
            f"Selection manifest not found:\n"
            f"{MANIFEST_PATH}"
        )

    manifest = pd.read_csv(
        MANIFEST_PATH
    )

    required_columns = {
        "subject",
        "selection_status",
        "acquisition_type"
    }

    missing = (
        required_columns
        - set(manifest.columns)
    )

    if missing:

        raise ValueError(
            "Selection manifest is missing required columns: "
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
            "No SELECTED rows found in selection manifest."
        )

    # ------------------------------------------------------------
    # Manifest uses "subject".
    # Internally we use "subject_id".
    # ------------------------------------------------------------

    selected["subject_id"] = (
        selected["subject"]
        .astype(str)
        .str.strip()
    )

    if selected["subject_id"].eq("").any():

        raise ValueError(
            "Selection manifest contains empty subject IDs."
        )

    if selected["subject_id"].duplicated().any():

        duplicates = sorted(
            selected.loc[
                selected["subject_id"].duplicated(),
                "subject_id"
            ].unique()
        )

        raise ValueError(
            "Multiple SELECTED rows found for subject(s): "
            f"{duplicates}"
        )

    selected["acquisition_type"] = (
        selected["acquisition_type"]
        .apply(normalize_acquisition_type)
    )

    selected = selected[
        [
            "subject_id",
            "acquisition_type"
        ]
    ].copy()

    selected = selected.sort_values(
        "subject_id"
    ).reset_index(
        drop=True
    )

    return selected


# ================================================================
# AAL ATLAS VALIDATION
# ================================================================

def validate_atlas(atlas):

    # ------------------------------------------------------------
    # Dimension
    # ------------------------------------------------------------

    if len(atlas.shape) != 3:

        raise ValueError(
            f"AAL atlas must be 3D. "
            f"Found shape: {atlas.shape}"
        )

    # ------------------------------------------------------------
    # Load data
    # ------------------------------------------------------------

    data = atlas.get_fdata(
        dtype=np.float32
    )

    if data.size == 0:

        raise ValueError(
            "AAL atlas is empty."
        )

    # ------------------------------------------------------------
    # Finite check
    # ------------------------------------------------------------

    if not np.all(
        np.isfinite(data)
    ):

        raise ValueError(
            "AAL atlas contains NaN or infinite values."
        )

    # ------------------------------------------------------------
    # Negative labels
    # ------------------------------------------------------------

    if np.any(data < 0):

        raise ValueError(
            "AAL atlas contains negative labels."
        )

    # ------------------------------------------------------------
    # Integer-label validation
    # ------------------------------------------------------------

    rounded = np.rint(
        data
    )

    max_error = np.max(
        np.abs(
            data - rounded
        )
    )

    print(
        "Maximum integer deviation:",
        float(max_error)
    )

    if max_error > 1e-5:

        raise ValueError(
            "AAL atlas contains non-integer labels."
        )

    # ------------------------------------------------------------
    # Get actual positive labels
    #
    # IMPORTANT:
    # We do NOT assume labels are 1..116.
    # ------------------------------------------------------------

    positive_labels = np.unique(
        rounded[rounded > 0]
    ).astype(np.int32)

    print(
        "Positive ROI labels:",
        len(positive_labels)
    )

    print(
        "AAL labels:",
        positive_labels.tolist()
    )

    # ------------------------------------------------------------
    # Exactly 116 ROIs
    # ------------------------------------------------------------

    if len(positive_labels) != EXPECTED_ROIS:

        raise ValueError(
            "Unexpected AAL ROI count.\n"
            f"Expected: {EXPECTED_ROIS}\n"
            f"Found   : {len(positive_labels)}"
        )

    print(
        "AAL label verification: PASS"
    )

    return positive_labels


# ================================================================
# MRI / AAL GEOMETRY VALIDATION
# ================================================================

def validate_geometry(
    mri,
    atlas,
    subject_id,
    volume_label
):

    # ------------------------------------------------------------
    # Shape
    # ------------------------------------------------------------

    if mri.shape != atlas.shape:

        raise ValueError(
            f"{subject_id} {volume_label}: "
            "MRI/AAL shape mismatch.\n"
            f"MRI={mri.shape}\n"
            f"AAL={atlas.shape}"
        )

    # ------------------------------------------------------------
    # Voxel spacing
    # ------------------------------------------------------------

    mri_spacing = (
        mri.header.get_zooms()[:3]
    )

    atlas_spacing = (
        atlas.header.get_zooms()[:3]
    )

    if not np.allclose(
        mri_spacing,
        atlas_spacing,
        atol=GEOMETRY_ATOL
    ):

        raise ValueError(
            f"{subject_id} {volume_label}: "
            "MRI/AAL spacing mismatch.\n"
            f"MRI={mri_spacing}\n"
            f"AAL={atlas_spacing}"
        )

    # ------------------------------------------------------------
    # Affine
    # ------------------------------------------------------------

    if not np.allclose(
        mri.affine,
        atlas.affine,
        atol=AFFINE_ATOL
    ):

        raise ValueError(
            f"{subject_id} {volume_label}: "
            "MRI/AAL affine mismatch."
        )


# ================================================================
# EXISTING FEATURE FILE VALIDATION
# ================================================================

def validate_existing_feature_csv(
    csv_path,
    subject_id,
    acquisition_type,
    volume_label,
    feature_names
):

    if not csv_path.is_file():
        return None

    try:

        df = pd.read_csv(
            csv_path
        )

        expected_columns = [
            "subject_id",
            "acquisition_type",
            "volume"
        ] + feature_names

        if list(df.columns) != expected_columns:
            return None

        if df.shape != (
            1,
            len(expected_columns)
        ):
            return None

        if str(
            df.iloc[0]["subject_id"]
        ) != subject_id:
            return None

        if str(
            df.iloc[0]["acquisition_type"]
        ) != acquisition_type:
            return None

        if str(
            df.iloc[0]["volume"]
        ) != volume_label:
            return None

        values = df[
            feature_names
        ].to_numpy(
            dtype=np.float64
        )

        if not np.all(
            np.isfinite(values)
        ):
            return None

        return df

    except Exception:

        return None


# ================================================================
# BUILD EXPECTED MRI INPUT INVENTORY
# ================================================================

def build_expected_inputs(selected):

    expected = []

    for _, row in selected.iterrows():

        subject_id = row[
            "subject_id"
        ]

        acquisition_type = row[
            "acquisition_type"
        ]

        # --------------------------------------------------------
        # RMS
        # --------------------------------------------------------

        if acquisition_type == "RMS":

            expected.append(
                {
                    "subject_id": subject_id,
                    "acquisition_type": "RMS",
                    "volume": "RMS",
                    "path": (
                        MRI_DIR
                        / f"{subject_id}_rms_n4_mni.nii.gz"
                    )
                }
            )

        # --------------------------------------------------------
        # 5ECHO
        # --------------------------------------------------------

        elif acquisition_type == "5ECHO":

            for echo in ECHOES:

                expected.append(
                    {
                        "subject_id": subject_id,
                        "acquisition_type": "5ECHO",
                        "volume": f"Echo {echo}",
                        "echo": echo,
                        "path": (
                            MRI_DIR
                            / f"{subject_id}_echo{echo}_mni.nii.gz"
                        )
                    }
                )

        else:

            raise ValueError(
                f"Unsupported acquisition type: "
                f"{acquisition_type}"
            )

    return expected


# ================================================================
# OUTPUT PATH
# ================================================================

def output_path_for(item):

    subject_id = item[
        "subject_id"
    ]

    acquisition_type = item[
        "acquisition_type"
    ]

    if acquisition_type == "RMS":

        return (
            OUTPUT_DIR
            / f"{subject_id}_rms_aal_features.csv"
        )

    echo = item[
        "echo"
    ]

    return (
        OUTPUT_DIR
        / f"{subject_id}_echo{echo}_aal_features.csv"
    )


# ================================================================
# NORMALIZE NILEARN OUTPUT
# ================================================================

def normalize_masker_output(
    features,
    subject_id,
    volume_label
):

    features = np.asarray(
        features,
        dtype=np.float64
    )

    print(
        "Masker output shape:",
        features.shape
    )

    # ------------------------------------------------------------
    # Single 3D image can return:
    #
    #   (116,)
    #
    # Some versions/configurations can return:
    #
    #   (1,116)
    # ------------------------------------------------------------

    if features.ndim == 1:

        if features.shape[0] != EXPECTED_ROIS:

            raise ValueError(
                f"{subject_id} {volume_label}: "
                "Unexpected 1D masker output shape: "
                f"{features.shape}"
            )

        feature_vector = features

    elif features.ndim == 2:

        if features.shape != (
            1,
            EXPECTED_ROIS
        ):

            raise ValueError(
                f"{subject_id} {volume_label}: "
                "Unexpected 2D masker output shape: "
                f"{features.shape}"
            )

        feature_vector = features[0]

    else:

        raise ValueError(
            f"{subject_id} {volume_label}: "
            "Unexpected masker output dimensions: "
            f"{features.shape}"
        )

    if not np.all(
        np.isfinite(feature_vector)
    ):

        raise ValueError(
            f"{subject_id} {volume_label}: "
            "Feature vector contains NaN or infinite values."
        )

    return feature_vector


# ================================================================
# PIPELINE CONFIGURATION
# ================================================================

print("\n" + "-" * 70)
print("PIPELINE CONFIGURATION")
print("-" * 70)

print(
    "MRI directory:",
    MRI_DIR
)

print(
    "AAL atlas:",
    ATLAS_PATH
)

print(
    "Selection manifest:",
    MANIFEST_PATH
)

print(
    "Output directory:",
    OUTPUT_DIR
)


# ================================================================
# PATH CHECKS
# ================================================================

if not MRI_DIR.is_dir():

    raise FileNotFoundError(
        f"MNI MRI directory not found:\n"
        f"{MRI_DIR}"
    )

if not ATLAS_PATH.is_file():

    raise FileNotFoundError(
        f"AAL atlas not found:\n"
        f"{ATLAS_PATH}"
    )

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# ================================================================
# LOAD CURRENT SUBJECT COHORT
# ================================================================

print("\n" + "=" * 70)
print("LOADING CURRENT SUBJECT COHORT")
print("=" * 70)

selected = load_manifest()

print(
    "Selected subjects:",
    len(selected)
)

print(
    "\nSelected acquisition types:"
)

print(
    selected[
        "acquisition_type"
    ].value_counts().to_string()
)


# ================================================================
# BUILD EXPECTED INPUTS
# ================================================================

expected_inputs = build_expected_inputs(
    selected
)

print(
    "\nExpected current MNI MRI volumes:",
    len(expected_inputs)
)

rms_count = sum(
    item["acquisition_type"] == "RMS"
    for item in expected_inputs
)

five_echo_count = sum(
    item["acquisition_type"] == "5ECHO"
    for item in expected_inputs
)

print(
    "  RMS volumes   :",
    rms_count
)

print(
    "  5ECHO volumes :",
    five_echo_count
)


# ================================================================
# VERIFY EXPECTED INPUT FILES
# ================================================================

print("\n" + "=" * 70)
print("VERIFYING CURRENT MNI MRI INPUTS")
print("=" * 70)

missing_inputs = []

for item in expected_inputs:

    if not item["path"].is_file():

        missing_inputs.append(
            str(item["path"])
        )

if missing_inputs:

    print(
        "\nMissing expected MRI files:"
    )

    for path in missing_inputs:

        print(
            " ",
            path
        )

    raise RuntimeError(
        f"{len(missing_inputs)} expected MRI file(s) missing."
    )

print(
    "All expected current MRI files: PASS"
)


# ================================================================
# DISCOVER REGISTERED FILES
# ================================================================

print("\n" + "=" * 70)
print("DISCOVERING REGISTERED MRI FILES")
print("=" * 70)

all_registered_files = sorted(
    [
        path
        for path in MRI_DIR.iterdir()
        if path.is_file()
        and path.name.endswith(
            ".nii.gz"
        )
    ]
)

current_subjects = set(
    selected[
        "subject_id"
    ].astype(str)
)

current_registered = []
legacy_registered = []

for path in all_registered_files:

    filename = path.name

    match_rms = RMS_PATTERN.match(
        filename
    )

    match_echo = ECHO_PATTERN.match(
        filename
    )

    subject_id = None

    if match_rms:

        subject_id = match_rms.group(1)

    elif match_echo:

        subject_id = match_echo.group(1)

    if subject_id in current_subjects:

        current_registered.append(
            path
        )

    else:

        legacy_registered.append(
            path
        )

print(
    "All registered NIfTI files:",
    len(all_registered_files)
)

print(
    "Current-cohort registered files:",
    len(current_registered)
)

print(
    "Legacy/unrelated registered files ignored:",
    len(legacy_registered)
)


# ================================================================
# LOAD AND VALIDATE AAL ATLAS
# ================================================================

print("\n" + "=" * 70)
print("LOADING VERIFIED AAL ATLAS")
print("=" * 70)

atlas_img = nib.load(
    str(ATLAS_PATH)
)

print(
    "Atlas shape:",
    atlas_img.shape
)

print(
    "Atlas voxel size:",
    atlas_img.header.get_zooms()[:3]
)

roi_labels = validate_atlas(
    atlas_img
)


# ================================================================
# FEATURE NAMES
# ================================================================

feature_names = [
    f"sMRI_AAL_{int(label)}"
    for label in roi_labels
]

if len(feature_names) != EXPECTED_ROIS:

    raise RuntimeError(
        "Incorrect number of AAL feature names."
    )

if len(set(feature_names)) != EXPECTED_ROIS:

    raise RuntimeError(
        "AAL feature names are not unique."
    )

print(
    "Feature names:",
    len(feature_names)
)


# ================================================================
# CREATE NILEARN MASKER
# ================================================================

print("\n" + "-" * 70)
print("CREATING AAL ROI MASKER")
print("-" * 70)

masker = NiftiLabelsMasker(
    labels_img=atlas_img,
    standardize=False,
    resampling_target=None,
    background_label=0
)

print(
    "Standardization : DISABLED"
)

print(
    "Resampling      : DISABLED"
)

print(
    "Background      : 0"
)


# ================================================================
# EXTRACTION
# ================================================================

print("\n" + "=" * 70)
print("STARTING AAL ROI EXTRACTION")
print("=" * 70)

successful = 0
skipped = 0
failed = 0

all_feature_rows = []
failed_items = []


for index, item in enumerate(
    expected_inputs,
    start=1
):

    subject_id = item[
        "subject_id"
    ]

    acquisition_type = item[
        "acquisition_type"
    ]

    volume_label = item[
        "volume"
    ]

    mri_path = item[
        "path"
    ]

    print("\n" + "-" * 70)

    print(
        f"FILE {index}/{len(expected_inputs)}"
    )

    print("-" * 70)

    print(
        "Subject:",
        subject_id
    )

    print(
        "Acquisition:",
        acquisition_type
    )

    print(
        "Volume:",
        volume_label
    )

    print(
        "Input:",
        mri_path
    )

    try:

        # --------------------------------------------------------
        # OUTPUT PATH
        # --------------------------------------------------------

        output_csv = output_path_for(
            item
        )


        # --------------------------------------------------------
        # REUSE VALID EXISTING FEATURE FILE
        # --------------------------------------------------------

        existing_df = (
            validate_existing_feature_csv(
                output_csv,
                subject_id,
                acquisition_type,
                volume_label,
                feature_names
            )
        )

        if existing_df is not None:

            print(
                "Existing valid feature file: REUSED"
            )

            all_feature_rows.append(
                existing_df
            )

            successful += 1
            skipped += 1

            continue


        # --------------------------------------------------------
        # LOAD MRI
        # --------------------------------------------------------

        mri = nib.load(
            str(mri_path)
        )

        print(
            "MRI shape:",
            mri.shape
        )

        print(
            "MRI voxel size:",
            mri.header.get_zooms()[:3]
        )


        # --------------------------------------------------------
        # VERIFY RAS
        # --------------------------------------------------------

        orientation = nib.aff2axcodes(
            mri.affine
        )

        print(
            "MRI orientation:",
            orientation
        )

        if orientation != (
            "R",
            "A",
            "S"
        ):

            raise ValueError(
                f"MRI is not RAS oriented: "
                f"{orientation}"
            )


        # --------------------------------------------------------
        # VERIFY MRI/AAL GEOMETRY
        # --------------------------------------------------------

        validate_geometry(
            mri,
            atlas_img,
            subject_id,
            volume_label
        )

        print(
            "MRI/AAL geometry: PASS"
        )


        # --------------------------------------------------------
        # MRI DATA VALIDATION
        # --------------------------------------------------------

        mri_data = mri.get_fdata(
            dtype=np.float32
        )

        if mri_data.size == 0:

            raise ValueError(
                "MRI is empty."
            )

        if not np.all(
            np.isfinite(mri_data)
        ):

            raise ValueError(
                "MRI contains NaN or infinite values."
            )

        nonzero_voxels = np.count_nonzero(
            mri_data
        )

        print(
            "Non-zero MRI voxels:",
            f"{nonzero_voxels:,}"
        )

        if nonzero_voxels == 0:

            raise ValueError(
                "MRI contains no non-zero data."
            )


        # --------------------------------------------------------
        # AAL EXTRACTION
        # --------------------------------------------------------

        features = masker.fit_transform(
            mri
        )

        feature_vector = normalize_masker_output(
            features,
            subject_id,
            volume_label
        )

        print(
            "ROI feature count:",
            len(feature_vector)
        )


        # --------------------------------------------------------
        # CREATE FEATURE ROW
        # --------------------------------------------------------

        row = {
            "subject_id": subject_id,
            "acquisition_type": acquisition_type,
            "volume": volume_label
        }

        for feature_name, value in zip(
            feature_names,
            feature_vector
        ):

            row[feature_name] = float(
                value
            )

        df = pd.DataFrame(
            [row],
            columns=[
                "subject_id",
                "acquisition_type",
                "volume"
            ] + feature_names
        )


        # --------------------------------------------------------
        # VERIFY FEATURE ROW
        # --------------------------------------------------------

        expected_columns = (
            3 + EXPECTED_ROIS
        )

        if df.shape != (
            1,
            expected_columns
        ):

            raise ValueError(
                "Unexpected feature row shape.\n"
                f"Expected: (1, {expected_columns})\n"
                f"Found   : {df.shape}"
            )

        values = df[
            feature_names
        ].to_numpy(
            dtype=np.float64
        )

        if not np.all(
            np.isfinite(values)
        ):

            raise ValueError(
                "Feature row contains "
                "non-finite values."
            )


        # --------------------------------------------------------
        # SAVE INDIVIDUAL FEATURE FILE
        # --------------------------------------------------------

        df.to_csv(
            output_csv,
            index=False
        )

        print(
            "Feature file saved:",
            output_csv
        )

        all_feature_rows.append(
            df
        )

        successful += 1

        print(
            "Status: SUCCESS"
        )


    except Exception as e:

        failed += 1

        failed_items.append(
            (
                subject_id,
                acquisition_type,
                volume_label,
                str(e)
            )
        )

        print(
            "Status: FAILED"
        )

        print(
            "Error:",
            str(e)
        )


# ================================================================
# EXTRACTION RESULT
# ================================================================

print("\n" + "=" * 70)
print("EXTRACTION RESULT")
print("=" * 70)

print(
    "Successful:",
    successful
)

print(
    "Reused valid:",
    skipped
)

print(
    "Failed:",
    failed
)

print(
    "Expected:",
    len(expected_inputs)
)


if failed:

    print(
        "\nFailed files:"
    )

    for (
        subject,
        acquisition,
        volume,
        error
    ) in failed_items:

        print(
            f"{subject} | "
            f"{acquisition} | "
            f"{volume} | "
            f"{error}"
        )

    raise RuntimeError(
        f"AAL extraction failed for "
        f"{failed} volume(s)."
    )


if successful != len(expected_inputs):

    raise RuntimeError(
        "Successful extraction count does not "
        "match expected input count."
    )


# ================================================================
# COMBINE FEATURE MATRIX
# ================================================================

print("\n" + "=" * 70)
print("CREATING COMBINED FEATURE MATRIX")
print("=" * 70)

if not all_feature_rows:

    raise RuntimeError(
        "No feature rows were produced."
    )

combined_df = pd.concat(
    all_feature_rows,
    ignore_index=True
)

combined_df = combined_df.sort_values(
    by=[
        "subject_id",
        "acquisition_type",
        "volume"
    ]
).reset_index(
    drop=True
)


# ================================================================
# FINAL MATRIX STRUCTURE
# ================================================================

expected_columns = [
    "subject_id",
    "acquisition_type",
    "volume"
] + feature_names

if list(
    combined_df.columns
) != expected_columns:

    raise RuntimeError(
        "Final feature column structure is incorrect."
    )


expected_shape = (
    len(expected_inputs),
    3 + EXPECTED_ROIS
)

if combined_df.shape != expected_shape:

    raise RuntimeError(
        "Unexpected final matrix shape.\n"
        f"Expected: {expected_shape}\n"
        f"Found   : {combined_df.shape}"
    )


# ================================================================
# FINAL SUBJECT CHECK
# ================================================================

expected_subjects = set(
    selected[
        "subject_id"
    ].astype(str)
)

actual_subjects = set(
    combined_df[
        "subject_id"
    ].astype(str)
)

if actual_subjects != expected_subjects:

    missing = sorted(
        expected_subjects
        - actual_subjects
    )

    unexpected = sorted(
        actual_subjects
        - expected_subjects
    )

    raise RuntimeError(
        "Final matrix subject mismatch.\n"
        f"Missing subjects    : {missing}\n"
        f"Unexpected subjects : {unexpected}"
    )


# ================================================================
# FINAL ACQUISITION CHECK
# ================================================================

expected_rms_subjects = set(
    selected.loc[
        selected["acquisition_type"] == "RMS",
        "subject_id"
    ]
)

expected_5echo_subjects = set(
    selected.loc[
        selected["acquisition_type"] == "5ECHO",
        "subject_id"
    ]
)

actual_rms_subjects = set(
    combined_df.loc[
        combined_df["acquisition_type"] == "RMS",
        "subject_id"
    ].astype(str)
)

actual_5echo_subjects = set(
    combined_df.loc[
        combined_df["acquisition_type"] == "5ECHO",
        "subject_id"
    ].astype(str)
)


if actual_rms_subjects != expected_rms_subjects:

    raise RuntimeError(
        "RMS subject set mismatch."
    )


if actual_5echo_subjects != expected_5echo_subjects:

    raise RuntimeError(
        "5ECHO subject set mismatch."
    )


# ================================================================
# RMS ROW VALIDATION
# ================================================================

rms_rows = combined_df[
    combined_df["acquisition_type"]
    == "RMS"
]

if len(rms_rows) != len(
    expected_rms_subjects
):

    raise RuntimeError(
        "RMS row count mismatch.\n"
        f"Expected: {len(expected_rms_subjects)}\n"
        f"Found   : {len(rms_rows)}"
    )


if not rms_rows[
    "volume"
].eq("RMS").all():

    raise RuntimeError(
        "RMS rows contain an invalid volume label."
    )


# ================================================================
# 5ECHO ROW VALIDATION
# ================================================================

five_echo_rows = combined_df[
    combined_df["acquisition_type"]
    == "5ECHO"
]

expected_5echo_rows = (
    len(expected_5echo_subjects)
    * 5
)

if len(five_echo_rows) != (
    expected_5echo_rows
):

    raise RuntimeError(
        "5ECHO row count mismatch.\n"
        f"Expected: {expected_5echo_rows}\n"
        f"Found   : {len(five_echo_rows)}"
    )


if expected_5echo_rows > 0:

    expected_echo_volume_labels = {
        f"Echo {echo}"
        for echo in ECHOES
    }

    actual_echo_volume_labels = set(
        five_echo_rows[
            "volume"
        ].astype(str)
    )

    if actual_echo_volume_labels != (
        expected_echo_volume_labels
    ):

        raise RuntimeError(
            "5ECHO volume labels are incorrect.\n"
            f"Expected: "
            f"{sorted(expected_echo_volume_labels)}\n"
            f"Found: "
            f"{sorted(actual_echo_volume_labels)}"
        )


# ================================================================
# DUPLICATE CHECK
# ================================================================

duplicate_count = combined_df.duplicated(
    subset=[
        "subject_id",
        "acquisition_type",
        "volume"
    ]
).sum()

if duplicate_count != 0:

    raise RuntimeError(
        "Duplicate subject/acquisition/volume rows detected."
    )


# ================================================================
# FINAL FEATURE VALIDATION
# ================================================================

feature_matrix = combined_df[
    feature_names
].to_numpy(
    dtype=np.float64
)

if not np.all(
    np.isfinite(feature_matrix)
):

    raise RuntimeError(
        "Final feature matrix contains "
        "NaN or infinite values."
    )


missing_values = (
    combined_df.isna()
    .sum()
    .sum()
)

if missing_values != 0:

    raise RuntimeError(
        "Final feature matrix contains "
        f"{missing_values} missing values."
    )


# ================================================================
# SAVE COMBINED MATRIX
# ================================================================

combined_df.to_csv(
    COMBINED_OUTPUT,
    index=False
)

print(
    "\nCombined feature matrix saved:"
)

print(
    COMBINED_OUTPUT
)


# ================================================================
# RELOAD FINAL MATRIX
# ================================================================

print("\n" + "=" * 70)
print("RELOADING FINAL FEATURE MATRIX")
print("=" * 70)

final_df = pd.read_csv(
    COMBINED_OUTPUT
)

if final_df.shape != expected_shape:

    raise RuntimeError(
        "Reloaded feature matrix has unexpected shape.\n"
        f"Expected: {expected_shape}\n"
        f"Found   : {final_df.shape}"
    )


if list(
    final_df.columns
) != expected_columns:

    raise RuntimeError(
        "Reloaded feature matrix has incorrect columns."
    )


final_feature_matrix = final_df[
    feature_names
].to_numpy(
    dtype=np.float64
)

if not np.all(
    np.isfinite(final_feature_matrix)
):

    raise RuntimeError(
        "Reloaded feature matrix contains "
        "non-finite values."
    )


if final_df.isna().sum().sum() != 0:

    raise RuntimeError(
        "Reloaded feature matrix contains "
        "missing values."
    )


# ================================================================
# RELOAD DUPLICATE CHECK
# ================================================================

reload_duplicates = final_df.duplicated(
    subset=[
        "subject_id",
        "acquisition_type",
        "volume"
    ]
).sum()

if reload_duplicates != 0:

    raise RuntimeError(
        "Reloaded matrix contains duplicate rows."
    )


# ================================================================
# FINAL STATUS
# ================================================================

print("\n" + "=" * 70)
print("AAL FEATURE EXTRACTION STATUS")
print("=" * 70)

print(
    "STATUS: SUCCESS"
)

print(
    f"Subjects              : {len(selected)}"
)

print(
    f"Total feature rows    : {len(final_df)}"
)

print(
    f"RMS rows              : {len(rms_rows)}"
)

print(
    f"5ECHO rows            : {len(five_echo_rows)}"
)

print(
    f"AAL ROIs              : {EXPECTED_ROIS}"
)

print(
    f"Columns               : {EXPECTED_ROIS + 3}"
)

print(
    "Original AAL IDs      : PRESERVED"
)

print(
    "Duplicate rows        : 0"
)

print(
    "Missing values        : 0"
)

print(
    "Finite feature values : PASS"
)

print(
    "\nAAL ROI extraction completed successfully."
)

print("=" * 70)