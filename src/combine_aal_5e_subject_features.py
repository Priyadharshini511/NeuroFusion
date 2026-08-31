import os
import numpy as np
import pandas as pd


# ======================================================================
# COBRE MPRAGE 5-ECHO AAL sMRI SUBJECT-LEVEL FEATURE COMBINATION
# ======================================================================

print("=" * 70)
print("COBRE MPRAGE 5-ECHO AAL sMRI SUBJECT-LEVEL FEATURE COMBINATION")
print("=" * 70)


# ----------------------------------------------------------------------
# PATHS
# ----------------------------------------------------------------------

INPUT_FILE = (
    r"processed_data\smri\features\aal_5e"
    r"\COBRE_MPRAGE_5E_AAL_sMRI_features.csv"
)

OUTPUT_DIR = (
    r"processed_data\smri\features\aal_5e"
)

OUTPUT_FILE = os.path.join(
    OUTPUT_DIR,
    "COBRE_MPRAGE_5E_AAL_sMRI_subject_features.csv"
)

os.makedirs(
    OUTPUT_DIR,
    exist_ok=True
)


# ----------------------------------------------------------------------
# EXPECTED DATASET
# ----------------------------------------------------------------------

EXPECTED_SUBJECTS = 15
EXPECTED_ECHOES = 5
EXPECTED_ROIS = 116
EXPECTED_ROWS = EXPECTED_SUBJECTS * EXPECTED_ECHOES


# ----------------------------------------------------------------------
# LOAD DATA
# ----------------------------------------------------------------------

print("\n" + "-" * 70)
print("LOADING 5-ECHO FEATURE MATRIX")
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


# ----------------------------------------------------------------------
# VERIFY INPUT COLUMNS
# ----------------------------------------------------------------------

print("\n" + "=" * 70)
print("INPUT STRUCTURE VERIFICATION")
print("=" * 70)

required_metadata = [
    "subject_id",
    "echo"
]

for column in required_metadata:

    if column not in df.columns:

        raise ValueError(
            f"Required column missing: {column}"
        )

    print(
        f"{column:15s}: FOUND"
    )


feature_columns = [
    column
    for column in df.columns
    if column.startswith("sMRI_AAL_")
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

print("\nAAL feature count: PASS")


# ----------------------------------------------------------------------
# VERIFY INPUT ROW COUNT
# ----------------------------------------------------------------------

print("\n" + "=" * 70)
print("INPUT DATASET VERIFICATION")
print("=" * 70)

print("\nExpected rows:")
print(EXPECTED_ROWS)

print("Actual rows:")
print(len(df))

if len(df) != EXPECTED_ROWS:

    raise ValueError(
        f"Expected {EXPECTED_ROWS} rows, "
        f"but found {len(df)}."
    )

print("Row count: PASS")


# ----------------------------------------------------------------------
# VERIFY SUBJECTS
# ----------------------------------------------------------------------

subjects = sorted(
    df["subject_id"].astype(str).unique()
)

print("\nExpected subjects:")
print(EXPECTED_SUBJECTS)

print("Actual subjects:")
print(len(subjects))

if len(subjects) != EXPECTED_SUBJECTS:

    raise ValueError(
        f"Expected {EXPECTED_SUBJECTS} subjects, "
        f"but found {len(subjects)}."
    )

print("Subject count: PASS")


# ----------------------------------------------------------------------
# VERIFY ECHOES
# ----------------------------------------------------------------------

echo_values = sorted(
    df["echo"].astype(int).unique()
)

print("\nEcho values found:")
print(echo_values)

expected_echoes = list(
    range(1, EXPECTED_ECHOES + 1)
)

print("\nExpected echo values:")
print(expected_echoes)

if echo_values != expected_echoes:

    raise ValueError(
        "Echo labels do not match expected values 1-5."
    )

print("Echo verification: PASS")


# ----------------------------------------------------------------------
# VERIFY SUBJECT/ECHO COMPLETENESS
# ----------------------------------------------------------------------

print("\n" + "=" * 70)
print("SUBJECT / ECHO COMPLETENESS")
print("=" * 70)

expected_pairs = (
    EXPECTED_SUBJECTS *
    EXPECTED_ECHOES
)

actual_pairs = (
    df[["subject_id", "echo"]]
    .drop_duplicates()
    .shape[0]
)

print("\nExpected subject/echo pairs:")
print(expected_pairs)

print("Actual subject/echo pairs:")
print(actual_pairs)

if actual_pairs != expected_pairs:

    raise ValueError(
        "Subject/echo pair count is incorrect."
    )


duplicate_pairs = (
    df[
        ["subject_id", "echo"]
    ]
    .duplicated()
    .sum()
)

print("\nDuplicate subject/echo pairs:")
print(duplicate_pairs)

if duplicate_pairs != 0:

    raise ValueError(
        "Duplicate subject/echo pairs detected."
    )

print("Duplicate pair check: PASS")


# ----------------------------------------------------------------------
# VERIFY EVERY SUBJECT HAS ALL 5 ECHOES
# ----------------------------------------------------------------------

subject_echo_table = pd.crosstab(
    df["subject_id"],
    df["echo"]
)

print("\nSubject × Echo table:")
print(subject_echo_table)

for subject in subjects:

    subject_echoes = sorted(
        df.loc[
            df["subject_id"].astype(str) == subject,
            "echo"
        ].astype(int).tolist()
    )

    if subject_echoes != expected_echoes:

        raise ValueError(
            f"Subject {subject} does not contain "
            f"all five echoes."
        )

print(
    "\nAll subjects contain echoes 1-5: PASS"
)


# ----------------------------------------------------------------------
# FEATURE DATA VALIDATION
# ----------------------------------------------------------------------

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
    dtype=np.float64
)

