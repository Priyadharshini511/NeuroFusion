# src/batch_register_mni.py

from pathlib import Path
import csv

import SimpleITK as sitk
import numpy as np


# ==============================================================
# COBRE sMRI BATCH MNI152 AFFINE REGISTRATION
#
# PIPELINE:
#   N4
#      ↓
#   HD-BET
#      ↓
#   Masking
#      ↓
#   Intensity normalization
#      ↓
#   MNI152 affine registration
#
# STRATEGY:
#   Echo 1 → affine registration to MNI152
#   Echoes 2-5 → SAME Echo-1 transform
#
# This preserves spatial correspondence across all five echoes.
#
# SUBJECT SELECTION:
#   Uses mprage_selection_manifest.csv
#
# IMPORTANT:
#   No independent registration is performed for Echoes 2-5.
# ==============================================================


# --------------------------------------------------------------
# PATHS
# --------------------------------------------------------------

INPUT_DIR = Path(
    "processed_data/smri/mprage_5e_normalized"
)

MNI_PATH = Path(
    "processed_data/smri/mni/mni152_template_2mm.nii.gz"
)

OUTPUT_DIR = Path(
    "processed_data/smri/registered"
)

TRANSFORM_DIR = Path(
    "processed_data/smri/transforms"
)

MANIFEST_FILE = Path(
    "processed_data/smri/mprage_selection/"
    "mprage_selection_manifest.csv"
)


OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

TRANSFORM_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# --------------------------------------------------------------
# SETTINGS
# --------------------------------------------------------------

ECHOES = [1, 2, 3, 4, 5]

VOXEL_TOLERANCE = 0.01

GEOMETRY_TOLERANCE = 1e-4

AFFINE_TOLERANCE = 1e-3

NONEMPTY_MIN_VOXELS = 1


# ==============================================================
# HEADER
# ==============================================================

print("=" * 70)
print("COBRE sMRI BATCH MNI152 AFFINE REGISTRATION")
print("=" * 70)

print()
print("Input directory:")
print(f"  {INPUT_DIR.resolve()}")

print()
print("MNI template:")
print(f"  {MNI_PATH.resolve()}")

print()
print("Output directory:")
print(f"  {OUTPUT_DIR.resolve()}")

print()
print("Transform directory:")
print(f"  {TRANSFORM_DIR.resolve()}")

print()
print("Selection manifest:")
print(f"  {MANIFEST_FILE.resolve()}")


# ==============================================================
# REQUIRED PATH CHECKS
# ==============================================================

if not INPUT_DIR.exists():

    raise FileNotFoundError(
        f"Normalized input directory does not exist:\n"
        f"{INPUT_DIR.resolve()}"
    )


if not MNI_PATH.exists():

    raise FileNotFoundError(
        f"MNI152 template was not found:\n"
        f"{MNI_PATH.resolve()}"
    )


if not MANIFEST_FILE.exists():

    raise FileNotFoundError(
        f"Selection manifest was not found:\n"
        f"{MANIFEST_FILE.resolve()}"
    )


# ==============================================================
# LOAD SELECTED SUBJECTS
# ==============================================================

def load_selected_subjects(manifest_file):
    """
    Load exactly the subjects with selection_status == SELECTED.
    """

    subjects = []

    with manifest_file.open(
        "r",
        newline="",
        encoding="utf-8-sig"
    ) as f:

        reader = csv.DictReader(f)

        if reader.fieldnames is None:
            raise ValueError(
                "Selection manifest has no header."
            )

        required_columns = {
            "subject",
            "selection_status"
        }

        missing = (
            required_columns -
            set(reader.fieldnames)
        )

        if missing:

            raise ValueError(
                "Selection manifest is missing required "
                "columns: "
                + ", ".join(sorted(missing))
            )

        for row in reader:

            status = str(
                row.get(
                    "selection_status",
                    ""
                )
            ).strip().upper()

            if status != "SELECTED":
                continue

            subject = str(
                row.get(
                    "subject",
                    ""
                )
            ).strip()

            if not subject:

                raise ValueError(
                    "A SELECTED manifest row has no subject ID."
                )

            subjects.append(subject)

    if not subjects:

        raise ValueError(
            "No SELECTED subjects were found "
            "in the selection manifest."
        )

    if len(subjects) != len(set(subjects)):

        duplicates = sorted(
            {
                subject
                for subject in subjects
                if subjects.count(subject) > 1
            }
        )

        raise ValueError(
            "Duplicate selected subjects found:\n"
            + "\n".join(duplicates)
        )

    return sorted(subjects)


