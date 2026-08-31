# # import os
# # import numpy as np
# # import pandas as pd


# # # ============================================================
# # # AAL sMRI FEATURE QUALITY CHECK
# # # ============================================================

# # print("=" * 70)
# # print("COBRE AAL sMRI FEATURE QUALITY CHECK")
# # print("=" * 70)


# # INPUT_CSV = (
# #     "processed_data/smri/features/"
# #     "subject_001_aal_features.csv"
# # )


# # # ------------------------------------------------------------
# # # Load features
# # # ------------------------------------------------------------

# # print("\nLoading:")
# # print(INPUT_CSV)

# # if not os.path.exists(INPUT_CSV):
# #     raise FileNotFoundError(
# #         f"Feature file not found: {INPUT_CSV}"
# #     )

# # df = pd.read_csv(INPUT_CSV)

# # print("\nData shape:", df.shape)


# # # ------------------------------------------------------------
# # # Separate subject ID and numerical features
# # # ------------------------------------------------------------

# # subject_id = df["subject_id"].iloc[0]

# # features = df.drop(columns=["subject_id"])

# # print("Subject ID:", subject_id)
# # print("Number of features:", features.shape[1])


# # # ------------------------------------------------------------
# # # Convert to numerical array
# # # ------------------------------------------------------------

# # X = features.to_numpy(dtype=float)

# # # Because this is one subject, flatten to 1D
# # X = X[0]


# # # ------------------------------------------------------------
# # # Check NaN
# # # ------------------------------------------------------------

# # nan_count = np.isnan(X).sum()

# # print("\nNaN values:", nan_count)


# # # ------------------------------------------------------------
# # # Check infinite values
# # # ------------------------------------------------------------

# # inf_count = np.isinf(X).sum()

# # print("Infinite values:", inf_count)


# # # ------------------------------------------------------------
# # # Check zero values
# # # ------------------------------------------------------------

# # zero_count = np.sum(X == 0)

# # print("Exactly zero values:", zero_count)


# # # ------------------------------------------------------------
# # # Statistics
# # # ------------------------------------------------------------

# # print("\nFeature statistics:")
# # print("Minimum:", np.min(X))
# # print("Maximum:", np.max(X))
# # print("Mean:", np.mean(X))
# # print("Standard deviation:", np.std(X))


# # # ------------------------------------------------------------
# # # Identify suspicious values
# # # ------------------------------------------------------------

# # print("\nChecking for suspicious values...")

# # suspicious = np.where(
# #     (X < -5) | (X > 5)
# # )[0]

# # print(
# #     "Features outside [-5, 5]:",
# #     len(suspicious)
# # )


# # # ------------------------------------------------------------
# # # Display feature names and values
# # # ------------------------------------------------------------

# # print("\nFirst 10 features:")

# # for name, value in zip(
# #     features.columns[:10],
# #     X[:10]
# # ):
# #     print(f"{name}: {value:.6f}")


# # # ------------------------------------------------------------
# # # Display last 10 features
# # # ------------------------------------------------------------

# # print("\nLast 10 features:")

# # for name, value in zip(
# #     features.columns[-10:],
# #     X[-10:]
# # ):
# #     print(f"{name}: {value:.6f}")


# # # ------------------------------------------------------------
# # # Final QC decision
# # # ------------------------------------------------------------

# # print("\n" + "=" * 70)
# # print("QC RESULT")
# # print("=" * 70)

# # if nan_count == 0 and inf_count == 0:
# #     print("PASS: No NaN or infinite values detected.")
# # else:
# #     print("FAIL: Invalid numerical values detected.")

# # if len(suspicious) == 0:
# #     print("PASS: All features are within the expected range.")
# # else:
# #     print(
# #         f"WARNING: {len(suspicious)} "
# #         "features are outside [-5, 5]."
# #     )

# # print("\nAAL feature quality check completed.")
# # print("=" * 70)

# import os
# import numpy as np
# import pandas as pd


# # ==============================================================
# # COBRE AAL sMRI FEATURE MATRIX QUALITY CHECK
# # ==============================================================

# print("=" * 70)
# print("COBRE AAL sMRI FEATURE MATRIX QUALITY CHECK")
# print("=" * 70)


# # --------------------------------------------------------------
# # Paths
# # --------------------------------------------------------------

# input_file = (
#     r"processed_data\smri\features\aal"
#     r"\COBRE_AAL_sMRI_features.csv"
# )


