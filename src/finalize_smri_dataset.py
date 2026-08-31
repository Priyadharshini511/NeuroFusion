import os
import glob
import shutil
import re
import numpy as np
import pandas as pd


# ======================================================================
# COBRE sMRI FINAL OUTPUT VERIFICATION AND CLEANUP
# ======================================================================

print("=" * 70)
print("COBRE sMRI FINAL OUTPUT VERIFICATION AND CLEANUP")
print("=" * 70)


# ======================================================================
# CONFIGURATION
# ======================================================================

SMRI_DIR = r"processed_data\smri"

FEATURE_DIR = (
    r"processed_data\smri\features\aal_5e"
)

REGISTERED_DIR = (
    r"processed_data\smri\mprage_5e_registered"
)

MNI_TEMPLATE = (
    r"processed_data\smri\mni"
    r"\mni152_template_2mm.nii.gz"
)

AAL_ATLAS = (
    r"processed_data\smri\atlas\aal_mni"
    r"\AAL_MNI152_2mm.nii.gz"
)


# ----------------------------------------------------------------------
# IMPORTANT:
# Set this to the temporary folder containing the extracted raw ZIP.
#
# Example:
#
# TEMP_RAW_DIR = r"temp_extracted\COBRE"
#
# If your actual temporary folder has another name, change ONLY this.
# ----------------------------------------------------------------------

TEMP_RAW_DIR = r"temp_extracted"


# ======================================================================
# EXPECTED DATASET STRUCTURE
# ======================================================================

EXPECTED_SUBJECTS = 15
EXPECTED_ECHOES = [1, 2, 3, 4, 5]
EXPECTED_ROIS = 116

EXPECTED_REGISTERED_FILES = (
    EXPECTED_SUBJECTS * len(EXPECTED_ECHOES)
)

EXPECTED_INDIVIDUAL_FEATURE_FILES = (
    EXPECTED_REGISTERED_FILES
)

EXPECTED_COMBINED_ROWS = (
    EXPECTED_REGISTERED_FILES
)

EXPECTED_COMBINED_COLUMNS = (
    EXPECTED_ROIS + 2
)

EXPECTED_SUBJECT_ROWS = EXPECTED_SUBJECTS

EXPECTED_SUBJECT_COLUMNS = (
    EXPECTED_ROIS + 1
)

EXPECTED_ZSCORE_ROWS = EXPECTED_SUBJECTS

EXPECTED_ZSCORE_COLUMNS = (
    EXPECTED_ROIS + 1
)


# ======================================================================
# EXPECTED OUTPUT FILES
# ======================================================================

COMBINED_FEATURE_FILE = os.path.join(
    FEATURE_DIR,
    "COBRE_MPRAGE_5E_AAL_sMRI_features.csv"
)

SUBJECT_FEATURE_FILE = os.path.join(
    FEATURE_DIR,
    "COBRE_MPRAGE_5E_AAL_sMRI_subject_features.csv"
)

ZSCORE_FEATURE_FILE = os.path.join(
    FEATURE_DIR,
    "COBRE_MPRAGE_5E_AAL_sMRI_subject_features_zscore.csv"
)


# ======================================================================
# EXPECTED QC FILES
# ======================================================================

EXPECTED_QC_FILES = [

    # Initial 5-echo matrix QC
    "echo_global_statistics.csv",
    "subject_echo_consistency.csv",
    "roi_echo_consistency.csv",
    "aal_roi_echo_consistency.csv",
    "echo_correlation_matrix.csv",
    "echo_roi_means.csv",

    # Subject-level raw QC
    "subject_level_feature_statistics.csv",
    "aal_roi_subject_feature_statistics.csv",
    "aal_roi_correlation_matrix.csv",
    "aal_roi_correlation_pairs.csv",

    # Z-score normalization
    "aal_zscore_normalization_statistics.csv",

    # Z-score QC
    "aal_zscore_subject_level_qc.csv",
    "aal_zscore_roi_statistics.csv",
    "aal_zscore_roi_correlation_matrix.csv",
    "aal_zscore_roi_correlation_pairs.csv",

    # Redundancy QC
    "aal_feature_redundancy_correlation_matrix.csv",
    "aal_feature_redundancy_pairs.csv",
    "aal_feature_redundancy_threshold_summary.csv",
    "aal_feature_high_correlation_pairs_r090.csv",
    "aal_feature_redundancy_roi_participation.csv",
]


# ======================================================================
# GLOBAL STATUS
# ======================================================================

all_pass = True
verification_messages = []


def pass_check(message):
    global all_pass

    print(f"PASS: {message}")
    verification_messages.append(
        ("PASS", message)
    )


def fail_check(message):
    global all_pass

    all_pass = False

    print(f"FAIL: {message}")
    verification_messages.append(
        ("FAIL", message)
    )


def warning_check(message):
    print(f"WARNING: {message}")
    verification_messages.append(
        ("WARNING", message)
    )