subjects = load_selected_subjects(
    MANIFEST_FILE
)


# ==============================================================
# DISPLAY CURRENT COHORT
# ==============================================================

print()
print("-" * 70)
print("SELECTED SUBJECTS FROM MANIFEST")
print("-" * 70)

for subject in subjects:
    print(f"  {subject}")

print()
print(
    f"Current selected subjects: "
    f"{len(subjects)}"
)

print(
    f"Expected MNI outputs: "
    f"{len(subjects) * len(ECHOES)}"
)

print(
    f"Expected transforms: "
    f"{len(subjects)}"
)


# ==============================================================
# LOAD MNI TEMPLATE
# ==============================================================

print()
print("-" * 70)
print("LOADING MNI152 TEMPLATE")
print("-" * 70)

fixed = sitk.ReadImage(
    str(MNI_PATH),
    sitk.sitkFloat32
)


MNI_SIZE = fixed.GetSize()

MNI_SPACING = fixed.GetSpacing()

MNI_ORIGIN = fixed.GetOrigin()

MNI_DIRECTION = fixed.GetDirection()


print()
print("MNI template information:")
print(
    "  Size      :",
    MNI_SIZE
)

print(
    "  Spacing   :",
    MNI_SPACING
)

print(
    "  Origin    :",
    MNI_ORIGIN
)

print(
    "  Direction :",
    MNI_DIRECTION
)


# ==============================================================
# MNI TEMPLATE VALIDATION
# ==============================================================

def validate_mni_template(image):
    """
    Validate basic MNI template numerical integrity.
    """

    array = sitk.GetArrayViewFromImage(
        image
    )

    if array.size == 0:

        raise RuntimeError(
            "MNI template is empty."
        )

    if not np.all(
        np.isfinite(array)
    ):

        raise RuntimeError(
            "MNI template contains non-finite values."
        )

    if np.count_nonzero(array) < NONEMPTY_MIN_VOXELS:

        raise RuntimeError(
            "MNI template contains no non-zero voxels."
        )


validate_mni_template(
    fixed
)

print(
    "MNI template numerical validation: PASS"
)


# ==============================================================
# NIFTI / SITK IMAGE VALIDATION
# ==============================================================

def validate_input_image(
    image,
    reference=None
):
    """
    Validate an input normalized MRI image.

    Checks:
      - 3D
      - finite
      - non-empty
      - voxel size
      - optional geometry against reference
    """

    if image.GetDimension() != 3:

        return (
            False,
            f"expected 3D image, "
            f"got dimension {image.GetDimension()}"
        )

    array = sitk.GetArrayViewFromImage(
        image
    )

    if array.size == 0:

        return (
            False,
            "image is empty"
        )

    if not np.all(
        np.isfinite(array)
    ):

        return (
            False,
            "image contains non-finite values"
        )

    if np.count_nonzero(array) == 0:

        return (
            False,
            "image contains no non-zero voxels"
        )

    spacing = np.asarray(
        image.GetSpacing(),
        dtype=float
    )

    if not np.allclose(
        spacing,
        [1.0, 1.0, 1.0],
        atol=VOXEL_TOLERANCE
    ):

        return (
            False,
            f"unexpected input spacing: "
            f"{tuple(spacing)}"
        )

    if reference is not None:

        if image.GetSize() != reference.GetSize():

            return (
                False,
                f"size mismatch: "
                f"{image.GetSize()} != "
                f"{reference.GetSize()}"
            )

        if not np.allclose(
            image.GetSpacing(),
            reference.GetSpacing(),
            atol=VOXEL_TOLERANCE
        ):

            return (
                False,
                "spacing mismatch with reference"
            )

        if not np.allclose(
            image.GetOrigin(),
            reference.GetOrigin(),
            atol=GEOMETRY_TOLERANCE
        ):

            return (
                False,
                "origin mismatch with reference"
            )

        if not np.allclose(
            image.GetDirection(),
            reference.GetDirection(),
            atol=GEOMETRY_TOLERANCE
        ):

            return (
                False,
                "direction mismatch with reference"
            )

    return (
        True,
        "VALID"
    )


