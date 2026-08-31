import os
import numpy as np
import pandas as pd


# ============================================================
# COBRE sMRI AAL FEATURE MATRIX VERIFICATION
# ============================================================

print("=" * 70)
print("COBRE sMRI AAL FEATURE MATRIX VERIFICATION")
print("=" * 70)


# ------------------------------------------------------------
# Path
# ------------------------------------------------------------

FEATURE_PATH = (
    r"processed_data\smri\features\aal"
    r"\COBRE_AAL_sMRI_features.csv"
)


# ------------------------------------------------------------
# Expected values
# ------------------------------------------------------------

EXPECTED_SUBJECTS = 53
EXPECTED_ROIS = 116
EXPECTED_COLUMNS = EXPECTED_ROIS + 1


# ------------------------------------------------------------
# Check file
# ------------------------------------------------------------

print("\nChecking feature file...")

if not os.path.exists(FEATURE_PATH):
    raise FileNotFoundError(
        f"sMRI feature matrix not found:\n{FEATURE_PATH}"
    )

print("Feature file found:")
print(FEATURE_PATH)


# ------------------------------------------------------------
# Load CSV
# ------------------------------------------------------------

print("\n" + "-" * 70)
print("LOADING FEATURE MATRIX")
print("-" * 70)

df = pd.read_csv(FEATURE_PATH)

print("Matrix shape:", df.shape)


# ------------------------------------------------------------
# Basic structure
# ------------------------------------------------------------

print("\n" + "-" * 70)
print("STRUCTURE VERIFICATION")
print("-" * 70)

print("Rows    :", df.shape[0])
print("Columns :", df.shape[1])

print("\nExpected:")
print("Subjects:", EXPECTED_SUBJECTS)
print("Columns :", EXPECTED_COLUMNS)


shape_ok = (
    df.shape[0] == EXPECTED_SUBJECTS
    and df.shape[1] == EXPECTED_COLUMNS
)

print(
    "\nMatrix shape:",
    "PASS" if shape_ok else "FAIL"
)


# ------------------------------------------------------------
# Subject ID verification
# ------------------------------------------------------------

print("\n" + "-" * 70)
print("SUBJECT ID VERIFICATION")
print("-" * 70)

if "subject_id" not in df.columns:
    raise ValueError(
        "Required column 'subject_id' is missing."
    )

subject_ids = df["subject_id"].astype(str)

unique_subjects = subject_ids.nunique()

print("Total subject IDs :", len(subject_ids))
print("Unique subjects   :", unique_subjects)

unique_ok = (
    unique_subjects == EXPECTED_SUBJECTS
    and len(subject_ids) == unique_subjects
)

print(
    "Unique subjects:",
    "PASS" if unique_ok else "FAIL"
)


# ------------------------------------------------------------
# Duplicate subject check
# ------------------------------------------------------------

duplicates = subject_ids[
    subject_ids.duplicated()
].tolist()

print("\nDuplicate subject IDs:", len(duplicates))

if duplicates:
    print("Duplicates:")
    for subject in duplicates:
        print(" ", subject)

duplicate_ok = len(duplicates) == 0

print(
    "Duplicate check:",
    "PASS" if duplicate_ok else "FAIL"
)


# ------------------------------------------------------------
# Feature column verification
# ------------------------------------------------------------

print("\n" + "-" * 70)
print("ROI FEATURE COLUMN VERIFICATION")
print("-" * 70)

feature_columns = [
    c for c in df.columns
    if c != "subject_id"
]

print("ROI feature columns:", len(feature_columns))

feature_count_ok = (
    len(feature_columns) == EXPECTED_ROIS
)

print(
    "ROI feature count:",
    "PASS" if feature_count_ok else "FAIL"
)


# ------------------------------------------------------------
# Check feature naming
# ------------------------------------------------------------

invalid_names = [
    c for c in feature_columns
    if not c.startswith("sMRI_AAL_")
]

print(
    "\nInvalid feature names:",
    len(invalid_names)
)

if invalid_names:
    print("Invalid names:")
    for name in invalid_names:
        print(" ", name)

feature_names_ok = len(invalid_names) == 0

print(
    "Feature naming:",
    "PASS" if feature_names_ok else "FAIL"
)


# ------------------------------------------------------------
# Check duplicate columns
# ------------------------------------------------------------

duplicate_columns = df.columns[
    df.columns.duplicated()
].tolist()

print("\nDuplicate columns:", len(duplicate_columns))

if duplicate_columns:
    for col in duplicate_columns:
        print(" ", col)

duplicate_columns_ok = (
    len(duplicate_columns) == 0
)

print(
    "Column uniqueness:",
    "PASS" if duplicate_columns_ok else "FAIL"
)


# ------------------------------------------------------------
# Check missing values
# ------------------------------------------------------------

print("\n" + "-" * 70)
print("MISSING VALUE VERIFICATION")
print("-" * 70)

missing_total = int(df.isna().sum().sum())

print("Total missing values:", missing_total)

