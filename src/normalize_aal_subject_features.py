import os
import numpy as np
import pandas as pd


# ======================================================================
# COBRE SUBJECT-LEVEL AAL sMRI FEATURE Z-SCORE NORMALIZATION
# ======================================================================

print("=" * 70)
print("COBRE SUBJECT-LEVEL AAL sMRI FEATURE Z-SCORE NORMALIZATION")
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

OUTPUT_FILE = (
    r"processed_data\smri\features\aal_5e"
    r"\COBRE_MPRAGE_5E_AAL_sMRI_subject_features_zscore.csv"
)


# ======================================================================
# EXPECTED DATASET
# ======================================================================

EXPECTED_SUBJECTS = 15
EXPECTED_ROIS = 116
EXPECTED_COLUMNS = EXPECTED_ROIS + 1


# ======================================================================
# LOAD INPUT
# ======================================================================

print("\n" + "-" * 70)
print("LOADING SUBJECT-LEVEL FEATURE MATRIX")
print("-" * 70)

print("\nInput:")
print(INPUT_FILE)

if not os.path.exists(INPUT_FILE):
    raise FileNotFoundError(
        f"Input feature matrix not found:\n{INPUT_FILE}"
    )

df = pd.read_csv(INPUT_FILE)

print("\nFeature matrix loaded successfully.")

print("\nShape:")
print(df.shape)


# ======================================================================
# INPUT STRUCTURE VERIFICATION
# ======================================================================

print("\n" + "=" * 70)
print("INPUT STRUCTURE VERIFICATION")
print("=" * 70)

if "subject_id" not in df.columns:
    raise ValueError(
        "subject_id column is missing."
    )

feature_columns = [
    column
    for column in df.columns
    if str(column).startswith("sMRI_AAL_")
]

print("\nSubjects:")
print(df["subject_id"].nunique())

print("Rows:")
print(len(df))

print("AAL ROI features:")
print(len(feature_columns))

print("Expected AAL ROI features:")
print(EXPECTED_ROIS)


if len(df) != EXPECTED_SUBJECTS:
    raise ValueError(
        f"Expected {EXPECTED_SUBJECTS} subjects, "
        f"but found {len(df)}."
    )

if len(feature_columns) != EXPECTED_ROIS:
    raise ValueError(
        f"Expected {EXPECTED_ROIS} AAL features, "
        f"but found {len(feature_columns)}."
    )

if len(df.columns) != EXPECTED_COLUMNS:
    raise ValueError(
        f"Expected {EXPECTED_COLUMNS} columns, "
        f"but found {len(df.columns)}."
    )

print("\nInput structure: PASS")


# ======================================================================
# SUBJECT ID VERIFICATION
# ======================================================================

print("\n" + "=" * 70)
print("SUBJECT ID VERIFICATION")
print("=" * 70)

unique_subjects = df["subject_id"].nunique()

duplicate_subjects = (
    df["subject_id"].duplicated().sum()
)

print("\nUnique subjects:")
print(unique_subjects)

print("Duplicate subject IDs:")
print(duplicate_subjects)


if unique_subjects != EXPECTED_SUBJECTS:
    raise ValueError(
        "Unexpected number of unique subjects."
    )

if duplicate_subjects != 0:
    raise ValueError(
        "Duplicate subject IDs detected."
    )

print("\nSubject ID verification: PASS")


# ======================================================================
# CONVERT FEATURES TO NUMERIC
# ======================================================================

print("\n" + "=" * 70)
print("FEATURE DATA VALIDATION")
print("=" * 70)

features = (
    df[feature_columns]
    .apply(
        pd.to_numeric,
        errors="coerce"
    )
)

feature_array = features.to_numpy(
    dtype=np.float64
)


# ======================================================================
# NAN / INF CHECK
# ======================================================================

nan_count = np.isnan(
    feature_array
).sum()

inf_count = np.isinf(
    feature_array
).sum()

print("\nNaN values:")
print(nan_count)

print("Infinite values:")
print(inf_count)


if nan_count != 0:
    raise ValueError(
        "Input contains NaN values."
    )

if inf_count != 0:
    raise ValueError(
        "Input contains infinite values."
    )

