import os
import re
import numpy as np
import pandas as pd


# ================================================================
# COBRE SUBJECT-LEVEL AAL sMRI Z-SCORE FEATURE MATRIX QUALITY CHECK
# ================================================================

print("=" * 70)
print("COBRE SUBJECT-LEVEL AAL sMRI Z-SCORE FEATURE MATRIX QUALITY CHECK")
print("=" * 70)


# ----------------------------------------------------------------
# Paths
# ----------------------------------------------------------------

INPUT_FILE = (
    r"processed_data\smri\features\aal_5e"
    r"\COBRE_MPRAGE_5E_AAL_sMRI_subject_features_zscore.csv"
)

OUTPUT_DIR = (
    r"processed_data\smri\features\aal_5e"
)

os.makedirs(OUTPUT_DIR, exist_ok=True)


# ----------------------------------------------------------------
# Expected dataset configuration
# ----------------------------------------------------------------

EXPECTED_SUBJECTS = 15
EXPECTED_ROIS = 116
EXPECTED_COLUMNS = EXPECTED_ROIS + 1

FEATURE_PREFIX = "sMRI_AAL_"


# ================================================================
# LOAD FEATURE MATRIX
# ================================================================

print("\n" + "-" * 70)
print("LOADING NORMALIZED FEATURE MATRIX")
print("-" * 70)

print("\nInput:")
print(INPUT_FILE)

if not os.path.exists(INPUT_FILE):
    print("\nERROR: Normalized feature matrix not found.")
    raise FileNotFoundError(INPUT_FILE)

df = pd.read_csv(INPUT_FILE)

print("\nFeature matrix loaded successfully.")
print("\nData shape:")
print(df.shape)


# ================================================================
# COLUMN STRUCTURE VERIFICATION
# ================================================================

print("\n" + "=" * 70)
print("COLUMN STRUCTURE VERIFICATION")
print("=" * 70)

print("\nTotal columns:")
print(df.shape[1])

print("\nFirst columns:")

for i, col in enumerate(df.columns[:10], start=1):
    print(f"{i:5d}. {col}")

if len(df.columns) > 10:
    print("  ...")

print("\nLast columns:")

start_number = max(1, len(df.columns) - 9)

for i, col in enumerate(
    df.columns[-10:],
    start=start_number
):
    print(f"{i:5d}. {col}")


# ----------------------------------------------------------------
# Subject ID column
# ----------------------------------------------------------------

subject_id_found = "subject_id" in df.columns

print("\nsubject_id column:",
      "FOUND" if subject_id_found else "NOT FOUND")

if not subject_id_found:
    raise ValueError(
        "Required subject_id column is missing."
    )


# ----------------------------------------------------------------
# Feature columns
# ----------------------------------------------------------------

feature_columns = [
    col
    for col in df.columns
    if col != "subject_id"
]

print("\nAAL feature columns:")
print(len(feature_columns))

print("Expected AAL feature columns:")
print(EXPECTED_ROIS)

if len(feature_columns) == EXPECTED_ROIS:
    print("AAL feature count: PASS")
else:
    print("AAL feature count: FAIL")
    raise ValueError(
        f"Expected {EXPECTED_ROIS} features, "
        f"found {len(feature_columns)}."
    )


print("\nTotal column count:")
print(df.shape[1])

print("Expected column count:")
print(EXPECTED_COLUMNS)

if df.shape[1] == EXPECTED_COLUMNS:
    print("Column count: PASS")
else:
    print("Column count: FAIL")
    raise ValueError(
        f"Expected {EXPECTED_COLUMNS} columns, "
        f"found {df.shape[1]}."
    )


# ================================================================
# DATASET STRUCTURE VERIFICATION
# ================================================================

print("\n" + "=" * 70)
print("DATASET STRUCTURE VERIFICATION")
print("=" * 70)

print("\nExpected subjects:")
print(EXPECTED_SUBJECTS)

print("Actual rows:")
print(len(df))

if len(df) == EXPECTED_SUBJECTS:
    print("Subject row count: PASS")