# ==============================================================
# MNI OUTPUT VALIDATION
# ==============================================================

def validate_mni_output(
    output_path,
    reference
):
    """
    Validate a registered MNI output against the MNI template.
    """

    try:

        image = sitk.ReadImage(
            str(output_path),
            sitk.sitkFloat32
        )

        valid, reason = validate_input_image(
            image
        )

        if not valid:

            return (
                False,
                reason,
                None
            )

        # ------------------------------------------------------
        # Exact MNI grid
        # ------------------------------------------------------

        if image.GetSize() != reference.GetSize():

            return (
                False,
                f"size mismatch: "
                f"{image.GetSize()} != "
                f"{reference.GetSize()}",
                None
            )

        if not np.allclose(
            image.GetSpacing(),
            reference.GetSpacing(),
            atol=VOXEL_TOLERANCE
        ):

            return (
                False,
                "spacing mismatch with MNI template",
                None
            )

        if not np.allclose(
            image.GetOrigin(),
            reference.GetOrigin(),
            atol=GEOMETRY_TOLERANCE
        ):

            return (
                False,
                "origin mismatch with MNI template",
                None
            )

        if not np.allclose(
            image.GetDirection(),
            reference.GetDirection(),
            atol=GEOMETRY_TOLERANCE
        ):

            return (
                False,
                "direction mismatch with MNI template",
                None
            )

        # ------------------------------------------------------
        # Physical affine/grid check
        # ------------------------------------------------------

        if not np.allclose(
            image.GetITKBase().GetDirection(),
            reference.GetITKBase().GetDirection(),
            atol=GEOMETRY_TOLERANCE
        ):

            return (
                False,
                "physical direction mismatch",
                None
            )

        return (
            True,
            "VALID",
            image
        )

    except Exception as exc:

        return (
            False,
            f"cannot read/validate MNI output: {exc}",
            None
        )


# ==============================================================
# TRANSFORM VALIDATION
# ==============================================================

def validate_transform(transform_path):
    """
    Validate that a subject transform is readable and is
    an appropriate 3D affine transform.

    The current registration method creates:
        sitk.AffineTransform(3)
    """

    try:

        transform = sitk.ReadTransform(
            str(transform_path)
        )

        transform_dimension = (
            transform.GetDimension()
        )

        if transform_dimension != 3:

            return (
                False,
                f"transform dimension is "
                f"{transform_dimension}, expected 3",
                None
            )

        transform_name = (
            transform.GetName()
        )

        if "AffineTransform" not in transform_name:

            return (
                False,
                f"unexpected transform type: "
                f"{transform_name}",
                None
            )

        parameters = np.asarray(
            transform.GetParameters(),
            dtype=float
        )

        if parameters.size != 12:

            return (
                False,
                f"unexpected affine parameter count: "
                f"{parameters.size}, expected 12",
                None
            )

        if not np.all(
            np.isfinite(parameters)
        ):

            return (
                False,
                "transform contains non-finite parameters",
                None
            )

        fixed_parameters = np.asarray(
            transform.GetFixedParameters(),
            dtype=float
        )

        if not np.all(
            np.isfinite(fixed_parameters)
        ):

            return (
                False,
                "transform contains non-finite "
                "fixed parameters",
                None
            )

        return (
            True,
            "VALID",
            transform
        )

    except Exception as exc:

        return (
            False,
            f"transform validation error: {exc}",
            None
        )


# ==============================================================
# COUNTERS
# ==============================================================