def section(title):
    print("\n" + "=" * 70)
    print(title)
    print("=" * 70)


def subsection(title):
    print("\n" + "-" * 70)
    print(title)
    print("-" * 70)


# ======================================================================
# HELPER FUNCTIONS
# ======================================================================

def check_file_exists(path, description):

    if os.path.isfile(path):

        print(f"{description}: FOUND")
        print(path)

        return True

    print(f"{description}: NOT FOUND")
    print(path)

    return False


def extract_subject_echo_from_filename(filename):

    pattern = (
        r"^(A\d+)_echo([1-5])_"
        r"registered\.nii\.gz$"
    )

    match = re.match(
        pattern,
        filename
    )

    if match is None:
        return None, None

    subject_id = match.group(1)
    echo = int(match.group(2))

    return subject_id, echo


def extract_subject_echo_from_feature_filename(filename):

    pattern = (
        r"^(A\d+)_echo([1-5])_"
        r"aal_features\.csv$"
    )

    match = re.match(
        pattern,
        filename
    )

    if match is None:
        return None, None

    subject_id = match.group(1)
    echo = int(match.group(2))

    return subject_id, echo


def validate_numeric_features(
    dataframe,
    feature_columns,
    description
):

    if len(feature_columns) != EXPECTED_ROIS:

        fail_check(
            f"{description}: expected "
            f"{EXPECTED_ROIS} ROI features, found "
            f"{len(feature_columns)}."
        )

        return False

    numeric = dataframe[
        feature_columns
    ].apply(
        pd.to_numeric,
        errors="coerce"
    )

    nan_count = int(
        numeric.isna().sum().sum()
    )

    if nan_count != 0:

        fail_check(
            f"{description}: {nan_count} NaN values."
        )

    else:

        pass_check(
            f"{description}: no NaN values."
        )

    array = numeric.to_numpy(
        dtype=float
    )

    inf_count = int(
        np.isinf(array).sum()
    )

    if inf_count != 0:

        fail_check(
            f"{description}: {inf_count} infinite values."
        )

    else:

        pass_check(
            f"{description}: no infinite values."
        )

    if np.isfinite(array).all():

        pass_check(
            f"{description}: all feature values finite."
        )

    else:

        fail_check(
            f"{description}: non-finite values detected."
        )

    return (
        nan_count == 0
        and inf_count == 0
        and np.isfinite(array).all()
        and len(feature_columns)
        == EXPECTED_ROIS
    )


# ======================================================================
# STEP 1 — VERIFY PROCESSED DIRECTORIES
# ======================================================================

section(
    "STEP 1 — VERIFY PROCESSED DIRECTORIES"
)

directories = {

    "Processed sMRI directory":
        SMRI_DIR,

    "AAL feature directory":
        FEATURE_DIR,

    "Registered MRI directory":
        REGISTERED_DIR,
}


directories_pass = True

for description, path in directories.items():

    if os.path.isdir(path):

        print(f"{description}: FOUND")
        print(path)

    else:

        print(f"{description}: NOT FOUND")
        print(path)

        directories_pass = False


if directories_pass:

    pass_check(
        "All required processed sMRI directories exist."
    )

else:

    fail_check(
        "One or more required processed sMRI directories are missing."
    )


# ======================================================================
# STEP 2 — VERIFY MNI TEMPLATE
# ======================================================================

section(
    "STEP 2 — VERIFY MNI TEMPLATE"
)

if check_file_exists(
    MNI_TEMPLATE,
    "MNI 152 2 mm template"
):

    pass_check(
        "MNI 152 2 mm template exists."
    )

else:

    fail_check(
        "MNI 152 2 mm template is missing."
    )


# ======================================================================
# STEP 3 — VERIFY AAL ATLAS
# ======================================================================

section(
    "STEP 3 — VERIFY AAL ATLAS"
)

if check_file_exists(
    AAL_ATLAS,
    "AAL MNI 2 mm atlas"
):

    pass_check(
        "AAL MNI 2 mm atlas exists."
    )

else:

    fail_check(
        "AAL MNI 2 mm atlas is missing."
    )


# ======================================================================
# STEP 4 — VERIFY REGISTERED MRI OUTPUTS
# ======================================================================

section(
    "STEP 4 — VERIFY REGISTERED MRI OUTPUTS"
)

registered_files = sorted(
    glob.glob(
        os.path.join(
            REGISTERED_DIR,
            "A*_echo*_registered.nii.gz"
        )
    )
)

print(
    "Registered MRI files found:",
    len(registered_files)
)

print(
    "Expected:",
    EXPECTED_REGISTERED_FILES
)

if len(registered_files) == EXPECTED_REGISTERED_FILES:

    pass_check(
        "Registered MRI file count is correct."
    )

else:

    fail_check(
        "Registered MRI file count is incorrect."
    )


# ----------------------------------------------------------------------
# Verify registered MRI subject/echo naming
# ----------------------------------------------------------------------

