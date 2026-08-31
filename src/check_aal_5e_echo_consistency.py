import os
import numpy as np
import pandas as pd


# ================================================================
# COBRE MPRAGE 5-ECHO AAL sMRI ECHO CONSISTENCY QC
# ================================================================

print("=" * 70)
print("COBRE MPRAGE 5-ECHO AAL sMRI ECHO CONSISTENCY QC")
print("=" * 70)


# ----------------------------------------------------------------
# Paths
# ----------------------------------------------------------------

INPUT_FILE = (
    r"processed_data\smri\features\aal_5e"
    r"\COBRE_MPRAGE_5E_AAL_sMRI_features.csv"
)

OUTPUT_DIR = (
    r"processed_data\smri\features\aal_5e"
)

os.makedirs(
    OUTPUT_DIR,
    exist_ok=True
)


# ----------------------------------------------------------------
# Expected configuration
# ----------------------------------------------------------------

EXPECTED_SUBJECTS = 15
EXPECTED_ECHOES = 5
EXPECTED_ROIS = 116


# ================================================================
# LOAD DATA
# ================================================================

print("\n" + "-" * 70)
print("LOADING 5-ECHO FEATURE MATRIX")
print("-" * 70)

print("\nInput:")
print(INPUT_FILE)


if not os.path.exists(INPUT_FILE):

    raise FileNotFoundError(
        f"Feature matrix not found:\n{INPUT_FILE}"
    )


df = pd.read_csv(
    INPUT_FILE
)


print("\nData shape:")
print(df.shape)


# ================================================================
# IDENTIFY FEATURE COLUMNS
# ================================================================

metadata_columns = [
    "subject_id",
    "echo"
]


for column in metadata_columns:

    if column not in df.columns:

        raise ValueError(
            f"Required column missing: {column}"
        )


feature_columns = [
    column
    for column in df.columns
    if column not in metadata_columns
]


if len(feature_columns) != EXPECTED_ROIS:

    raise ValueError(
        f"Expected {EXPECTED_ROIS} ROI features, "
        f"found {len(feature_columns)}."
    )


print("\nSubjects:")
print(
    df["subject_id"].nunique()
)


print("Echoes:")
print(
    sorted(df["echo"].unique())
)


print("AAL ROIs:")
print(
    len(feature_columns)
)


# ================================================================
# NUMERIC CONVERSION
# ================================================================

features = df[
    feature_columns
].apply(
    pd.to_numeric,
    errors="coerce"
)


if features.isna().sum().sum() != 0:

    raise ValueError(
        "Feature matrix contains NaN values."
    )


feature_array = features.to_numpy(
    dtype=float
)


if not np.isfinite(
    feature_array
).all():

    raise ValueError(
        "Feature matrix contains non-finite values."
    )


# ================================================================
# ECHO MEAN / STD
# ================================================================

print("\n" + "=" * 70)
print("GLOBAL ECHO CONSISTENCY")
print("=" * 70)


echo_summary = []


for echo in range(
    1,
    EXPECTED_ECHOES + 1
):

    echo_features = features[
        df["echo"] == echo
    ]


    echo_array = echo_features.to_numpy(
        dtype=float
    )


    row = {

        "echo": echo,

        "subjects": len(echo_features),

        "global_min":
            np.min(echo_array),

        "global_max":
            np.max(echo_array),

        "global_mean":
            np.mean(echo_array),

        "global_std":
            np.std(echo_array)

    }


    echo_summary.append(
        row
    )


    print("\n" + "-" * 70)

    print(
        f"ECHO {echo}"
    )

    print("-" * 70)

    print(
        "Subjects:",
        len(echo_features)
    )

    print(
        "Minimum:",
        row["global_min"]
    )

    print(
        "Maximum:",
        row["global_max"]
    )

    print(
        "Mean:",
        row["global_mean"]
    )

    print(
        "Std:",
        row["global_std"]
    )


echo_summary_df = pd.DataFrame(
    echo_summary
)


echo_summary_path = os.path.join(
    OUTPUT_DIR,
    "echo_global_statistics.csv"
)


echo_summary_df.to_csv(
    echo_summary_path,
    index=False
)


print(
    "\nEcho global statistics saved:"
)

print(
    echo_summary_path
)


# ================================================================
# SUBJECT × ROI × ECHO ANALYSIS
# ================================================================

print("\n" + "=" * 70)
print("SUBJECT-LEVEL ECHO CONSISTENCY")
print("=" * 70)


subjects = sorted(
    df["subject_id"].unique()
)


if len(subjects) != EXPECTED_SUBJECTS:

    raise ValueError(
        f"Expected {EXPECTED_SUBJECTS} subjects, "
        f"found {len(subjects)}."
    )


# ----------------------------------------------------------------
# Store statistics
# ----------------------------------------------------------------

