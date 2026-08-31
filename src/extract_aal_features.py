# # # import os
# # # import glob
# # # import numpy as np
# # # import pandas as pd
# # # import nibabel as nib
# # # from nilearn.maskers import NiftiLabelsMasker


# # # # ============================================================
# # # # COBRE AAL-BASED sMRI ROI FEATURE EXTRACTION
# # # # ============================================================

# # # print("=" * 70)
# # # print("COBRE AAL-BASED sMRI ROI FEATURE EXTRACTION")
# # # print("=" * 70)


# # # # ------------------------------------------------------------
# # # # Paths
# # # # ------------------------------------------------------------

# # # MRI_DIR = r"processed_data\smri\registered"

# # # ATLAS_PATH = (
# # #     r"processed_data\smri\atlas\aal_mni"
# # #     r"\AAL_MNI152_2mm.nii.gz"
# # # )

# # # OUTPUT_DIR = r"processed_data\smri\features\aal"

# # # os.makedirs(OUTPUT_DIR, exist_ok=True)


# # # # ------------------------------------------------------------
# # # # Find registered COBRE MRI images
# # # # ------------------------------------------------------------

# # # mri_files = sorted(
# # #     glob.glob(
# # #         os.path.join(
# # #             MRI_DIR,
# # #             "A*_mni.nii.gz"
# # #         )
# # #     )
# # # )

# # # print("\nRegistered MRI images found:", len(mri_files))

# # # if len(mri_files) == 0:
# # #     raise FileNotFoundError(
# # #         "No registered COBRE MRI images found."
# # #     )

# # # for f in mri_files:
# # #     print("  ", os.path.basename(f))


# # # # ------------------------------------------------------------
# # # # Check atlas
# # # # ------------------------------------------------------------

# # # print("\n" + "-" * 70)
# # # print("Loading verified AAL atlas...")
# # # print("-" * 70)

# # # if not os.path.exists(ATLAS_PATH):
# # #     raise FileNotFoundError(
# # #         f"AAL atlas not found:\n{ATLAS_PATH}"
# # #     )

# # # atlas_img = nib.load(ATLAS_PATH)

# # # print("Atlas:", ATLAS_PATH)
# # # print("Atlas shape:", atlas_img.shape)
# # # print("Atlas voxel size:", atlas_img.header.get_zooms()[:3])


# # # # ------------------------------------------------------------
# # # # Get atlas ROI labels
# # # # ------------------------------------------------------------

# # # atlas_data = atlas_img.get_fdata()

# # # roi_labels = np.unique(atlas_data)
# # # roi_labels = roi_labels[roi_labels != 0]

# # # roi_labels = roi_labels.astype(int)

# # # print("\nNumber of non-zero atlas labels:", len(roi_labels))
# # # print("Minimum label:", roi_labels.min())
# # # print("Maximum label:", roi_labels.max())


# # # # ------------------------------------------------------------
# # # # Create ROI masker
# # # # ------------------------------------------------------------

# # # print("\nCreating AAL ROI masker...")

# # # masker = NiftiLabelsMasker(
# # #     labels_img=atlas_img,
# # #     standardize=False,
# # #     resampling_target=None,
# # #     background_label=0
# # # )


# # # # ------------------------------------------------------------
# # # # Process every subject
# # # # ------------------------------------------------------------

# # # successful = 0
# # # failed = 0

# # # all_feature_rows = []

# # # print("\n" + "=" * 70)
# # # print("STARTING ROI FEATURE EXTRACTION")
# # # print("=" * 70)


# # # for mri_path in mri_files:

# # #     filename = os.path.basename(mri_path)

# # #     subject_id = filename.replace(
# # #         "_mni.nii.gz",
# # #         ""
# # #     )

# # #     output_csv = os.path.join(
# # #         OUTPUT_DIR,
# # #         f"{subject_id}_aal_features.csv"
# # #     )

# # #     print("\n" + "-" * 70)
# # #     print("Subject:", subject_id)
# # #     print("-" * 70)

# # #     try:

# # #         # ----------------------------------------------------
# # #         # Load MRI
# # #         # ----------------------------------------------------

# # #         mri = nib.load(mri_path)

# # #         print("MRI shape:", mri.shape)
# # #         print(
# # #             "MRI voxel size:",
# # #             mri.header.get_zooms()[:3]
# # #         )


# # #         # # ----------------------------------------------------
# # #         # # Verify geometry
# # #         # # ----------------------------------------------------

# # #         # if mri.shape != atlas_img.shape:

# # #         #     raise ValueError(
# # #         #         f"Geometry mismatch: "
# # #         #         f"MRI shape {mri.shape} "
# # #         #         f"!= atlas shape {atlas_img.shape}"
# # #         #     )

# # # # ----------------------------------------------------
# # # # Verify complete geometry
# # # # ----------------------------------------------------

# # # if mri.shape != atlas_img.shape:
# # #     raise ValueError(
# # #         f"Shape mismatch: "
# # #         f"MRI {mri.shape} != Atlas {atlas_img.shape}"
# # #     )

# # # mri_spacing = mri.header.get_zooms()[:3]
# # # atlas_spacing = atlas_img.header.get_zooms()[:3]

# # # if not np.allclose(
# # #     mri_spacing,
# # #     atlas_spacing,
# # #     atol=1e-5
# # # ):
# # #     raise ValueError(
# # #         f"Voxel spacing mismatch: "
# # #         f"MRI {mri_spacing} != Atlas {atlas_spacing}"
# # #     )

# # # if not np.allclose(
# # #     mri.affine,
# # #     atlas_img.affine,
# # #     atol=1e-3
# # # ):
# # #     raise ValueError(
# # #         "Affine geometry mismatch between "
# # #         "MRI and AAL atlas."
# # #     )

# # #         # ----------------------------------------------------
# # #         # Extract mean intensity for every ROI
# # #         # ----------------------------------------------------

# # #         print("Extracting ROI mean intensities...")

# # #         features = masker.fit_transform(mri)

# # #         if features.ndim == 2:
# # #             feature_vector = features[0]
# # #         else:
# # #             feature_vector = features


# # #         # ----------------------------------------------------
# # #         # Verify number of features
# # #         # ----------------------------------------------------

# # #         print(
# # #             "Extracted features:",
# # #             len(feature_vector)
# # #         )

# # #         if len(feature_vector) != len(roi_labels):