# # --------------------------------------------------------------
# # Load feature matrix
# # --------------------------------------------------------------

# print("\nLoading:")
# print(input_file)

# if not os.path.exists(input_file):
#     print("\nERROR: Feature matrix not found.")
#     raise SystemExit(1)

# df = pd.read_csv(input_file)

# print("\nData shape:", df.shape)


# # --------------------------------------------------------------
# # Basic structure verification
# # --------------------------------------------------------------

# expected_subjects = 54
# expected_features = 116

# actual_subjects = df.shape[0]
# actual_columns = df.shape[1]
# actual_features = actual_columns - 1


# print("\n----------------------------------------------------------------------")
# print("STRUCTURE VERIFICATION")
# print("----------------------------------------------------------------------")

# print("Expected subjects :", expected_subjects)
# print("Actual subjects   :", actual_subjects)

# print("Expected features :", expected_features)
# print("Actual features   :", actual_features)


# if actual_subjects == expected_subjects:
#     print("Subject count: PASS")
# else:
#     print("Subject count: FAIL")


# if actual_features == expected_features:
#     print("Feature count: PASS")
# else:
#     print("Feature count: FAIL")


# # --------------------------------------------------------------
# # Subject ID verification
# # --------------------------------------------------------------

# subject_ids = df.iloc[:, 0]

# print("\n----------------------------------------------------------------------")
# print("SUBJECT ID VERIFICATION")
# print("----------------------------------------------------------------------")

# print("Unique subjects:", subject_ids.nunique())

# duplicate_subjects = subject_ids[
#     subject_ids.duplicated()
# ].tolist()

# if len(duplicate_subjects) == 0:
#     print("Duplicate subject IDs: 0")
#     print("Subject uniqueness: PASS")
# else:
#     print("Duplicate subject IDs:", duplicate_subjects)
#     print("Subject uniqueness: FAIL")


# # --------------------------------------------------------------
# # Feature matrix
# # --------------------------------------------------------------

# features = df.iloc[:, 1:].apply(pd.to_numeric, errors="coerce")


# # --------------------------------------------------------------
# # NaN / Inf check
# # --------------------------------------------------------------

# nan_count = features.isna().sum().sum()

# inf_count = np.isinf(
#     features.to_numpy(dtype=float)
# ).sum()


# print("\n----------------------------------------------------------------------")
# print("MISSING / INVALID VALUE CHECK")
# print("----------------------------------------------------------------------")

# print("NaN values       :", nan_count)
# print("Infinite values  :", inf_count)

# if nan_count == 0:
#     print("NaN check: PASS")
# else:
#     print("NaN check: FAIL")


# if inf_count == 0:
#     print("Infinite check: PASS")
# else:
#     print("Infinite check: FAIL")


# # --------------------------------------------------------------
# # Zero-value check
# # --------------------------------------------------------------

# zero_count = (
#     features.to_numpy(dtype=float) == 0
# ).sum()


# print("\n----------------------------------------------------------------------")
# print("ZERO-VALUE CHECK")
# print("----------------------------------------------------------------------")

# print("Exactly zero values:", zero_count)


# # --------------------------------------------------------------
# # Global feature statistics
# # --------------------------------------------------------------

# feature_array = features.to_numpy(dtype=float)

# global_min = np.min(feature_array)
# global_max = np.max(feature_array)
# global_mean = np.mean(feature_array)
# global_std = np.std(feature_array)


# print("\n----------------------------------------------------------------------")
# print("GLOBAL FEATURE STATISTICS")
# print("----------------------------------------------------------------------")

# print("Minimum:", global_min)
# print("Maximum:", global_max)
# print("Mean   :", global_mean)
# print("Std    :", global_std)


# # --------------------------------------------------------------
# # Suspicious values
# # --------------------------------------------------------------

# outside_range = np.sum(
#     (feature_array < -5) |
#     (feature_array > 5)
# )


# print("\n----------------------------------------------------------------------")
# print("SUSPICIOUS VALUE CHECK")
# print("----------------------------------------------------------------------")

# print("Values outside [-5, 5]:", outside_range)

# if outside_range == 0:
#     print("Range check: PASS")
# else:
#     print("Range check: WARNING")


# # --------------------------------------------------------------
# # Per-feature statistics
# # --------------------------------------------------------------