subject_consistency_rows = []


roi_consistency_rows = []


# ================================================================
# SUBJECT-LEVEL ANALYSIS
# ================================================================

for subject in subjects:

    subject_df = df[
        df["subject_id"] == subject
    ].copy()


    # ------------------------------------------------------------
    # Verify exactly five echoes
    # ------------------------------------------------------------

    echoes = sorted(
        subject_df["echo"].unique()
    )


    if echoes != [1, 2, 3, 4, 5]:

        raise ValueError(
            f"{subject} does not contain echoes 1-5."
        )


    # ------------------------------------------------------------
    # Subject feature matrix
    # ------------------------------------------------------------

    subject_features = (
        subject_df
        .sort_values("echo")
        [feature_columns]
        .to_numpy(dtype=float)
    )


    # Shape should be 5 × 116

    if subject_features.shape != (
        EXPECTED_ECHOES,
        EXPECTED_ROIS
    ):

        raise ValueError(
            f"Unexpected shape for {subject}: "
            f"{subject_features.shape}"
        )


    # ------------------------------------------------------------
    # Across-echo statistics
    # ------------------------------------------------------------

    roi_mean = np.mean(
        subject_features,
        axis=0
    )


    roi_std = np.std(
        subject_features,
        axis=0
    )


    roi_min = np.min(
        subject_features,
        axis=0
    )


    roi_max = np.max(
        subject_features,
        axis=0
    )


    # ------------------------------------------------------------
    # Coefficient of variation
    # ------------------------------------------------------------

    absolute_mean = np.abs(
        roi_mean
    )


    roi_cv = np.divide(
        roi_std,
        absolute_mean,
        out=np.zeros_like(roi_std),
        where=absolute_mean > 1e-12
    )


    # ------------------------------------------------------------
    # Relative range
    # ------------------------------------------------------------

    roi_range = (
        roi_max - roi_min
    )


    roi_relative_range = np.divide(
        roi_range,
        absolute_mean,
        out=np.zeros_like(roi_range),
        where=absolute_mean > 1e-12
    )


    # ------------------------------------------------------------
    # Subject-level summary
    # ------------------------------------------------------------

    subject_row = {

        "subject_id": subject,

        "mean_echo_std":
            np.mean(roi_std),

        "median_echo_std":
            np.median(roi_std),

        "maximum_echo_std":
            np.max(roi_std),

        "mean_echo_cv":
            np.mean(roi_cv),

        "median_echo_cv":
            np.median(roi_cv),

        "maximum_echo_cv":
            np.max(roi_cv),

        "mean_relative_range":
            np.mean(roi_relative_range),

        "maximum_relative_range":
            np.max(roi_relative_range)

    }


    subject_consistency_rows.append(
        subject_row
    )


    # ------------------------------------------------------------
    # ROI-level rows for this subject
    # ------------------------------------------------------------

    for i, roi_name in enumerate(
        feature_columns
    ):

        roi_consistency_rows.append({

            "subject_id":
                subject,

            "roi":
                roi_name,

            "mean_across_echoes":
                roi_mean[i],

            "std_across_echoes":
                roi_std[i],

            "cv_across_echoes":
                roi_cv[i],

            "range_across_echoes":
                roi_range[i],

            "relative_range":
                roi_relative_range[i]

        })


# ================================================================
# SAVE SUBJECT CONSISTENCY
# ================================================================

subject_consistency_df = pd.DataFrame(
    subject_consistency_rows
)


subject_consistency_path = os.path.join(
    OUTPUT_DIR,
    "subject_echo_consistency.csv"
)


subject_consistency_df.to_csv(
    subject_consistency_path,
    index=False
)


print("\nSubject-level consistency saved:")

print(
    subject_consistency_path
)


# ================================================================
# SAVE ROI CONSISTENCY
# ================================================================

roi_consistency_df = pd.DataFrame(
    roi_consistency_rows
)


roi_consistency_path = os.path.join(
    OUTPUT_DIR,
    "roi_echo_consistency.csv"
)


roi_consistency_df.to_csv(
    roi_consistency_path,
    index=False
)


print("\nROI-level consistency saved:")

print(
    roi_consistency_path
)


# ================================================================
# ROI-WISE GLOBAL CONSISTENCY
# ================================================================

print("\n" + "=" * 70)
print("ROI-WISE ECHO CONSISTENCY")
print("=" * 70)


roi_global = (
    roi_consistency_df
    .groupby("roi")
    .agg(

        mean_echo_std=(
            "std_across_echoes",
            "mean"
        ),

        median_echo_std=(
            "std_across_echoes",
            "median"
        ),

        maximum_echo_std=(
            "std_across_echoes",
            "max"
        ),

        mean_echo_cv=(
            "cv_across_echoes",
            "mean"
        ),

        median_echo_cv=(
            "cv_across_echoes",
            "median"
        ),

        maximum_echo_cv=(
            "cv_across_echoes",
            "max"
        ),

        mean_relative_range=(
            "relative_range",
            "mean"
        ),

        maximum_relative_range=(
            "relative_range",
            "max"
        )

    )
    .reset_index()
)