registered_echo1 = 0
registered_echoes_2_5 = 0

skipped_echo1 = 0
skipped_echoes_2_5 = 0

failed_subjects = 0

failure_details = []


# ==============================================================
# PROCESS SUBJECTS
# ==============================================================

for index, subject in enumerate(
    subjects,
    start=1
):

    print()
    print("=" * 70)
    print(
        f"SUBJECT {index}/{len(subjects)} : "
        f"{subject}"
    )
    print("=" * 70)

    subject_failed = False


    # ----------------------------------------------------------
    # Paths
    # ----------------------------------------------------------

    echo1_input = (
        INPUT_DIR /
        f"{subject}_echo1_normalized.nii.gz"
    )

    transform_path = (
        TRANSFORM_DIR /
        f"{subject}_to_mni.tfm"
    )

    echo1_output = (
        OUTPUT_DIR /
        f"{subject}_echo1_mni.nii.gz"
    )


    # ==========================================================
    # LOAD ECHO 1
    # ==========================================================

    if not echo1_input.exists():

        print(
            "ERROR: Echo 1 normalized input is missing."
        )

        failed_subjects += 1

        failure_details.append(
            (
                subject,
                "missing Echo-1 normalized input"
            )
        )

        continue


    try:

        moving = sitk.ReadImage(
            str(echo1_input),
            sitk.sitkFloat32
        )

    except Exception as exc:

        print(
            "ERROR: Could not read Echo 1 input:"
        )
        print(exc)

        failed_subjects += 1

        failure_details.append(
            (
                subject,
                f"Echo-1 read error: {exc}"
            )
        )

        continue


    # ==========================================================
    # VALIDATE ECHO 1 INPUT
    # ==========================================================

    input_valid, input_reason = (
        validate_input_image(
            moving
        )
    )

    if not input_valid:

        print(
            "ERROR: Echo 1 input validation failed:"
        )
        print(
            f"  {input_reason}"
        )

        failed_subjects += 1

        failure_details.append(
            (
                subject,
                f"invalid Echo-1 input: "
                f"{input_reason}"
            )
        )

        continue


    print()
    print("Echo 1 input:")
    print(
        "  Size     :",
        moving.GetSize()
    )
    print(
        "  Spacing  :",
        moving.GetSpacing()
    )
    print(
        "  Origin   :",
        moving.GetOrigin()
    )
    print(
        "  Direction:",
        moving.GetDirection()
    )

    print(
        "Echo 1 input validation: PASS"
    )


    # ==========================================================
    # CHECK EXISTING REGISTRATION
    # ==========================================================

    existing_registration_valid = False


    if (
        echo1_output.exists()
        and transform_path.exists()
    ):

        print()
        print(
            "Existing Echo 1 registration and "
            "transform found."
        )

        (
            transform_valid,
            transform_reason,
            existing_transform
        ) = validate_transform(
            transform_path
        )

        (
            output_valid,
            output_reason,
            existing_output
        ) = validate_mni_output(
            echo1_output,
            fixed
        )

        if (
            transform_valid
            and output_valid
        ):

            print(
                "Existing transform validation: PASS"
            )

            print(
                "Existing Echo 1 MNI output validation: PASS"
            )

            print(
                "Skipping new Echo 1 registration."
            )

            transform = existing_transform

            existing_registration_valid = True

            skipped_echo1 += 1

        else:

            print(
                "Existing registration is invalid."
            )

            if not transform_valid:

                print(
                    f"  Transform: {transform_reason}"
                )

            if not output_valid:

                print(
                    f"  Echo 1 output: {output_reason}"
                )

            print(
                "Registration will be recreated."
            )


    # ==========================================================
    # CREATE NEW REGISTRATION
    # ==========================================================

    if not existing_registration_valid:

        # ------------------------------------------------------
        # Remove invalid existing output
        # ------------------------------------------------------

        if echo1_output.exists():

            try:

                echo1_output.unlink()

                print(
                    "Removed invalid Echo 1 MNI output."
                )

            except Exception as exc:

                print(
                    "ERROR: Could not remove invalid "
                    "Echo 1 output:"
                )
                print(exc)

                failed_subjects += 1

                failure_details.append(
                    (
                        subject,
                        "could not remove invalid Echo-1 output"
                    )
                )

                continue


        # ------------------------------------------------------
        # Remove invalid existing transform
        # ------------------------------------------------------

        if transform_path.exists():

            try:

                transform_path.unlink()

                print(
                    "Removed invalid transform."
                )

            except Exception as exc:

                print(
                    "ERROR: Could not remove invalid "
                    "transform:"
                )
                print(exc)

                failed_subjects += 1

                failure_details.append(
                    (
                        subject,
                        "could not remove invalid transform"
                    )
                )

                continue


        # ======================================================
        # INITIAL AFFINE TRANSFORM
        # ======================================================

        print()
        print(
            "Creating initial affine transform..."
        )

        initial_transform = (
            sitk.CenteredTransformInitializer(
                fixed,
                moving,
                sitk.AffineTransform(3),
                sitk.CenteredTransformInitializerFilter.GEOMETRY
            )
        )


        # ======================================================
        # REGISTRATION METHOD
        # ======================================================

        registration = (
            sitk.ImageRegistrationMethod()
        )


        # ------------------------------------------------------
        # Metric
        # ------------------------------------------------------

        registration.SetMetricAsMattesMutualInformation(
            numberOfHistogramBins=50
        )


        # ------------------------------------------------------
        # Random metric sampling
        # ------------------------------------------------------

        registration.SetMetricSamplingStrategy(
            registration.RANDOM
        )

        registration.SetMetricSamplingPercentage(
            0.20
        )


        # ------------------------------------------------------
        # Interpolation
        # ------------------------------------------------------

        registration.SetInterpolator(
            sitk.sitkLinear
        )


        # ------------------------------------------------------
        # Multi-resolution
        # ------------------------------------------------------

        registration.SetShrinkFactorsPerLevel(
            shrinkFactors=[4, 2, 1]
        )

        registration.SetSmoothingSigmasPerLevel(
            smoothingSigmas=[2, 1, 0]
        )

        registration.SmoothingSigmasAreSpecifiedInPhysicalUnitsOn()


        # ------------------------------------------------------
        # Optimizer
        # ------------------------------------------------------

        registration.SetOptimizerAsGradientDescent(
            learningRate=1.0,
            numberOfIterations=100,
            convergenceMinimumValue=1e-6,
            convergenceWindowSize=10
        )

        registration.SetOptimizerScalesFromPhysicalShift()


        # ------------------------------------------------------
        # Initial transform
        # ------------------------------------------------------

        registration.SetInitialTransform(
            initial_transform,
            inPlace=False
        )


        # ======================================================
        # RUN REGISTRATION
        # ======================================================

        print()
        print(
            "Starting Echo 1 -> MNI152 affine registration..."
        )

        print(
            "CPU processing..."
        )

        final_transform = registration.Execute(
            fixed,
            moving
        )


        print()
        print(
            "Registration completed."
        )

        print(
            "Final metric value:",
            registration.GetMetricValue()
        )

        print(
            "Optimizer iterations:",
            registration.GetOptimizerIteration()
        )


        # ======================================================
        # VALIDATE TRANSFORM BEFORE SAVING
        # ======================================================

        transform_name = (
            final_transform.GetName()
        )

        if "AffineTransform" not in transform_name:

            raise RuntimeError(
                "Registration did not return the expected "
                "3D affine transform."
            )

        parameters = np.asarray(
            final_transform.GetParameters(),
            dtype=float
        )

        if parameters.size != 12:

            raise RuntimeError(
                "Unexpected number of affine transform parameters."
            )

        if not np.all(
            np.isfinite(parameters)
        ):

            raise RuntimeError(
                "Final transform contains non-finite parameters."
            )


        # ======================================================
        # SAVE TRANSFORM
        # ======================================================

        sitk.WriteTransform(
            final_transform,
            str(transform_path)
        )

        print()
        print(
            "Transform saved:"
        )
        print(
            f"  {transform_path}"
        )


        # ======================================================
        # VERIFY SAVED TRANSFORM
        # ======================================================

        (
            saved_transform_valid,
            saved_transform_reason,
            transform
        ) = validate_transform(
            transform_path
        )

        if not saved_transform_valid:

            raise RuntimeError(
                "Saved transform failed validation: "
                + saved_transform_reason
            )

        print(
            "Saved transform validation: PASS"
        )


        # ======================================================
        # RESAMPLE ECHO 1 TO MNI
        # ======================================================

        registered = sitk.Resample(
            moving,
            fixed,
            transform,
            sitk.sitkLinear,
            0.0,
            sitk.sitkFloat32
        )


        # ------------------------------------------------------
        # Save Echo 1
        # ------------------------------------------------------

        sitk.WriteImage(
            registered,
            str(echo1_output),
            useCompression=True
        )


        # ------------------------------------------------------
        # Validate Echo 1 output
        # ------------------------------------------------------

        (
            output_valid,
            output_reason,
            _
        ) = validate_mni_output(
            echo1_output,
            fixed
        )

        if not output_valid:

            raise RuntimeError(
                "Echo 1 MNI output failed validation: "
                + output_reason
            )


        print()
        print(
            "Echo 1 MNI output validation: PASS"
        )

        print(
            "  Size     :",
            MNI_SIZE
        )

        print(
            "  Spacing  :",
            MNI_SPACING
        )

        print(
            "  Origin   :",
            MNI_ORIGIN
        )

        print(
            "  Direction:",
            MNI_DIRECTION
        )


        registered_echo1 += 1


    # ==========================================================
    # TRANSFORM MUST EXIST
    # ==========================================================

    if not transform_path.exists():

        print(
            "ERROR: Subject transform does not exist."
        )

        subject_failed = True

        failure_details.append(
            (
                subject,
                "missing subject transform"
            )
        )


    else:

        (
            transform_valid,
            transform_reason,
            transform
        ) = validate_transform(
            transform_path
        )

        if not transform_valid:

            print(
                "ERROR: Subject transform failed validation:"
            )
            print(
                f"  {transform_reason}"
            )

            subject_failed = True

            failure_details.append(
                (
                    subject,
                    f"invalid transform: "
                    f"{transform_reason}"
                )
            )


    # ==========================================================
    # APPLY SAME TRANSFORM TO ECHOES 2-5
    # ==========================================================

    if not subject_failed:

        for echo in [2, 3, 4, 5]:

            print()
            print(
                "-" * 70
            )

            print(
                f"Processing Echo {echo}..."
            )

            print(
                "-" * 70
            )


            input_path = (
                INPUT_DIR /
                f"{subject}_echo{echo}_normalized.nii.gz"
            )

            output_path = (
                OUTPUT_DIR /
                f"{subject}_echo{echo}_mni.nii.gz"
            )


            # --------------------------------------------------
            # Check input
            # --------------------------------------------------

            if not input_path.exists():

                raise RuntimeError(
                    f"Missing Echo {echo} normalized input: "
                    f"{input_path}"
                )


            # --------------------------------------------------
            # Read input
            # --------------------------------------------------

            try:

                echo_image = sitk.ReadImage(
                    str(input_path),
                    sitk.sitkFloat32
                )

            except Exception as exc:

                raise RuntimeError(
                    f"Could not read Echo {echo} input: "
                    f"{exc}"
                )


            # --------------------------------------------------
            # Validate input against Echo 1 geometry
            # --------------------------------------------------

            (
                echo_valid,
                echo_reason
            ) = validate_input_image(
                echo_image,
                reference=moving
            )

            if not echo_valid:

                raise RuntimeError(
                    f"Echo {echo} input validation failed: "
                    f"{echo_reason}"
                )


            # --------------------------------------------------
            # Resume-safe existing output
            # --------------------------------------------------

            if output_path.exists():

                (
                    existing_valid,
                    existing_reason,
                    _
                ) = validate_mni_output(
                    output_path,
                    fixed
                )

                if existing_valid:

                    print(
                        f"Echo {echo} MNI output is valid."
                    )

                    print(
                        "Skipping."
                    )

                    skipped_echoes_2_5 += 1

                    continue

                print(
                    f"Existing Echo {echo} output is invalid:"
                )

                print(
                    f"  {existing_reason}"
                )

                print(
                    "Recreating output."
                )

                try:

                    output_path.unlink()

                except Exception as exc:

                    raise RuntimeError(
                        f"Could not remove invalid Echo "
                        f"{echo} output: {exc}"
                    )


            # --------------------------------------------------
            # Apply EXACT same Echo-1 transform
            # --------------------------------------------------

            echo_registered = sitk.Resample(
                echo_image,
                fixed,
                transform,
                sitk.sitkLinear,
                0.0,
                sitk.sitkFloat32
            )


            # --------------------------------------------------
            # Save
            # --------------------------------------------------

            sitk.WriteImage(
                echo_registered,
                str(output_path),
                useCompression=True
            )


            # --------------------------------------------------
            # Verify
            # --------------------------------------------------

            (
                output_valid,
                output_reason,
                _
            ) = validate_mni_output(
                output_path,
                fixed
            )

            if not output_valid:

                raise RuntimeError(
                    f"Echo {echo} MNI output failed "
                    f"validation: {output_reason}"
                )


            print(
                f"Echo {echo}: "
                "MNI registration applied and verified."
            )


            registered_echoes_2_5 += 1


    # ==========================================================
    # SUBJECT FINAL CHECK
    # ==========================================================

    if not subject_failed:

        subject_complete = True

        # ------------------------------------------------------
        # Transform
        # ------------------------------------------------------

        (
            final_transform_valid,
            final_transform_reason,
            _
        ) = validate_transform(
            transform_path
        )

        if not final_transform_valid:

            subject_complete = False

            failure_details.append(
                (
                    subject,
                    f"final transform invalid: "
                    f"{final_transform_reason}"
                )
            )


        # ------------------------------------------------------
        # All five MNI outputs
        # ------------------------------------------------------

        for echo in ECHOES:

            output_path = (
                OUTPUT_DIR /
                f"{subject}_echo{echo}_mni.nii.gz"
            )

            if not output_path.exists():

                subject_complete = False

                failure_details.append(
                    (
                        f"{subject}_echo{echo}",
                        "missing final MNI output"
                    )
                )

                continue


            (
                final_output_valid,
                final_output_reason,
                _
            ) = validate_mni_output(
                output_path,
                fixed
            )

            if not final_output_valid:

                subject_complete = False

                failure_details.append(
                    (
                        f"{subject}_echo{echo}",
                        f"final MNI validation failed: "
                        f"{final_output_reason}"
                    )
                )


        if not subject_complete:

            subject_failed = True


    # ==========================================================
    # SUBJECT RESULT
    # ==========================================================

    if subject_failed:

        failed_subjects += 1

        print()
        print(
            f"SUBJECT {subject}: FAILED/PARTIAL"
        )

    else:

        print()
        print(
            f"SUBJECT {subject}: COMPLETED"
        )