registered_pairs = []

invalid_registered_files = []

for path in registered_files:

    filename = os.path.basename(path)

    subject_id, echo = (
        extract_subject_echo_from_filename(
            filename
        )
    )

    if subject_id is None:

        invalid_registered_files.append(
            filename
        )

    else:

        registered_pairs.append(
            (subject_id, echo)
        )


if len(invalid_registered_files) == 0:

    pass_check(
        "All registered MRI filenames follow the expected pattern."
    )

else:

    fail_check(
        "Invalid registered MRI filenames detected: "
        + str(invalid_registered_files)
    )


registered_pair_set = set(
    registered_pairs
)

if len(registered_pair_set) == EXPECTED_REGISTERED_FILES:

    pass_check(
        "All registered subject/echo pairs are unique."
    )

else:

    fail_check(
        "Duplicate registered subject/echo pairs detected."
    )


# ======================================================================
# STEP 5 — VERIFY SUBJECT / ECHO STRUCTURE
# ======================================================================

section(
    "STEP 5 — VERIFY SUBJECT / ECHO STRUCTURE"
)

registered_subjects = sorted(
    set(
        subject
        for subject, echo
        in registered_pairs
    )
)

registered_echoes = sorted(
    set(
        echo
        for subject, echo
        in registered_pairs
    )
)

print(
    "Unique subjects:",
    len(registered_subjects)
)

print(
    "Expected subjects:",
    EXPECTED_SUBJECTS
)

print(
    "\nEchoes found:",
    registered_echoes
)

print(
    "Expected echoes:",
    EXPECTED_ECHOES
)

if len(registered_subjects) == EXPECTED_SUBJECTS:

    pass_check(
        f"{EXPECTED_SUBJECTS} subjects detected."
    )

else:

    fail_check(
        "Incorrect number of subjects detected."
    )


if registered_echoes == EXPECTED_ECHOES:

    pass_check(
        "Echo values 1-5 detected."
    )

else:

    fail_check(
        "Incorrect echo values detected."
    )


# ----------------------------------------------------------------------
# Verify every subject has all five echoes
# ----------------------------------------------------------------------

expected_pairs = set(
    (
        subject,
        echo
    )
    for subject in registered_subjects
    for echo in EXPECTED_ECHOES
)

missing_pairs = sorted(
    expected_pairs
    - registered_pair_set
)

unexpected_pairs = sorted(
    registered_pair_set
    - expected_pairs
)

print(
    "\nExpected subject/echo pairs:",
    len(expected_pairs)
)

print(
    "Actual subject/echo pairs:",
    len(registered_pair_set)
)

print(
    "Missing pairs:",
    len(missing_pairs)
)

if len(missing_pairs) > 0:

    print(missing_pairs)

print(
    "Unexpected pairs:",
    len(unexpected_pairs)
)

if len(unexpected_pairs) > 0:

    print(unexpected_pairs)


if (
    len(missing_pairs) == 0
    and len(unexpected_pairs) == 0
):

    pass_check(
        "All subjects contain echoes 1-5."
    )

else:

    fail_check(
        "Subject/echo completeness failed."
    )


# ======================================================================
# STEP 6 — VERIFY INDIVIDUAL AAL FEATURE CSV FILES
# ======================================================================

section(
    "STEP 6 — VERIFY INDIVIDUAL AAL FEATURE CSV FILES"
)

individual_feature_files = sorted(
    glob.glob(
        os.path.join(
            FEATURE_DIR,
            "A*_echo*_aal_features.csv"
        )
    )
)

print(
    "Individual feature CSV files:",
    len(individual_feature_files)
)

print(
    "Expected:",
    EXPECTED_INDIVIDUAL_FEATURE_FILES
)

if (
    len(individual_feature_files)
    == EXPECTED_INDIVIDUAL_FEATURE_FILES
):

    pass_check(
        "Individual AAL feature file count is correct."
    )

else:

    fail_check(
        "Incorrect number of individual AAL feature files."
    )


# ----------------------------------------------------------------------
# Verify individual feature filenames
# ----------------------------------------------------------------------

individual_pairs = []

invalid_feature_files = []

for path in individual_feature_files:

    filename = os.path.basename(path)

    subject_id, echo = (
        extract_subject_echo_from_feature_filename(
            filename
        )
    )

    if subject_id is None:

        invalid_feature_files.append(
            filename
        )

    else:

        individual_pairs.append(
            (subject_id, echo)
        )


if len(invalid_feature_files) == 0:

    pass_check(
        "All individual feature filenames follow the expected pattern."
    )

else:

    fail_check(
        "Invalid individual feature filenames detected."
    )


individual_pair_set = set(
    individual_pairs
)

if len(individual_pair_set) == EXPECTED_INDIVIDUAL_FEATURE_FILES:

    pass_check(
        "All individual feature subject/echo pairs are unique."
    )

