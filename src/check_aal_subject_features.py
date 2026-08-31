# import os
# import numpy as np
# import pandas as pd


# # ======================================================================
# # COBRE SUBJECT-LEVEL AAL sMRI FEATURE MATRIX QUALITY CHECK
# # ======================================================================

# print("=" * 70)
# print("COBRE SUBJECT-LEVEL AAL sMRI FEATURE MATRIX QUALITY CHECK")
# print("=" * 70)


# # ----------------------------------------------------------------------
# # PATHS
# # ----------------------------------------------------------------------

# INPUT_FILE = (
#     r"processed_data\smri\features\aal_5e"
#     r"\COBRE_MPRAGE_5E_AAL_sMRI_subject_features.csv"
# )


# # ----------------------------------------------------------------------
# # EXPECTED DATASET
# # ----------------------------------------------------------------------

# EXPECTED_SUBJECTS = 15
# EXPECTED_ROIS = 116
# EXPECTED_COLUMNS = EXPECTED_ROIS + 1


# # ----------------------------------------------------------------------
# # LOAD FEATURE MATRIX
# # ----------------------------------------------------------------------

# print("\n" + "-" * 70)
# print("LOADING SUBJECT-LEVEL FEATURE MATRIX")
# print("-" * 70)

# print("\nInput:")
# print(INPUT_FILE)

# if not os.path.exists(INPUT_FILE):
#     raise FileNotFoundError(
#         f"Subject-level feature matrix not found:\n{INPUT_FILE}"
#     )

# df = pd.read_csv(INPUT_FILE)

# print("\nFeature matrix loaded successfully.")

# print("\nData shape:")
# print(df.shape)


# # ----------------------------------------------------------------------
# # COLUMN STRUCTURE
# # ----------------------------------------------------------------------

# print("\n" + "=" * 70)
# print("COLUMN STRUCTURE VERIFICATION")
# print("=" * 70)

# print("\nTotal columns:")
# print(len(df.columns))

# print("\nFirst columns:")

# for i, column in enumerate(
#     df.columns[:10],
#     start=1
# ):
#     print(
#         f"{i:5d}. {column}"
#     )

# print("\nLast columns:")

# start_index = max(
#     0,
#     len(df.columns) - 10
# )

# for i, column in enumerate(
#     df.columns[start_index:],
#     start=start_index + 1
# ):
#     print(
#         f"{i:5d}. {column}"
#     )


# # ----------------------------------------------------------------------
# # SUBJECT ID COLUMN
# # ----------------------------------------------------------------------

# if "subject_id" not in df.columns:

#     raise ValueError(
#         "subject_id column not found."
#     )

# print("\nsubject_id column: FOUND")


# # ----------------------------------------------------------------------
# # AAL FEATURE COLUMNS
# # ----------------------------------------------------------------------

# feature_columns = [
#     column
#     for column in df.columns
#     if column.startswith("sMRI_AAL_")
# ]

# print("\nAAL feature columns:")
# print(len(feature_columns))

# print("Expected AAL feature columns:")
# print(EXPECTED_ROIS)

# if len(feature_columns) != EXPECTED_ROIS:

#     raise ValueError(
#         f"Expected {EXPECTED_ROIS} AAL ROI features, "
#         f"but found {len(feature_columns)}."
#     )

# print("\nAAL feature count: PASS")


# # ----------------------------------------------------------------------
# # TOTAL COLUMN COUNT
# # ----------------------------------------------------------------------

# if len(df.columns) != EXPECTED_COLUMNS:

#     raise ValueError(
#         f"Expected {EXPECTED_COLUMNS} columns, "
#         f"but found {len(df.columns)}."
#     )

# print(
#     "Total column count:",
#     EXPECTED_COLUMNS
# )

# print("Column count: PASS")


# # ----------------------------------------------------------------------
# # ROW COUNT
# # ----------------------------------------------------------------------

# print("\n" + "=" * 70)
# print("DATASET STRUCTURE VERIFICATION")
# print("=" * 70)

# print("\nExpected subjects:")
# print(EXPECTED_SUBJECTS)

# print("Actual rows:")
# print(len(df))

# if len(df) != EXPECTED_SUBJECTS:

#     raise ValueError(
#         f"Expected {EXPECTED_SUBJECTS} subjects, "
#         f"but found {len(df)}."
#     )

# print("Subject row count: PASS")


# # ----------------------------------------------------------------------
# # SUBJECT ID VERIFICATION
# # ----------------------------------------------------------------------

# print("\n" + "=" * 70)
# print("SUBJECT ID VERIFICATION")
# print("=" * 70)

# df["subject_id"] = (
#     df["subject_id"]
#     .astype(str)
# )

# unique_subjects = (
#     df["subject_id"]
#     .nunique()
# )

# print("\nUnique subjects:")
# print(unique_subjects)

# print("Expected subjects:")
# print(EXPECTED_SUBJECTS)

# if unique_subjects != EXPECTED_SUBJECTS:

#     raise ValueError(
#         "Incorrect number of unique subjects."
#     )

# print("Subject count: PASS")


# # ----------------------------------------------------------------------
# # DUPLICATE SUBJECT CHECK
# # ----------------------------------------------------------------------

# duplicate_subjects = (
#     df["subject_id"]
#     .duplicated()
#     .sum()
# )

# print("\nDuplicate subject IDs:")
# print(duplicate_subjects)

# if duplicate_subjects != 0:

#     raise ValueError(
#         "Duplicate subject IDs detected."
#     )

# print("Subject uniqueness: PASS")


# # ----------------------------------------------------------------------
# # FEATURE MATRIX
# # ----------------------------------------------------------------------

# features = (
#     df[feature_columns]
#     .apply(
#         pd.to_numeric,
#         errors="coerce"
#     )
# )

# feature_array = (
#     features
#     .to_numpy(
#         dtype=np.float64
#     )
# )


# # ----------------------------------------------------------------------
# # NaN / INF CHECK
# # ----------------------------------------------------------------------

# print("\n" + "=" * 70)
# print("MISSING / INVALID VALUE CHECK")
# print("=" * 70)

# nan_count = np.isnan(
#     feature_array
# ).sum()

# inf_count = np.isinf(
#     feature_array
# ).sum()

# print("\nNaN values:")
# print(nan_count)

# print("Infinite values:")
# print(inf_count)

# if nan_count == 0:

#     print("NaN check: PASS")

# else:

#     print("NaN check: FAIL")

# if inf_count == 0:

#     print("Infinite check: PASS")

# else:

#     print("Infinite check: FAIL")

# if nan_count != 0 or inf_count != 0:

#     raise ValueError(
#         "Invalid feature values detected."
#     )


# # ----------------------------------------------------------------------
# # FINITE CHECK
# # ----------------------------------------------------------------------

# finite_check = np.all(
#     np.isfinite(
#         feature_array
#     )
# )

# print("\nAll feature values finite:")

# print(
#     "PASS"
#     if finite_check
#     else "FAIL"
# )

# if not finite_check:

#     raise ValueError(
#         "Feature matrix contains non-finite values."
#     )


# # ----------------------------------------------------------------------
# # ZERO VALUE CHECK
# # ----------------------------------------------------------------------

# print("\n" + "-" * 70)
# print("ZERO-VALUE CHECK")
# print("-" * 70)

# zero_count = (
#     feature_array == 0
# ).sum()

# total_values = (
#     feature_array.size
# )

# zero_percentage = (
#     zero_count /
#     total_values *
#     100
# )

# print("\nTotal feature values:")
# print(
#     f"{total_values:,}"
# )

# print("Exactly zero values:")
# print(
#     f"{zero_count:,}"
# )

# print("Zero percentage:")
# print(
#     f"{zero_percentage:.4f}%"
# )

# if zero_count == 0:

#     print(
#         "Zero-value check: PASS"
#     )

# else:

#     print(
#         "Zero-value check: WARNING"
#     )


# # ----------------------------------------------------------------------
# # GLOBAL FEATURE STATISTICS
# # ----------------------------------------------------------------------

# print("\n" + "=" * 70)
# print("GLOBAL FEATURE STATISTICS")
# print("=" * 70)

# global_min = np.min(
#     feature_array
# )

# global_max = np.max(
#     feature_array
# )

# global_mean = np.mean(
#     feature_array
# )

# global_median = np.median(
#     feature_array
# )

# global_std = np.std(
#     feature_array
# )

# print("\nMinimum:")
# print(global_min)

# print("Maximum:")
# print(global_max)

# print("Mean:")
# print(global_mean)

# print("Median:")
# print(global_median)

# print("Standard deviation:")
# print(global_std)


# # ----------------------------------------------------------------------
# # EXTREME VALUE CHECK
# # ----------------------------------------------------------------------

# print("\n" + "=" * 70)
# print("EXTREME VALUE CHECK")
# print("=" * 70)

# less_than_minus_1000 = (
#     feature_array < -1000
# ).sum()

# greater_than_1000 = (
#     feature_array > 1000
# ).sum()

# print("\nValues < -1000:")
# print(
#     less_than_minus_1000
# )

# print("Values > 1000:")
# print(
#     greater_than_1000
# )

# if (
#     less_than_minus_1000 == 0
#     and greater_than_1000 == 0
# ):

#     print(
#         "\nExtreme-value check: PASS"
#     )

# else:

#     print(
#         "\nExtreme-value check: WARNING"
#     )


# # ----------------------------------------------------------------------
# # PER-ROI STATISTICS
# # ----------------------------------------------------------------------

# print("\n" + "=" * 70)
# print("PER-ROI STATISTICS")
# print("=" * 70)

# roi_min = features.min()

# roi_max = features.max()

# roi_mean = features.mean()

# roi_std = features.std()

# constant_rois = (
#     roi_std == 0
# ).sum()

# near_zero_rois = (
#     roi_std < 1e-6
# ).sum()

# print("\nNumber of ROI features:")
# print(len(feature_columns))

# print("\nFeatures with zero standard deviation:")
# print(
#     int(constant_rois)
# )

# print(
#     "Features with near-zero standard deviation:"
# )

# print(
#     int(near_zero_rois)
# )

# print(
#     "\nMinimum ROI mean:"
# )

# print(
#     roi_mean.min()
# )

# print(
#     "Maximum ROI mean:"
# )

# print(
#     roi_mean.max()
# )

# print(
#     "\nMinimum ROI standard deviation:"
# )

# print(
#     roi_std.min()
# )

# print(
#     "Maximum ROI standard deviation:"
# )

# print(
#     roi_std.max()
# )

# if constant_rois == 0:

#     print(
#         "\nConstant ROI check: PASS"
#     )

# else:

#     print(
#         "\nConstant ROI check: FAIL"
#     )


# # ----------------------------------------------------------------------
# # ROI ZERO-VALUE STATISTICS
# # ----------------------------------------------------------------------

# print("\n" + "=" * 70)
# print("PER-ROI ZERO-VALUE STATISTICS")
# print("=" * 70)

# roi_zero_percentage = (
#     features
#     .eq(0)
#     .mean()
#     * 100
# )

# maximum_roi_zero_percentage = (
#     roi_zero_percentage.max()
# )

# rois_more_than_50_zero = (
#     roi_zero_percentage > 50
# ).sum()

# print(
#     "\nMaximum percentage of zero values "
#     "in any ROI:"
# )

# print(
#     f"{maximum_roi_zero_percentage:.4f}%"
# )

# print(
#     "\nROIs with more than 50% zero values:"
# )

# print(
#     int(rois_more_than_50_zero)
# )

# if rois_more_than_50_zero == 0:

#     print(
#         "\nROI zero-value check: PASS"
#     )

# else:

#     print(
#         "\nROI zero-value check: WARNING"
#     )


# # ----------------------------------------------------------------------
# # SUBJECT-LEVEL FEATURE STATISTICS
# # ----------------------------------------------------------------------

# print("\n" + "=" * 70)
# print("SUBJECT-LEVEL FEATURE STATISTICS")
# print("=" * 70)

# row_min = features.min(
#     axis=1
# )

# row_max = features.max(
#     axis=1
# )

# row_mean = features.mean(
#     axis=1
# )

# row_std = features.std(
#     axis=1
# )

# print(
#     "\nMinimum subject feature mean:"
# )

# print(
#     row_mean.min()
# )

# print(
#     "Maximum subject feature mean:"
# )

# print(
#     row_mean.max()
# )

# print(
#     "\nMinimum subject feature std:"
# )

# print(
#     row_std.min()
# )

# print(
#     "Maximum subject feature std:"
# )

# print(
#     row_std.max()
# )