# # #             raise ValueError(
# # #                 f"ROI count mismatch: "
# # #                 f"extracted {len(feature_vector)}, "
# # #                 f"expected {len(roi_labels)}"
# # #             )


# # #         # ----------------------------------------------------
# # #         # Create feature names
# # #         # ----------------------------------------------------

# # #         feature_names = [
# # #             f"sMRI_AAL_{label}"
# # #             for label in roi_labels
# # #         ]


# # #         # ----------------------------------------------------
# # #         # Create dataframe
# # #         # ----------------------------------------------------

# # #         df = pd.DataFrame(
# # #             [feature_vector],
# # #             columns=feature_names
# # #         )

# # #         df.insert(
# # #             0,
# # #             "subject_id",
# # #             subject_id
# # #         )


# # #         # ----------------------------------------------------
# # #         # Save subject features
# # #         # ----------------------------------------------------

# # #         df.to_csv(
# # #             output_csv,
# # #             index=False
# # #         )

# # #         print("Saved:", output_csv)


# # #         # ----------------------------------------------------
# # #         # Store for combined dataset
# # #         # ----------------------------------------------------

# # #         all_feature_rows.append(df)

# # #         successful += 1

# # #         print("Status: SUCCESS")


# # #     except Exception as e:

# # #         failed += 1

# # #         print("Status: FAILED")
# # #         print("Error:", str(e))


# # # # ------------------------------------------------------------
# # # # Create combined feature matrix
# # # # ------------------------------------------------------------

# # # print("\n" + "=" * 70)
# # # print("CREATING COMBINED AAL FEATURE MATRIX")
# # # print("=" * 70)


# # # if len(all_feature_rows) > 0:

# # #     combined_df = pd.concat(
# # #         all_feature_rows,
# # #         ignore_index=True
# # #     )

# # #     combined_path = os.path.join(
# # #         OUTPUT_DIR,
# # #         "COBRE_AAL_sMRI_features.csv"
# # #     )

# # #     combined_df.to_csv(
# # #         combined_path,
# # #         index=False
# # #     )

# # #     print("\nCombined feature matrix saved:")
# # #     print(combined_path)

# # #     print("\nCombined matrix shape:")
# # #     print(combined_df.shape)

# # #     print("\nSubjects:", combined_df.shape[0])
# # #     print("Columns :", combined_df.shape[1])

# # #     print("\nNumber of sMRI ROI features:")
# # #     print(combined_df.shape[1] - 1)

# # # else:

# # #     print("\nNo successful feature extraction.")
# # #     combined_df = None


# # # # ------------------------------------------------------------
# # # # Final verification
# # # # ------------------------------------------------------------

# # # print("\n" + "=" * 70)
# # # print("AAL FEATURE EXTRACTION SUMMARY")
# # # print("=" * 70)

# # # print("Total subjects :", len(mri_files))
# # # print("Successful     :", successful)
# # # print("Failed         :", failed)

# # # if combined_df is not None:

# # #     print(
# # #         "ROI features   :",
# # #         combined_df.shape[1] - 1
# # #     )

# # #     print(
# # #         "Final matrix   :",
# # #         combined_df.shape
# # #     )

# # # print("=" * 70)

# # # if failed == 0:
# # #     print("BATCH AAL sMRI FEATURE EXTRACTION COMPLETED SUCCESSFULLY")
# # # else:
# # #     print("BATCH AAL sMRI FEATURE EXTRACTION COMPLETED WITH ERRORS")



# # import os
# # import glob
# # import numpy as np
# # import pandas as pd
# # import nibabel as nib
# # from nilearn.maskers import NiftiLabelsMasker


# # # ============================================================
# # # COBRE AAL-BASED sMRI ROI FEATURE EXTRACTION
# # # ============================================================

# # print("=" * 70)
# # print("COBRE AAL-BASED sMRI ROI FEATURE EXTRACTION")
# # print("=" * 70)


# # # ------------------------------------------------------------
# # # Paths
# # # ------------------------------------------------------------

# # MRI_DIR = r"processed_data\smri\registered"

# # ATLAS_PATH = (
# #     r"processed_data\smri\atlas\aal_mni"
# #     r"\AAL_MNI152_2mm.nii.gz"
# # )

# # OUTPUT_DIR = r"processed_data\smri\features\aal"

# # os.makedirs(OUTPUT_DIR, exist_ok=True)


# # # ------------------------------------------------------------
# # # Find registered COBRE MRI images
# # # ------------------------------------------------------------

# # mri_files = sorted(
# #     glob.glob(
# #         os.path.join(
# #             MRI_DIR,
# #             "A*_mni.nii.gz"
# #         )
# #     )
# # )

# # print("\nRegistered MRI images found:", len(mri_files))

# # if len(mri_files) == 0:
# #     raise FileNotFoundError(
# #         "No registered COBRE MRI images found."
# #     )

# # for f in mri_files:
# #     print("  ", os.path.basename(f))


# # # ------------------------------------------------------------
# # # Check atlas
# # # ------------------------------------------------------------

# # print("\n" + "-" * 70)
# # print("Loading verified AAL atlas...")
# # print("-" * 70)

# # if not os.path.exists(ATLAS_PATH):
# #     raise FileNotFoundError(
# #         f"AAL atlas not found:\n{ATLAS_PATH}"
# #     )

# # atlas_img = nib.load(ATLAS_PATH)

# # print("Atlas:", ATLAS_PATH)
# # print("Atlas shape:", atlas_img.shape)
# # print("Atlas voxel size:", atlas_img.header.get_zooms()[:3])


# # # ------------------------------------------------------------
# # # Get atlas ROI labels
# # # ------------------------------------------------------------

# # atlas_data = atlas_img.get_fdata()

# # roi_labels = np.unique(atlas_data)

# # roi_labels = roi_labels[roi_labels != 0]

# # roi_labels = roi_labels.astype(int)

# # print("\nNumber of non-zero atlas labels:", len(roi_labels))
# # print("Minimum label:", roi_labels.min())
# # print("Maximum label:", roi_labels.max())


# # # ------------------------------------------------------------
# # # Create ROI masker
# # # ------------------------------------------------------------

# # print("\nCreating AAL ROI masker...")

# # masker = NiftiLabelsMasker(
# #     labels_img=atlas_img,
# #     standardize=False,
# #     resampling_target=None,
# #     background_label=0
# # )


