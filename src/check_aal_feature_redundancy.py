import os
import re
import numpy as np
import pandas as pd


# ======================================================================
# COBRE SUBJECT-LEVEL AAL sMRI FEATURE REDUNDANCY / MULTICOLLINEARITY QC
# ======================================================================

print("=" * 70)
print("COBRE SUBJECT-LEVEL AAL sMRI FEATURE REDUNDANCY QC")
print("=" * 70)


# ----------------------------------------------------------------------
# Paths
# ----------------------------------------------------------------------

INPUT_FILE = (
    r"processed_data\smri\features\aal_5e"
    r"\COBRE_MPRAGE_5E_AAL_sMRI_subject_features_zscore.csv"
)

OUTPUT_DIR = (
    r"processed_data\smri\features\aal_5e"
)

os.makedirs(OUTPUT_DIR, exist_ok=True)


# ----------------------------------------------------------------------
# Expected dataset
# ----------------------------------------------------------------------

EXPECTED_SUBJECTS = 15
EXPECTED_ROIS = 116
EXPECTED_COLUMNS = EXPECTED_ROIS + 1


# ----------------------------------------------------------------------
# Load data
# ----------------------------------------------------------------------

print("\n" + "-" * 70)
print("LOADING NORMALIZED FEATURE MATRIX")
print("-" * 70)

print("\nInput:")
print(INPUT_FILE)

if not os.path.exists(INPUT_FILE):
    raise FileNotFoundError(
        f"Normalized feature matrix not found:\n{INPUT_FILE}"
    )

df = pd.read_csv(INPUT_FILE)

print("\nFeature matrix loaded successfully.")
print("\nShape:")
print(df.shape)


# ----------------------------------------------------------------------
# Structure verification
# ----------------------------------------------------------------------

print("\n" + "=" * 70)
print("INPUT STRUCTURE VERIFICATION")
print("=" * 70)

if "subject_id" not in df.columns:
    raise ValueError("subject_id column is missing.")

feature_columns = [
    c for c in df.columns
    if c.startswith("sMRI_AAL_")
]

print("\nSubjects:")
print(df["subject_id"].nunique())

print("Rows:")
print(len(df))

print("AAL ROI features:")
print(len(feature_columns))

print("Expected AAL ROI features:")
print(EXPECTED_ROIS)

if (
    len(df) != EXPECTED_SUBJECTS
    or df["subject_id"].nunique() != EXPECTED_SUBJECTS
):
    raise ValueError(
        "Unexpected subject count."
    )

if len(feature_columns) != EXPECTED_ROIS:
    raise ValueError(
        f"Expected {EXPECTED_ROIS} AAL features, "
        f"found {len(feature_columns)}."
    )

if len(df.columns) != EXPECTED_COLUMNS:
    raise ValueError(
        f"Expected {EXPECTED_COLUMNS} columns, "
        f"found {len(df.columns)}."
    )

print("\nInput structure: PASS")


# ----------------------------------------------------------------------
# Subject verification
# ----------------------------------------------------------------------

print("\n" + "=" * 70)
print("SUBJECT ID VERIFICATION")
print("=" * 70)

subject_ids = df["subject_id"]

print("\nUnique subjects:")
print(subject_ids.nunique())

duplicate_subjects = subject_ids[
    subject_ids.duplicated()
].tolist()

print("Duplicate subject IDs:")
print(len(duplicate_subjects))

if len(duplicate_subjects) != 0:
    raise ValueError(
        f"Duplicate subject IDs detected: "
        f"{duplicate_subjects}"
    )

print("\nSubject uniqueness: PASS")


# ----------------------------------------------------------------------
# Feature matrix
# ----------------------------------------------------------------------

features = df[feature_columns].apply(
    pd.to_numeric,
    errors="coerce"
)

feature_array = features.to_numpy(
    dtype=float
)


# ----------------------------------------------------------------------
# Numerical validation
# ----------------------------------------------------------------------

print("\n" + "=" * 70)
print("FEATURE MATRIX VALIDATION")
print("=" * 70)

nan_count = np.isnan(feature_array).sum()
inf_count = np.isinf(feature_array).sum()

print("\nFeature matrix:")
print(feature_array.shape)

print("\nNaN values:")
print(nan_count)

print("Infinite values:")
print(inf_count)

if nan_count != 0:
    raise ValueError(
        "NaN values detected."
    )