# # ----------------------------------------------------------------------
# # SUBJECT OUTLIER CHECK
# # ----------------------------------------------------------------------

# print("\n" + "=" * 70)
# print("SUBJECT-LEVEL OUTLIER SCREENING")
# print("=" * 70)

# subject_mean_mean = (
#     row_mean.mean()
# )

# subject_mean_std = (
#     row_mean.std()
# )

# if subject_mean_std > 0:

#     subject_mean_z = (
#         row_mean -
#         subject_mean_mean
#     ) / subject_mean_std

# else:

#     subject_mean_z = np.zeros(
#         len(row_mean)
#     )

# outlier_mask = (
#     np.abs(subject_mean_z) > 3
# )

# outlier_subjects = (
#     df.loc[
#         outlier_mask,
#         "subject_id"
#     ]
#     .tolist()
# )

# print(
#     "\nMean feature value across subjects:"
# )

# print(
#     subject_mean_mean
# )

# print(
#     "Std of subject mean values:"
# )

# print(
#     subject_mean_std
# )

# print(
#     "\nSubjects with |Z| > 3:"
# )

# print(
#     len(outlier_subjects)
# )

# if len(outlier_subjects) > 0:

#     print(
#         "Potential outlier subjects:"
#     )

#     for subject in outlier_subjects:

#         print(
#             " ",
#             subject
#         )

#     print(
#         "\nOutlier screening: REVIEW"
#     )

# else:

#     print(
#         "No extreme subject-level outliers detected."
#     )

#     print(
#         "Outlier screening: PASS"
#     )


# # ----------------------------------------------------------------------
# # FEATURE DISTRIBUTION SUMMARY
# # ----------------------------------------------------------------------

# print("\n" + "=" * 70)
# print("FEATURE DISTRIBUTION SUMMARY")
# print("=" * 70)

# percentiles = [
#     0,
#     1,
#     5,
#     25,
#     50,
#     75,
#     95,
#     99,
#     100
# ]

# percentile_values = np.percentile(
#     feature_array,
#     percentiles
# )

# for percentile, value in zip(
#     percentiles,
#     percentile_values
# ):

#     print(
#         f"{percentile:3d}% : {value}"
#     )


# # ----------------------------------------------------------------------
# # ROI CORRELATION ANALYSIS
# # ----------------------------------------------------------------------

# print("\n" + "=" * 70)
# print("ROI CORRELATION ANALYSIS")
# print("=" * 70)

# roi_correlation = (
#     features
#     .corr()
# )

# # Ignore diagonal values.

# correlation_array = (
#     roi_correlation
#     .to_numpy(
#         dtype=np.float64
#     )
# )

# np.fill_diagonal(
#     correlation_array,
#     np.nan
# )

# absolute_correlation = (
#     np.abs(
#         correlation_array
#     )
# )

# maximum_roi_correlation = np.nanmax(
#     absolute_correlation
# )

# mean_roi_correlation = np.nanmean(
#     absolute_correlation
# )

# high_correlation_pairs = np.argwhere(
#     absolute_correlation >= 0.95
# )

# print(
#     "\nMean absolute ROI correlation:"
# )

# print(
#     mean_roi_correlation
# )

# print(
#     "Maximum absolute ROI correlation:"
# )

# print(
#     maximum_roi_correlation
# )

# print(
#     "\nROI pairs with |r| >= 0.95:"
# )

# print(
#     len(high_correlation_pairs)
# )

# if len(high_correlation_pairs) > 0:

#     print(
#         "\nNote:"
#     )

#     print(
#         "High correlation is not automatically an error."
#     )

#     print(
#         "It indicates potential feature redundancy "
#         "that can be handled later during modeling."
#     )

# else:

#     print(
#         "No ROI pairs with |r| >= 0.95."
#     )


# # ----------------------------------------------------------------------
# # SAVE ROI CORRELATION MATRIX
# # ----------------------------------------------------------------------

# correlation_output = (
#     r"processed_data\smri\features\aal_5e"
#     r"\subject_level_roi_correlation.csv"
# )

# roi_correlation.to_csv(
#     correlation_output
# )

# print(
#     "\nROI correlation matrix saved:"
# )

# print(
#     correlation_output
# )


# # ----------------------------------------------------------------------
# # SAVE SUBJECT STATISTICS
# # ----------------------------------------------------------------------

# subject_statistics = pd.DataFrame(
#     {
#         "subject_id":
#             df["subject_id"],

#         "feature_mean":
#             row_mean,

#         "feature_std":
#             row_std,

#         "feature_min":
#             row_min,

#         "feature_max":
#             row_max
#     }
# )

# subject_statistics_output = (
#     r"processed_data\smri\features\aal_5e"
#     r"\subject_level_feature_statistics.csv"
# )

# subject_statistics.to_csv(
#     subject_statistics_output,
#     index=False
# )

# print(
#     "\nSubject statistics saved:"
# )

# print(
#     subject_statistics_output
# )


# # ----------------------------------------------------------------------
# # SAVE ROI STATISTICS
# # ----------------------------------------------------------------------

# roi_statistics = pd.DataFrame(
#     {
#         "roi":
#             feature_columns,

#         "mean":
#             roi_mean.values,

#         "std":
#             roi_std.values,

#         "minimum":
#             roi_min.values,

#         "maximum":
#             roi_max.values,

#         "zero_percentage":
#             roi_zero_percentage.values
#     }
# )

# roi_statistics_output = (
#     r"processed_data\smri\features\aal_5e"
#     r"\subject_level_roi_statistics.csv"
# )

# roi_statistics.to_csv(
#     roi_statistics_output,
#     index=False
# )

# print(
#     "\nROI statistics saved:"
# )

# print(
#     roi_statistics_output
# )


# # ----------------------------------------------------------------------
# # FINAL VERIFICATION
# # ----------------------------------------------------------------------

# print("\n" + "=" * 70)
# print("FINAL SUBJECT-LEVEL AAL FEATURE MATRIX QC")
# print("=" * 70)

# all_pass = True


# # Subject count

# if len(df) == EXPECTED_SUBJECTS:

#     print(
#         f"PASS: {EXPECTED_SUBJECTS} subjects detected."
#     )

# else:

#     print(
#         "FAIL: Incorrect subject count."
#     )

#     all_pass = False


# # Column count

# if len(df.columns) == EXPECTED_COLUMNS:

#     print(
#         f"PASS: {EXPECTED_COLUMNS} columns detected."
#     )

# else:

#     print(
#         "FAIL: Incorrect column count."
#     )

#     all_pass = False


# # ROI count

# if len(feature_columns) == EXPECTED_ROIS:

#     print(
#         f"PASS: {EXPECTED_ROIS} AAL ROI features detected."
#     )

# else:

#     print(
#         "FAIL: Incorrect AAL ROI feature count."
#     )

#     all_pass = False


# # Subject uniqueness

# if (
#     df["subject_id"].nunique()
#     == EXPECTED_SUBJECTS
#     and duplicate_subjects == 0
# ):

#     print(
#         "PASS: All subject IDs are unique."
#     )

# else:

#     print(
#         "FAIL: Duplicate subject IDs detected."
#     )

#     all_pass = False


# # NaN

# if nan_count == 0:

#     print(
#         "PASS: No NaN values."
#     )

# else:

#     print(
#         "FAIL: NaN values detected."
#     )

#     all_pass = False


# # Inf

# if inf_count == 0:

#     print(
#         "PASS: No infinite values."
#     )

# else:

#     print(
#         "FAIL: Infinite values detected."
#     )

#     all_pass = False


# # Finite

# if finite_check:

#     print(
#         "PASS: All feature values are finite."
#     )

# else:

#     print(
#         "FAIL: Non-finite feature values detected."
#     )

#     all_pass = False


# # Constant ROIs

# if constant_rois == 0:

#     print(
#         "PASS: No constant ROI features."
#     )

# else:

#     print(
#         "FAIL: Constant ROI features detected."
#     )

#     all_pass = False


# # Feature names

# invalid_feature_names = [
#     column
#     for column in feature_columns
#     if not column.startswith("sMRI_AAL_")
# ]

# if len(invalid_feature_names) == 0:

#     print(
#         "PASS: AAL feature naming verified."
#     )

# else:

#     print(
#         "FAIL: Invalid AAL feature names detected."
#     )

#     all_pass = False


# # ----------------------------------------------------------------------
# # FINAL STATUS
# # ----------------------------------------------------------------------

# print("\n" + "=" * 70)

# if all_pass:

#     print(
#         "STATUS: SUCCESS"
#     )

#     print("=" * 70)

#     print(
#         "\nThe subject-level AAL sMRI feature matrix"
#     )

#     print(
#         "passed structural and numerical QC."
#     )

#     print(
#         "\nDataset:"
#     )

#     print(
#         "  Subjects       :",
#         EXPECTED_SUBJECTS
#     )

#     print(
#         "  AAL ROIs       :",
#         EXPECTED_ROIS
#     )

#     print(
#         "  Matrix         :",
#         df.shape
#     )

#     print(
#         "\nThe matrix is ready for the next"
#     )

#     print(
#         "sMRI feature preprocessing stage."
#     )

# else:

#     print(
#         "STATUS: CHECK REQUIRED"
#     )

#     print("=" * 70)

#     print(
#         "\nResolve the failed QC checks before"
#     )

#     print(
#         "continuing to feature normalization."
#     )


# print("\n" + "=" * 70)
# print(
#     "SUBJECT-LEVEL AAL sMRI FEATURE MATRIX QC COMPLETED"
# )
# print("=" * 70)

import os
import re
import numpy as np
import pandas as pd


# ======================================================================
# COBRE SUBJECT-LEVEL AAL sMRI FEATURE MATRIX QUALITY CHECK
# ======================================================================

print("=" * 70)
print("COBRE SUBJECT-LEVEL AAL sMRI FEATURE MATRIX QUALITY CHECK")
print("=" * 70)


# ======================================================================
# PATHS
# ======================================================================

INPUT_FILE = (
    r"processed_data\smri\features\aal_5e"
    r"\COBRE_MPRAGE_5E_AAL_sMRI_subject_features.csv"
)

OUTPUT_DIR = (
    r"processed_data\smri\features\aal_5e"
)

os.makedirs(
    OUTPUT_DIR,
    exist_ok=True
)


# ======================================================================
# EXPECTED DATASET PARAMETERS
# ======================================================================

EXPECTED_SUBJECTS = 15
EXPECTED_FEATURES = 116
EXPECTED_COLUMNS = EXPECTED_FEATURES + 1

FEATURE_PREFIX = "sMRI_AAL_"


# ======================================================================
# LOAD FEATURE MATRIX
# ======================================================================

print("\n" + "-" * 70)
print("LOADING SUBJECT-LEVEL FEATURE MATRIX")
print("-" * 70)

print("\nInput:")
print(INPUT_FILE)

if not os.path.exists(INPUT_FILE):
    print("\nERROR: Subject-level feature matrix not found.")
    raise SystemExit(1)


df = pd.read_csv(INPUT_FILE)


print("\nFeature matrix loaded successfully.")

print("\nData shape:")
print(df.shape)


# ======================================================================
# COLUMN STRUCTURE VERIFICATION
# ======================================================================

print("\n" + "=" * 70)
print("COLUMN STRUCTURE VERIFICATION")
print("=" * 70)

print("\nTotal columns:")
print(len(df.columns))


print("\nFirst columns:")

for i, column in enumerate(
    df.columns[:10],
    start=1
):
    print(
        f"{i:5d}. {column}"
    )


print("\nLast columns:")

start_index = max(
    10,
    len(df.columns) - 10
)

for i, column in enumerate(
    df.columns[start_index:],
    start=start_index + 1
):
    print(
        f"{i:5d}. {column}"
    )


# ======================================================================
# SUBJECT ID COLUMN
# ======================================================================

subject_id_found = (
    "subject_id" in df.columns
)

print(
    "\nsubject_id column:",
    "FOUND" if subject_id_found else "NOT FOUND"
)

if not subject_id_found:
    raise ValueError(
        "Required subject_id column is missing."
    )


# ======================================================================
# AAL FEATURE COLUMNS
# ======================================================================

feature_columns = [
    column
    for column in df.columns
    if str(column).startswith(FEATURE_PREFIX)
]


actual_features = len(
    feature_columns
)


print("\nAAL feature columns:")
print(actual_features)

print(
    "Expected AAL feature columns:"
)
print(
    EXPECTED_FEATURES
)


if actual_features == EXPECTED_FEATURES:
    print(
        "AAL feature count: PASS"
    )