else:
    print("Subject row count: FAIL")
    raise ValueError(
        f"Expected {EXPECTED_SUBJECTS} rows, "
        f"found {len(df)}."
    )


# ================================================================
# SUBJECT ID VERIFICATION
# ================================================================

print("\n" + "=" * 70)
print("SUBJECT ID VERIFICATION")
print("=" * 70)

subject_ids = df["subject_id"].astype(str)

unique_subjects = subject_ids.nunique()

print("\nUnique subjects:")
print(unique_subjects)

print("Expected subjects:")
print(EXPECTED_SUBJECTS)

if unique_subjects == EXPECTED_SUBJECTS:
    print("Subject count: PASS")
else:
    print("Subject count: FAIL")
    raise ValueError(
        "Unexpected number of unique subjects."
    )


# ----------------------------------------------------------------
# Duplicate subject IDs
# ----------------------------------------------------------------

duplicate_subjects = (
    subject_ids[
        subject_ids.duplicated(keep=False)
    ]
    .unique()
    .tolist()
)

print("\nDuplicate subject IDs:")

if len(duplicate_subjects) == 0:
    print("0")
    print("Subject uniqueness: PASS")
else:
    print(duplicate_subjects)
    print("Subject uniqueness: FAIL")


# ----------------------------------------------------------------
# Subject ID format
# ----------------------------------------------------------------

print("\n" + "=" * 70)
print("SUBJECT ID FORMAT CHECK")
print("=" * 70)

subject_pattern = re.compile(
    r"^A\d{8}$"
)

invalid_subject_ids = [
    sid
    for sid in subject_ids
    if not subject_pattern.match(sid)
]

print("\nInvalid subject IDs:")

if len(invalid_subject_ids) == 0:
    print("NONE")
    print("Subject ID format: PASS")
else:
    print(invalid_subject_ids)
    print("Subject ID format: FAIL")


# ================================================================
# FEATURE MATRIX
# ================================================================

features = df[feature_columns].apply(
    pd.to_numeric,
    errors="coerce"
)

feature_array = features.to_numpy(
    dtype=float
)

print("\n" + "=" * 70)
print("NORMALIZED FEATURE MATRIX VALIDATION")
print("=" * 70)

print("\nFeature matrix:")
print(features.shape)


# ================================================================
# NaN / INF CHECK
# ================================================================

nan_count = int(
    np.isnan(feature_array).sum()
)

inf_count = int(
    np.isinf(feature_array).sum()
)

print("\nNaN values:")
print(nan_count)

if nan_count == 0:
    print("NaN check: PASS")
else:
    print("NaN check: FAIL")


print("\nInfinite values:")
print(inf_count)

if inf_count == 0:
    print("Infinite check: PASS")
else:
    print("Infinite check: FAIL")


if nan_count == 0 and inf_count == 0:
    print("\nAll feature values finite: PASS")
else:
    raise ValueError(
        "NaN or infinite values detected."
    )


# ================================================================
# ZERO-VALUE CHECK
# ================================================================

print("\n" + "-" * 70)
print("ZERO-VALUE CHECK")
print("-" * 70)

total_feature_values = feature_array.size

zero_count = int(
    np.count_nonzero(
        feature_array == 0
    )
)

zero_percentage = (
    zero_count / total_feature_values * 100
)

print("\nTotal feature values:")
print(f"{total_feature_values:,}")

print("Exactly zero values:")
print(f"{zero_count:,}")

print("Zero percentage:")
print(f"{zero_percentage:.4f}%")

if zero_count == 0:
    print("Zero-value check: PASS")
else:
    print(
        "Zero-value check: INFORMATIONAL"
    )


# ================================================================
# GLOBAL NORMALIZED FEATURE STATISTICS
# ================================================================

print("\n" + "=" * 70)
print("GLOBAL NORMALIZED FEATURE STATISTICS")
print("=" * 70)

global_min = np.min(feature_array)
global_max = np.max(feature_array)
global_mean = np.mean(feature_array)
global_median = np.median(feature_array)
global_std = np.std(feature_array)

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
# EXTREME VALUE CHECK
# ================================================================