# ==============================================================
# FINAL BATCH VALIDATION
# ==============================================================

print()
print("=" * 70)
print("FINAL MNI152 BATCH VALIDATION")
print("=" * 70)


final_valid_subjects = []
final_invalid_entries = []


for subject in subjects:

    transform_path = (
        TRANSFORM_DIR /
        f"{subject}_to_mni.tfm"
    )

    # ----------------------------------------------------------
    # Validate transform
    # ----------------------------------------------------------

    if not transform_path.exists():

        final_invalid_entries.append(
            (
                subject,
                "missing transform"
            )
        )

        continue


    (
        transform_valid,
        transform_reason,
        _
    ) = validate_transform(
        transform_path
    )

    if not transform_valid:

        final_invalid_entries.append(
            (
                subject,
                f"invalid transform: "
                f"{transform_reason}"
            )
        )

        continue


    subject_valid = True


    # ----------------------------------------------------------
    # Validate all five MNI outputs
    # ----------------------------------------------------------

    for echo in ECHOES:

        output_path = (
            OUTPUT_DIR /
            f"{subject}_echo{echo}_mni.nii.gz"
        )

        if not output_path.exists():

            subject_valid = False

            final_invalid_entries.append(
                (
                    f"{subject}_echo{echo}",
                    "missing MNI output"
                )
            )

            continue


        (
            output_valid,
            output_reason,
            _
        ) = validate_mni_output(
            output_path,
            fixed
        )

        if not output_valid:

            subject_valid = False

            final_invalid_entries.append(
                (
                    f"{subject}_echo{echo}",
                    f"invalid MNI output: "
                    f"{output_reason}"
                )
            )


    if subject_valid:

        final_valid_subjects.append(
            subject
        )