print("\nInput finite-value check: PASS")


# ======================================================================
# INPUT STATISTICS
# ======================================================================

print("\n" + "=" * 70)
print("INPUT FEATURE STATISTICS")
print("=" * 70)

print("\nMinimum:")
print(np.min(feature_array))

print("Maximum:")
print(np.max(feature_array))

print("Mean:")
print(np.mean(feature_array))

print("Median:")
print(np.median(feature_array))

print("Standard deviation:")
print(np.std(feature_array))


# ======================================================================
# CHECK CONSTANT FEATURES
# ======================================================================

print("\n" + "=" * 70)
print("CONSTANT FEATURE CHECK")
print("=" * 70)

input_feature_std = features.std(
    axis=0,
    ddof=1
)

constant_features = (
    input_feature_std == 0
)

constant_count = int(
    constant_features.sum()
)

print("\nConstant AAL ROIs:")
print(constant_count)


if constant_count != 0:

    print(
        "\nConstant ROIs detected:"
    )

    for column in feature_columns:

        if input_feature_std[column] == 0:

            print(
                " ",
                column
            )

    raise ValueError(
        "Cannot perform standard z-score normalization "
        "because constant ROI features are present."
    )

print(
    "\nConstant feature check: PASS"
)


# ======================================================================
# Z-SCORE NORMALIZATION
# ======================================================================

print("\n" + "=" * 70)
print("Z-SCORE NORMALIZATION")
print("=" * 70)

print(
    "\nNormalization method:"
)

print(
    "ROI-wise standardization across the 15 subjects"
)

print(
    "\nFormula:"
)

print(
    "z = (x - mean) / standard deviation"
)

print(
    "\nEach AAL ROI is standardized independently."
)

print(
    "The subject_id column is NOT normalized."
)


# ----------------------------------------------------------------------
# Calculate mean and standard deviation from the complete dataset
# ----------------------------------------------------------------------

roi_means = features.mean(
    axis=0
)

roi_stds = features.std(
    axis=0,
    ddof=1
)


# ----------------------------------------------------------------------
# Perform z-score normalization
# ----------------------------------------------------------------------

normalized_features = (
    features
    .subtract(
        roi_means,
        axis="columns"
    )
    .divide(
        roi_stds,
        axis="columns"
    )
)


normalized_array = (
    normalized_features
    .to_numpy(
        dtype=np.float64
    )
)


# ======================================================================
# NORMALIZED DATA VALIDATION
# ======================================================================

print("\n" + "=" * 70)
print("NORMALIZED FEATURE VALIDATION")
print("=" * 70)

normalized_nan = np.isnan(
    normalized_array
).sum()

normalized_inf = np.isinf(
    normalized_array
).sum()


print("\nNormalized NaN values:")
print(normalized_nan)

print("Normalized infinite values:")
print(normalized_inf)


if normalized_nan != 0:
    raise ValueError(
        "Normalized matrix contains NaN values."
    )

if normalized_inf != 0:
    raise ValueError(
        "Normalized matrix contains infinite values."
    )

print(
    "\nNormalized finite-value check: PASS"
)


# ======================================================================
# VERIFY ROI MEANS AFTER NORMALIZATION
# ======================================================================

print("\n" + "=" * 70)
print("POST-NORMALIZATION ROI MEAN CHECK")
print("=" * 70)

normalized_roi_means = (
    normalized_features.mean(
        axis=0
    )
)

maximum_absolute_mean = np.max(
    np.abs(
        normalized_roi_means.to_numpy(
            dtype=np.float64
        )
    )
)

print(
    "\nMaximum absolute ROI mean:"
)

print(
    maximum_absolute_mean
)


# Numerical tolerance
MEAN_TOLERANCE = 1e-10

if maximum_absolute_mean < MEAN_TOLERANCE:

    print(
        "ROI mean normalization: PASS"
    )

else:

    print(
        "ROI mean normalization: WARNING"
    )


# ======================================================================
# VERIFY ROI STANDARD DEVIATIONS
# ======================================================================

print("\n" + "=" * 70)
print("POST-NORMALIZATION ROI STANDARD DEVIATION CHECK")
print("=" * 70)