print("\n" + "=" * 70)
print("NORMALIZED EXTREME VALUE CHECK")
print("=" * 70)

below_minus5 = int(
    np.sum(feature_array < -5)
)

above_plus5 = int(
    np.sum(feature_array > 5)
)

absolute_above5 = int(
    np.sum(np.abs(feature_array) > 5)
)

print("\nValues < -5:")
print(below_minus5)

print("Values > 5:")
print(above_plus5)

print("Values with |z| > 5:")
print(absolute_above5)

if absolute_above5 == 0:
    print("\nExtreme normalized-value check: PASS")
else:
    print(
        "\nExtreme normalized-value check: WARNING"
    )


# ================================================================
# ROI-WISE NORMALIZATION VERIFICATION
# ================================================================

print("\n" + "=" * 70)
print("ROI-WISE NORMALIZATION VERIFICATION")
print("=" * 70)

roi_means = features.mean(
    axis=0
)

roi_stds = features.std(
    axis=0
)

max_abs_roi_mean = float(
    np.max(np.abs(roi_means))
)

min_roi_std = float(
    roi_stds.min()
)

max_roi_std = float(
    roi_stds.max()
)

max_std_deviation = float(
    np.max(np.abs(roi_stds - 1.0))
)

print("\nMaximum absolute ROI mean:")
print(max_abs_roi_mean)

print("\nMinimum ROI standard deviation:")
print(min_roi_std)

print("Maximum ROI standard deviation:")
print(max_roi_std)

print("\nMaximum deviation from std=1:")
print(max_std_deviation)


# ----------------------------------------------------------------
# Tolerance
# ----------------------------------------------------------------

MEAN_TOLERANCE = 1e-10
STD_TOLERANCE = 1e-10

mean_check = (
    max_abs_roi_mean <= MEAN_TOLERANCE
)

std_check = (
    max_std_deviation <= STD_TOLERANCE
)

print("\nROI mean normalization:")

if mean_check:
    print("PASS")
else:
    print("WARNING")

print("\nROI standard deviation normalization:")

if std_check:
    print("PASS")
else:
    print("WARNING")


# ================================================================
# PER-ROI STATISTICS
# ================================================================

print("\n" + "=" * 70)
print("PER-ROI STATISTICS")
print("=" * 70)

constant_rois = int(
    np.sum(roi_stds == 0)
)

near_zero_rois = int(
    np.sum(roi_stds < 1e-6)
)

print("\nNumber of ROI features:")
print(len(feature_columns))

print("\nFeatures with zero standard deviation:")
print(constant_rois)

print("Features with near-zero standard deviation:")
print(near_zero_rois)

print("\nMinimum ROI mean:")
print(float(roi_means.min()))

print("Maximum ROI mean:")
print(float(roi_means.max()))

print("\nMinimum ROI standard deviation:")
print(min_roi_std)

print("Maximum ROI standard deviation:")
print(max_roi_std)

if constant_rois == 0:
    print("\nConstant ROI check: PASS")
else:
    print("\nConstant ROI check: FAIL")


# ================================================================
# SUBJECT-LEVEL NORMALIZED STATISTICS
# ================================================================

print("\n" + "=" * 70)
print("SUBJECT-LEVEL NORMALIZED STATISTICS")
print("=" * 70)

subject_feature_means = features.mean(
    axis=1
)

subject_feature_stds = features.std(
    axis=1
)

print("\nMinimum subject normalized mean:")
print(float(subject_feature_means.min()))

print("Maximum subject normalized mean:")
print(float(subject_feature_means.max()))

print("\nMinimum subject normalized std:")
print(float(subject_feature_stds.min()))

print("Maximum subject normalized std:")
print(float(subject_feature_stds.max()))


# ================================================================
# SUBJECT-LEVEL OUTLIER SCREENING
# ================================================================

print("\n" + "=" * 70)
print("SUBJECT-LEVEL NORMALIZED OUTLIER SCREENING")
print("=" * 70)

subject_mean_global = float(
    subject_feature_means.mean()
)