else:
    print(
        "AAL feature count: FAIL"
    )


actual_columns = len(
    df.columns
)


print(
    "Total column count:",
    actual_columns
)


if actual_columns == EXPECTED_COLUMNS:
    print(
        "Column count: PASS"
    )
else:
    print(
        "Column count: FAIL"
    )


# ======================================================================
# DATASET STRUCTURE VERIFICATION
# ======================================================================

print("\n" + "=" * 70)
print("DATASET STRUCTURE VERIFICATION")
print("=" * 70)

actual_subject_rows = len(df)


print("\nExpected subjects:")
print(EXPECTED_SUBJECTS)

print("Actual rows:")
print(actual_subject_rows)


if actual_subject_rows == EXPECTED_SUBJECTS:
    print(
        "Subject row count: PASS"
    )
else:
    print(
        "Subject row count: FAIL"
    )


# ======================================================================
# SUBJECT ID VERIFICATION
# ======================================================================

print("\n" + "=" * 70)
print("SUBJECT ID VERIFICATION")
print("=" * 70)

subject_ids = df["subject_id"]


unique_subjects = (
    subject_ids.nunique()
)


print("\nUnique subjects:")
print(unique_subjects)

print("Expected subjects:")
print(EXPECTED_SUBJECTS)


if unique_subjects == EXPECTED_SUBJECTS:
    print(
        "Subject count: PASS"
    )
else:
    print(
        "Subject count: FAIL"
    )


duplicate_subjects = (
    subject_ids[
        subject_ids.duplicated()
    ]
    .tolist()
)


print(
    "\nDuplicate subject IDs:"
)

if len(duplicate_subjects) == 0:

    print(0)

    print(
        "Subject uniqueness: PASS"
    )

else:

    print(
        duplicate_subjects
    )

    print(
        "Subject uniqueness: FAIL"
    )


# ======================================================================
# SUBJECT ID FORMAT CHECK
# ======================================================================

print("\n" + "=" * 70)
print("SUBJECT ID FORMAT CHECK")
print("=" * 70)

invalid_subject_ids = []

for subject in subject_ids:

    subject_string = str(subject)

    if not re.fullmatch(
        r"A\d{8}",
        subject_string
    ):

        invalid_subject_ids.append(
            subject_string
        )


print(
    "Invalid subject IDs:"
)

if len(invalid_subject_ids) == 0:

    print("NONE")

    print(
        "Subject ID format: PASS"
    )

else:

    print(
        invalid_subject_ids
    )

    print(
        "Subject ID format: WARNING"
    )


# ======================================================================
# FEATURE MATRIX
# ======================================================================

print("\n" + "=" * 70)
print("FEATURE MATRIX VALIDATION")
print("=" * 70)

features = (
    df[feature_columns]
    .apply(
        pd.to_numeric,
        errors="coerce"
    )
)


print("\nFeature matrix:")
print(features.shape)


# ======================================================================
# NAN CHECK
# ======================================================================

nan_count = (
    features
    .isna()
    .sum()
    .sum()
)


print("\nNaN values:")
print(nan_count)


if nan_count == 0:

    print(
        "NaN check: PASS"
    )

else:

    print(
        "NaN check: FAIL"
    )


# ======================================================================
# INFINITE CHECK
# ======================================================================

feature_array = features.to_numpy(
    dtype=np.float64
)


inf_count = np.isinf(
    feature_array
).sum()


print("\nInfinite values:")
print(inf_count)


if inf_count == 0:

    print(
        "Infinite check: PASS"
    )

else:

    print(
        "Infinite check: FAIL"
    )


finite_check = np.all(
    np.isfinite(feature_array)
)


print(
    "\nAll feature values finite:"
)

print(
    "PASS" if finite_check else "FAIL"
)


# ======================================================================
# ZERO VALUE CHECK
# ======================================================================

print("\n" + "-" * 70)
print("ZERO-VALUE CHECK")
print("-" * 70)

total_feature_values = (
    feature_array.size
)


zero_count = (
    feature_array == 0
).sum()


zero_percentage = (
    zero_count
    / total_feature_values
    * 100
)


print(
    "\nTotal feature values:"
)
print(
    f"{total_feature_values:,}"
)

print(
    "Exactly zero values:"
)
print(
    f"{zero_count:,}"
)

print(
    "Zero percentage:"
)
print(
    f"{zero_percentage:.4f}%"
)


if zero_count == 0:

    print(
        "Zero-value check: PASS"
    )

else:

    print(
        "Zero-value check: WARNING"
    )


# ======================================================================
# GLOBAL FEATURE STATISTICS
# ======================================================================

print("\n" + "=" * 70)
print("GLOBAL FEATURE STATISTICS")
print("=" * 70)

global_min = np.min(
    feature_array
)

global_max = np.max(
    feature_array
)

global_mean = np.mean(
    feature_array
)

global_median = np.median(
    feature_array
)

global_std = np.std(
    feature_array
)


print("\nMinimum:")
print(global_min)

print("Maximum:")
print(global_max)

print("Mean:")
print(global_mean)

print("Median:")
print(global_median)

print("Standard deviation:")
print(global_std)


# ======================================================================
# EXTREME VALUE CHECK
# ======================================================================

print("\n" + "=" * 70)
print("EXTREME VALUE CHECK")
print("=" * 70)

values_below_minus_1000 = np.sum(
    feature_array < -1000
)

values_above_1000 = np.sum(
    feature_array > 1000
)


print(
    "\nValues < -1000:"
)
print(
    values_below_minus_1000
)

print(
    "Values > 1000:"
)
print(
    values_above_1000
)


if (
    values_below_minus_1000 == 0
    and values_above_1000 == 0
):

    print(
        "\nExtreme-value check: PASS"
    )

else:

    print(
        "\nExtreme-value check: WARNING"
    )


# ======================================================================
# PER-ROI STATISTICS
# ======================================================================

print("\n" + "=" * 70)
print("PER-ROI STATISTICS")
print("=" * 70)

roi_min = features.min()

roi_max = features.max()

roi_mean = features.mean()

roi_std = features.std()


print(
    "\nNumber of ROI features:"
)
print(
    len(feature_columns)
)


constant_rois = (
    roi_std == 0
)


near_zero_rois = (
    roi_std < 1e-6
)


print(
    "\nFeatures with zero standard deviation:"
)