nan_count = np.isnan(
    feature_array
).sum()

inf_count = np.isinf(
    feature_array
).sum()

print("\nFeature matrix:")
print(features.shape)

print("\nNaN values:")
print(nan_count)

print("Infinite values:")
print(inf_count)

if nan_count != 0:

    raise ValueError(
        "NaN values detected in feature matrix."
    )

if inf_count != 0:

    raise ValueError(
        "Infinite values detected in feature matrix."
    )

print("\nFeature finite-value check: PASS")


# ----------------------------------------------------------------------
# SAVE ORIGINAL ROW ORDER
# ----------------------------------------------------------------------

# Make sure subject IDs are strings and echo values are integers.

df["subject_id"] = (
    df["subject_id"]
    .astype(str)
)

df["echo"] = (
    pd.to_numeric(
        df["echo"],
        errors="raise"
    )
    .astype(int)
)


# ----------------------------------------------------------------------
# SORT DATA
# ----------------------------------------------------------------------

df = df.sort_values(
    ["subject_id", "echo"]
).reset_index(
    drop=True
)


# ----------------------------------------------------------------------
# CALCULATE SUBJECT-LEVEL MEAN
# ----------------------------------------------------------------------

print("\n" + "=" * 70)
print("COMBINING FIVE ECHOES")
print("=" * 70)

print("\nCombination method:")
print("Mean intensity across Echoes 1-5")

print("\nOperation:")
print(
    "For each subject and each AAL ROI:"
)

print(
    "subject_feature = mean(Echo1, Echo2, Echo3, Echo4, Echo5)"
)


# ----------------------------------------------------------------------
# GROUP BY SUBJECT
# ----------------------------------------------------------------------

subject_features = (
    df.groupby(
        "subject_id",
        sort=True
    )[feature_columns]
    .mean()
    .reset_index()
)


# ----------------------------------------------------------------------
# VERIFY SUBJECT-LEVEL MATRIX
# ----------------------------------------------------------------------

print("\n" + "=" * 70)
print("SUBJECT-LEVEL MATRIX VERIFICATION")
print("=" * 70)

expected_subject_shape = (
    EXPECTED_SUBJECTS,
    EXPECTED_ROIS + 1
)

print("\nExpected shape:")
print(expected_subject_shape)

print("Actual shape:")
print(subject_features.shape)

if subject_features.shape != expected_subject_shape:

    raise ValueError(
        "Subject-level feature matrix shape mismatch."
    )

print("Matrix shape: PASS")


# ----------------------------------------------------------------------
# VERIFY SUBJECT IDS
# ----------------------------------------------------------------------

unique_subjects_output = (
    subject_features["subject_id"]
    .nunique()
)

print("\nUnique subjects:")
print(unique_subjects_output)

if unique_subjects_output != EXPECTED_SUBJECTS:

    raise ValueError(
        "Incorrect number of unique subjects."
    )

print("Subject uniqueness: PASS")


# ----------------------------------------------------------------------
# VERIFY FEATURE VALUES
# ----------------------------------------------------------------------

subject_feature_array = (
    subject_features[
        feature_columns
    ]
    .to_numpy(
        dtype=np.float64
    )
)

subject_nan_count = np.isnan(
    subject_feature_array
).sum()

subject_inf_count = np.isinf(
    subject_feature_array
).sum()

print("\nSubject-level NaN values:")
print(subject_nan_count)

print("Subject-level infinite values:")
print(subject_inf_count)

if subject_nan_count != 0:

    raise ValueError(
        "NaN values detected after echo combination."
    )

if subject_inf_count != 0:

    raise ValueError(
        "Infinite values detected after echo combination."
    )

print("\nSubject-level finite-value check: PASS")


# ----------------------------------------------------------------------
# VERIFY FEATURE RANGE
# ----------------------------------------------------------------------

print("\n" + "-" * 70)
print("SUBJECT-LEVEL FEATURE STATISTICS")
print("-" * 70)

global_min = np.min(
    subject_feature_array
)

global_max = np.max(
    subject_feature_array
)

global_mean = np.mean(
    subject_feature_array
)

global_std = np.std(
    subject_feature_array
)