# # # ------------------------------------------------------------
# # # Process every subject
# # # ------------------------------------------------------------

# # successful = 0
# # failed = 0

# # all_feature_rows = []

# # print("\n" + "=" * 70)
# # print("STARTING ROI FEATURE EXTRACTION")
# # print("=" * 70)


# # for mri_path in mri_files:

# #     filename = os.path.basename(mri_path)

# #     subject_id = filename.replace(
# #         "_mni.nii.gz",
# #         ""
# #     )

# #     output_csv = os.path.join(
# #         OUTPUT_DIR,
# #         f"{subject_id}_aal_features.csv"
# #     )

# #     print("\n" + "-" * 70)
# #     print("Subject:", subject_id)
# #     print("-" * 70)

# #     try:

# #         # ----------------------------------------------------
# #         # Load MRI
# #         # ----------------------------------------------------

# #         mri = nib.load(mri_path)

# #         print("MRI shape:", mri.shape)

# #         print(
# #             "MRI voxel size:",
# #             mri.header.get_zooms()[:3]
# #         )


# #         # ----------------------------------------------------
# #         # Verify complete geometry
# #         # ----------------------------------------------------

# #         if mri.shape != atlas_img.shape:

# #             raise ValueError(
# #                 f"Shape mismatch: "
# #                 f"MRI {mri.shape} != Atlas {atlas_img.shape}"
# #             )


# #         mri_spacing = mri.header.get_zooms()[:3]

# #         atlas_spacing = atlas_img.header.get_zooms()[:3]


# #         if not np.allclose(
# #             mri_spacing,
# #             atlas_spacing,
# #             atol=1e-5
# #         ):

# #             raise ValueError(
# #                 f"Voxel spacing mismatch: "
# #                 f"MRI {mri_spacing} != Atlas {atlas_spacing}"
# #             )


# #         if not np.allclose(
# #             mri.affine,
# #             atlas_img.affine,
# #             atol=1e-3
# #         ):

# #             raise ValueError(
# #                 "Affine geometry mismatch between "
# #                 "MRI and AAL atlas."
# #             )


# #         print("Geometry verification: PASSED")


# #         # ----------------------------------------------------
# #         # Extract mean intensity for every ROI
# #         # ----------------------------------------------------

# #         print("Extracting ROI mean intensities...")

# #         features = masker.fit_transform(mri)


# #         if features.ndim == 2:

# #             feature_vector = features[0]

# #         else:

# #             feature_vector = features


# #         # ----------------------------------------------------
# #         # Verify number of features
# #         # ----------------------------------------------------

# #         print(
# #             "Extracted features:",
# #             len(feature_vector)
# #         )


# #         if len(feature_vector) != len(roi_labels):

# #             raise ValueError(
# #                 f"ROI count mismatch: "
# #                 f"extracted {len(feature_vector)}, "
# #                 f"expected {len(roi_labels)}"
# #             )


# #         # ----------------------------------------------------
# #         # Check for invalid feature values
# #         # ----------------------------------------------------

# #         if not np.all(np.isfinite(feature_vector)):

# #             raise ValueError(
# #                 "Feature vector contains NaN or infinite values."
# #             )


# #         # ----------------------------------------------------
# #         # Create feature names
# #         # ----------------------------------------------------

# #         feature_names = [

# #             f"sMRI_AAL_{label}"

# #             for label in roi_labels

# #         ]


# #         # ----------------------------------------------------
# #         # Create dataframe
# #         # ----------------------------------------------------

# #         df = pd.DataFrame(
# #             [feature_vector],
# #             columns=feature_names
# #         )


# #         df.insert(
# #             0,
# #             "subject_id",
# #             subject_id
# #         )


# #         # ----------------------------------------------------
# #         # Save subject features
# #         # ----------------------------------------------------

# #         df.to_csv(
# #             output_csv,
# #             index=False
# #         )


# #         print("Saved:", output_csv)


# #         # ----------------------------------------------------
# #         # Store for combined dataset
# #         # ----------------------------------------------------

# #         all_feature_rows.append(df)

# #         successful += 1

# #         print("Status: SUCCESS")


# #     except Exception as e:

# #         failed += 1

# #         print("Status: FAILED")

# #         print("Error:", str(e))


# # # ------------------------------------------------------------
# # # Create combined feature matrix
# # # ------------------------------------------------------------

# # print("\n" + "=" * 70)
# # print("CREATING COMBINED AAL FEATURE MATRIX")
# # print("=" * 70)


# # if len(all_feature_rows) > 0:

# #     combined_df = pd.concat(
# #         all_feature_rows,
# #         ignore_index=True
# #     )


# #     combined_path = os.path.join(
# #         OUTPUT_DIR,
# #         "COBRE_AAL_sMRI_features.csv"
# #     )


# #     combined_df.to_csv(
# #         combined_path,
# #         index=False
# #     )


# #     print("\nCombined feature matrix saved:")

# #     print(combined_path)


# #     print("\nCombined matrix shape:")

# #     print(combined_df.shape)


# #     print("\nSubjects:", combined_df.shape[0])

# #     print("Columns :", combined_df.shape[1])


# #     print("\nNumber of sMRI ROI features:")

# #     print(combined_df.shape[1] - 1)


# # else:

# #     print("\nNo successful feature extraction.")

# #     combined_df = None


# # # ------------------------------------------------------------
# # # Final verification
# # # ------------------------------------------------------------

# # print("\n" + "=" * 70)
# # print("AAL FEATURE EXTRACTION SUMMARY")
# # print("=" * 70)


# # print("Total subjects :", len(mri_files))

# # print("Successful     :", successful)

# # print("Failed         :", failed)


# # if combined_df is not None:

# #     print(
# #         "ROI features   :",
# #         combined_df.shape[1] - 1
# #     )

# #     print(
# #         "Final matrix   :",
# #         combined_df.shape
# #     )


# # print("=" * 70)


# # if failed == 0:

# #     print(
# #         "BATCH AAL sMRI FEATURE EXTRACTION "
# #         "COMPLETED SUCCESSFULLY"
# #     )

# # else:

# #     print(
# #         "BATCH AAL sMRI FEATURE EXTRACTION "
# #         "COMPLETED WITH ERRORS"
# #     )

# import os
# import glob
# import numpy as np
# import pandas as pd
# import nibabel as nib
# from nilearn.maskers import NiftiLabelsMasker