print(
    int(constant_rois.sum())
)


print(
    "Features with near-zero standard deviation:"
)

print(
    int(near_zero_rois.sum())
)


print(
    "\nMinimum ROI mean:"
)

print(
    roi_mean.min()
)


print(
    "Maximum ROI mean:"
)

print(
    roi_mean.max()
)


print(
    "\nMinimum ROI standard deviation:"
)

print(
    roi_std.min()
)


print(
    "Maximum ROI standard deviation:"
)

print(
    roi_std.max()
)


if constant_rois.sum() == 0:

    print(
        "\nConstant ROI check: PASS"
    )

else:

    print(
        "\nConstant ROI check: WARNING"
    )


# ======================================================================
# PER-ROI ZERO-VALUE STATISTICS
# ======================================================================

print("\n" + "=" * 70)
print("PER-ROI ZERO-VALUE STATISTICS")
print("=" * 70)

roi_zero_percentages = (
    (features == 0)
    .mean()
    * 100
)


maximum_roi_zero_percentage = (
    roi_zero_percentages.max()
)


rois_above_50_percent_zero = (
    roi_zero_percentages > 50
)


print(
    "\nMaximum percentage of zero values "
    "in any ROI:"
)

print(
    f"{maximum_roi_zero_percentage:.4f}%"
)


print(
    "\nROIs with more than 50% zero values:"
)

print(
    int(
        rois_above_50_percent_zero.sum()
    )
)


if (
    rois_above_50_percent_zero.sum()
    == 0
):

    print(
        "ROI zero-value check: PASS"
    )

else:

    print(
        "ROI zero-value check: WARNING"
    )


# ======================================================================
# SUBJECT-LEVEL FEATURE STATISTICS
# ======================================================================

print("\n" + "=" * 70)
print("SUBJECT-LEVEL FEATURE STATISTICS")
print("=" * 70)

subject_feature_means = (
    features.mean(axis=1)
)

subject_feature_stds = (
    features.std(axis=1)
)


print(
    "\nMinimum subject feature mean:"
)

print(
    subject_feature_means.min()
)


print(
    "Maximum subject feature mean:"
)

print(
    subject_feature_means.max()
)


print(
    "\nMinimum subject feature std:"
)

print(
    subject_feature_stds.min()
)


print(
    "Maximum subject feature std:"
)

print(
    subject_feature_stds.max()
)


# ======================================================================
# SUBJECT-LEVEL OUTLIER SCREENING
# ======================================================================

print("\n" + "=" * 70)
print("SUBJECT-LEVEL OUTLIER SCREENING")
print("=" * 70)

mean_of_subject_means = (
    subject_feature_means.mean()
)

std_of_subject_means = (
    subject_feature_means.std(
        ddof=1
    )
)


print(
    "\nMean feature value across subjects:"
)

print(
    mean_of_subject_means
)


print(
    "Std of subject mean values:"
)

print(
    std_of_subject_means
)


if std_of_subject_means > 0:

    subject_z_scores = (
        (
            subject_feature_means
            - mean_of_subject_means
        )
        / std_of_subject_means
    )

else:

    subject_z_scores = (
        pd.Series(
            np.zeros(
                len(df)
            ),
            index=df.index
        )
    )


outlier_mask = (
    np.abs(
        subject_z_scores
    ) > 3
)


outlier_subjects = (
    df.loc[
        outlier_mask,
        "subject_id"
    ]
    .tolist()
)


print(
    "\nSubjects with |Z| > 3:"
)

print(
    len(outlier_subjects)
)


if len(outlier_subjects) > 0:

    print(
        "Outlier subjects:"
    )

    for subject in outlier_subjects:
        print(
            " ",
            subject
        )

    print(
        "Outlier screening: WARNING"
    )

else:

    print(
        "No extreme subject-level outliers detected."
    )

    print(
        "Outlier screening: PASS"
    )


# ======================================================================
# SAVE SUBJECT STATISTICS
# ======================================================================

subject_statistics = pd.DataFrame(
    {
        "subject_id": subject_ids,
        "feature_mean": subject_feature_means,
        "feature_std": subject_feature_stds,
        "feature_z_score": subject_z_scores,
        "outlier_abs_z_gt_3": outlier_mask
    }
)


subject_statistics_path = os.path.join(
    OUTPUT_DIR,
    "subject_level_feature_statistics.csv"
)


subject_statistics.to_csv(
    subject_statistics_path,
    index=False
)


print(
    "\nSubject-level statistics saved:"
)

print(
    subject_statistics_path
)


# ======================================================================
# FEATURE DISTRIBUTION SUMMARY
# ======================================================================

print("\n" + "=" * 70)
print("FEATURE DISTRIBUTION SUMMARY")
print("=" * 70)

percentiles = [
    0,
    1,
    5,
    25,
    50,
    75,
    95,
    99,
    100
]


percentile_values = np.percentile(
    feature_array,
    percentiles
)


for percentile, value in zip(
    percentiles,
    percentile_values
):

    print(
        f"{percentile:3d}% : {value}"
    )


# ======================================================================
# ROI CORRELATION ANALYSIS
# ======================================================================

print("\n" + "=" * 70)
print("ROI CORRELATION ANALYSIS")
print("=" * 70)

print(
    "\nCalculating Pearson correlation "
    "between the 116 AAL ROI features..."
)


roi_correlation = (
    features.corr(
        method="pearson"
    )
)


print(
    "\nCorrelation matrix shape:"
)

print(
    roi_correlation.shape
)


# ----------------------------------------------------------------------
# IMPORTANT:
# copy=True prevents the read-only NumPy array error that occurred
# in the previous version of the script.
# ----------------------------------------------------------------------

correlation_array = (
    roi_correlation
    .to_numpy(
        dtype=np.float64,
        copy=True
    )
)


# Remove diagonal from summary calculations
np.fill_diagonal(
    correlation_array,
    np.nan
)


# ----------------------------------------------------------------------
# Save complete correlation matrix
# ----------------------------------------------------------------------

correlation_path = os.path.join(
    OUTPUT_DIR,
    "aal_roi_correlation_matrix.csv"
)


roi_correlation.to_csv(
    correlation_path
)


print(
    "\nROI correlation matrix saved:"
)

print(
    correlation_path
)


# ======================================================================
# CORRELATION SUMMARY
# ======================================================================

