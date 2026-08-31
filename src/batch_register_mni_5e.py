import os
import glob
import SimpleITK as sitk


# ================================================================
# COBRE MPRAGE 5-ECHO BATCH MNI AFFINE REGISTRATION
# ================================================================

INPUT_DIR = r"processed_data\smri\mprage_5e_normalized"
MNI_PATH = r"processed_data\smri\mni\mni152_template_2mm.nii.gz"

OUTPUT_DIR = r"processed_data\smri\mprage_5e_registered"
TRANSFORM_DIR = r"processed_data\smri\mprage_5e_transforms"


# ================================================================
# CREATE DIRECTORIES
# ================================================================

os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(TRANSFORM_DIR, exist_ok=True)


# ================================================================
# FIND NORMALIZED ECHO 1 FILES
# ================================================================

echo1_files = sorted(
    glob.glob(
        os.path.join(
            INPUT_DIR,
            "A*_echo1_normalized.nii.gz"
        )
    )
)


print("=" * 70)
print("COBRE MPRAGE 5-ECHO BATCH MNI AFFINE REGISTRATION")
print("=" * 70)

print("Input directory     :", INPUT_DIR)
print("MNI template        :", MNI_PATH)
print("Output directory    :", OUTPUT_DIR)
print("Transform directory :", TRANSFORM_DIR)
print()
print("Subjects found      :", len(echo1_files))
print()


# ================================================================
# CHECK INPUTS
# ================================================================

if len(echo1_files) == 0:
    print("ERROR: No Echo 1 normalized files found.")
    print()
    print("Expected pattern:")
    print("A*_echo1_normalized.nii.gz")
    raise SystemExit(1)


if not os.path.exists(MNI_PATH):
    print("ERROR: MNI152 template was not found.")
    print()
    print("Expected:")
    print(MNI_PATH)
    raise SystemExit(1)


# ================================================================
# LOAD MNI TEMPLATE
# ================================================================

print("Loading MNI152 2 mm template...")

fixed = sitk.ReadImage(
    MNI_PATH,
    sitk.sitkFloat32
)

print("MNI size    :", fixed.GetSize())
print("MNI spacing :", fixed.GetSpacing())
print("MNI origin  :", fixed.GetOrigin())
print()


# ================================================================
# COUNTERS
# ================================================================

successful_subjects = 0
skipped_subjects = 0
failed_subjects = 0

total_echoes_saved = 0
total_echoes_expected = len(echo1_files) * 5


# ================================================================
# PROCESS EACH SUBJECT
# ================================================================