subject_mean_std = float(
    subject_feature_means.std(
        ddof=1
    )
)

if subject_mean_std > 0:

    subject_mean_z = (
        subject_feature_means
        - subject_mean_global
    ) / subject_mean_std

else:

    subject_mean_z = pd.Series(
        0.0,
        index=subject_feature_means.index
    )


subject_outlier_mask = (
    np.abs(
        subject_mean_z
    ) > 3
)

subject_outlier_count = int(
    subject_outlier_mask.sum()
)

print("\nMean subject feature value:")
print(subject_mean_global)

print("Std of subject mean values:")
print(subject_mean_std)

print("\nSubjects with |Z| > 3:")
print(subject_outlier_count)

if subject_outlier_count == 0:

    print(
        "No extreme subject-level "
        "outliers detected."
    )

    print(
        "Outlier screening: PASS"
    )

else:

    print(
        "Subjects requiring review:"
    )

    for idx in df.index[
        subject_outlier_mask
    ]:

        print(
            f"  {subject_ids.iloc[idx]} : "
            f"Z = {subject_mean_z.iloc[idx]:.4f}"
        )

    print(
        "Outlier screening: WARNING"
    )


# ================================================================
# FEATURE DISTRIBUTION
# ================================================================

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

for p, value in zip(
    percentiles,
    percentile_values
):

    print(
        f"{p:3d}% : {value}"
    )


# ================================================================
# ROI CORRELATION ANALYSIS
# ================================================================

print("\n" + "=" * 70)
print("ROI CORRELATION ANALYSIS")
print("=" * 70)

print(
    "\nCalculating Pearson correlation "
    f"between the {EXPECTED_ROIS} "
    "normalized AAL ROI features..."
)

correlation_matrix = (
    features.corr(
        method="pearson"
    )
)

# Make an explicit writable NumPy copy.
# This avoids the read-only array error that
# occurred in the previous version.

corr_array = correlation_matrix.to_numpy(
    dtype=float,
    copy=True
)

np.fill_diagonal(
    corr_array,
    np.nan
)

off_diagonal_values = (
    corr_array[
        ~np.isnan(corr_array)
    ]
)

mean_absolute_correlation = float(
    np.mean(
        np.abs(
            off_diagonal_values
        )
    )
)

maximum_absolute_correlation = float(
    np.max(
        np.abs(
            off_diagonal_values
        )
    )
)

minimum_correlation = float(
    np.min(
        off_diagonal_values
    )
)

maximum_correlation = float(
    np.max(
        off_diagonal_values
    )
)

print("\nCorrelation matrix shape:")
print(correlation_matrix.shape)

correlation_matrix_path = os.path.join(
    OUTPUT_DIR,
    "aal_zscore_roi_correlation_matrix.csv"
)

correlation_matrix.to_csv(
    correlation_matrix_path
)

print("\nROI correlation matrix saved:")
print(correlation_matrix_path)


# ================================================================
# ROI CORRELATION SUMMARY
# ================================================================

print("\n" + "-" * 70)
print("ROI CORRELATION SUMMARY")
print("-" * 70)

print(
    "\nMean absolute off-diagonal correlation:"
)

print(
    mean_absolute_correlation
)

print(
    "\nMaximum absolute off-diagonal correlation:"
)