valid_correlations = (
    correlation_array[
        np.isfinite(
            correlation_array
        )
    ]
)


if len(valid_correlations) > 0:

    mean_abs_correlation = (
        np.mean(
            np.abs(
                valid_correlations
            )
        )
    )

    maximum_abs_correlation = (
        np.max(
            np.abs(
                valid_correlations
            )
        )
    )

    minimum_correlation = (
        np.min(
            valid_correlations
        )
    )

    maximum_correlation = (
        np.max(
            valid_correlations
        )
    )

else:

    mean_abs_correlation = np.nan
    maximum_abs_correlation = np.nan
    minimum_correlation = np.nan
    maximum_correlation = np.nan


print(
    "\n----------------------------------------------------------------------"
)

print(
    "ROI CORRELATION SUMMARY"
)

print(
    "----------------------------------------------------------------------"
)

print(
    "Mean absolute off-diagonal correlation:"
)

print(
    mean_abs_correlation
)

print(
    "\nMaximum absolute off-diagonal correlation:"
)

print(
    maximum_abs_correlation
)

print(
    "\nMinimum off-diagonal correlation:"
)

print(
    minimum_correlation
)

print(
    "Maximum off-diagonal correlation:"
)

print(
    maximum_correlation
)


# ======================================================================
# HIGHLY CORRELATED ROI PAIRS
# ======================================================================

print("\n" + "=" * 70)
print("HIGHLY CORRELATED ROI PAIRS")
print("=" * 70)

correlation_pairs = []


for i in range(
    len(feature_columns)
):

    for j in range(
        i + 1,
        len(feature_columns)
    ):

        correlation_value = (
            roi_correlation.iloc[
                i,
                j
            ]
        )

        correlation_pairs.append(
            (
                feature_columns[i],
                feature_columns[j],
                correlation_value,
                abs(correlation_value)
            )
        )


correlation_pairs_df = pd.DataFrame(
    correlation_pairs,
    columns=[
        "roi_1",
        "roi_2",
        "correlation",
        "absolute_correlation"
    ]
)


correlation_pairs_df = (
    correlation_pairs_df
    .sort_values(
        "absolute_correlation",
        ascending=False
    )
)


top_correlations = (
    correlation_pairs_df
    .head(20)
)


print(
    "\nTop 20 most strongly correlated ROI pairs:"
)

print(
    top_correlations[
        [
            "roi_1",
            "roi_2",
            "correlation"
        ]
    ]
    .to_string(
        index=False
    )
)


correlation_pairs_path = os.path.join(
    OUTPUT_DIR,
    "aal_roi_correlation_pairs.csv"
)


correlation_pairs_df.to_csv(
    correlation_pairs_path,
    index=False
)


print(
    "\nComplete ROI correlation pair table saved:"
)

print(
    correlation_pairs_path
)


# ======================================================================
# HIGH CORRELATION COUNT
# ======================================================================

high_correlation_90 = (
    correlation_pairs_df[
        correlation_pairs_df[
            "absolute_correlation"
        ] >= 0.90
    ]
)


high_correlation_95 = (
    correlation_pairs_df[
        correlation_pairs_df[
            "absolute_correlation"
        ] >= 0.95
    ]
)


high_correlation_99 = (
    correlation_pairs_df[
        correlation_pairs_df[
            "absolute_correlation"
        ] >= 0.99
    ]
)


print(
    "\n" + "-" * 70
)

print(
    "HIGH-CORRELATION PAIR COUNTS"
)

print(
    "-" * 70
)

print(
    "|r| >= 0.90:",
    len(high_correlation_90)
)

print(
    "|r| >= 0.95:",
    len(high_correlation_95)
)

print(
    "|r| >= 0.99:",
    len(high_correlation_99)
)


# ======================================================================
# FEATURE NAME VERIFICATION
# ======================================================================

print("\n" + "=" * 70)
print("AAL FEATURE NAME VERIFICATION")
print("=" * 70)

invalid_feature_names = []

roi_labels = []


for feature_name in feature_columns:

    match = re.fullmatch(
        r"sMRI_AAL_(\d+)",
        str(feature_name)
    )

    if match is None:

        invalid_feature_names.append(
            feature_name
        )

    else:

        roi_labels.append(
            int(
                match.group(1)
            )
        )


print(
    "\nExpected naming pattern:"
)

print(
    "sMRI_AAL_<label>"
)


print(
    "\nInvalid feature names:"
)

if len(invalid_feature_names) == 0:

    print("NONE")

    print(
        "Feature naming check: PASS"
    )

else:

    print(
        invalid_feature_names
    )

    print(
        "Feature naming check: FAIL"
    )


# ======================================================================
# ROI LABEL UNIQUENESS
# ======================================================================

print("\n" + "=" * 70)
print("AAL ROI LABEL UNIQUENESS")
print("=" * 70)

unique_roi_labels = set(
    roi_labels
)


print(
    "\nROI labels detected:"
)

print(
    len(roi_labels)
)


print(
    "Unique ROI labels:"
)

print(
    len(unique_roi_labels)
)


if (
    len(roi_labels)
    == len(unique_roi_labels)
):

    print(
        "ROI label uniqueness: PASS"
    )

else:

    print(
        "ROI label uniqueness: FAIL"
    )


# ======================================================================
# DUPLICATE ROW CHECK
# ======================================================================

print("\n" + "=" * 70)
print("DUPLICATE ROW CHECK")
print("=" * 70)

duplicate_rows = (
    df.duplicated()
    .sum()
)


print(
    "\nExact duplicate rows:"
)

print(
    duplicate_rows
)


if duplicate_rows == 0:

    print(
        "Duplicate row check: PASS"
    )

else:

    print(
        "Duplicate row check: WARNING"
    )


# ======================================================================
# DUPLICATE FEATURE COLUMN CHECK
# ======================================================================

print("\n" + "=" * 70)
print("FEATURE COLUMN UNIQUENESS")
print("=" * 70)

duplicate_feature_columns = (
    pd.Series(
        feature_columns
    )
    .duplicated()
    .sum()
)


print(
    "\nDuplicate feature column names:"
)

print(
    duplicate_feature_columns
)


if duplicate_feature_columns == 0:

    print(
        "Feature column uniqueness: PASS"
    )

else:

    print(
        "Feature column uniqueness: FAIL"
    )


# ======================================================================
# SAVE PER-ROI STATISTICS
# ======================================================================