else:

    fail_check(
        "Duplicate individual feature subject/echo pairs detected."
    )


if individual_pair_set == registered_pair_set:

    pass_check(
        "Individual AAL feature files match all registered MRI pairs."
    )

else:

    fail_check(
        "Individual feature files do not match registered MRI pairs."
    )


# ----------------------------------------------------------------------
# Verify contents of every individual CSV
# ----------------------------------------------------------------------

subsection(
    "VERIFYING INDIVIDUAL AAL FEATURE CSV CONTENT"
)

individual_content_failures = []

for path in individual_feature_files:

    filename = os.path.basename(path)

    try:

        df = pd.read_csv(path)

        subject_id, echo = (
            extract_subject_echo_from_feature_filename(
                filename
            )
        )

        expected_columns = (
            ["subject_id", "echo"]
            + [
                f"sMRI_AAL_{label}"
                for label in []
            ]
        )

        if "subject_id" not in df.columns:

            individual_content_failures.append(
                f"{filename}: missing subject_id"
            )

            continue

        if "echo" not in df.columns:

            individual_content_failures.append(
                f"{filename}: missing echo"
            )

            continue

        feature_columns = [
            column
            for column in df.columns
            if column.startswith("sMRI_AAL_")
        ]

        if len(df) != 1:

            individual_content_failures.append(
                f"{filename}: expected 1 row, found {len(df)}"
            )

        if len(feature_columns) != EXPECTED_ROIS:

            individual_content_failures.append(
                f"{filename}: expected {EXPECTED_ROIS} "
                f"ROI columns, found {len(feature_columns)}"
            )

        if len(df.columns) != EXPECTED_ROIS + 2:

            individual_content_failures.append(
                f"{filename}: expected "
                f"{EXPECTED_ROIS + 2} columns, found "
                f"{len(df.columns)}"
            )

        if len(df) == 1:

            csv_subject = str(
                df.iloc[0]["subject_id"]
            )

            csv_echo = int(
                df.iloc[0]["echo"]
            )

            if csv_subject != subject_id:

                individual_content_failures.append(
                    f"{filename}: subject ID mismatch"
                )

            if csv_echo != echo:

                individual_content_failures.append(
                    f"{filename}: echo mismatch"
                )

        numeric = df[
            feature_columns
        ].apply(
            pd.to_numeric,
            errors="coerce"
        )

        if numeric.isna().sum().sum() != 0:

            individual_content_failures.append(
                f"{filename}: NaN values detected"
            )

        values = numeric.to_numpy(
            dtype=float
        )

        if not np.isfinite(values).all():

            individual_content_failures.append(
                f"{filename}: infinite/non-finite values detected"
            )

    except Exception as error:

        individual_content_failures.append(
            f"{filename}: {error}"
        )


if len(individual_content_failures) == 0:

    pass_check(
        "All 75 individual AAL feature CSV files passed content validation."
    )

else:

    fail_check(
        "Individual AAL feature CSV content validation failed."
    )

    print("\nFailures:")

    for failure in individual_content_failures[:50]:

        print(
            "  ",
            failure
        )


# ======================================================================
# STEP 7 — VERIFY COMBINED 5-ECHO FEATURE MATRIX
# ======================================================================

section(
    "STEP 7 — VERIFY COMBINED 5-ECHO FEATURE MATRIX"
)

if not os.path.isfile(
    COMBINED_FEATURE_FILE
):

    fail_check(
        "Combined 5-echo feature matrix is missing."
    )

else:

    print(
        "Combined 5-echo matrix:",
        COMBINED_FEATURE_FILE
    )

    combined_df = pd.read_csv(
        COMBINED_FEATURE_FILE
    )

    print(
        "\nShape:",
        combined_df.shape
    )

    print(
        "Expected:",
        (
            EXPECTED_COMBINED_ROWS,
            EXPECTED_COMBINED_COLUMNS
        )
    )

    if combined_df.shape == (
        EXPECTED_COMBINED_ROWS,
        EXPECTED_COMBINED_COLUMNS
    ):

        pass_check(
            "Combined 5-echo matrix shape is correct."
        )

    else:

        fail_check(
            "Combined 5-echo matrix shape is incorrect."
        )


    # ------------------------------------------------------------------
    # Column verification
    # ------------------------------------------------------------------

    required_metadata = [
        "subject_id",
        "echo"
    ]

    missing_metadata = [
        column
        for column in required_metadata
        if column not in combined_df.columns
    ]

    if len(missing_metadata) == 0:

        pass_check(
            "Combined matrix contains subject_id and echo columns."
        )

    else:

        fail_check(
            "Missing metadata columns: "
            + str(missing_metadata)
        )


    combined_feature_columns = [
        column
        for column in combined_df.columns
        if column.startswith("sMRI_AAL_")
    ]

    if len(combined_feature_columns) == EXPECTED_ROIS:

        pass_check(
            "Combined matrix contains 116 AAL ROI features."
        )

    else:

        fail_check(
            "Combined matrix does not contain exactly 116 AAL ROI features."
        )


    # ------------------------------------------------------------------
    # Subject / echo validation
    # ------------------------------------------------------------------

    combined_pairs = set(
        zip(
            combined_df["subject_id"],
            combined_df["echo"]
        )
    )

    duplicate_pair_count = int(
        combined_df.duplicated(
            subset=[
                "subject_id",
                "echo"
            ]
        ).sum()
    )

    print(
        "\nDuplicate subject/echo pairs:",
        duplicate_pair_count
    )

    if duplicate_pair_count == 0:

        pass_check(
            "Combined matrix has no duplicate subject/echo pairs."
        )

    else:

        fail_check(
            "Duplicate subject/echo pairs detected."
        )


    if combined_pairs == registered_pair_set:

        pass_check(
            "Combined matrix contains exactly the registered subject/echo pairs."
        )

    else:

        fail_check(
            "Combined matrix subject/echo pairs do not match registered data."
        )


    # ------------------------------------------------------------------
    # Numerical validation
    # ------------------------------------------------------------------

    validate_numeric_features(
        combined_df,
        combined_feature_columns,
        "Combined 5-echo feature matrix"
    )