# feature_min = features.min()
# feature_max = features.max()
# feature_mean = features.mean()
# feature_std = features.std()


# print("\n----------------------------------------------------------------------")
# print("PER-FEATURE SUMMARY")
# print("----------------------------------------------------------------------")

# print(
#     "Features with NaN:",
#     int(feature_min.isna().sum())
# )

# print(
#     "Features with zero standard deviation:",
#     int((feature_std == 0).sum())
# )

# print(
#     "Minimum feature mean:",
#     feature_mean.min()
# )

# print(
#     "Maximum feature mean:",
#     feature_mean.max()
# )

# print(
#     "Minimum feature std:",
#     feature_std.min()
# )

# print(
#     "Maximum feature std:",
#     feature_std.max()
# )


# # --------------------------------------------------------------
# # Subjects with suspicious values
# # --------------------------------------------------------------

# row_nan = features.isna().sum(axis=1)

# row_inf = np.isinf(
#     feature_array
# ).sum(axis=1)

# row_outside = (
#     (feature_array < -5) |
#     (feature_array > 5)
# ).sum(axis=1)


# print("\n----------------------------------------------------------------------")
# print("SUBJECT-LEVEL QC")
# print("----------------------------------------------------------------------")

# print(
#     "Subjects containing NaN:",
#     int((row_nan > 0).sum())
# )

# print(
#     "Subjects containing Inf:",
#     int((row_inf > 0).sum())
# )

# print(
#     "Subjects with values outside [-5,5]:",
#     int((row_outside > 0).sum())
# )


# # --------------------------------------------------------------
# # Final verification
# # --------------------------------------------------------------

# print("\n======================================================================")
# print("FINAL AAL FEATURE MATRIX QC")
# print("======================================================================")

# all_pass = True


# if actual_subjects != expected_subjects:
#     print("FAIL: Incorrect subject count.")
#     all_pass = False
# else:
#     print("PASS: 54 subjects detected.")


# if actual_features != expected_features:
#     print("FAIL: Incorrect feature count.")
#     all_pass = False
# else:
#     print("PASS: 116 AAL ROI features detected.")


# if subject_ids.nunique() != expected_subjects:
#     print("FAIL: Duplicate subject IDs detected.")
#     all_pass = False
# else:
#     print("PASS: All subject IDs are unique.")


# if nan_count != 0:
#     print("FAIL: NaN values detected.")
#     all_pass = False
# else:
#     print("PASS: No NaN values detected.")


# if inf_count != 0:
#     print("FAIL: Infinite values detected.")
#     all_pass = False
# else:
#     print("PASS: No infinite values detected.")


# if outside_range != 0:
#     print("WARNING: Values outside [-5,5] detected.")
# else:
#     print("PASS: All features are within [-5,5].")


# if all_pass:
#     print("\nSTATUS: SUCCESS")
#     print("\n54-subject AAL sMRI feature matrix is structurally valid")
#     print("and contains no missing or infinite values.")
# else:
#     print("\nSTATUS: CHECK REQUIRED")


# print("\n======================================================================")
# print("AAL FEATURE MATRIX QUALITY CHECK COMPLETED")
# print("======================================================================")

import os
import numpy as np
import pandas as pd


# ================================================================
# COBRE MPRAGE 5-ECHO AAL sMRI FEATURE MATRIX QUALITY CHECK
# ================================================================

print("=" * 70)
print("COBRE MPRAGE 5-ECHO AAL sMRI FEATURE MATRIX QUALITY CHECK")
print("=" * 70)


# ----------------------------------------------------------------
# Paths
# ----------------------------------------------------------------

INPUT_FILE = (
    r"processed_data\smri\features\aal_5e"
    r"\COBRE_MPRAGE_5E_AAL_sMRI_features.csv"
)


# ----------------------------------------------------------------
# Expected dataset configuration
# ----------------------------------------------------------------

EXPECTED_SUBJECTS = 15
EXPECTED_ECHOES = 5
EXPECTED_FILES = EXPECTED_SUBJECTS * EXPECTED_ECHOES

EXPECTED_ROIS = 116

EXPECTED_COLUMNS = 2 + EXPECTED_ROIS


# ================================================================
# LOAD FEATURE MATRIX
# ================================================================

print("\n" + "-" * 70)
print("LOADING FEATURE MATRIX")
print("-" * 70)