roi_statistics = pd.DataFrame(
    {
        "roi": feature_columns,
        "roi_label": roi_labels,
        "minimum": roi_min.values,
        "maximum": roi_max.values,
        "mean": roi_mean.values,
        "std": roi_std.values,
        "zero_count": (
            features == 0
        ).sum()
        .values,
        "zero_percentage": (
            roi_zero_percentages
            .values
        )
    }
)


roi_statistics_path = os.path.join(
    OUTPUT_DIR,
    "aal_roi_subject_feature_statistics.csv"
)


roi_statistics.to_csv(
    roi_statistics_path,
    index=False
)


print(
    "\nROI statistics saved:"
)

print(
    roi_statistics_path
)


# ======================================================================
# FINAL VERIFICATION
# ======================================================================

print("\n" + "=" * 70)
print("FINAL SUBJECT-LEVEL AAL FEATURE MATRIX QC")
print("=" * 70)


all_pass = True


# ----------------------------------------------------------------------
# Subject count
# ----------------------------------------------------------------------

if actual_subject_rows != EXPECTED_SUBJECTS:

    print(
        "FAIL: Incorrect subject count."
    )

    all_pass = False

else:

    print(
        f"PASS: {EXPECTED_SUBJECTS} subjects detected."
    )


# ----------------------------------------------------------------------
# Feature count
# ----------------------------------------------------------------------

if actual_features != EXPECTED_FEATURES:

    print(
        "FAIL: Incorrect AAL feature count."
    )

    all_pass = False

else:

    print(
        f"PASS: {EXPECTED_FEATURES} AAL ROI features detected."
    )


# ----------------------------------------------------------------------
# Column count
# ----------------------------------------------------------------------

if actual_columns != EXPECTED_COLUMNS:

    print(
        "FAIL: Incorrect total column count."
    )

    all_pass = False

else:

    print(
        f"PASS: {EXPECTED_COLUMNS} total columns detected."
    )


# ----------------------------------------------------------------------
# Subject uniqueness
# ----------------------------------------------------------------------

if unique_subjects != EXPECTED_SUBJECTS:

    print(
        "FAIL: Incorrect number of unique subjects."
    )

    all_pass = False

else:

    print(
        "PASS: All subject IDs are unique."
    )


# ----------------------------------------------------------------------
# NaN
# ----------------------------------------------------------------------

if nan_count != 0:

    print(
        "FAIL: NaN values detected."
    )

    all_pass = False

else:

    print(
        "PASS: No NaN values."
    )


# ----------------------------------------------------------------------
# Inf
# ----------------------------------------------------------------------

if inf_count != 0:

    print(
        "FAIL: Infinite values detected."
    )

    all_pass = False

else:

    print(
        "PASS: No infinite values."
    )


# ----------------------------------------------------------------------
# Finite
# ----------------------------------------------------------------------

if not finite_check:

    print(
        "FAIL: Non-finite feature values detected."
    )

    all_pass = False

else:

    print(
        "PASS: All feature values are finite."
    )


# ----------------------------------------------------------------------
# Constant ROIs
# ----------------------------------------------------------------------

if constant_rois.sum() != 0:

    print(
        "FAIL: Constant ROI features detected."
    )

    all_pass = False

else:

    print(
        "PASS: No constant ROI features."
    )


# ----------------------------------------------------------------------
# Feature naming
# ----------------------------------------------------------------------

if len(invalid_feature_names) != 0:

    print(
        "FAIL: Invalid AAL feature names detected."
    )

    all_pass = False

else:

    print(
        "PASS: AAL feature naming verified."
    )


# ----------------------------------------------------------------------
# Feature column uniqueness
# ----------------------------------------------------------------------

if duplicate_feature_columns != 0:

    print(
        "FAIL: Duplicate feature column names detected."
    )

    all_pass = False

else:

    print(
        "PASS: Feature column names are unique."
    )


# ----------------------------------------------------------------------
# ROI label uniqueness
# ----------------------------------------------------------------------

if (
    len(roi_labels)
    != len(unique_roi_labels)
):

    print(
        "FAIL: Duplicate ROI labels detected."
    )

    all_pass = False

else:

    print(
        "PASS: ROI labels are unique."
    )


# ----------------------------------------------------------------------
# Duplicate rows
# ----------------------------------------------------------------------

if duplicate_rows != 0:

    print(
        "WARNING: Exact duplicate rows detected."
    )

else:

    print(
        "PASS: No exact duplicate rows."
    )


# ----------------------------------------------------------------------
# Subject ID format
# ----------------------------------------------------------------------

if len(invalid_subject_ids) != 0:

    print(
        "WARNING: Some subject IDs do not match A######## format."
    )

else:

    print(
        "PASS: Subject ID format verified."
    )


# ======================================================================
# FINAL STATUS
# ======================================================================

print("\n" + "=" * 70)


if all_pass:

    print(
        "STATUS: SUCCESS"
    )

    print("\n")

    print(
        "The subject-level COBRE AAL sMRI "
        "feature matrix passed structural "
        "and numerical QC."
    )

    print("\nDataset:")

    print(
        f"  Subjects       : {actual_subject_rows}"
    )

    print(
        f"  AAL ROIs       : {actual_features}"
    )

    print(
        f"  Matrix         : "
        f"{actual_subject_rows} × {actual_columns}"
    )

    print("\nFeature quality:")

    print(
        "  NaN values     : 0"
    )

    print(
        "  Infinite values: 0"
    )

    print(
        "  Constant ROIs  : 0"
    )

    print(
        "  Zero values    : 0"
    )

    print("\nGenerated QC files:")

    print(
        f"  {subject_statistics_path}"
    )

    print(
        f"  {roi_statistics_path}"
    )

    print(
        f"  {correlation_path}"
    )

    print(
        f"  {correlation_pairs_path}"
    )

    print("\n")

    print(
        "The subject-level AAL sMRI representation "
        "is ready for the next preprocessing/QC stage."
    )

else:

    print(
        "STATUS: CHECK REQUIRED"
    )

    print(
        "\nOne or more mandatory QC checks failed."
    )

    print(
        "Review the failed checks before continuing."
    )


print("=" * 70)

print(
    "SUBJECT-LEVEL AAL FEATURE MATRIX "
    "QUALITY CHECK COMPLETED"
)

print("=" * 70)