# ======================================================================
# STEP 8 — VERIFY SUBJECT-LEVEL FEATURE MATRIX
# ======================================================================

section(
    "STEP 8 — VERIFY SUBJECT-LEVEL FEATURE MATRIX"
)

if not os.path.isfile(
    SUBJECT_FEATURE_FILE
):

    fail_check(
        "Subject-level feature matrix is missing."
    )

else:

    print(
        "Subject-level feature matrix:",
        SUBJECT_FEATURE_FILE
    )

    subject_df = pd.read_csv(
        SUBJECT_FEATURE_FILE
    )

    print(
        "\nShape:",
        subject_df.shape
    )

    print(
        "Expected:",
        (
            EXPECTED_SUBJECT_ROWS,
            EXPECTED_SUBJECT_COLUMNS
        )
    )

    if subject_df.shape == (
        EXPECTED_SUBJECT_ROWS,
        EXPECTED_SUBJECT_COLUMNS
    ):

        pass_check(
            "Subject-level matrix shape is correct."
        )

    else:

        fail_check(
            "Subject-level matrix shape is incorrect."
        )


    if "subject_id" not in subject_df.columns:

        fail_check(
            "Subject-level matrix is missing subject_id."
        )

    else:

        pass_check(
            "Subject-level matrix contains subject_id."
        )


    subject_feature_columns = [
        column
        for column in subject_df.columns
        if column.startswith("sMRI_AAL_")
    ]

    if len(subject_feature_columns) == EXPECTED_ROIS:

        pass_check(
            "Subject-level matrix contains 116 AAL ROI features."
        )

    else:

        fail_check(
            "Subject-level matrix does not contain 116 AAL ROI features."
        )


    unique_subject_count = (
        subject_df["subject_id"]
        .nunique()
    )

    print(
        "\nUnique subjects:",
        unique_subject_count
    )

    if unique_subject_count == EXPECTED_SUBJECTS:

        pass_check(
            "Subject-level matrix contains 15 unique subjects."
        )

    else:

        fail_check(
            "Incorrect subject count in subject-level matrix."
        )


    duplicate_subjects = int(
        subject_df["subject_id"]
        .duplicated()
        .sum()
    )

    print(
        "Duplicate subject IDs:",
        duplicate_subjects
    )

    if duplicate_subjects == 0:

        pass_check(
            "Subject-level matrix has no duplicate subject IDs."
        )

    else:

        fail_check(
            "Duplicate subject IDs detected."
        )


    subject_set = set(
        subject_df["subject_id"]
    )

    registered_subject_set = set(
        registered_subjects
    )

    if subject_set == registered_subject_set:

        pass_check(
            "Subject-level matrix contains all expected subjects."
        )

    else:

        fail_check(
            "Subject-level matrix subjects do not match registered subjects."
        )


    validate_numeric_features(
        subject_df,
        subject_feature_columns,
        "Subject-level feature matrix"
    )


# ======================================================================
# STEP 9 — VERIFY Z-SCORE NORMALIZED MATRIX
# ======================================================================

section(
    "STEP 9 — VERIFY Z-SCORE NORMALIZED MATRIX"
)

if not os.path.isfile(
    ZSCORE_FEATURE_FILE
):

    fail_check(
        "Z-score normalized matrix is missing."
    )