for index, echo1_path in enumerate(echo1_files, start=1):

    filename = os.path.basename(echo1_path)

    subject = filename.replace(
        "_echo1_normalized.nii.gz",
        ""
    )

    print()
    print("=" * 70)
    print(f"SUBJECT {index}/{len(echo1_files)}: {subject}")
    print("=" * 70)


    # ============================================================
    # CHECK ALL FIVE INPUT ECHOES
    # ============================================================

    echo_paths = []

    missing_echo = False

    for echo in range(1, 6):

        echo_path = os.path.join(
            INPUT_DIR,
            f"{subject}_echo{echo}_normalized.nii.gz"
        )

        echo_paths.append(echo_path)

        if not os.path.exists(echo_path):

            print(
                f"ERROR: Missing Echo {echo}:"
            )
            print(echo_path)

            missing_echo = True


    if missing_echo:

        print()
        print("Subject failed because one or more echoes are missing.")

        failed_subjects += 1
        continue


    # ============================================================
    # OUTPUT PATHS
    # ============================================================

    transform_path = os.path.join(
        TRANSFORM_DIR,
        f"{subject}_to_mni.tfm"
    )


    registered_paths = []

    for echo in range(1, 6):

        output_path = os.path.join(
            OUTPUT_DIR,
            f"{subject}_echo{echo}_registered.nii.gz"
        )

        registered_paths.append(output_path)


    # ============================================================
    # CHECK WHETHER SUBJECT IS ALREADY COMPLETE
    # ============================================================

    all_outputs_exist = (
        os.path.exists(transform_path)
        and all(
            os.path.exists(path)
            for path in registered_paths
        )
    )


    if all_outputs_exist:

        print("Registration already exists.")

        print("Transform:")
        print(transform_path)

        print()
        print("All five registered echoes already exist.")

        skipped_subjects += 1
        total_echoes_saved += 5

        continue


    try:

        # ========================================================
        # LOAD ECHO 1
        # ========================================================

        print()
        print("-" * 70)
        print("LOADING ECHO 1 FOR REGISTRATION")
        print("-" * 70)

        moving = sitk.ReadImage(
            echo_paths[0],
            sitk.sitkFloat32
        )

        print("Input:")
        print(echo_paths[0])

        print()
        print("Moving image:")
        print("  Size    :", moving.GetSize())
        print("  Spacing :", moving.GetSpacing())
        print("  Origin  :", moving.GetOrigin())


        # ========================================================
        # INITIAL AFFINE TRANSFORMATION
        # ========================================================

        print()
        print("Creating initial affine transformation...")

        initial_transform = sitk.CenteredTransformInitializer(
            fixed,
            moving,
            sitk.AffineTransform(3),
            sitk.CenteredTransformInitializerFilter.GEOMETRY
        )


        # ========================================================
        # REGISTRATION METHOD
        # ========================================================

        registration = sitk.ImageRegistrationMethod()


        # --------------------------------------------------------
        # Mattes Mutual Information
        # --------------------------------------------------------

        registration.SetMetricAsMattesMutualInformation(
            numberOfHistogramBins=50
        )


        # --------------------------------------------------------
        # Random sampling
        # --------------------------------------------------------

        registration.SetMetricSamplingStrategy(
            registration.RANDOM
        )

        registration.SetMetricSamplingPercentage(
            0.20
        )


        # --------------------------------------------------------
        # Interpolation
        # --------------------------------------------------------

        registration.SetInterpolator(
            sitk.sitkLinear
        )


        # ========================================================
        # MULTI-RESOLUTION
        # ========================================================

        registration.SetShrinkFactorsPerLevel(
            shrinkFactors=[4, 2, 1]
        )

        registration.SetSmoothingSigmasPerLevel(
            smoothingSigmas=[2, 1, 0]
        )

        registration.SmoothingSigmasAreSpecifiedInPhysicalUnitsOn()


        # ========================================================
        # OPTIMIZER
        # ========================================================

        registration.SetOptimizerAsRegularStepGradientDescent(
            learningRate=1.0,
            minStep=0.001,
            numberOfIterations=100,
            gradientMagnitudeTolerance=1e-6
        )

        registration.SetOptimizerScalesFromPhysicalShift()


        # ========================================================
        # INITIAL TRANSFORM
        # ========================================================

        registration.SetInitialTransform(
            initial_transform,
            inPlace=False
        )


        # ========================================================
        # RUN REGISTRATION
        # ========================================================

        print()
        print("=" * 70)
        print("RUNNING AFFINE REGISTRATION")
        print("=" * 70)

        print("Registration image: Echo 1")
        print("CPU processing - please wait...")
        print()

        final_transform = registration.Execute(
            fixed,
            moving
        )


        print()
        print("Registration completed.")

        print(
            "Final metric value:",
            registration.GetMetricValue()
        )

        print(
            "Optimizer iterations:",
            registration.GetOptimizerIteration()
        )

        print(
            "Stop condition:",
            registration.GetOptimizerStopConditionDescription()
        )


        # ========================================================
        # SAVE TRANSFORM
        # ========================================================

        sitk.WriteTransform(
            final_transform,
            transform_path
        )

        print()
        print("Transformation saved:")
        print(transform_path)


        # ========================================================
        # APPLY SAME TRANSFORM TO ALL FIVE ECHOES
        # ========================================================

        print()
        print("=" * 70)
        print("RESAMPLING ALL FIVE ECHOES INTO MNI SPACE")
        print("=" * 70)


        subject_echo_success = 0


        for echo_index in range(5):

            echo_number = echo_index + 1

            input_path = echo_paths[echo_index]
            output_path = registered_paths[echo_index]


            print()
            print("-" * 70)
            print(f"ECHO {echo_number}")
            print("-" * 70)

            print("Input:")
            print(input_path)

            print()
            print("Output:")
            print(output_path)


            # ----------------------------------------------------
            # Load echo
            # ----------------------------------------------------

            echo_image = sitk.ReadImage(
                input_path,
                sitk.sitkFloat32
            )


            print()
            print("Input size    :", echo_image.GetSize())
            print("Input spacing :", echo_image.GetSpacing())


            # ----------------------------------------------------
            # Apply SAME MNI transform
            # ----------------------------------------------------

            registered = sitk.Resample(
                echo_image,
                fixed,
                final_transform,
                sitk.sitkLinear,
                0.0,
                sitk.sitkFloat32
            )


            # ----------------------------------------------------
            # Save
            # ----------------------------------------------------

            sitk.WriteImage(
                registered,
                output_path,
                useCompression=True
            )


            print()
            print("Saved successfully.")

            print("Output size    :", registered.GetSize())
            print("Output spacing :", registered.GetSpacing())


            # ----------------------------------------------------
            # Verify immediately
            # ----------------------------------------------------

            check = sitk.ReadImage(
                output_path,
                sitk.sitkFloat32
            )


            size_match = (
                check.GetSize() == fixed.GetSize()
            )

            spacing_match = all(
                abs(a - b) < 1e-5
                for a, b in zip(
                    check.GetSpacing(),
                    fixed.GetSpacing()
                )
            )


            if not size_match:
                raise RuntimeError(
                    f"Echo {echo_number}: "
                    "Output size does not match MNI template."
                )


            if not spacing_match:
                raise RuntimeError(
                    f"Echo {echo_number}: "
                    "Output spacing does not match MNI template."
                )


            print(
                f"Echo {echo_number} geometry verification: PASSED"
            )


            subject_echo_success += 1


        # ========================================================
        # SUBJECT VERIFICATION
        # ========================================================

        if subject_echo_success != 5:

            raise RuntimeError(
                f"Only {subject_echo_success}/5 echoes "
                "were successfully registered."
            )


        # Verify transform exists

        if not os.path.exists(transform_path):

            raise RuntimeError(
                "Transformation file was not created."
            )


        print()
        print("=" * 70)
        print(
            f"SUCCESS: {subject} — "
            "all five echoes registered to MNI"
        )
        print("=" * 70)


        successful_subjects += 1
        total_echoes_saved += 5


    except Exception as e:

        print()
        print("=" * 70)
        print("ERROR PROCESSING SUBJECT")
        print("=" * 70)

        print("Subject:", subject)
        print("Error  :", str(e))

        print("=" * 70)

        failed_subjects += 1


# ================================================================
# FINAL SUMMARY
# ================================================================

print()
print()
print("=" * 70)
print("MNI 5-ECHO REGISTRATION SUMMARY")
print("=" * 70)

print(
    f"Subjects expected : {len(echo1_files)}"
)

print(
    f"Subjects successful: {successful_subjects}"
)

print(
    f"Subjects skipped   : {skipped_subjects}"
)

print(
    f"Subjects failed    : {failed_subjects}"
)

print()

print(
    f"Echo files expected: {total_echoes_expected}"
)

print(
    f"Echo files saved   : {total_echoes_saved}"
)

print()

print("Output folder:")
print(OUTPUT_DIR)

print()

print("Transform folder:")
print(TRANSFORM_DIR)

print("=" * 70)


if (
    failed_subjects == 0
    and total_echoes_saved == total_echoes_expected
):

    print()
    print(
        "STATUS: ALL SUBJECTS AND ALL FIVE ECHOES "
        "REGISTERED SUCCESSFULLY"
    )
    print()

else:

    print()
    print(
        "STATUS: REGISTRATION COMPLETED WITH ERRORS"
    )
    print()