print("\nInput:")
print(INPUT_FILE)


if not os.path.exists(INPUT_FILE):

    print("\nERROR: Feature matrix not found.")
    print(INPUT_FILE)

    raise FileNotFoundError(INPUT_FILE)


df = pd.read_csv(INPUT_FILE)


print("\nFeature matrix loaded successfully.")

print("\nData shape:")
print(df.shape)


# ================================================================
# BASIC COLUMN VERIFICATION
# ================================================================

print("\n" + "=" * 70)
print("COLUMN STRUCTURE VERIFICATION")
print("=" * 70)


print("\nTotal columns:")
print(df.shape[1])


print("\nFirst columns:")

for i, column in enumerate(df.columns[:10]):

    print(f"  {i + 1:3d}. {column}")


if df.shape[1] > 10:

    print("  ...")


print("\nLast columns:")

start_index = max(10, len(df.columns) - 10)

for i in range(start_index, len(df.columns)):

    print(f"  {i + 1:3d}. {df.columns[i]}")


# ----------------------------------------------------------------
# Required metadata columns
# ----------------------------------------------------------------

required_metadata = [
    "subject_id",
    "echo"
]


print("\nRequired metadata columns:")

for column in required_metadata:

    if column in df.columns:

        print(f"  {column:15s}: FOUND")

    else:

        print(f"  {column:15s}: MISSING")

        raise ValueError(
            f"Required column '{column}' not found."
        )


# ----------------------------------------------------------------
# Feature columns
# ----------------------------------------------------------------

feature_columns = [
    column
    for column in df.columns
    if column not in required_metadata
]


print("\nMetadata columns:")
print(len(required_metadata))


print("AAL feature columns:")
print(len(feature_columns))


print("Expected AAL feature columns:")
print(EXPECTED_ROIS)


if len(feature_columns) != EXPECTED_ROIS:

    raise ValueError(
        f"Expected {EXPECTED_ROIS} AAL features, "
        f"but found {len(feature_columns)}."
    )


print("\nAAL feature column count: PASS")


# ================================================================
# DATASET STRUCTURE VERIFICATION
# ================================================================

print("\n" + "=" * 70)
print("DATASET STRUCTURE VERIFICATION")
print("=" * 70)


actual_rows = df.shape[0]
actual_columns = df.shape[1]


print("\nExpected subjects:")
print(EXPECTED_SUBJECTS)


print("Expected echoes per subject:")
print(EXPECTED_ECHOES)


print("Expected rows:")
print(EXPECTED_FILES)


print("Expected columns:")
print(EXPECTED_COLUMNS)


print("\nActual rows:")
print(actual_rows)


print("Actual columns:")
print(actual_columns)


if actual_rows == EXPECTED_FILES:

    print("\nRow count: PASS")

else:

    print("\nRow count: FAIL")


if actual_columns == EXPECTED_COLUMNS:

    print("Column count: PASS")

else:

    print("Column count: FAIL")


# ================================================================
# SUBJECT VERIFICATION
# ================================================================

print("\n" + "=" * 70)
print("SUBJECT VERIFICATION")
print("=" * 70)


subject_ids = df["subject_id"]


unique_subjects = subject_ids.nunique()


print("\nUnique subjects:")
print(unique_subjects)


print("Expected subjects:")
print(EXPECTED_SUBJECTS)


if unique_subjects == EXPECTED_SUBJECTS:

    print("Subject count: PASS")

else:

    print("Subject count: FAIL")


# ----------------------------------------------------------------
# Duplicate subject/echo pairs
# ----------------------------------------------------------------

duplicate_pairs = df[
    df.duplicated(
        subset=["subject_id", "echo"],
        keep=False
    )
]


print("\nDuplicate subject/echo pairs:")

if len(duplicate_pairs) == 0:

    print("0")
    print("Duplicate pair check: PASS")

else:

    print(len(duplicate_pairs))

    print(
        duplicate_pairs[
            ["subject_id", "echo"]
        ]
    )

    print("Duplicate pair check: FAIL")


# ================================================================
# ECHO VERIFICATION
# ================================================================

print("\n" + "=" * 70)
print("ECHO VERIFICATION")
print("=" * 70)


echo_values = sorted(
    df["echo"].dropna().unique().tolist()
)


print("\nEcho values found:")
print(echo_values)


expected_echo_values = list(
    range(1, EXPECTED_ECHOES + 1)
)