# ==============================================================
# FINAL COUNTS
# ==============================================================

expected_subjects = len(subjects)

expected_outputs = (
    expected_subjects *
    len(ECHOES)
)

actual_current_outputs = 0

actual_current_transforms = 0


for subject in subjects:

    transform_path = (
        TRANSFORM_DIR /
        f"{subject}_to_mni.tfm"
    )

    if transform_path.exists():
        actual_current_transforms += 1


    for echo in ECHOES:

        output_path = (
            OUTPUT_DIR /
            f"{subject}_echo{echo}_mni.nii.gz"
        )

        if output_path.exists():
            actual_current_outputs += 1


print()
print(
    f"Expected selected subjects : "
    f"{expected_subjects}"
)

print(
    f"Expected MNI outputs       : "
    f"{expected_outputs}"
)

print(
    f"Actual current MNI outputs : "
    f"{actual_current_outputs}"
)

print(
    f"Expected transforms        : "
    f"{expected_subjects}"
)

print(
    f"Actual transforms          : "
    f"{actual_current_transforms}"
)

print(
    f"Valid complete subjects    : "
    f"{len(final_valid_subjects)}"
)

print(
    f"Invalid/missing entries    : "
    f"{len(final_invalid_entries)}"
)


# ==============================================================
# INVALID DETAILS
# ==============================================================