# # ================================================================
# # COBRE AAL-BASED sMRI ROI FEATURE EXTRACTION
# # ================================================================

# print("=" * 70)
# print("COBRE AAL-BASED sMRI ROI FEATURE EXTRACTION")
# print("=" * 70)


# # ----------------------------------------------------------------
# # Paths
# # ----------------------------------------------------------------

# MRI_DIR = r"processed_data\smri\registered"

# ATLAS_PATH = (
#     r"processed_data\smri\atlas\aal_mni"
#     r"\AAL_MNI152_2mm.nii.gz"
# )

# OUTPUT_DIR = (
#     r"processed_data\smri\features\aal"
# )

# os.makedirs(
#     OUTPUT_DIR,
#     exist_ok=True
# )


# # ----------------------------------------------------------------
# # Find registered MNI-space MRI images
# # ----------------------------------------------------------------

# mri_files = sorted(
#     glob.glob(
#         os.path.join(
#             MRI_DIR,
#             "A*_mni.nii.gz"
#         )
#     )
# )

# print("\nRegistered MRI images found:", len(mri_files))
# print("MRI directory:", MRI_DIR)

# if len(mri_files) == 0:
#     raise FileNotFoundError(
#         "No registered COBRE MRI images found."
#     )


# # ----------------------------------------------------------------
# # Check atlas
# # ----------------------------------------------------------------

# print("\n" + "-" * 70)
# print("LOADING VERIFIED AAL ATLAS")
# print("-" * 70)

# if not os.path.exists(ATLAS_PATH):
#     raise FileNotFoundError(
#         f"AAL atlas not found:\n{ATLAS_PATH}"
#     )

# atlas_img = nib.load(
#     ATLAS_PATH
# )

# print("Atlas:")
# print(ATLAS_PATH)

# print("\nAtlas shape:")
# print(atlas_img.shape)

# print("\nAtlas voxel size:")
# print(atlas_img.header.get_zooms()[:3])


# # ----------------------------------------------------------------
# # Get atlas ROI labels
# # ----------------------------------------------------------------

# atlas_data = atlas_img.get_fdata()

# roi_labels = np.unique(
#     atlas_data
# )

# roi_labels = roi_labels[
#     roi_labels > 0
# ]

# roi_labels = roi_labels.astype(
#     int
# )

# print("\nNumber of non-zero atlas labels:")
# print(len(roi_labels))

# print("Minimum label:")
# print(roi_labels.min())

# print("Maximum label:")
# print(roi_labels.max())


# # ----------------------------------------------------------------
# # Expected AAL atlas
# # ----------------------------------------------------------------

# EXPECTED_ROIS = 116

# if len(roi_labels) != EXPECTED_ROIS:
#     raise ValueError(
#         f"Expected {EXPECTED_ROIS} AAL ROI labels, "
#         f"but found {len(roi_labels)}."
#     )

# print(
#     f"\nAAL ROI label verification: "
#     f"{EXPECTED_ROIS}/{EXPECTED_ROIS} labels found."
# )


# # ----------------------------------------------------------------
# # Create ROI masker
# # ----------------------------------------------------------------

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
# print("Resampling       : DISABLED")
# print("Interpolation    : Not required")
# print("Background label : 0")


# # ----------------------------------------------------------------
# # Counters
# # ----------------------------------------------------------------

# successful = 0
# failed = 0

# all_feature_rows = []


# # ----------------------------------------------------------------
# # Process every subject
# # ----------------------------------------------------------------

# print("\n" + "=" * 70)
# print("STARTING ROI FEATURE EXTRACTION")
# print("=" * 70)

# for mri_path in mri_files:

#     filename = os.path.basename(
#         mri_path
#     )

#     subject_id = filename.replace(
#         "_mni.nii.gz",
#         ""
#     )

#     output_csv = os.path.join(
#         OUTPUT_DIR,
#         f"{subject_id}_aal_features.csv"
#     )

#     print("\n" + "-" * 70)
#     print("Subject:", subject_id)
#     print("-" * 70)

#     try:

#         # --------------------------------------------------------
#         # Load MRI
#         # --------------------------------------------------------

#         mri = nib.load(
#             mri_path
#         )

#         print("\nMRI:")
#         print("Path:", mri_path)

#         print(
#             "MRI shape:",
#             mri.shape
#         )

#         print(
#             "MRI voxel size:",
#             mri.header.get_zooms()[:3]
#         )


#         # --------------------------------------------------------
#         # Verify MRI geometry
#         # --------------------------------------------------------

#         if mri.shape != atlas_img.shape:

#             raise ValueError(
#                 f"Shape mismatch:\n"
#                 f"MRI   : {mri.shape}\n"
#                 f"Atlas : {atlas_img.shape}"
#             )


#         # --------------------------------------------------------
#         # Verify voxel spacing
#         # --------------------------------------------------------

#         mri_spacing = (
#             mri.header.get_zooms()[:3]
#         )

#         atlas_spacing = (
#             atlas_img.header.get_zooms()[:3]
#         )

#         if not np.allclose(
#             mri_spacing,
#             atlas_spacing,
#             atol=1e-5
#         ):

#             raise ValueError(
#                 f"Voxel spacing mismatch:\n"
#                 f"MRI   : {mri_spacing}\n"
#                 f"Atlas : {atlas_spacing}"
#             )


#         # --------------------------------------------------------
#         # Verify affine geometry
#         # --------------------------------------------------------

#         if not np.allclose(
#             mri.affine,
#             atlas_img.affine,
#             atol=1e-3
#         ):

#             raise ValueError(
#                 "Affine geometry mismatch between "
#                 "MRI and AAL atlas."
#             )


#         print(
#             "\nGeometry verification: PASSED"
#         )


#         # --------------------------------------------------------
#         # Check MRI data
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


#         # --------------------------------------------------------
#         # Check that MRI contains non-zero voxels
#         # --------------------------------------------------------

#         nonzero_voxels = np.count_nonzero(
#             mri_data
#         )

#         print(
#             "Non-zero MRI voxels:",
#             nonzero_voxels
#         )

#         if nonzero_voxels == 0:

#             raise ValueError(
#                 "MRI contains no non-zero voxels."
#             )


#         # --------------------------------------------------------
#         # Extract mean intensity from each AAL ROI
#         # --------------------------------------------------------