global_median = np.median(
    subject_feature_array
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


# ----------------------------------------------------------------------
# CHECK ZERO VALUES
# ----------------------------------------------------------------------

zero_count = (
    subject_feature_array == 0
).sum()

print("\nExactly zero values:")
print(zero_count)

if zero_count == 0:

    print("Zero-value check: PASS")

else:

    print(
        "Zero-value check: WARNING"
    )


# ----------------------------------------------------------------------
# PER-ROI STATISTICS
# ----------------------------------------------------------------------

roi_std = (
    subject_features[
        feature_columns
    ].std()
)

constant_rois = (
    roi_std == 0
).sum()

print("\n" + "-" * 70)
print("PER-ROI VARIABILITY")
print("-" * 70)

print("\nROI features:")
print(len(feature_columns))

print("\nConstant ROIs:")
print(int(constant_rois))

print(
    "\nMinimum ROI standard deviation:"
)

print(
    roi_std.min()
)

print(
    "\nMaximum ROI standard deviation:"
)

print(
    roi_std.max()
)

if constant_rois != 0:

    raise ValueError(
        "Constant ROI features detected."
    )

print("\nConstant ROI check: PASS")


# ----------------------------------------------------------------------
# SAVE SUBJECT-LEVEL FEATURE MATRIX
# ----------------------------------------------------------------------

print("\n" + "=" * 70)
print("SAVING SUBJECT-LEVEL FEATURE MATRIX")
print("=" * 70)

subject_features.to_csv(
    OUTPUT_FILE,
    index=False
)

print("\nOutput:")
print(OUTPUT_FILE)

print("\nFile saved successfully.")


# ----------------------------------------------------------------------
# RELOAD AND VERIFY SAVED FILE
# ----------------------------------------------------------------------

print("\n" + "=" * 70)
print("VERIFYING SAVED FILE")
print("=" * 70)

verified_df = pd.read_csv(
    OUTPUT_FILE
)

print("\nReloaded shape:")
print(verified_df.shape)

if verified_df.shape != expected_subject_shape:

    raise ValueError(
        "Saved subject-level matrix has incorrect shape."
    )

verified_feature_columns = [
    column
    for column in verified_df.columns
    if column.startswith("sMRI_AAL_")
]

if len(verified_feature_columns) != EXPECTED_ROIS:

    raise ValueError(
        "Saved file does not contain 116 AAL features."
    )

verified_features = (
    verified_df[
        verified_feature_columns
    ]
    .apply(
        pd.to_numeric,
        errors="coerce"
    )
    .to_numpy(
        dtype=np.float64
    )
)

verified_nan = np.isnan(
    verified_features
).sum()

verified_inf = np.isinf(
    verified_features
).sum()

print("\nVerified NaN values:")
print(verified_nan)

print("Verified infinite values:")
print(verified_inf)

if verified_nan != 0 or verified_inf != 0:

    raise ValueError(
        "Saved matrix contains invalid values."
    )

print("\nSaved file verification: PASS")


# ----------------------------------------------------------------------
# FINAL SUMMARY
# ----------------------------------------------------------------------

print("\n" + "=" * 70)
print("5-ECHO SUBJECT-LEVEL FEATURE COMBINATION SUMMARY")
print("=" * 70)

print(
    "\nInput dataset:"
)

print(
    "Subjects       :",
    EXPECTED_SUBJECTS
)

print(
    "Echoes         :",
    EXPECTED_ECHOES
)

print(
    "AAL ROIs       :",
    EXPECTED_ROIS
)

print(
    "Input rows     :",
    len(df)
)

print(
    "Input columns  :",
    len(df.columns)
)

print(
    "\nOutput dataset:"
)

print(
    "Subjects       :",
    subject_features.shape[0]
)

print(
    "AAL ROI features:",
    subject_features.shape[1] - 1
)

print(
    "Output matrix  :",
    subject_features.shape
)

print(
    "\nCombination method:"
)

print(
    "Arithmetic mean across the 5 echoes"
)

print(
    "\nOutput file:"
)

print(
    OUTPUT_FILE
)


# ----------------------------------------------------------------------
# FINAL STATUS
# ----------------------------------------------------------------------

if (
    subject_features.shape
    == expected_subject_shape
    and verified_nan == 0
    and verified_inf == 0
    and constant_rois == 0
):

    print("\n" + "=" * 70)

    print(
        "STATUS: SUCCESS"
    )

    print("=" * 70)

    print(
        "\nThe five echo-specific AAL feature vectors"
    )

    print(
        "were successfully combined at the subject level."
    )

    print(
        "\nFinal representation:"
    )

    print(
        "15 subjects × 116 AAL ROI features"
    )

    print(
        "\nThe original 75 × 118 five-echo matrix"
    )

    print(
        "has been preserved."
    )

    print(
        "\nThe new subject-level matrix is ready"
    )

    print(
        "for subject-level sMRI preprocessing/QC."
    )

else:

    print("\n" + "=" * 70)

    print(
        "STATUS: CHECK REQUIRED"
    )

    print("=" * 70)


print("\n" + "=" * 70)
print(
    "5-ECHO SUBJECT-LEVEL AAL FEATURE COMBINATION COMPLETED"
)
print("=" * 70)