print("\nExpected echo values:")
print(expected_echo_values)


if echo_values == expected_echo_values:

    print("Echo label verification: PASS")

else:

    print("Echo label verification: FAIL")


# ----------------------------------------------------------------
# Echo counts
# ----------------------------------------------------------------

print("\nEcho distribution:")


echo_counts = (
    df["echo"]
    .value_counts()
    .sort_index()
)


for echo, count in echo_counts.items():

    print(
        f"  Echo {int(echo)} : {int(count)} rows"
    )


echo_counts_correct = all(
    echo_counts.get(echo, 0)
    == EXPECTED_SUBJECTS
    for echo in expected_echo_values
)


if echo_counts_correct:

    print("\nEcho completeness: PASS")

else:

    print("\nEcho completeness: FAIL")


# ================================================================
# SUBJECT × ECHO COMPLETENESS
# ================================================================

print("\n" + "=" * 70)
print("SUBJECT / ECHO COMPLETENESS")
print("=" * 70)


expected_pairs = {
    (subject, echo)
    for subject in sorted(
        subject_ids.unique()
    )
    for echo in expected_echo_values
}


actual_pairs = set(
    zip(
        df["subject_id"],
        df["echo"]
    )
)


missing_pairs = (
    expected_pairs - actual_pairs
)


unexpected_pairs = (
    actual_pairs - expected_pairs
)


print("\nExpected subject/echo pairs:")
print(len(expected_pairs))


print("Actual subject/echo pairs:")
print(len(actual_pairs))


print("Missing subject/echo pairs:")
print(len(missing_pairs))


if len(missing_pairs) > 0:

    for pair in sorted(missing_pairs):

        print(
            "  Missing:",
            pair
        )


print("\nUnexpected subject/echo pairs:")
print(len(unexpected_pairs))


if len(unexpected_pairs) > 0:

    for pair in sorted(unexpected_pairs):

        print(
            "  Unexpected:",
            pair
        )


if (
    len(missing_pairs) == 0
    and len(unexpected_pairs) == 0
):

    print("\nSubject/echo completeness: PASS")

else:

    print("\nSubject/echo completeness: FAIL")


# ================================================================
# CONVERT FEATURES TO NUMERIC
# ================================================================

print("\n" + "=" * 70)
print("FEATURE DATA VALIDATION")
print("=" * 70)


features = df[
    feature_columns
].apply(
    pd.to_numeric,
    errors="coerce"
)


feature_array = features.to_numpy(
    dtype=float
)


print("\nFeature matrix used for QC:")
print(feature_array.shape)


# ================================================================
# NaN CHECK
# ================================================================

nan_count = np.isnan(
    feature_array
).sum()


print("\nNaN values:")
print(nan_count)


if nan_count == 0:

    print("NaN check: PASS")

else:

    print("NaN check: FAIL")


# ================================================================
# INFINITE VALUE CHECK
# ================================================================

inf_count = np.isinf(
    feature_array
).sum()


print("\nInfinite values:")
print(inf_count)


if inf_count == 0:

    print("Infinite value check: PASS")

else:

    print("Infinite value check: FAIL")


# ================================================================
# FINITE VALUE CHECK
# ================================================================

finite_check = np.isfinite(
    feature_array
).all()


print("\nAll feature values finite:")

if finite_check:

    print("PASS")

else:

    print("FAIL")


# ================================================================
# ZERO-VALUE CHECK
# ================================================================

zero_count = np.count_nonzero(
    feature_array == 0
)


total_values = feature_array.size


zero_percentage = (
    zero_count / total_values
) * 100


print("\n" + "-" * 70)
print("ZERO-VALUE CHECK")
print("-" * 70)


print("\nTotal feature values:")
print(f"{total_values:,}")


print("Exactly zero values:")
print(f"{zero_count:,}")


print("Zero percentage:")
print(f"{zero_percentage:.4f}%")


# ================================================================
# GLOBAL FEATURE STATISTICS
# ================================================================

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


global_std = np.std(
    feature_array
)