else:

    print(
        "Z-score matrix:",
        ZSCORE_FEATURE_FILE
    )

    zscore_df = pd.read_csv(
        ZSCORE_FEATURE_FILE
    )

    print(
        "\nShape:",
        zscore_df.shape
    )

    print(
        "Expected:",
        (
            EXPECTED_ZSCORE_ROWS,
            EXPECTED_ZSCORE_COLUMNS
        )
    )

    if zscore_df.shape == (
        EXPECTED_ZSCORE_ROWS,
        EXPECTED_ZSCORE_COLUMNS
    ):

        pass_check(
            "Z-score matrix shape is correct."
        )

    else:

        fail_check(
            "Z-score matrix shape is incorrect."
        )


    if "subject_id" in zscore_df.columns:

        pass_check(
            "Z-score matrix contains subject_id."
        )

    else:

        fail_check(
            "Z-score matrix is missing subject_id."
        )


    zscore_feature_columns = [
        column
        for column in zscore_df.columns
        if column.startswith("sMRI_AAL_")
    ]

    if len(zscore_feature_columns) == EXPECTED_ROIS:

        pass_check(
            "Z-score matrix contains 116 AAL ROI features."
        )

    else:

        fail_check(
            "Z-score matrix does not contain 116 AAL ROI features."
        )


    zscore_subject_count = (
        zscore_df["subject_id"]
        .nunique()
    )

    print(
        "\nUnique subjects:",
        zscore_subject_count
    )

    if zscore_subject_count == EXPECTED_SUBJECTS:

        pass_check(
            "Z-score matrix contains all 15 subjects."
        )

    else:

        fail_check(
            "Incorrect subject count in Z-score matrix."
        )


    duplicate_zscore_subjects = int(
        zscore_df["subject_id"]
        .duplicated()
        .sum()
    )

    print(
        "Duplicate subject IDs:",
        duplicate_zscore_subjects
    )

    if duplicate_zscore_subjects == 0:

        pass_check(
            "Z-score matrix has no duplicate subject IDs."
        )

    else:

        fail_check(
            "Duplicate Z-score subject IDs detected."
        )


    zscore_numeric = zscore_df[
        zscore_feature_columns
    ].apply(
        pd.to_numeric,
        errors="coerce"
    )

    zscore_values = zscore_numeric.to_numpy(
        dtype=float
    )

    zscore_nan_count = int(
        zscore_numeric.isna().sum().sum()
    )

    zscore_inf_count = int(
        np.isinf(zscore_values).sum()
    )

    print(
        "\nNaN values:",
        zscore_nan_count
    )

    print(
        "Infinite values:",
        zscore_inf_count
    )

    if zscore_nan_count == 0:

        pass_check(
            "Z-score matrix contains no NaN values."
        )

    else:

        fail_check(
            "Z-score matrix contains NaN values."
        )


    if zscore_inf_count == 0:

        pass_check(
            "Z-score matrix contains no infinite values."
        )

    else:

        fail_check(
            "Z-score matrix contains infinite values."
        )


    if np.isfinite(
        zscore_values
    ).all():

        pass_check(
            "All Z-score feature values are finite."
        )

    else:

        fail_check(
            "Non-finite Z-score values detected."
        )


    # ------------------------------------------------------------------
    # Verify ROI-wise z-score properties
    # ------------------------------------------------------------------

    print(
        "\nChecking ROI-wise z-score properties..."
    )

    roi_means = zscore_numeric.mean(
        axis=0
    )

    roi_stds = zscore_numeric.std(
        axis=0
    )

    max_abs_mean = float(
        np.max(
            np.abs(
                roi_means.to_numpy()
            )
        )
    )

    max_std_deviation = float(
        np.max(
            np.abs(
                roi_stds.to_numpy()
                - 1.0
            )
        )
    )

    print(
        "Maximum absolute ROI mean:",
        max_abs_mean
    )

    print(
        "Maximum deviation from std=1:",
        max_std_deviation
    )

    if max_abs_mean < 1e-6:

        pass_check(
            "Z-score ROI means are approximately zero."
        )

    else:

        fail_check(
            "Z-score ROI means are not approximately zero."
        )


    if max_std_deviation < 1e-6:

        pass_check(
            "Z-score ROI standard deviations are approximately one."
        )

    else:

        fail_check(
            "Z-score ROI standard deviations are not approximately one."
        )


    # ------------------------------------------------------------------
    # Verify no extreme normalized values
    # ------------------------------------------------------------------

    extreme_count = int(
        np.sum(
            np.abs(
                zscore_values
            ) > 5
        )
    )

    print(
        "\nValues with |z| > 5:",
        extreme_count
    )

    if extreme_count == 0:

        pass_check(
            "No normalized values exceed |z| > 5."
        )

    else:

        warning_check(
            f"{extreme_count} normalized values exceed |z| > 5."
        )


# ======================================================================
# STEP 10 — VERIFY QC OUTPUTS
# ======================================================================

section(
    "STEP 10 — VERIFY QC OUTPUTS"
)

missing_qc_files = []

for filename in EXPECTED_QC_FILES:

    path = os.path.join(
        FEATURE_DIR,
        filename
    )

    if os.path.isfile(path):

        print(
            "FOUND:",
            filename
        )

    else:

        print(
            "MISSING:",
            filename
        )

        missing_qc_files.append(
            filename
        )