if inf_count != 0:
    raise ValueError(
        "Infinite values detected."
    )

print("\nFinite-value check: PASS")


# ----------------------------------------------------------------------
# Constant / near-constant features
# ----------------------------------------------------------------------

print("\n" + "=" * 70)
print("FEATURE VARIABILITY CHECK")
print("=" * 70)

roi_std = np.std(
    feature_array,
    axis=0,
    ddof=1
)

constant_mask = roi_std == 0

near_constant_threshold = 0.01

near_constant_mask = (
    roi_std < near_constant_threshold
)

print("\nConstant ROIs:")
print(int(constant_mask.sum()))

print(
    f"ROIs with std < {near_constant_threshold}:"
)
print(int(near_constant_mask.sum()))

if constant_mask.any():
    print("\nConstant ROI names:")
    for roi in np.array(feature_columns)[constant_mask]:
        print(" ", roi)

    raise ValueError(
        "Constant ROI features detected."
    )

print("\nFeature variability check: PASS")


# ----------------------------------------------------------------------
# Pearson correlation matrix
# ----------------------------------------------------------------------

print("\n" + "=" * 70)
print("ROI CORRELATION ANALYSIS")
print("=" * 70)

print(
    "\nCalculating Pearson correlation "
    "between all 116 AAL ROIs..."
)

correlation = np.corrcoef(
    feature_array,
    rowvar=False
)

# Make a writable copy before modifying diagonal.
# This avoids the NumPy read-only array error encountered previously.
correlation = np.array(
    correlation,
    dtype=float,
    copy=True
)

np.fill_diagonal(
    correlation,
    np.nan
)

correlation_df = pd.DataFrame(
    correlation,
    index=feature_columns,
    columns=feature_columns
)

correlation_path = os.path.join(
    OUTPUT_DIR,
    "aal_feature_redundancy_correlation_matrix.csv"
)

correlation_df.to_csv(
    correlation_path
)

print("\nCorrelation matrix shape:")
print(correlation.shape)

print("\nCorrelation matrix saved:")
print(correlation_path)


# ----------------------------------------------------------------------
# Absolute correlation matrix
# ----------------------------------------------------------------------

absolute_correlation = np.abs(
    correlation
)


# ----------------------------------------------------------------------
# Global correlation statistics
# ----------------------------------------------------------------------

valid_correlations = (
    correlation[
        ~np.isnan(correlation)
    ]
)

abs_correlations = (
    absolute_correlation[
        ~np.isnan(absolute_correlation)
    ]
)

print("\n" + "-" * 70)
print("GLOBAL CORRELATION SUMMARY")
print("-" * 70)

print(
    "\nMean absolute correlation:"
)
print(
    np.mean(abs_correlations)
)

print(
    "Median absolute correlation:"
)
print(
    np.median(abs_correlations)
)

print(
    "Maximum absolute correlation:"
)
print(
    np.max(abs_correlations)
)

print(
    "Minimum correlation:"
)
print(
    np.min(valid_correlations)
)

print(
    "Maximum correlation:"
)
print(
    np.max(valid_correlations)
)


# ----------------------------------------------------------------------
# Create unique ROI pairs
# ----------------------------------------------------------------------

print("\n" + "=" * 70)
print("GENERATING UNIQUE ROI PAIRS")
print("=" * 70)

pair_rows = []

for i in range(
    len(feature_columns)
):

    for j in range(
        i + 1,
        len(feature_columns)
    ):

        r = correlation[i, j]

        pair_rows.append(
            {
                "roi_1": feature_columns[i],
                "roi_2": feature_columns[j],
                "correlation": r,
                "absolute_correlation": abs(r)
            }
        )

pairs_df = pd.DataFrame(
    pair_rows
)

pairs_df = pairs_df.sort_values(
    "absolute_correlation",
    ascending=False
).reset_index(
    drop=True
)


# ----------------------------------------------------------------------
# Save complete pair table
# ----------------------------------------------------------------------

pairs_path = os.path.join(
    OUTPUT_DIR,
    "aal_feature_redundancy_pairs.csv"
)

pairs_df.to_csv(
    pairs_path,
    index=False
)

print("\nTotal unique ROI pairs:")
print(len(pairs_df))

print("\nComplete ROI pair table saved:")
print(pairs_path)


# ----------------------------------------------------------------------
# Highly correlated pair counts
# ----------------------------------------------------------------------