print(
    maximum_absolute_correlation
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


# ================================================================
# HIGHLY CORRELATED ROI PAIRS
# ================================================================

print("\n" + "=" * 70)
print("HIGHLY CORRELATED ROI PAIRS")
print("=" * 70)

pair_rows = []

for i in range(
    len(feature_columns)
):

    for j in range(
        i + 1,
        len(feature_columns)
    ):

        correlation = (
            correlation_matrix.iloc[i, j]
        )

        pair_rows.append(
            {
                "roi_1":
                    feature_columns[i],

                "roi_2":
                    feature_columns[j],

                "correlation":
                    correlation,

                "absolute_correlation":
                    abs(correlation)
            }
        )


correlation_pairs_df = pd.DataFrame(
    pair_rows
)

correlation_pairs_df = (
    correlation_pairs_df
    .sort_values(
        "absolute_correlation",
        ascending=False
    )
    .reset_index(drop=True)
)


print(
    "\nTop 20 most strongly "
    "correlated ROI pairs:"
)

print(
    correlation_pairs_df[
        [
            "roi_1",
            "roi_2",
            "correlation"
        ]
    ].head(20).to_string(
        index=False
    )
)


correlation_pairs_path = os.path.join(
    OUTPUT_DIR,
    "aal_zscore_roi_correlation_pairs.csv"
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


# ================================================================
# CORRELATION THRESHOLD COUNTS
# ================================================================

print("\n" + "-" * 70)
print("HIGH-CORRELATION PAIR COUNTS")
print("-" * 70)

abs_correlations = (
    correlation_pairs_df[
        "absolute_correlation"
    ]
)

count_090 = int(
    np.sum(
        abs_correlations >= 0.90
    )
)

count_095 = int(
    np.sum(
        abs_correlations >= 0.95
    )
)

count_099 = int(
    np.sum(
        abs_correlations >= 0.99
    )
)

print(
    "|r| >= 0.90:",
    count_090
)

print(
    "|r| >= 0.95:",
    count_095
)

print(
    "|r| >= 0.99:",
    count_099
)


# ================================================================
# FEATURE NAME VERIFICATION
# ================================================================

print("\n" + "=" * 70)
print("AAL FEATURE NAME VERIFICATION")
print("=" * 70)

print("\nExpected naming pattern:")
print(
    "sMRI_AAL_<label>"
)

invalid_feature_names = []

roi_labels = []

for feature_name in feature_columns:

    if not feature_name.startswith(
        FEATURE_PREFIX
    ):

        invalid_feature_names.append(
            feature_name
        )

        continue

    label_text = feature_name[
        len(FEATURE_PREFIX):
    ]

    try:

        label = int(label_text)

        roi_labels.append(label)

    except ValueError:

        invalid_feature_names.append(
            feature_name
        )


print("\nInvalid feature names:")

if len(invalid_feature_names) == 0:

    print("NONE")
    print("Feature naming check: PASS")

else:

    for name in invalid_feature_names:
        print(" ", name)

    print(
        "Feature naming check: FAIL"
    )


# ================================================================
# ROI LABEL UNIQUENESS
# ================================================================

print("\n" + "=" * 70)
print("AAL ROI LABEL UNIQUENESS")
print("=" * 70)

print("\nROI labels detected:")
print(len(roi_labels))

print("Unique ROI labels:")
print(len(set(roi_labels)))

if (
    len(roi_labels) == EXPECTED_ROIS
    and len(set(roi_labels))
    == EXPECTED_ROIS
):

    print(
        "ROI label uniqueness: PASS"
    )

else:

    print(
        "ROI label uniqueness: FAIL"
    )


# ================================================================
# DUPLICATE ROW CHECK
# ================================================================

print("\n" + "=" * 70)
print("DUPLICATE ROW CHECK")
print("=" * 70)

feature_duplicate_rows = (
    features.duplicated()
)

duplicate_feature_rows = int(
    feature_duplicate_rows.sum()
)

print("\nExact duplicate feature rows:")
print(duplicate_feature_rows)

if duplicate_feature_rows == 0:

    print(
        "Duplicate row check: PASS"
    )

else:

    print(
        "Duplicate row check: WARNING"
    )


# ================================================================
# FEATURE COLUMN UNIQUENESS
# ================================================================

print("\n" + "=" * 70)
print("FEATURE COLUMN UNIQUENESS")
print("=" * 70)

duplicate_feature_names = (
    pd.Series(
        feature_columns
    )
    .duplicated()
)

duplicate_feature_name_count = int(
    duplicate_feature_names.sum()
)

print("\nDuplicate feature column names:")
print(
    duplicate_feature_name_count
)

if duplicate_feature_name_count == 0:

    print(
        "Feature column uniqueness: PASS"
    )

else:

    print(
        "Feature column uniqueness: FAIL"
    )


# ================================================================
# SUBJECT-LEVEL QC TABLE
# ================================================================

subject_qc_df = pd.DataFrame(
    {
        "subject_id":
            subject_ids,

        "mean_normalized_feature":
            subject_feature_means,

        "std_normalized_feature":
            subject_feature_stds,

        "absolute_mean_z":
            np.abs(subject_mean_z),

        "outlier_gt_3sd":
            subject_outlier_mask
    }
)


subject_qc_path = os.path.join(
    OUTPUT_DIR,
    "aal_zscore_subject_level_qc.csv"
)

subject_qc_df.to_csv(
    subject_qc_path,
    index=False
)

print("\nSubject-level QC table saved:")
print(subject_qc_path)


# ================================================================
# ROI STATISTICS TABLE
# ================================================================

roi_statistics_df = pd.DataFrame(
    {
        "roi":
            feature_columns,

        "mean":
            roi_means.values,

        "std":
            roi_stds.values,

        "minimum":
            features.min().values,

        "maximum":
            features.max().values,

        "median":
            features.median().values,

        "zero_count":
            (
                features == 0
            ).sum().values,

        "absolute_mean":
            np.abs(
                roi_means.values
            ),

        "std_deviation_from_1":
            np.abs(
                roi_stds.values - 1.0
            )
    }
)

roi_statistics_path = os.path.join(
    OUTPUT_DIR,
    "aal_zscore_roi_statistics.csv"
)

roi_statistics_df.to_csv(
    roi_statistics_path,
    index=False
)

print("\nROI statistics saved:")
print(roi_statistics_path)


# ================================================================
# ORIGINAL NORMALIZED MATRIX PRESERVATION
# ================================================================

print("\n" + "=" * 70)
print("NORMALIZED MATRIX PRESERVATION CHECK")
print("=" * 70)

reloaded_df = pd.read_csv(
    INPUT_FILE
)

same_shape = (
    reloaded_df.shape
    == df.shape
)

same_columns = (
    list(reloaded_df.columns)
    == list(df.columns)
)

same_subject_order = (
    reloaded_df["subject_id"].astype(str).tolist()
    == subject_ids.tolist()
)

print("\nSaved file shape preserved:")
print(
    "PASS" if same_shape else "FAIL"
)

print("Column order preserved:")
print(
    "PASS" if same_columns else "FAIL"
)

print("Subject order preserved:")
print(
    "PASS" if same_subject_order else "FAIL"
)


# ================================================================
# FINAL STATUS
# ================================================================

print("\n" + "=" * 70)
print("FINAL SUBJECT-LEVEL AAL Z-SCORE FEATURE MATRIX QC")
print("=" * 70)

all_pass = True


# Structure
if len(df) == EXPECTED_SUBJECTS:

    print(
        f"PASS: {EXPECTED_SUBJECTS} subjects detected."
    )

else:

    print(
        "FAIL: Incorrect subject count."
    )

    all_pass = False


if len(feature_columns) == EXPECTED_ROIS:

    print(
        f"PASS: {EXPECTED_ROIS} AAL ROI features detected."
    )

else:

    print(
        "FAIL: Incorrect AAL ROI feature count."
    )

    all_pass = False


if df.shape[1] == EXPECTED_COLUMNS:

    print(
        f"PASS: {EXPECTED_COLUMNS} total columns detected."
    )

else:

    print(
        "FAIL: Incorrect total column count."
    )

    all_pass = False


# Subject IDs
if unique_subjects == EXPECTED_SUBJECTS:

    print(
        "PASS: All subject IDs are unique."
    )

else:

    print(
        "FAIL: Subject uniqueness check failed."
    )

    all_pass = False


if len(invalid_subject_ids) == 0:

    print(
        "PASS: Subject ID format verified."
    )

else:

    print(
        "FAIL: Invalid subject IDs detected."
    )

    all_pass = False


# Feature validity
if nan_count == 0:

    print(
        "PASS: No NaN values."
    )

else:

    print(
        "FAIL: NaN values detected."
    )

    all_pass = False


if inf_count == 0:

    print(
        "PASS: No infinite values."
    )

else:

    print(
        "FAIL: Infinite values detected."
    )

    all_pass = False


if constant_rois == 0:

    print(
        "PASS: No constant ROI features."
    )

else:

    print(
        "FAIL: Constant ROI features detected."
    )

    all_pass = False


if invalid_feature_names == []:

    print(
        "PASS: AAL feature naming verified."
    )

else:

    print(
        "FAIL: Invalid AAL feature names."
    )

    all_pass = False


if duplicate_feature_name_count == 0:

    print(
        "PASS: Feature column names are unique."
    )

else:

    print(
        "FAIL: Duplicate feature column names."
    )

    all_pass = False


if (
    len(roi_labels) == EXPECTED_ROIS
    and len(set(roi_labels))
    == EXPECTED_ROIS
):

    print(
        "PASS: ROI labels are unique."
    )

else:

    print(
        "FAIL: ROI label uniqueness failed."
    )

    all_pass = False


if duplicate_feature_rows == 0:

    print(
        "PASS: No exact duplicate feature rows."
    )

else:

    print(
        "WARNING: Duplicate feature rows detected."
    )


# Normalization checks
if mean_check:

    print(
        "PASS: ROI means are approximately zero."
    )

else:

    print(
        "FAIL: ROI mean normalization failed."
    )

    all_pass = False


if std_check:

    print(
        "PASS: ROI standard deviations are approximately one."
    )

else:

    print(
        "FAIL: ROI standard deviation normalization failed."
    )

    all_pass = False


# Saved-file checks
if same_shape:

    print(
        "PASS: Saved normalized matrix shape verified."
    )

else:

    print(
        "FAIL: Saved matrix shape mismatch."
    )

    all_pass = False


if same_columns:

    print(
        "PASS: Saved column ordering verified."
    )

else:

    print(
        "FAIL: Saved column ordering changed."
    )

    all_pass = False


if same_subject_order:

    print(
        "PASS: Saved subject ordering verified."
    )

else:

    print(
        "FAIL: Saved subject ordering changed."
    )

    all_pass = False


# Extreme values are treated as a warning rather than automatic
# failure because the purpose of this check is screening.
if absolute_above5 == 0:

    print(
        "PASS: No normalized values exceed |z| > 5."
    )

else:

    print(
        "WARNING: Normalized values exceed |z| > 5."
    )


# ================================================================
# FINAL RESULT
# ================================================================

print("\n" + "=" * 70)

if all_pass:

    print("STATUS: SUCCESS")

    print("\nThe subject-level COBRE AAL sMRI")
    print("z-score normalized feature matrix")
    print("passed structural and numerical QC.")

    print("\nDataset:")
    print(
        f"  Subjects       : {EXPECTED_SUBJECTS}"
    )

    print(
        f"  AAL ROIs       : {EXPECTED_ROIS}"
    )

    print(
        f"  Matrix         : "
        f"{EXPECTED_SUBJECTS} × {EXPECTED_COLUMNS}"
    )

    print("\nNormalization:")
    print(
        "  Method         : ROI-wise z-score"
    )

    print(
        "  Axis           : Across subjects"
    )

    print(
        f"  Max |ROI mean| : "
        f"{max_abs_roi_mean:.3e}"
    )

    print(
        f"  Max |std - 1|  : "
        f"{max_std_deviation:.3e}"
    )

    print("\nGenerated QC files:")

    print(
        f"  {subject_qc_path}"
    )

    print(
        f"  {roi_statistics_path}"
    )

    print(
        f"  {correlation_matrix_path}"
    )

    print(
        f"  {correlation_pairs_path}"
    )

    print(
        "\nThe normalized AAL sMRI representation "
        "is ready for the next preprocessing/QC stage."
    )

else:

    print("STATUS: CHECK REQUIRED")

    print(
        "\nOne or more mandatory QC checks failed."
    )

    print(
        "Do NOT proceed to the next stage until "
        "the failed checks are reviewed."
    )


print("\n" + "=" * 70)
print(
    "AAL Z-SCORE FEATURE MATRIX QUALITY CHECK COMPLETED"
)
print("=" * 70)