normalized_roi_stds = (
    normalized_features.std(
        axis=0,
        ddof=1
    )
)

minimum_normalized_std = (
    normalized_roi_stds.min()
)

maximum_normalized_std = (
    normalized_roi_stds.max()
)

maximum_std_error = np.max(
    np.abs(
        normalized_roi_stds.to_numpy(
            dtype=np.float64
        )
        - 1.0
    )
)


print(
    "\nMinimum normalized ROI std:"
)

print(
    minimum_normalized_std
)

print(
    "Maximum normalized ROI std:"
)

print(
    maximum_normalized_std
)

print(
    "Maximum deviation from std=1:"
)

print(
    maximum_std_error
)


STD_TOLERANCE = 1e-10

if maximum_std_error < STD_TOLERANCE:

    print(
        "\nROI standard deviation normalization: PASS"
    )

else:

    print(
        "\nROI standard deviation normalization: WARNING"
    )


# ======================================================================
# GLOBAL NORMALIZED STATISTICS
# ======================================================================

print("\n" + "=" * 70)
print("GLOBAL NORMALIZED FEATURE STATISTICS")
print("=" * 70)

normalized_global_min = np.min(
    normalized_array
)

normalized_global_max = np.max(
    normalized_array
)

normalized_global_mean = np.mean(
    normalized_array
)

normalized_global_median = np.median(
    normalized_array
)

normalized_global_std = np.std(
    normalized_array
)


print("\nMinimum:")
print(normalized_global_min)

print("Maximum:")
print(normalized_global_max)

print("Mean:")
print(normalized_global_mean)

print("Median:")
print(normalized_global_median)

print("Standard deviation:")
print(normalized_global_std)


# ======================================================================
# NORMALIZED ZERO CHECK
# ======================================================================

normalized_zero_count = (
    normalized_array == 0
).sum()

normalized_zero_percentage = (
    normalized_zero_count
    / normalized_array.size
    * 100
)


print("\n" + "-" * 70)
print("NORMALIZED ZERO-VALUE CHECK")
print("-" * 70)

print(
    "\nExactly zero values:"
)

print(
    normalized_zero_count
)

print(
    "Zero percentage:"
)

print(
    f"{normalized_zero_percentage:.4f}%"
)


# ======================================================================
# NORMALIZED FEATURE RANGE / OUTLIER SCREEN
# ======================================================================

print("\n" + "=" * 70)
print("NORMALIZED FEATURE OUTLIER SCREENING")
print("=" * 70)

values_below_minus_5 = np.sum(
    normalized_array < -5
)

values_above_5 = np.sum(
    normalized_array > 5
)

absolute_above_5 = (
    np.abs(
        normalized_array
    ) > 5
).sum()


print(
    "\nValues < -5:"
)

print(
    values_below_minus_5
)

print(
    "Values > 5:"
)

print(
    values_above_5
)

print(
    "Values with |z| > 5:"
)

print(
    absolute_above_5
)


if absolute_above_5 == 0:

    print(
        "\nExtreme normalized-value check: PASS"
    )

else:

    print(
        "\nExtreme normalized-value check: WARNING"
    )

    print(
        "This does not automatically mean the data are invalid."
    )


# ======================================================================
# SUBJECT-LEVEL NORMALIZED STATISTICS
# ======================================================================

print("\n" + "=" * 70)
print("SUBJECT-LEVEL NORMALIZED STATISTICS")
print("=" * 70)

normalized_subject_means = (
    normalized_features.mean(
        axis=1
    )
)

normalized_subject_stds = (
    normalized_features.std(
        axis=1,
        ddof=1
    )
)


print(
    "\nMinimum subject normalized mean:"
)

print(
    normalized_subject_means.min()
)

print(
    "Maximum subject normalized mean:"
)

print(
    normalized_subject_means.max()
)

print(
    "\nMinimum subject normalized std:"
)

print(
    normalized_subject_stds.min()
)

print(
    "Maximum subject normalized std:"
)

print(
    normalized_subject_stds.max()
)


# ======================================================================
# SUBJECT-LEVEL OUTLIER SCREENING AFTER NORMALIZATION
# ======================================================================