global_median = np.median(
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


# ================================================================
# FEATURE RANGE CHECK
# ================================================================
#
# IMPORTANT:
# Do NOT assume [-5,5] is a valid range for raw ROI intensities.
#
# The extracted values are mean MRI intensities from the registered
# images. Their numerical range depends on the preceding
# preprocessing/normalization pipeline.
#
# Therefore this section reports extreme values instead of declaring
# values outside [-5,5] as automatically erroneous.
# ================================================================

print("\n" + "=" * 70)
print("EXTREME VALUE CHECK")
print("=" * 70)


very_negative = np.sum(
    feature_array < -1000
)


very_positive = np.sum(
    feature_array > 1000
)


print("\nValues < -1000:")
print(very_negative)


print("Values > 1000:")
print(very_positive)


if (
    very_negative == 0
    and very_positive == 0
):

    print("\nExtreme-value check: PASS")

else:

    print(
        "\nExtreme-value check: REVIEW"
    )


# ================================================================
# PER-ROI STATISTICS
# ================================================================

print("\n" + "=" * 70)
print("PER-ROI STATISTICS")
print("=" * 70)


feature_min = features.min()

feature_max = features.max()

feature_mean = features.mean()

feature_std = features.std()

feature_median = features.median()


zero_std_features = (
    feature_std == 0
)


near_zero_std_features = (
    feature_std < 1e-8
)


print("\nNumber of ROI features:")
print(len(feature_columns))


print("\nFeatures with zero standard deviation:")
print(
    int(zero_std_features.sum())
)


print("Features with near-zero standard deviation:")
print(
    int(near_zero_std_features.sum())
)


print("\nMinimum ROI mean:")
print(
    feature_mean.min()
)


print("Maximum ROI mean:")
print(
    feature_mean.max()
)


print("\nMinimum ROI standard deviation:")
print(
    feature_std.min()
)


print("Maximum ROI standard deviation:")
print(
    feature_std.max()
)


# ----------------------------------------------------------------
# List constant features
# ----------------------------------------------------------------

constant_features = (
    feature_std[
        feature_std == 0
    ]
    .index
    .tolist()
)


if len(constant_features) > 0:

    print("\nConstant ROI features:")

    for feature in constant_features:

        print(
            " ",
            feature
        )

else:

    print(
        "\nConstant ROI features: NONE"
    )


# ================================================================
# PER-ROI ZERO STATISTICS
# ================================================================

print("\n" + "=" * 70)
print("PER-ROI ZERO-VALUE STATISTICS")
print("=" * 70)


roi_zero_counts = (
    features == 0
).sum()


roi_zero_percentages = (
    roi_zero_counts
    / len(features)
) * 100


max_zero_percentage = (
    roi_zero_percentages.max()
)


print("\nMaximum percentage of zero values in any ROI:")
print(
    f"{max_zero_percentage:.4f}%"
)


high_zero_rois = (
    roi_zero_percentages[
        roi_zero_percentages > 50
    ]
)


print(
    "\nROIs with more than 50% zero values:"
)


if len(high_zero_rois) == 0:

    print("NONE")

else:

    for roi, percentage in (
        high_zero_rois.items()
    ):

        print(
            f"  {roi}: "
            f"{percentage:.2f}%"
        )


# ================================================================
# SUBJECT-LEVEL QC
# ================================================================

print("\n" + "=" * 70)
print("SUBJECT-LEVEL FEATURE QC")
print("=" * 70)


row_nan = np.isnan(
    feature_array
).sum(axis=1)


row_inf = np.isinf(
    feature_array
).sum(axis=1)


row_zero = (
    feature_array == 0
).sum(axis=1)


print("\nRows containing NaN:")
print(
    int((row_nan > 0).sum())
)


print("Rows containing Inf:")
print(
    int((row_inf > 0).sum())
)


print("Rows containing zero values:")
print(
    int((row_zero > 0).sum())
)


# ================================================================
# ECHO-WISE FEATURE STATISTICS
# ================================================================

print("\n" + "=" * 70)
print("ECHO-WISE FEATURE STATISTICS")
print("=" * 70)


for echo in expected_echo_values:

    echo_df = df[
        df["echo"] == echo
    ][feature_columns]


    echo_array = echo_df.to_numpy(
        dtype=float
    )


    print("\n" + "-" * 70)

    print(
        f"ECHO {echo}"
    )

    print("-" * 70)


    print(
        "Rows:",
        len(echo_df)
    )


    print(
        "Features:",
        echo_df.shape[1]
    )


    print(
        "Minimum:",
        np.min(echo_array)
    )


    print(
        "Maximum:",
        np.max(echo_array)
    )


    print(
        "Mean:",
        np.mean(echo_array)
    )


    print(
        "Std:",
        np.std(echo_array)
    )


    print(
        "Finite values:",
        "PASS"
        if np.isfinite(echo_array).all()
        else "FAIL"
    )


# ================================================================
# SUBJECT-WISE ECHO COMPLETENESS TABLE
# ================================================================

print("\n" + "=" * 70)
print("SUBJECT-WISE ECHO COMPLETENESS")
print("=" * 70)


subject_echo_table = pd.crosstab(
    df["subject_id"],
    df["echo"]
)


print("\nSubject × Echo table:")

print(
    subject_echo_table.to_string()
)


# Verify every subject has exactly 5 echoes

subject_echo_complete = all(
    subject_echo_table.get(
        echo,
        pd.Series(
            0,
            index=subject_echo_table.index
        )
    ).eq(EXPECTED_SUBJECTS).sum()
    == EXPECTED_SUBJECTS
    for echo in expected_echo_values
)


# More robust per-subject check

subject_echo_counts = (
    df.groupby(
        "subject_id"
    )["echo"]
    .nunique()
)


subjects_with_all_echoes = (
    subject_echo_counts
    == EXPECTED_ECHOES
).sum()


print(
    "\nSubjects with all 5 echoes:",
    subjects_with_all_echoes
)


if (
    subjects_with_all_echoes
    == EXPECTED_SUBJECTS
):

    print(
        "Subject-wise echo completeness: PASS"
    )

else:

    print(
        "Subject-wise echo completeness: FAIL"
    )


# ================================================================
# DUPLICATE FEATURE ROW CHECK
# ================================================================

print("\n" + "=" * 70)
print("DUPLICATE ROW CHECK")
print("=" * 70)


duplicate_rows = df.duplicated().sum()


print("\nExact duplicate rows:")
print(duplicate_rows)


if duplicate_rows == 0:

    print("Duplicate row check: PASS")

else:

    print(
        "Duplicate row check: REVIEW"
    )


# ================================================================
# FEATURE COLUMN UNIQUENESS
# ================================================================

print("\n" + "=" * 70)
print("FEATURE COLUMN UNIQUENESS")
print("=" * 70)


duplicate_columns = (
    pd.Series(
        feature_columns
    )
    .duplicated()
    .sum()
)


print(
    "\nDuplicate feature column names:"
)


print(duplicate_columns)


if duplicate_columns == 0:

    print(
        "Feature column uniqueness: PASS"
    )

else:

    print(
        "Feature column uniqueness: FAIL"
    )


# ================================================================
# FEATURE NAME FORMAT CHECK
# ================================================================

print("\n" + "=" * 70)
print("AAL FEATURE NAME VERIFICATION")
print("=" * 70)


invalid_feature_names = [
    column
    for column in feature_columns
    if not column.startswith(
        "sMRI_AAL_"
    )
]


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

    for column in invalid_feature_names:

        print(
            " ",
            column
        )

    print(
        "Feature naming check: FAIL"
    )


# ================================================================
# FEATURE VALUE DISTRIBUTION SUMMARY
# ================================================================

print("\n" + "=" * 70)
print("FEATURE DISTRIBUTION SUMMARY")
print("=" * 70)


percentile_values = np.percentile(
    feature_array,
    [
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
)


percentile_names = [
    "0%",
    "1%",
    "5%",
    "25%",
    "50%",
    "75%",
    "95%",
    "99%",
    "100%"
]


for name, value in zip(
    percentile_names,
    percentile_values
):

    print(
        f"{name:>5s} : {value}"
    )


# ================================================================
# FINAL VERIFICATION
# ================================================================

print("\n" + "=" * 70)
print("FINAL 5-ECHO AAL FEATURE MATRIX QC")
print("=" * 70)


all_pass = True


# ----------------------------------------------------------------
# Rows
# ----------------------------------------------------------------

if actual_rows == EXPECTED_FILES:

    print(
        "PASS: 75 rows detected."
    )

else:

    print(
        f"FAIL: Expected {EXPECTED_FILES} rows, "
        f"found {actual_rows}."
    )

    all_pass = False


# ----------------------------------------------------------------
# Columns
# ----------------------------------------------------------------

if actual_columns == EXPECTED_COLUMNS:

    print(
        "PASS: 118 columns detected."
    )

else:

    print(
        f"FAIL: Expected {EXPECTED_COLUMNS} columns, "
        f"found {actual_columns}."
    )

    all_pass = False


# ----------------------------------------------------------------
# Subjects
# ----------------------------------------------------------------

if unique_subjects == EXPECTED_SUBJECTS:

    print(
        "PASS: 15 unique subjects detected."
    )

else:

    print(
        "FAIL: Incorrect subject count."
    )

    all_pass = False


# ----------------------------------------------------------------
# Echoes
# ----------------------------------------------------------------

if echo_values == expected_echo_values:

    print(
        "PASS: Echoes 1-5 detected."
    )

else:

    print(
        "FAIL: Incorrect echo labels."
    )

    all_pass = False


# ----------------------------------------------------------------
# Subject/echo completeness
# ----------------------------------------------------------------

if (
    len(missing_pairs) == 0
    and len(unexpected_pairs) == 0
    and duplicate_pairs.empty
):

    print(
        "PASS: All subject/echo pairs are complete."
    )

else:

    print(
        "FAIL: Subject/echo completeness problem."
    )

    all_pass = False


# ----------------------------------------------------------------
# AAL ROI count
# ----------------------------------------------------------------

if len(feature_columns) == EXPECTED_ROIS:

    print(
        "PASS: 116 AAL ROI features detected."
    )

else:

    print(
        "FAIL: Incorrect AAL ROI feature count."
    )

    all_pass = False


# ----------------------------------------------------------------
# NaN
# ----------------------------------------------------------------

if nan_count == 0:

    print(
        "PASS: No NaN values."
    )

else:

    print(
        "FAIL: NaN values detected."
    )

    all_pass = False


# ----------------------------------------------------------------
# Inf
# ----------------------------------------------------------------

if inf_count == 0:

    print(
        "PASS: No infinite values."
    )

else:

    print(
        "FAIL: Infinite values detected."
    )

    all_pass = False


# ----------------------------------------------------------------
# Finite
# ----------------------------------------------------------------

if finite_check:

    print(
        "PASS: All feature values are finite."
    )

else:

    print(
        "FAIL: Non-finite feature values detected."
    )

    all_pass = False


# ----------------------------------------------------------------
# Constant features
# ----------------------------------------------------------------

if len(constant_features) == 0:

    print(
        "PASS: No constant ROI features."
    )

else:

    print(
        "WARNING: Constant ROI features detected."
    )


# ----------------------------------------------------------------
# Duplicate columns
# ----------------------------------------------------------------

if duplicate_columns == 0:

    print(
        "PASS: Feature column names are unique."
    )

else:

    print(
        "FAIL: Duplicate feature column names."
    )

    all_pass = False


# ----------------------------------------------------------------
# Feature names
# ----------------------------------------------------------------

if len(invalid_feature_names) == 0:

    print(
        "PASS: AAL feature naming verified."
    )

else:

    print(
        "FAIL: Invalid AAL feature names."
    )

    all_pass = False


# ----------------------------------------------------------------
# Exact duplicate rows
# ----------------------------------------------------------------

if duplicate_rows == 0:

    print(
        "PASS: No exact duplicate rows."
    )

else:

    print(
        "WARNING: Exact duplicate rows detected."
    )


# ================================================================
# FINAL STATUS
# ================================================================

print("\n" + "=" * 70)


if all_pass:

    print(
        "STATUS: SUCCESS"
    )

    print("=" * 70)

    print(
        "\nThe 5-echo COBRE AAL sMRI feature matrix "
        "passed structural and numerical QC."
    )

    print(
        "\nDataset:"
    )

    print(
        "  Subjects       : 15"
    )

    print(
        "  Echoes         : 5"
    )

    print(
        "  Subject-echoes : 75"
    )

    print(
        "  AAL ROIs       : 116"
    )

    print(
        "  Matrix         : 75 × 118"
    )

    print(
        "\nThe feature matrix is ready for the "
        "next preprocessing/QC stage."
    )

else:

    print(
        "STATUS: CHECK REQUIRED"
    )

    print("=" * 70)

    print(
        "\nOne or more mandatory QC checks failed."
    )

    print(
        "Do NOT continue to downstream modeling "
        "until the failed checks are reviewed."
    )


print("\n" + "=" * 70)
print(
    "5-ECHO AAL FEATURE MATRIX QUALITY CHECK COMPLETED"
)
print("=" * 70)