roi_global_path = os.path.join(
    OUTPUT_DIR,
    "aal_roi_echo_consistency.csv"
)


roi_global.to_csv(
    roi_global_path,
    index=False
)


print(
    "\nGlobal ROI consistency saved:"
)

print(
    roi_global_path
)


# ================================================================
# PRINT GLOBAL CONSISTENCY SUMMARY
# ================================================================

print("\n" + "-" * 70)
print("GLOBAL CONSISTENCY SUMMARY")
print("-" * 70)


print(
    "\nMean of subject-level mean echo STD:"
)

print(
    subject_consistency_df[
        "mean_echo_std"
    ].mean()
)


print(
    "\nMaximum subject-level mean echo STD:"
)

print(
    subject_consistency_df[
        "mean_echo_std"
    ].max()
)


print(
    "\nMean subject-level echo CV:"
)

print(
    subject_consistency_df[
        "mean_echo_cv"
    ].mean()
)


print(
    "\nMaximum subject-level echo CV:"
)

print(
    subject_consistency_df[
        "mean_echo_cv"
    ].max()
)


# ================================================================
# IDENTIFY HIGHEST-VARIABILITY ROIS
# ================================================================

print("\n" + "=" * 70)
print("HIGHEST ECHO-VARIABILITY ROIs")
print("=" * 70)


top_rois = (
    roi_global
    .sort_values(
        "mean_echo_cv",
        ascending=False
    )
    .head(10)
)


print(
    "\nTop 10 ROIs by mean echo CV:"
)


print(
    top_rois[
        [
            "roi",
            "mean_echo_cv",
            "maximum_echo_cv",
            "mean_echo_std"
        ]
    ]
    .to_string(
        index=False
    )
)


# ================================================================
# LOWEST-VARIABILITY ROIS
# ================================================================

print("\n" + "=" * 70)
print("LOWEST ECHO-VARIABILITY ROIs")
print("=" * 70)


lowest_rois = (
    roi_global
    .sort_values(
        "mean_echo_cv",
        ascending=True
    )
    .head(10)
)


print(
    "\n10 most consistent ROIs by mean echo CV:"
)


print(
    lowest_rois[
        [
            "roi",
            "mean_echo_cv",
            "maximum_echo_cv",
            "mean_echo_std"
        ]
    ]
    .to_string(
        index=False
    )
)


# ================================================================
# ECHO CORRELATION
# ================================================================

print("\n" + "=" * 70)
print("ECHO-TO-ECHO CORRELATION")
print("=" * 70)


# ----------------------------------------------------------------
# Create subject/ROI matrix for each echo
# ----------------------------------------------------------------

echo_matrices = {}


for echo in range(
    1,
    EXPECTED_ECHOES + 1
):

    echo_df = (
        df[
            df["echo"] == echo
        ]
        .sort_values("subject_id")
    )


    echo_matrices[echo] = (
        echo_df[
            feature_columns
        ]
        .to_numpy(dtype=float)
        .reshape(-1)
    )


# ----------------------------------------------------------------
# Correlation matrix
# ----------------------------------------------------------------

correlation_matrix = np.zeros(
    (
        EXPECTED_ECHOES,
        EXPECTED_ECHOES
    ),
    dtype=float
)


for i in range(
    EXPECTED_ECHOES
):

    for j in range(
        EXPECTED_ECHOES
    ):

        correlation_matrix[i, j] = np.corrcoef(
            echo_matrices[i + 1],
            echo_matrices[j + 1]
        )[0, 1]


correlation_df = pd.DataFrame(
    correlation_matrix,
    index=[
        f"echo_{i}"
        for i in range(1, 6)
    ],
    columns=[
        f"echo_{i}"
        for i in range(1, 6)
    ]
)


correlation_path = os.path.join(
    OUTPUT_DIR,
    "echo_correlation_matrix.csv"
)


correlation_df.to_csv(
    correlation_path
)


print(
    "\nEcho correlation matrix:"
)


print(
    correlation_df.to_string()
)


print(
    "\nCorrelation matrix saved:"
)

print(
    correlation_path
)


# ================================================================
# ADJACENT ECHO CORRELATIONS
# ================================================================

print("\n" + "-" * 70)
print("ADJACENT ECHO CORRELATIONS")
print("-" * 70)


adjacent_correlations = []


for echo in range(
    1,
    EXPECTED_ECHOES
):

    correlation = correlation_matrix[
        echo - 1,
        echo
    ]


    adjacent_correlations.append(
        correlation
    )


    print(
        f"Echo {echo} vs Echo {echo + 1}: "
        f"{correlation:.6f}"
    )