if final_invalid_entries:

    print()
    print(
        "FINAL INVALID/MISSING ENTRIES:"
    )

    for item, reason in final_invalid_entries:

        print(
            f"  {item}: {reason}"
        )


# ==============================================================
# PROCESSING SUMMARY
# ==============================================================

print()
print("Processing summary:")

print(
    f"  Echo 1 newly registered   : "
    f"{registered_echo1}"
)

print(
    f"  Echoes 2-5 newly registered: "
    f"{registered_echoes_2_5}"
)

print(
    f"  Echo 1 skipped             : "
    f"{skipped_echo1}"
)

print(
    f"  Echoes 2-5 skipped         : "
    f"{skipped_echoes_2_5}"
)

print(
    f"  Failed subjects            : "
    f"{failed_subjects}"
)


# ==============================================================
# FAILURE DETAILS
# ==============================================================

if failure_details:

    print()
    print(
        "PROCESSING FAILURE DETAILS:"
    )

    for item, reason in failure_details:

        print(
            f"  {item}: {reason}"
        )


# ==============================================================
# OUTPUT PATHS
# ==============================================================

print()
print("MNI output directory:")
print(
    f"  {OUTPUT_DIR.resolve()}"
)

print()
print("Transform directory:")
print(
    f"  {TRANSFORM_DIR.resolve()}"
)


# ==============================================================
# FINAL STATUS
# ==============================================================

print()
print("=" * 70)

if (
    len(final_valid_subjects)
    == expected_subjects
    and
    actual_current_outputs
    == expected_outputs
    and
    actual_current_transforms
    == expected_subjects
    and
    not final_invalid_entries
):

    print(
        "STATUS: MNI152 REGISTRATION "
        "VALIDATION PASSED"
    )

else:

    print(
        "STATUS: MNI152 REGISTRATION "
        "VALIDATION FAILED"
    )

print("=" * 70)