print("\n" + "=" * 70)
print("NORMALIZED SUBJECT-LEVEL OUTLIER SCREENING")
print("=" * 70)

subject_mean_global = (
    normalized_subject_means.mean()
)

subject_mean_std = (
    normalized_subject_means.std(
        ddof=1
    )
)


if subject_mean_std > 0:

    normalized_subject_z = (
        (
            normalized_subject_means
            - subject_mean_global
        )
        / subject_mean_std
    )

else:

    normalized_subject_z = pd.Series(
        np.zeros(
            len(df)
        ),
        index=df.index
    )


normalized_subject_outliers = (
    np.abs(
        normalized_subject_z
    ) > 3
)


normalized_outlier_subjects = (
    df.loc[
        normalized_subject_outliers,
        "subject_id"
    ]
    .tolist()
)


print(
    "\nSubjects with |Z| > 3:"
)

print(
    len(
        normalized_outlier_subjects
    )
)


if len(
    normalized_outlier_subjects
) == 0:

    print(
        "No extreme normalized subject-level outliers detected."
    )

    print(
        "Normalized outlier screening: PASS"
    )

else:

    print(
        "Outlier subjects:"
    )

    for subject in normalized_outlier_subjects:

        print(
            " ",
            subject
        )

    print(
        "Normalized outlier screening: WARNING"
    )


# ======================================================================
# CREATE OUTPUT DATAFRAME
# ======================================================================

print("\n" + "=" * 70)
print("CREATING NORMALIZED FEATURE MATRIX")
print("=" * 70)

normalized_df = pd.DataFrame(
    normalized_array,
    columns=feature_columns
)

normalized_df.insert(
    0,
    "subject_id",
    df["subject_id"].values
)


print(
    "\nOutput shape:"
)

print(
    normalized_df.shape
)


# ======================================================================
# OUTPUT STRUCTURE VERIFICATION
# ======================================================================

if normalized_df.shape != (
    EXPECTED_SUBJECTS,
    EXPECTED_COLUMNS
):

    raise ValueError(
        f"Unexpected normalized matrix shape: "
        f"{normalized_df.shape}"
    )


if (
    normalized_df["subject_id"]
    .tolist()
    !=
    df["subject_id"]
    .tolist()
):

    raise ValueError(
        "Subject ordering changed during normalization."
    )


print(
    "\nOutput structure verification: PASS"
)

print(
    "Subject ordering preserved: PASS"
)

print(
    "AAL ROI ordering preserved: PASS"
)


# ======================================================================
# SAVE NORMALIZED MATRIX
# ======================================================================

print("\n" + "=" * 70)
print("SAVING Z-SCORE NORMALIZED FEATURE MATRIX")
print("=" * 70)

normalized_df.to_csv(
    OUTPUT_FILE,
    index=False
)


print(
    "\nOutput:"
)

print(
    OUTPUT_FILE
)

print(
    "\nFile saved successfully."
)


# ======================================================================
# RELOAD AND VERIFY SAVED FILE
# ======================================================================

print("\n" + "=" * 70)
print("VERIFYING SAVED NORMALIZED FILE")
print("=" * 70)

saved_df = pd.read_csv(
    OUTPUT_FILE
)


print(
    "\nReloaded shape:"
)

print(
    saved_df.shape
)


if saved_df.shape != normalized_df.shape:

    raise ValueError(
        "Reloaded normalized file has an unexpected shape."
    )


saved_features = (
    saved_df[feature_columns]
    .apply(
        pd.to_numeric,
        errors="coerce"
    )
)


saved_array = (
    saved_features
    .to_numpy(
        dtype=np.float64
    )
)


saved_nan = np.isnan(
    saved_array
).sum()

saved_inf = np.isinf(
    saved_array
).sum()


print(
    "\nVerified NaN values:"
)

print(
    saved_nan
)

print(
    "Verified infinite values:"
)

print(
    saved_inf
)


if saved_nan != 0:
    raise ValueError(
        "Saved normalized file contains NaN values."
    )

if saved_inf != 0:
    raise ValueError(
        "Saved normalized file contains infinite values."
    )