mean_adjacent_correlation = np.mean(
    adjacent_correlations
)


minimum_adjacent_correlation = np.min(
    adjacent_correlations
)


print(
    "\nMean adjacent echo correlation:"
)

print(
    mean_adjacent_correlation
)


print(
    "\nMinimum adjacent echo correlation:"
)

print(
    minimum_adjacent_correlation
)


# ================================================================
# ECHO MEAN DIFFERENCE
# ================================================================

print("\n" + "=" * 70)
print("ECHO MEAN DIFFERENCE")
print("=" * 70)


echo_means = (
    df.groupby("echo")[
        feature_columns
    ]
    .mean()
)


echo_mean_difference = []


for echo in range(
    1,
    EXPECTED_ECHOES
):

    difference = np.mean(
        np.abs(
            echo_means.loc[echo + 1]
            -
            echo_means.loc[echo]
        )
    )


    echo_mean_difference.append(
        difference
    )


    print(
        f"Echo {echo} -> Echo {echo + 1}: "
        f"{difference:.8f}"
    )


# ================================================================
# SAVE ECHO MEAN TABLE
# ================================================================

echo_means_path = os.path.join(
    OUTPUT_DIR,
    "echo_roi_means.csv"
)


echo_means.to_csv(
    echo_means_path
)


print(
    "\nEcho ROI mean table saved:"
)

print(
    echo_means_path
)


# ================================================================
# FINAL QC SUMMARY
# ================================================================

print("\n" + "=" * 70)
print("5-ECHO CONSISTENCY QC SUMMARY")
print("=" * 70)


print(
    "\nSubjects analyzed:",
    len(subjects)
)


print(
    "Echoes analyzed:",
    EXPECTED_ECHOES
)


print(
    "AAL ROIs analyzed:",
    EXPECTED_ROIS
)


print(
    "Subject-level consistency rows:",
    len(subject_consistency_df)
)


print(
    "ROI-level consistency rows:",
    len(roi_consistency_df)
)


print(
    "\nMean adjacent echo correlation:",
    f"{mean_adjacent_correlation:.6f}"
)


print(
    "Minimum adjacent echo correlation:",
    f"{minimum_adjacent_correlation:.6f}"
)


print(
    "\nMean subject echo CV:",
    f"{subject_consistency_df['mean_echo_cv'].mean():.6f}"
)


print(
    "Maximum subject echo CV:",
    f"{subject_consistency_df['mean_echo_cv'].max():.6f}"
)


# ================================================================
# BASIC INTEGRITY CHECKS
# ================================================================

integrity_pass = True


if len(subject_consistency_df) != EXPECTED_SUBJECTS:

    print(
        "\nFAIL: Incorrect number of subject consistency rows."
    )

    integrity_pass = False


if len(roi_consistency_df) != (
    EXPECTED_SUBJECTS * EXPECTED_ROIS
):

    print(
        "\nFAIL: Incorrect number of ROI consistency rows."
    )

    integrity_pass = False


if not np.isfinite(
    correlation_matrix
).all():

    print(
        "\nFAIL: Invalid echo correlation values."
    )

    integrity_pass = False


if not np.isfinite(
    roi_global[
        [
            "mean_echo_std",
            "mean_echo_cv"
        ]
    ].to_numpy()
).all():

    print(
        "\nFAIL: Invalid ROI consistency statistics."
    )

    integrity_pass = False


# ================================================================
# FINAL STATUS
# ================================================================

print("\n" + "=" * 70)


if integrity_pass:

    print(
        "STATUS: SUCCESS"
    )

    print("=" * 70)

    print(
        "\n5-echo AAL consistency analysis completed."
    )

    print(
        "\nThe five echoes were analyzed independently "
        "without prematurely averaging them."
    )

    print(
        "\nGenerated QC files:"
    )

    print(
        "  1. echo_global_statistics.csv"
    )

    print(
        "  2. subject_echo_consistency.csv"
    )

    print(
        "  3. roi_echo_consistency.csv"
    )

    print(
        "  4. aal_roi_echo_consistency.csv"
    )

    print(
        "  5. echo_correlation_matrix.csv"
    )

    print(
        "  6. echo_roi_means.csv"
    )

    print(
        "\nDo NOT choose the final echo-combination strategy "
        "from assumptions alone."
    )

    print(
        "Use the QC results to determine the next step."
    )

else:

    print(
        "STATUS: CHECK REQUIRED"
    )

    print("=" * 70)

    print(
        "\nOne or more integrity checks failed."
    )


print("\n" + "=" * 70)
print(
    "5-ECHO AAL ECHO CONSISTENCY QC COMPLETED"
)
print("=" * 70)