#         print(
#             "\nExtracting mean intensity "
#             "for each AAL ROI..."
#         )

#         features = masker.fit_transform(
#             mri
#         )


#         # --------------------------------------------------------
#         # Convert to 1D feature vector
#         # --------------------------------------------------------

#         if features.ndim == 2:

#             feature_vector = features[0]

#         else:

#             feature_vector = features


#         # --------------------------------------------------------
#         # Verify feature vector
#         # --------------------------------------------------------

#         print(
#             "Extracted feature count:",
#             len(feature_vector)
#         )

#         if len(feature_vector) != EXPECTED_ROIS:

#             raise ValueError(
#                 f"ROI feature count mismatch:\n"
#                 f"Extracted : {len(feature_vector)}\n"
#                 f"Expected  : {EXPECTED_ROIS}"
#             )


#         # --------------------------------------------------------
#         # Check feature values
#         # --------------------------------------------------------

#         if not np.all(
#             np.isfinite(feature_vector)
#         ):

#             raise ValueError(
#                 "Feature vector contains "
#                 "NaN or infinite values."
#             )


#         # --------------------------------------------------------
#         # Create feature names
#         # --------------------------------------------------------

#         feature_names = [
#             f"sMRI_AAL_{label}"
#             for label in roi_labels
#         ]


#         # --------------------------------------------------------
#         # Create subject dataframe
#         # --------------------------------------------------------

#         df = pd.DataFrame(
#             [feature_vector],
#             columns=feature_names
#         )

#         df.insert(
#             0,
#             "subject_id",
#             subject_id
#         )


#         # --------------------------------------------------------
#         # Verify dataframe
#         # --------------------------------------------------------

#         if df.shape != (
#             1,
#             EXPECTED_ROIS + 1
#         ):

#             raise ValueError(
#                 f"Unexpected subject feature shape: "
#                 f"{df.shape}"
#             )


#         # --------------------------------------------------------
#         # Save subject feature CSV
#         # --------------------------------------------------------

#         df.to_csv(
#             output_csv,
#             index=False
#         )

#         print(
#             "\nSubject features saved:"
#         )

#         print(
#             output_csv
#         )


#         # --------------------------------------------------------
#         # Store row
#         # --------------------------------------------------------

#         all_feature_rows.append(
#             df
#         )

#         successful += 1

#         print(
#             "Status: SUCCESS"
#         )


#     except Exception as e:

#         failed += 1

#         print(
#             "\nStatus: FAILED"
#         )

#         print(
#             "Error:",
#             str(e)
#         )


# # ----------------------------------------------------------------
# # Create combined feature matrix
# # ----------------------------------------------------------------

# print("\n" + "=" * 70)
# print("CREATING COMBINED AAL FEATURE MATRIX")
# print("=" * 70)


# combined_df = None

# if len(all_feature_rows) > 0:

#     combined_df = pd.concat(
#         all_feature_rows,
#         ignore_index=True
#     )


#     # ------------------------------------------------------------
#     # Save combined matrix
#     # ------------------------------------------------------------

#     combined_path = os.path.join(
#         OUTPUT_DIR,
#         "COBRE_AAL_sMRI_features.csv"
#     )

#     combined_df.to_csv(
#         combined_path,
#         index=False
#     )


#     print(
#         "\nCombined feature matrix saved:"
#     )

#     print(
#         combined_path
#     )


#     # ------------------------------------------------------------
#     # Matrix dimensions
#     # ------------------------------------------------------------

#     print(
#         "\nCombined matrix shape:"
#     )

#     print(
#         combined_df.shape
#     )

#     print(
#         "\nSubjects:",
#         combined_df.shape[0]
#     )

#     print(
#         "Columns:",
#         combined_df.shape[1]
#     )

#     print(
#         "sMRI ROI features:",
#         combined_df.shape[1] - 1
#     )


#     # ------------------------------------------------------------
#     # Final matrix verification
#     # ------------------------------------------------------------

#     expected_shape = (
#         len(mri_files),
#         EXPECTED_ROIS + 1
#     )

#     print(
#         "\nExpected matrix shape:"
#     )

#     print(
#         expected_shape
#     )


#     if combined_df.shape == expected_shape:

#         print(
#             "Final matrix verification: PASSED"
#         )

#     else:

#         print(
#             "Final matrix verification: FAILED"
#         )


#     # ------------------------------------------------------------
#     # Verify subject IDs
#     # ------------------------------------------------------------

#     unique_subjects = (
#         combined_df["subject_id"]
#         .nunique()
#     )

#     print(
#         "\nUnique subjects:",
#         unique_subjects
#     )

#     if unique_subjects != len(
#         combined_df
#     ):

#         raise ValueError(
#             "Duplicate subject IDs detected."
#         )


#     # ------------------------------------------------------------
#     # Verify no missing values
#     # ------------------------------------------------------------

#     missing_values = (
#         combined_df
#         .isna()
#         .sum()
#         .sum()
#     )

#     print(
#         "Missing values:",
#         missing_values
#     )

#     if missing_values != 0:

#         raise ValueError(
#             "Combined feature matrix contains "
#             "missing values."
#         )


# else:

#     print(
#         "\nNo successful feature extraction."
#     )


# # ----------------------------------------------------------------
# # Final summary
# # ----------------------------------------------------------------

# print("\n" + "=" * 70)
# print("AAL FEATURE EXTRACTION SUMMARY")
# print("=" * 70)

# print(
#     "Total subjects :",
#     len(mri_files)
# )

# print(
#     "Successful     :",
#     successful
# )

# print(
#     "Failed         :",
#     failed
# )

# if combined_df is not None:

#     print(
#         "ROI features   :",
#         combined_df.shape[1] - 1
#     )

#     print(
#         "Final matrix   :",
#         combined_df.shape
#     )


# print("=" * 70)


# # ----------------------------------------------------------------
# # Final status
# # ----------------------------------------------------------------

# if (
#     failed == 0
#     and combined_df is not None
#     and combined_df.shape
#     == (len(mri_files), EXPECTED_ROIS + 1)
# ):

#     print(
#         "BATCH AAL sMRI FEATURE EXTRACTION "
#         "COMPLETED SUCCESSFULLY"
#     )

#     print(
#         "\nExpected final result:"
#     )

#     print(
#         f"{len(mri_files)} subjects × "
#         f"{EXPECTED_ROIS} AAL ROI features"
#     )

# else:

#     print(
#         "BATCH AAL sMRI FEATURE EXTRACTION "
#         "COMPLETED WITH ERRORS"
#     )

# print("=" * 70)

import os
import glob
import numpy as np
import pandas as pd
import nibabel as nib
from nilearn.maskers import NiftiLabelsMasker


# ================================================================
# COBRE MPRAGE 5-ECHO AAL-BASED sMRI ROI FEATURE EXTRACTION
# ================================================================

print("=" * 70)
print("COBRE MPRAGE 5-ECHO AAL sMRI ROI FEATURE EXTRACTION")
print("=" * 70)


# ================================================================
# PATHS
# ================================================================

MRI_DIR = (
    r"processed_data\smri\mprage_5e_registered"
)

ATLAS_PATH = (
    r"processed_data\smri\atlas\aal_mni"
    r"\AAL_MNI152_2mm.nii.gz"
)

OUTPUT_DIR = (
    r"processed_data\smri\features\aal_5e"
)

os.makedirs(
    OUTPUT_DIR,
    exist_ok=True
)


# ================================================================
# EXPECTED DATASET
# ================================================================

EXPECTED_SUBJECTS = 15
EXPECTED_ECHOES = 5
EXPECTED_ROIS = 116

EXPECTED_ECHO_FILES = (
    EXPECTED_SUBJECTS * EXPECTED_ECHOES
)


# ================================================================
# HEADER
# ================================================================

print("\n" + "-" * 70)
print("PIPELINE CONFIGURATION")
print("-" * 70)

print("MRI directory:")
print(MRI_DIR)

print("\nAAL atlas:")
print(ATLAS_PATH)

print("\nOutput directory:")
print(OUTPUT_DIR)

print("\nExpected subjects :", EXPECTED_SUBJECTS)
print("Expected echoes   :", EXPECTED_ECHOES)
print("Expected ROIs     :", EXPECTED_ROIS)
print(
    "Expected MRI files:",
    EXPECTED_ECHO_FILES
)


# ================================================================
# CHECK MRI DIRECTORY
# ================================================================

if not os.path.isdir(MRI_DIR):

    raise FileNotFoundError(
        f"\nRegistered MRI directory not found:\n{MRI_DIR}"
    )


# ================================================================
# FIND ALL REGISTERED 5-ECHO MRI FILES
# ================================================================

mri_files = sorted(
    glob.glob(
        os.path.join(
            MRI_DIR,
            "A*_echo*_registered.nii.gz"
        )
    )
)


print("\n" + "-" * 70)
print("REGISTERED MRI FILE CHECK")
print("-" * 70)

print(
    "Registered 5-echo MRI files found:",
    len(mri_files)
)


if len(mri_files) == 0:

    raise FileNotFoundError(
        "\nNo registered 5-echo MRI files found.\n"
        f"Expected location:\n{MRI_DIR}\n"
        "\nExpected filename pattern:\n"
        "A*_echo*_registered.nii.gz"
    )


if len(mri_files) != EXPECTED_ECHO_FILES:

    raise ValueError(
        "\nUnexpected number of registered MRI files.\n"
        f"Expected : {EXPECTED_ECHO_FILES}\n"
        f"Found    : {len(mri_files)}"
    )


print(
    "File count verification: PASS"
)


# ================================================================
# DISCOVER SUBJECTS AND ECHOES
# ================================================================

subject_echo_map = {}

for path in mri_files:

    filename = os.path.basename(path)

    # Example:
    # A00028408_echo1_registered.nii.gz

    parts = filename.split("_")

    if len(parts) < 3:

        raise ValueError(
            f"Unexpected filename format:\n{filename}"
        )

    subject_id = parts[0]

    echo_part = parts[1]

    if not echo_part.startswith("echo"):

        raise ValueError(
            f"Could not determine echo number:\n{filename}"
        )

    try:

        echo_number = int(
            echo_part.replace(
                "echo",
                ""
            )
        )

    except ValueError:

        raise ValueError(
            f"Invalid echo number:\n{filename}"
        )


    if echo_number < 1 or echo_number > EXPECTED_ECHOES:

        raise ValueError(
            f"Unexpected echo number in:\n{filename}"
        )


    if subject_id not in subject_echo_map:

        subject_echo_map[subject_id] = []

    subject_echo_map[subject_id].append(
        echo_number
    )


# ================================================================
# VERIFY SUBJECT / ECHO ORGANIZATION
# ================================================================

subjects = sorted(
    subject_echo_map.keys()
)


print("\n" + "-" * 70)
print("SUBJECT / ECHO VERIFICATION")
print("-" * 70)

print(
    "Unique subjects found:",
    len(subjects)
)


if len(subjects) != EXPECTED_SUBJECTS:

    raise ValueError(
        "\nUnexpected number of subjects.\n"
        f"Expected : {EXPECTED_SUBJECTS}\n"
        f"Found    : {len(subjects)}"
    )


for subject_id in subjects:

    echoes = sorted(
        subject_echo_map[subject_id]
    )

    print(
        f"{subject_id}: echoes {echoes}"
    )

    if echoes != list(
        range(
            1,
            EXPECTED_ECHOES + 1
        )
    ):

        raise ValueError(
            f"\nSubject {subject_id} does not have "
            f"all five echoes.\n"
            f"Found echoes: {echoes}"
        )


print(
    "\nSubject / echo verification: PASS"
)


# ================================================================
# CHECK AAL ATLAS
# ================================================================

print("\n" + "=" * 70)
print("LOADING VERIFIED AAL ATLAS")
print("=" * 70)


if not os.path.exists(ATLAS_PATH):

    raise FileNotFoundError(
        f"\nAAL atlas not found:\n{ATLAS_PATH}"
    )


atlas_img = nib.load(
    ATLAS_PATH
)


atlas_data = atlas_img.get_fdata()


print("\nAtlas:")
print(ATLAS_PATH)

print(
    "\nAtlas shape:",
    atlas_img.shape
)

print(
    "Atlas voxel size:",
    atlas_img.header.get_zooms()[:3]
)

print(
    "Atlas affine:"
)

print(
    atlas_img.affine
)


# ================================================================
# VERIFY AAL LABELS
# ================================================================

print("\n" + "-" * 70)
print("VERIFYING AAL LABELS")
print("-" * 70)


if not np.all(
    np.isfinite(atlas_data)
):

    raise ValueError(
        "AAL atlas contains NaN or infinite values."
    )