print("\n" + "=" * 70)
print("CORRELATION THRESHOLD ANALYSIS")
print("=" * 70)

thresholds = [
    0.80,
    0.85,
    0.90,
    0.95,
    0.99
]

threshold_rows = []

for threshold in thresholds:

    count = int(
        (
            pairs_df["absolute_correlation"]
            >= threshold
        ).sum()
    )

    threshold_rows.append(
        {
            "threshold": threshold,
            "number_of_pairs": count
        }
    )

    print(
        f"\n|r| >= {threshold:.2f}:",
        count
    )

threshold_df = pd.DataFrame(
    threshold_rows
)

threshold_path = os.path.join(
    OUTPUT_DIR,
    "aal_feature_redundancy_threshold_summary.csv"
)

threshold_df.to_csv(
    threshold_path,
    index=False
)

print(
    "\nThreshold summary saved:"
)
print(threshold_path)


# ----------------------------------------------------------------------
# Top 20 correlated pairs
# ----------------------------------------------------------------------

print("\n" + "=" * 70)
print("TOP 20 MOST CORRELATED ROI PAIRS")
print("=" * 70)

top20 = pairs_df.head(20)

print()

print(
    top20[
        [
            "roi_1",
            "roi_2",
            "correlation"
        ]
    ].to_string(index=False)
)


# ----------------------------------------------------------------------
# Highly correlated pairs >= 0.90
# ----------------------------------------------------------------------

high_corr = pairs_df[
    pairs_df["absolute_correlation"] >= 0.90
].copy()

high_corr_path = os.path.join(
    OUTPUT_DIR,
    "aal_feature_high_correlation_pairs_r090.csv"
)

high_corr.to_csv(
    high_corr_path,
    index=False
)

print("\n" + "=" * 70)
print("HIGH-CORRELATION ROI SCREEN")
print("=" * 70)

print(
    "\nROI pairs with |r| >= 0.90:"
)
print(len(high_corr))

if len(high_corr) > 0:

    print("\nHighly correlated pairs:")

    print(
        high_corr[
            [
                "roi_1",
                "roi_2",
                "correlation"
            ]
        ].to_string(index=False)
    )

else:

    print("\nNo ROI pairs reached |r| >= 0.90.")


print(
    "\nHigh-correlation pair table saved:"
)

print(high_corr_path)


# ----------------------------------------------------------------------
# Determine ROIs participating in high correlations
# ----------------------------------------------------------------------

print("\n" + "=" * 70)
print("ROI REDUNDANCY PARTICIPATION")
print("=" * 70)

if len(high_corr) > 0:

    roi_participation = {}

    for _, row in high_corr.iterrows():

        roi1 = row["roi_1"]
        roi2 = row["roi_2"]

        roi_participation[roi1] = (
            roi_participation.get(roi1, 0) + 1
        )

        roi_participation[roi2] = (
            roi_participation.get(roi2, 0) + 1
        )

    participation_df = pd.DataFrame(
        [
            {
                "roi": roi,
                "high_correlation_pair_count": count
            }
            for roi, count
            in roi_participation.items()
        ]
    )

    participation_df = (
        participation_df
        .sort_values(
            "high_correlation_pair_count",
            ascending=False
        )
        .reset_index(drop=True)
    )

else:

    participation_df = pd.DataFrame(
        columns=[
            "roi",
            "high_correlation_pair_count"
        ]
    )

participation_path = os.path.join(
    OUTPUT_DIR,
    "aal_feature_redundancy_roi_participation.csv"
)

participation_df.to_csv(
    participation_path,
    index=False
)

print(
    "\nROIs participating in |r| >= 0.90 pairs:"
)
print(len(participation_df))

if len(participation_df) > 0:

    print("\nTop ROIs by redundancy participation:")
    print(
        participation_df.head(20).to_string(
            index=False
        )
    )

print(
    "\nROI participation table saved:"
)
print(participation_path)


# ----------------------------------------------------------------------
# Correlation distribution
# ----------------------------------------------------------------------

print("\n" + "=" * 70)
print("CORRELATION DISTRIBUTION")
print("=" * 70)

percentiles = [
    0,
    1,
    5,
    10,
    25,
    50,
    75,
    90,
    95,
    99,
    100
]

for p in percentiles:

    value = np.percentile(
        abs_correlations,
        p
    )

    print(
        f"{p:>3}% absolute correlation:",
        f"{value:.6f}"
    )