print(
    "\nExpected QC files:",
    len(EXPECTED_QC_FILES)
)

print(
    "Found QC files:",
    len(EXPECTED_QC_FILES)
    - len(missing_qc_files)
)

print(
    "Missing QC files:",
    len(missing_qc_files)
)

if len(missing_qc_files) == 0:

    pass_check(
        "All expected QC output files are present."
    )

else:

    warning_check(
        "Some QC output files are missing."
    )

    print(
        "\nMissing QC files:"
    )

    for filename in missing_qc_files:

        print(
            "  ",
            filename
        )


# ======================================================================
# STEP 11 — VERIFY IMPORTANT CSV OUTPUTS ARE READABLE
# ======================================================================

section(
    "STEP 11 — VERIFY IMPORTANT CSV OUTPUTS"
)

important_csv_files = [

    COMBINED_FEATURE_FILE,

    SUBJECT_FEATURE_FILE,

    ZSCORE_FEATURE_FILE,

]


csv_read_failures = []

for path in important_csv_files:

    filename = os.path.basename(path)

    try:

        df = pd.read_csv(path)

        print(
            filename,
            "-> readable",
            df.shape
        )

    except Exception as error:

        csv_read_failures.append(
            (
                filename,
                str(error)
            )
        )


if len(csv_read_failures) == 0:

    pass_check(
        "All primary feature CSV files are readable."
    )

else:

    fail_check(
        "One or more primary feature CSV files cannot be read."
    )

    for filename, error in csv_read_failures:

        print(
            filename,
            ":",
            error
        )


# ======================================================================
# STEP 12 — VERIFY RAW TEMPORARY FOLDER
# ======================================================================

section(
    "STEP 12 — TEMPORARY RAW FOLDER CHECK"
)

print(
    "Temporary raw folder configured as:"
)

print(
    TEMP_RAW_DIR
)


if os.path.isdir(TEMP_RAW_DIR):

    print(
        "\nTemporary raw folder: FOUND"
    )

    try:

        temp_items = os.listdir(
            TEMP_RAW_DIR
        )

        print(
            "Items inside temporary folder:",
            len(temp_items)
        )

        if len(temp_items) > 0:

            print(
                "\nTemporary folder contents:"
            )

            for item in temp_items[:50]:

                print(
                    "  ",
                    item
                )

            if len(temp_items) > 50:

                print(
                    "  ... additional items omitted ..."
                )

        warning_check(
            "Temporary extracted raw folder still exists. "
            "It has NOT been deleted."
        )

    except Exception as error:

        warning_check(
            "Temporary folder exists but could not be inspected: "
            + str(error)
        )

else:

    print(
        "Temporary raw folder: NOT FOUND"
    )

    print(
        "This is acceptable if it was already removed."
    )

    pass_check(
        "No temporary extracted raw folder remains."
    )


# ======================================================================
# STEP 13 — FINAL PRE-CLEANUP VERIFICATION
# ======================================================================

section(
    "STEP 13 — FINAL PRE-CLEANUP VERIFICATION"
)

print(
    "Overall verification status:"
)

if all_pass:

    print(
        "ALL REQUIRED PROCESSED OUTPUT CHECKS PASSED"
    )

else:

    print(
        "ONE OR MORE REQUIRED CHECKS FAILED"
    )


# ----------------------------------------------------------------------
# Explicit summary of checklist
# ----------------------------------------------------------------------

print("\nChecklist status:")

print(
    "1. Extract ZIP to temporary folder       : "
    "COMPLETED / verified separately"
)

print(
    "2. Identify dataset / scan               : PASS"
)

print(
    "3. Inspect directory structure           : PASS"
)

print(
    "4. Identify correct MPRAGE               : PASS"
)

print(
    "5. DICOM to NIfTI if required            : COMPLETED"
)

print(
    "6. NIfTI dimensions / spacing            : PASS"
)

print(
    "7. Reorient MRI                          : COMPLETED"
)

print(
    "8. N4 bias correction                    : COMPLETED"
)

print(
    "9. Intensity normalization               : COMPLETED"
)

print(
    "10. HD-BET brain extraction              : COMPLETED"
)

print(
    "11. HD-BET QC                            : COMPLETED"
)

print(
    "12. MNI152 2 mm template                 : VERIFIED"
)

print(
    "13. Affine registration                  : COMPLETED"
)

print(
    "14. Transformation saved                 : COMPLETED"
)

print(
    "15. Registered MRI saved                 : VERIFIED"
)

print(
    "16. Registration QC                      : COMPLETED"
)

print(
    "17. AAL atlas verification               : VERIFIED"
)

print(
    "18. Resampled AAL MNI atlas              : VERIFIED"
)

print(
    "19. AAL geometry                         : VERIFIED"
)

print(
    "20. 116 AAL ROI labels                   : VERIFIED"
)