rounded_atlas = np.rint(
    atlas_data
)

max_integer_error = np.max(
    np.abs(
        atlas_data - rounded_atlas
    )
)


print(
    "Maximum integer deviation:",
    max_integer_error
)


if max_integer_error >= 1e-5:

    raise ValueError(
        "AAL atlas contains non-integer labels."
    )


roi_labels = np.unique(
    rounded_atlas
)

roi_labels = roi_labels[
    roi_labels > 0
]

roi_labels = roi_labels.astype(
    np.int32
)


print(
    "Positive AAL labels:",
    len(roi_labels)
)

print(
    "Minimum label:",
    roi_labels.min()
)

print(
    "Maximum label:",
    roi_labels.max()
)


if len(roi_labels) != EXPECTED_ROIS:

    raise ValueError(
        "\nUnexpected number of AAL ROIs.\n"
        f"Expected : {EXPECTED_ROIS}\n"
        f"Found    : {len(roi_labels)}"
    )


print(
    "\nAAL ROI verification: PASS"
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


print("Standardization : DISABLED")
print("Resampling      : DISABLED")
print("Background      : 0")


# ================================================================
# FEATURE NAMES
# ================================================================

feature_names = [
    f"sMRI_AAL_{label}"
    for label in roi_labels
]


# ================================================================
# COUNTERS
# ================================================================

successful = 0
failed = 0

all_feature_rows = []


# ================================================================
# START EXTRACTION
# ================================================================

print("\n" + "=" * 70)
print("STARTING 5-ECHO AAL ROI FEATURE EXTRACTION")
print("=" * 70)


for index, mri_path in enumerate(
    mri_files,
    start=1
):

    filename = os.path.basename(
        mri_path
    )

    parts = filename.split("_")

    subject_id = parts[0]

    echo_number = int(
        parts[1].replace(
            "echo",
            ""
        )
    )


    print("\n" + "-" * 70)
    print(
        f"FILE {index}/{len(mri_files)}"
    )
    print("-" * 70)

    print(
        "Subject:",
        subject_id
    )

    print(
        "Echo:",
        echo_number
    )

    print(
        "Input:",
        mri_path
    )


    try:

        # ========================================================
        # LOAD MRI
        # ========================================================

        mri = nib.load(
            mri_path
        )


        print("\nMRI shape:")
        print(
            mri.shape
        )

        print(
            "MRI voxel size:",
            mri.header.get_zooms()[:3]
        )


        # ========================================================
        # GEOMETRY CHECK
        # ========================================================

        shape_match = (
            mri.shape
            == atlas_img.shape
        )


        spacing_match = np.allclose(
            mri.header.get_zooms()[:3],
            atlas_img.header.get_zooms()[:3],
            atol=1e-5
        )


        affine_match = np.allclose(
            mri.affine,
            atlas_img.affine,
            atol=1e-3
        )


        print("\nGeometry:")
        print(
            "Shape  :",
            "PASS" if shape_match else "FAIL"
        )

        print(
            "Spacing:",
            "PASS" if spacing_match else "FAIL"
        )

        print(
            "Affine :",
            "PASS" if affine_match else "FAIL"
        )


        if not shape_match:

            raise ValueError(
                "MRI/AAL shape mismatch."
            )


        if not spacing_match:

            raise ValueError(
                "MRI/AAL voxel spacing mismatch."
            )


        if not affine_match:

            raise ValueError(
                "MRI/AAL affine mismatch."
            )


        # ========================================================
        # MRI DATA VALIDATION
        # ========================================================

        mri_data = mri.get_fdata(
            dtype=np.float32
        )


        finite_check = np.all(
            np.isfinite(mri_data)
        )


        if not finite_check:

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


        print(
            "MRI data validation: PASS"
        )


        # ========================================================
        # EXTRACT AAL FEATURES
        # ========================================================

        print(
            "\nExtracting 116 AAL ROI mean intensities..."
        )


        features = masker.fit_transform(
            mri
        )


        if features.ndim == 2:

            feature_vector = features[0]

        else:

            feature_vector = features


        # ========================================================
        # FEATURE COUNT
        # ========================================================

        print(
            "Extracted features:",
            len(feature_vector)
        )


        if len(feature_vector) != EXPECTED_ROIS:

            raise ValueError(
                "\nUnexpected feature count.\n"
                f"Expected : {EXPECTED_ROIS}\n"
                f"Extracted: {len(feature_vector)}"
            )


        # ========================================================
        # FEATURE VALUE CHECK
        # ========================================================

        if not np.all(
            np.isfinite(feature_vector)
        ):

            raise ValueError(
                "Extracted feature vector contains "
                "NaN or infinite values."
            )


        # ========================================================
        # CREATE DATAFRAME
        # ========================================================

        row = {
            "subject_id": subject_id,
            "echo": echo_number
        }


        for feature_name, value in zip(
            feature_names,
            feature_vector
        ):

            row[feature_name] = float(
                value
            )


        df = pd.DataFrame(
            [row]
        )


        # ========================================================
        # VERIFY DATAFRAME
        # ========================================================

        expected_columns = (
            EXPECTED_ROIS + 2
        )


        if df.shape != (
            1,
            expected_columns
        ):

            raise ValueError(
                "\nUnexpected feature row shape.\n"
                f"Expected: (1, {expected_columns})\n"
                f"Found   : {df.shape}"
            )


        # ========================================================
        # SAVE INDIVIDUAL SUBJECT-ECHO FILE
        # ========================================================

        output_csv = os.path.join(
            OUTPUT_DIR,
            f"{subject_id}_echo{echo_number}_aal_features.csv"
        )


        df.to_csv(
            output_csv,
            index=False
        )


        print(
            "\nFeature file saved:"
        )

        print(
            output_csv
        )


        # ========================================================
        # STORE ROW
        # ========================================================

        all_feature_rows.append(
            df
        )


        successful += 1


        print(
            "\nStatus: SUCCESS"
        )


    except Exception as e:

        failed += 1


        print(
            "\nStatus: FAILED"
        )

        print(
            "Error:",
            str(e)
        )


# ================================================================
# COMBINE ALL FEATURES
# ================================================================

print("\n" + "=" * 70)
print("CREATING COMBINED 5-ECHO AAL FEATURE MATRIX")
print("=" * 70)


if len(all_feature_rows) == 0:

    raise RuntimeError(
        "No successful feature extraction occurred."
    )


combined_df = pd.concat(
    all_feature_rows,
    ignore_index=True
)


# ================================================================
# SORT MATRIX
# ================================================================

combined_df = combined_df.sort_values(
    by=[
        "subject_id",
        "echo"
    ]
).reset_index(
    drop=True
)


# ================================================================
# COMBINED OUTPUT
# ================================================================

combined_path = os.path.join(
    OUTPUT_DIR,
    "COBRE_MPRAGE_5E_AAL_sMRI_features.csv"
)


combined_df.to_csv(
    combined_path,
    index=False
)


print(
    "\nCombined feature matrix saved:"
)

print(
    combined_path
)


# ================================================================
# MATRIX DIMENSIONS
# ================================================================

print(
    "\nCombined matrix shape:"
)

print(
    combined_df.shape
)


print(
    "\nRows:",
    combined_df.shape[0]
)

print(
    "Columns:",
    combined_df.shape[1]
)

print(
    "Subject/echo columns:",
    2
)

print(
    "AAL ROI features:",
    combined_df.shape[1] - 2
)


# ================================================================
# EXPECTED MATRIX SHAPE
# ================================================================

expected_shape = (
    EXPECTED_ECHO_FILES,
    EXPECTED_ROIS + 2
)


print(
    "\nExpected matrix shape:"
)

print(
    expected_shape
)


if combined_df.shape == expected_shape:

    print(
        "Matrix dimension verification: PASS"
    )

else:

    print(
        "Matrix dimension verification: FAIL"
    )

    raise ValueError(
        "\nUnexpected final feature matrix shape."
    )


# ================================================================
# VERIFY SUBJECT COUNT
# ================================================================

unique_subjects = (
    combined_df[
        "subject_id"
    ].nunique()
)


print(
    "\nUnique subjects:",
    unique_subjects
)


if unique_subjects != EXPECTED_SUBJECTS:

    raise ValueError(
        "\nUnexpected subject count.\n"
        f"Expected: {EXPECTED_SUBJECTS}\n"
        f"Found   : {unique_subjects}"
    )


# ================================================================
# VERIFY ECHO COUNT
# ================================================================

unique_echoes = sorted(
    combined_df[
        "echo"
    ].unique()
)


print(
    "Unique echoes:",
    unique_echoes
)


if unique_echoes != list(
    range(
        1,
        EXPECTED_ECHOES + 1
    )
):

    raise ValueError(
        "\nEcho verification failed."
    )


# ================================================================
# VERIFY EVERY SUBJECT HAS 5 ECHOES
# ================================================================

echo_counts = (
    combined_df
    .groupby(
        "subject_id"
    )["echo"]
    .nunique()
)


if not np.all(
    echo_counts.values
    == EXPECTED_ECHOES
):

    raise ValueError(
        "\nSome subjects do not have "
        "all five echoes."
    )


print(
    "Subject/echo completeness: PASS"
)


# ================================================================
# VERIFY DUPLICATE SUBJECT-ECHO PAIRS
# ================================================================

duplicate_pairs = (
    combined_df
    .duplicated(
        subset=[
            "subject_id",
            "echo"
        ]
    )
    .sum()
)


print(
    "Duplicate subject/echo pairs:",
    duplicate_pairs
)


if duplicate_pairs != 0:

    raise ValueError(
        "Duplicate subject/echo pairs detected."
    )


# ================================================================
# VERIFY MISSING VALUES
# ================================================================

missing_values = (
    combined_df
    .isna()
    .sum()
    .sum()
)


print(
    "Missing values:",
    missing_values
)


if missing_values != 0:

    raise ValueError(
        "Missing values detected in final "
        "feature matrix."
    )


# ================================================================
# VERIFY FINITE FEATURE VALUES
# ================================================================

feature_matrix = combined_df[
    feature_names
].to_numpy(
    dtype=np.float32
)


finite_features = np.all(
    np.isfinite(
        feature_matrix
    )
)


print(
    "All feature values finite:",
    "PASS" if finite_features else "FAIL"
)


if not finite_features:

    raise ValueError(
        "Final feature matrix contains "
        "NaN or infinite values."
    )


# ================================================================
# FINAL SUMMARY
# ================================================================

print("\n" + "=" * 70)
print("5-ECHO AAL FEATURE EXTRACTION SUMMARY")
print("=" * 70)

print(
    "Subjects expected :",
    EXPECTED_SUBJECTS
)

print(
    "Subjects found    :",
    unique_subjects
)

print(
    "Echoes per subject:",
    EXPECTED_ECHOES
)

print(
    "MRI files expected:",
    EXPECTED_ECHO_FILES
)

print(
    "MRI files processed:",
    successful
)

print(
    "Failed files      :",
    failed
)

print(
    "AAL ROI features  :",
    EXPECTED_ROIS
)

print(
    "Final matrix      :",
    combined_df.shape
)

print(
    "\nOutput directory:"
)

print(
    OUTPUT_DIR
)

print(
    "\nCombined feature matrix:"
)

print(
    combined_path
)

print("=" * 70)


# ================================================================
# FINAL STATUS
# ================================================================

if (
    failed == 0
    and successful == EXPECTED_ECHO_FILES
    and combined_df.shape == expected_shape
    and unique_subjects == EXPECTED_SUBJECTS
    and duplicate_pairs == 0
    and missing_values == 0
    and finite_features
):

    print(
        "STATUS: SUCCESS"
    )

    print("=" * 70)

    print(
        "\nALL 15 SUBJECTS AND ALL 5 ECHOES "
        "SUCCESSFULLY EXTRACTED."
    )

    print(
        "\nFinal dataset:"
    )

    print(
        f"{EXPECTED_SUBJECTS} subjects × "
        f"{EXPECTED_ECHOES} echoes × "
        f"{EXPECTED_ROIS} AAL ROIs"
    )

    print(
        "\nFinal feature matrix:"
    )

    print(
        f"{EXPECTED_ECHO_FILES} rows × "
        f"{EXPECTED_ROIS + 2} columns"
    )

    print(
        "\nReady for the next feature-processing/QC stage."
    )

else:

    print(
        "STATUS: FAILED"
    )

    print("=" * 70)

    raise RuntimeError(
        "AAL 5-echo feature extraction "
        "verification failed."
    )


print("=" * 70)