print(
    "\nSaved file verification: PASS"
)


# ======================================================================
# VERIFY ORIGINAL DATA WAS NOT MODIFIED
# ======================================================================

print("\n" + "=" * 70)
print("ORIGINAL FEATURE MATRIX PRESERVATION CHECK")
print("=" * 70)

original_again = pd.read_csv(
    INPUT_FILE
)


if not original_again.equals(
    df
):

    raise ValueError(
        "Original feature matrix changed unexpectedly."
    )


print(
    "\nOriginal raw subject-level feature matrix:"
)

print(
    "PRESERVED"
)

print(
    "Original matrix preservation: PASS"
)


# ======================================================================
# SAVE NORMALIZATION STATISTICS
# ======================================================================

normalization_statistics = pd.DataFrame(
    {
        "roi": feature_columns,
        "mean_before_normalization":
            roi_means.values,
        "std_before_normalization":
            roi_stds.values,
        "mean_after_normalization":
            normalized_roi_means.values,
        "std_after_normalization":
            normalized_roi_stds.values
    }
)


statistics_file = os.path.join(
    OUTPUT_DIR,
    "aal_zscore_normalization_statistics.csv"
)


normalization_statistics.to_csv(
    statistics_file,
    index=False
)


print(
    "\nNormalization statistics saved:"
)

print(
    statistics_file
)


# ======================================================================
# FINAL SUMMARY
# ======================================================================

print("\n" + "=" * 70)
print("Z-SCORE NORMALIZATION SUMMARY")
print("=" * 70)

print(
    "\nInput dataset:"
)

print(
    f"  Subjects       : {EXPECTED_SUBJECTS}"
)

print(
    f"  AAL ROIs       : {EXPECTED_ROIS}"
)

print(
    f"  Input matrix   : "
    f"{EXPECTED_SUBJECTS} × {EXPECTED_COLUMNS}"
)


print(
    "\nNormalization:"
)

print(
    "  Method         : ROI-wise z-score"
)

print(
    "  Axis           : Across subjects"
)

print(
    "  Original file  : Preserved"
)


print(
    "\nOutput dataset:"
)

print(
    f"  Subjects       : {len(normalized_df)}"
)

print(
    f"  AAL ROIs       : {len(feature_columns)}"
)

print(
    f"  Output matrix  : {normalized_df.shape}"
)


print(
    "\nValidation:"
)

print(
    f"  NaN values     : {saved_nan}"
)

print(
    f"  Infinite values: {saved_inf}"
)

print(
    f"  Max |ROI mean| : "
    f"{maximum_absolute_mean:.3e}"
)

print(
    f"  Max |std - 1|  : "
    f"{maximum_std_error:.3e}"
)


# ======================================================================
# FINAL STATUS
# ======================================================================

print("\n" + "=" * 70)


if (
    normalized_df.shape
    == (
        EXPECTED_SUBJECTS,
        EXPECTED_COLUMNS
    )
    and saved_nan == 0
    and saved_inf == 0
    and constant_count == 0
    and maximum_absolute_mean < MEAN_TOLERANCE
    and maximum_std_error < STD_TOLERANCE
):

    print(
        "STATUS: SUCCESS"
    )

    print("\n")

    print(
        "The 116 AAL subject-level sMRI features "
        "were successfully z-score standardized."
    )

    print(
        "\nFinal normalized representation:"
    )

    print(
        f"{EXPECTED_SUBJECTS} subjects × "
        f"{EXPECTED_ROIS} AAL ROI features"
    )

    print(
        "\nNormalized matrix:"
    )

    print(
        OUTPUT_FILE
    )

    print(
        "\nNormalization statistics:"
    )

    print(
        statistics_file
    )

    print(
        "\nThe original subject-level feature matrix "
        "was preserved unchanged."
    )

    print(
        "\nReady for the next standardized-feature QC stage."
    )

else:

    print(
        "STATUS: CHECK REQUIRED"
    )

    print(
        "\nOne or more normalization checks failed."
    )


print("=" * 70)

print(
    "AAL sMRI Z-SCORE NORMALIZATION COMPLETED"
)

print("=" * 70)