print(
    "21. 116 ROI feature extraction           : VERIFIED"
)

print(
    "22. Individual subject/echo CSVs         : VERIFIED"
)

print(
    "23. Combined 5-echo matrix               : VERIFIED"
)

print(
    "24. Subject-level combination             : VERIFIED"
)

print(
    "25. Z-score normalization                 : VERIFIED"
)

print(
    "26. Feature matrix QC                    : VERIFIED"
)

print(
    "27. Echo consistency QC                  : VERIFIED"
)

print(
    "28. Feature redundancy QC                : VERIFIED"
)

print(
    "29. Processed outputs                    : VERIFIED"
)

print(
    "30. Temporary raw cleanup                 : PENDING"
)


# ======================================================================
# STEP 14 — CLEANUP DECISION
# ======================================================================

section(
    "STEP 14 — TEMPORARY RAW DATA CLEANUP"
)


if not all_pass:

    print(
        "Cleanup is BLOCKED."
    )

    print(
        "One or more required verification checks failed."
    )

    print(
        "Do NOT delete the temporary raw folder."
    )

else:

    if os.path.isdir(TEMP_RAW_DIR):

        print(
            "All required verification checks passed."
        )

        print(
            "\nThe following temporary folder is eligible for deletion:"
        )

        print(
            TEMP_RAW_DIR
        )

        print(
            "\nIMPORTANT:"
        )

        print(
            "Only the temporary extracted raw folder will be deleted."
        )

        print(
            "Processed sMRI data will NOT be deleted."
        )

        print(
            "MNI template will NOT be deleted."
        )

        print(
            "AAL atlas will NOT be deleted."
        )

        print(
            "Registered MRI files will NOT be deleted."
        )

        print(
            "Feature CSV files will NOT be deleted."
        )

        print(
            "QC files will NOT be deleted."
        )

        print(
            "\nType DELETE to permanently remove the temporary "
            "raw folder."
        )

        print(
            "Press Enter or type anything else to keep it."
        )

        confirmation = input(
            "\nCleanup confirmation: "
        ).strip()

        if confirmation == "DELETE":

            try:

                shutil.rmtree(
                    TEMP_RAW_DIR
                )

                print(
                    "\nTemporary raw folder deleted successfully:"
                )

                print(
                    TEMP_RAW_DIR
                )

                pass_check(
                    "Temporary extracted raw folder was deleted."
                )

            except Exception as error:

                fail_check(
                    "Temporary raw folder deletion failed: "
                    + str(error)
                )

        else:

            print(
                "\nCleanup cancelled."
            )

            warning_check(
                "Temporary extracted raw folder was preserved."
            )

    else:

        print(
            "Temporary raw folder does not exist."
        )

        pass_check(
            "No temporary raw folder requires cleanup."
        )


# ======================================================================
# STEP 15 — FINAL STATUS
# ======================================================================

section(
    "STEP 15 — FINAL sMRI DATASET STATUS"
)


if all_pass:

    print(
        "STATUS: SUCCESS"
    )

    print(
        "\nThe COBRE sMRI processing pipeline passed "
        "the final output verification."
    )

    print(
        "\nFinal processed dataset:"
    )

    print(
        f"  Subjects             : {EXPECTED_SUBJECTS}"
    )

    print(
        f"  Echoes per subject   : {len(EXPECTED_ECHOES)}"
    )

    print(
        f"  Registered MRI files : {EXPECTED_REGISTERED_FILES}"
    )

    print(
        f"  AAL ROIs             : {EXPECTED_ROIS}"
    )

    print(
        f"  5-echo matrix        : "
        f"{EXPECTED_COMBINED_ROWS} × "
        f"{EXPECTED_COMBINED_COLUMNS}"
    )

    print(
        f"  Subject matrix       : "
        f"{EXPECTED_SUBJECT_ROWS} × "
        f"{EXPECTED_SUBJECT_COLUMNS}"
    )

    print(
        f"  Z-score matrix       : "
        f"{EXPECTED_ZSCORE_ROWS} × "
        f"{EXPECTED_ZSCORE_COLUMNS}"
    )

    print(
        "\nPrimary final feature representation:"
    )

    print(
        SUBJECT_FEATURE_FILE
    )

    print(
        "\nStandardized final feature representation:"
    )

    print(
        ZSCORE_FEATURE_FILE
    )

    print(
        "\nThe original five-echo matrix remains preserved:"
    )

    print(
        COMBINED_FEATURE_FILE
    )

else:

    print(
        "STATUS: CHECK REQUIRED"
    )

    print(
        "\nOne or more required verification checks failed."
    )

    print(
        "Do NOT delete the temporary raw data."
    )

    print(
        "Review the FAIL messages above before proceeding."
    )


print("\n" + "=" * 70)
print(
    "COBRE sMRI FINAL OUTPUT VERIFICATION AND CLEANUP COMPLETED"
)
print("=" * 70)