# ----------------------------------------------------------------------
# Redundancy decision support
# ----------------------------------------------------------------------

print("\n" + "=" * 70)
print("REDUNDANCY DECISION SUPPORT")
print("=" * 70)

count_90 = int(
    (
        pairs_df["absolute_correlation"]
        >= 0.90
    ).sum()
)

count_95 = int(
    (
        pairs_df["absolute_correlation"]
        >= 0.95
    ).sum()
)

count_99 = int(
    (
        pairs_df["absolute_correlation"]
        >= 0.99
    ).sum()
)

print(
    "\n|r| >= 0.90 pairs:",
    count_90
)

print(
    "|r| >= 0.95 pairs:",
    count_95
)

print(
    "|r| >= 0.99 pairs:",
    count_99
)

if count_99 > 0:

    print(
        "\nRecommendation:"
    )

    print(
        "Very strong redundancy exists."
    )

elif count_95 > 0:

    print(
        "\nRecommendation:"
    )

    print(
        "Strong redundancy exists."
    )

elif count_90 > 0:

    print(
        "\nRecommendation:"
    )

    print(
        "Some high-correlation ROI pairs exist."
    )

    print(
        "Do NOT automatically remove ROIs."
    )

    print(
        "Use the redundancy results together "
        "with the downstream model strategy."
    )

else:

    print(
        "\nRecommendation:"
    )

    print(
        "No major pairwise redundancy detected "
        "at |r| >= 0.90."
    )


# ----------------------------------------------------------------------
# Important methodological protection
# ----------------------------------------------------------------------

print("\n" + "=" * 70)
print("FEATURE PRESERVATION CHECK")
print("=" * 70)

print(
    "\nInput normalized feature matrix:"
)
print(
    f"{EXPECTED_SUBJECTS} subjects × "
    f"{EXPECTED_ROIS} AAL ROIs"
)

print(
    "\nNo ROI features were removed."
)

print(
    "Original normalized matrix remains unchanged."
)

print(
    "\nFeature preservation: PASS"
)


# ----------------------------------------------------------------------
# Final summary
# ----------------------------------------------------------------------

print("\n" + "=" * 70)
print("AAL FEATURE REDUNDANCY QC SUMMARY")
print("=" * 70)

print(
    "\nSubjects analyzed:",
    EXPECTED_SUBJECTS
)

print(
    "AAL ROIs analyzed:",
    EXPECTED_ROIS
)

print(
    "Unique ROI pairs:",
    len(pairs_df)
)

print(
    "Mean absolute correlation:",
    np.mean(abs_correlations)
)

print(
    "Maximum absolute correlation:",
    np.max(abs_correlations)
)

print(
    "|r| >= 0.90 pairs:",
    count_90
)

print(
    "|r| >= 0.95 pairs:",
    count_95
)

print(
    "|r| >= 0.99 pairs:",
    count_99
)

print("\nGenerated files:")

print(
    "  1.",
    correlation_path
)

print(
    "  2.",
    pairs_path
)

print(
    "  3.",
    threshold_path
)

print(
    "  4.",
    high_corr_path
)

print(
    "  5.",
    participation_path
)


# ----------------------------------------------------------------------
# Final status
# ----------------------------------------------------------------------

print("\n" + "=" * 70)
print("FINAL AAL FEATURE REDUNDANCY QC")
print("=" * 70)

all_pass = (
    len(df) == EXPECTED_SUBJECTS
    and len(feature_columns) == EXPECTED_ROIS
    and nan_count == 0
    and inf_count == 0
    and not constant_mask.any()
    and len(pairs_df)
    == (
        EXPECTED_ROIS
        * (EXPECTED_ROIS - 1)
        // 2
    )
)

if all_pass:

    print("\nSTATUS: SUCCESS")

    print(
        "\nThe normalized subject-level AAL sMRI "
        "feature matrix passed redundancy QC."
    )

    print(
        "\nThe 116 AAL ROI features were "
        "preserved unchanged."
    )

    print(
        "\nNo automatic ROI removal was performed."
    )

    print(
        "\nThe redundancy results can now be used "
        "to decide the appropriate downstream "
        "feature-processing strategy."
    )

else:

    print("\nSTATUS: CHECK REQUIRED")

    print(
        "\nOne or more redundancy QC checks failed."
    )


print("\n" + "=" * 70)
print(
    "AAL FEATURE REDUNDANCY QC COMPLETED"
)
print("=" * 70)