missing_ok = missing_total == 0

print(
    "Missing values:",
    "PASS" if missing_ok else "FAIL"
)


# ------------------------------------------------------------
# Convert ROI features to numeric
# ------------------------------------------------------------

print("\n" + "-" * 70)
print("NUMERIC FEATURE VERIFICATION")
print("-" * 70)

X = df[feature_columns].apply(
    pd.to_numeric,
    errors="coerce"
)

non_numeric_count = int(
    X.isna().sum().sum()
)

print(
    "Non-numeric feature values:",
    non_numeric_count
)

numeric_ok = non_numeric_count == 0

print(
    "Numeric features:",
    "PASS" if numeric_ok else "FAIL"
)


# ------------------------------------------------------------
# NaN / Inf verification
# ------------------------------------------------------------

X_array = X.to_numpy(dtype=np.float64)

nan_count = int(
    np.isnan(X_array).sum()
)

inf_count = int(
    np.isinf(X_array).sum()
)

print("\nNaN values :", nan_count)
print("Inf values :", inf_count)

finite_ok = (
    nan_count == 0
    and inf_count == 0
)

print(
    "Finite values:",
    "PASS" if finite_ok else "FAIL"
)


# ------------------------------------------------------------
# Feature statistics
# ------------------------------------------------------------

print("\n" + "-" * 70)
print("FEATURE VALUE STATISTICS")
print("-" * 70)

if finite_ok:

    print(
        "Minimum feature value:",
        float(np.min(X_array))
    )

    print(
        "Maximum feature value:",
        float(np.max(X_array))
    )

    print(
        "Mean feature value:",
        float(np.mean(X_array))
    )

    print(
        "Standard deviation:",
        float(np.std(X_array))
    )


# ------------------------------------------------------------
# Check constant features
# ------------------------------------------------------------

print("\n" + "-" * 70)
print("FEATURE VARIANCE CHECK")
print("-" * 70)

if finite_ok:

    feature_std = np.std(
        X_array,
        axis=0
    )

    constant_features = [
        feature_columns[i]
        for i, std in enumerate(feature_std)
        if np.isclose(std, 0.0)
    ]

    print(
        "Constant ROI features:",
        len(constant_features)
    )

    if constant_features:
        print("\nConstant features:")
        for feature in constant_features:
            print(" ", feature)

    variance_ok = (
        len(constant_features) == 0
    )

else:

    variance_ok = False


print(
    "Feature variance:",
    "PASS" if variance_ok else "CHECK"
)


# ------------------------------------------------------------
# Check subject ordering
# ------------------------------------------------------------

print("\n" + "-" * 70)
print("SUBJECT ORDER VERIFICATION")
print("-" * 70)

print("First 5 subjects:")

for subject in subject_ids.head(5):
    print(" ", subject)

print("\nLast 5 subjects:")

for subject in subject_ids.tail(5):
    print(" ", subject)


# ------------------------------------------------------------
# Check ROI labels
# ------------------------------------------------------------

print("\n" + "-" * 70)
print("AAL ROI LABEL VERIFICATION")
print("-" * 70)

roi_labels = []

for column in feature_columns:

    try:
        label = int(
            column.replace(
                "sMRI_AAL_",
                ""
            )
        )

        roi_labels.append(label)

    except ValueError:

        pass


print("ROI labels detected:", len(roi_labels))

if roi_labels:

    print(
        "Minimum ROI label:",
        min(roi_labels)
    )

    print(
        "Maximum ROI label:",
        max(roi_labels)
    )

    print(
        "First 10 ROI labels:",
        roi_labels[:10]
    )

    print(
        "Last 10 ROI labels:",
        roi_labels[-10:]
    )


roi_label_ok = (
    len(roi_labels) == EXPECTED_ROIS
)


print(
    "ROI label verification:",
    "PASS" if roi_label_ok else "FAIL"
)


# ------------------------------------------------------------
# Check complete matrix
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("FINAL sMRI FEATURE MATRIX STATUS")
print("=" * 70)

all_checks = [
    shape_ok,
    unique_ok,
    duplicate_ok,
    feature_count_ok,
    feature_names_ok,
    duplicate_columns_ok,
    missing_ok,
    numeric_ok,
    finite_ok,
    variance_ok,
    roi_label_ok
]

if all(all_checks):

    print("STATUS: SUCCESS")
    print()
    print("The sMRI AAL feature matrix is valid.")
    print()
    print("Subjects       :", EXPECTED_SUBJECTS)
    print("AAL ROI        :", EXPECTED_ROIS)
    print("Final matrix   :", df.shape)
    print("Missing values :", missing_total)
    print("NaN values     :", nan_count)
    print("Inf values     :", inf_count)
    print()
    print(
        "READY FOR DOWNSTREAM NEUROFUSION PROCESSING."
    )

else:

    print("STATUS: VERIFICATION FAILED")
    print()
    print(
        "DO NOT proceed to fusion until the failed "
        "checks are resolved."
    )

print("=" * 70)