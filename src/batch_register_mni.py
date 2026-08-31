# import os
# import glob
# import SimpleITK as sitk


# # ================================================================
# # COBRE sMRI BATCH MNI AFFINE REGISTRATION
# # ================================================================

# INPUT_DIR = r"processed_data\smri\hd_bet"
# MNI_PATH = r"processed_data\smri\mni\mni152_template_2mm.nii.gz"
# OUTPUT_DIR = r"processed_data\smri\registered"
# TRANSFORM_DIR = r"processed_data\smri\transforms"


# # ------------------------------------------------
# # Create output directories
# # ------------------------------------------------

# os.makedirs(OUTPUT_DIR, exist_ok=True)
# os.makedirs(TRANSFORM_DIR, exist_ok=True)


# # ------------------------------------------------
# # Find COBRE brain images
# # ------------------------------------------------

# input_files = sorted(
#     glob.glob(os.path.join(INPUT_DIR, "A*_brain.nii.gz"))
# )


# print("=" * 70)
# print("COBRE sMRI BATCH MNI AFFINE REGISTRATION")
# print("=" * 70)

# print(f"Input brain images: {len(input_files)}")
# print()


# if len(input_files) == 0:
#     print("ERROR: No COBRE brain images found.")
#     print(f"Expected location: {INPUT_DIR}")
#     raise SystemExit(1)


# # ------------------------------------------------
# # Load fixed MNI template
# # ------------------------------------------------

# print("Loading MNI152 2 mm template...")

# fixed = sitk.ReadImage(
#     MNI_PATH,
#     sitk.sitkFloat32
# )

# print("MNI size     :", fixed.GetSize())
# print("MNI spacing  :", fixed.GetSpacing())
# print()


# # ------------------------------------------------
# # Counters
# # ------------------------------------------------

# successful = 0
# skipped = 0
# failed = 0


# # ------------------------------------------------
# # Process every subject
# # ------------------------------------------------

# for moving_path in input_files:

#     filename = os.path.basename(moving_path)

#     # A00000300_brain.nii.gz
#     subject = filename.replace("_brain.nii.gz", "")

#     output_path = os.path.join(
#         OUTPUT_DIR,
#         f"{subject}_mni.nii.gz"
#     )

#     transform_path = os.path.join(
#         TRANSFORM_DIR,
#         f"{subject}_to_mni.tfm"
#     )


#     print("-" * 70)
#     print(f"Subject: {subject}")


#     # ------------------------------------------------
#     # Skip if both outputs already exist
#     # ------------------------------------------------

#     if (
#         os.path.exists(output_path)
#         and os.path.exists(transform_path)
#     ):
#         print("MNI registration already exists.")
#         print(f"Skipping: {output_path}")
#         skipped += 1
#         continue


#     try:

#         # ------------------------------------------------
#         # Load moving brain
#         # ------------------------------------------------

#         moving = sitk.ReadImage(
#             moving_path,
#             sitk.sitkFloat32
#         )

#         print("Moving brain size :", moving.GetSize())
#         print("Moving spacing    :", moving.GetSpacing())


#         # ------------------------------------------------
#         # Initial affine transformation
#         # ------------------------------------------------

#         initial_transform = sitk.CenteredTransformInitializer(
#             fixed,
#             moving,
#             sitk.AffineTransform(3),
#             sitk.CenteredTransformInitializerFilter.GEOMETRY
#         )


#         # ------------------------------------------------
#         # Registration method
#         # ------------------------------------------------

#         registration = sitk.ImageRegistrationMethod()


#         # Mattes Mutual Information
#         registration.SetMetricAsMattesMutualInformation(
#             numberOfHistogramBins=50
#         )


#         # Random metric sampling
#         registration.SetMetricSamplingStrategy(
#             registration.RANDOM
#         )

#         registration.SetMetricSamplingPercentage(
#             0.20
#         )


#         # Linear interpolation
#         registration.SetInterpolator(
#             sitk.sitkLinear
#         )


#         # ------------------------------------------------
#         # Multi-resolution registration
#         # ------------------------------------------------

#         registration.SetShrinkFactorsPerLevel(
#             shrinkFactors=[4, 2, 1]
#         )

#         registration.SetSmoothingSigmasPerLevel(
#             smoothingSigmas=[2, 1, 0]
#         )

#         registration.SmoothingSigmasAreSpecifiedInPhysicalUnitsOn()


#         # ------------------------------------------------
#         # Optimizer
#         # ------------------------------------------------

#         registration.SetOptimizerAsGradientDescent(
#             learningRate=1.0,
#             numberOfIterations=100,
#             convergenceMinimumValue=1e-6,
#             convergenceWindowSize=10
#         )

#         registration.SetOptimizerScalesFromPhysicalShift()


#         # ------------------------------------------------
#         # Set initial transform
#         # ------------------------------------------------

#         registration.SetInitialTransform(
#             initial_transform,
#             inPlace=False
#         )


#         # ------------------------------------------------
#         # Run registration
#         # ------------------------------------------------

#         print("Starting affine registration...")
#         print("CPU processing - please wait...")


#         final_transform = registration.Execute(
#             fixed,
#             moving
#         )


#         print("Registration completed.")

#         print(
#             "Final metric value:",
#             registration.GetMetricValue()
#         )

#         print(
#             "Optimizer iterations:",
#             registration.GetOptimizerIteration()
#         )


#         # ------------------------------------------------
#         # Save transform
#         # ------------------------------------------------

#         sitk.WriteTransform(
#             final_transform,
#             transform_path
#         )

#         print("Transform saved:")
#         print(transform_path)


#         # ------------------------------------------------
#         # Resample moving image into MNI space
#         # ------------------------------------------------

#         registered = sitk.Resample(
#             moving,
#             fixed,
#             final_transform,
#             sitk.sitkLinear,
#             0.0,
#             sitk.sitkFloat32
#         )


#         # ------------------------------------------------
#         # Save registered image
#         # ------------------------------------------------

#         sitk.WriteImage(
#             registered,
#             output_path,
#             useCompression=True
#         )


#         print("Registered image saved:")
#         print(output_path)

#         print("Output size    :", registered.GetSize())
#         print("Output spacing :", registered.GetSpacing())


#         # ------------------------------------------------
#         # Verification
#         # ------------------------------------------------

#         check = sitk.ReadImage(
#             output_path
#         )

#         if (
#             check.GetSize() != fixed.GetSize()
#             or check.GetSpacing() != fixed.GetSpacing()
#         ):
#             raise RuntimeError(
#                 "Output geometry does not match MNI template."
#             )


#         print("Geometry verification: PASSED")

#         successful += 1


#     except Exception as e:

#         print()
#         print("ERROR processing subject:", subject)
#         print("Error:", str(e))

#         failed += 1


# # ------------------------------------------------
# # Final summary
# # ------------------------------------------------

# print()
# print("=" * 70)
# print("MNI REGISTRATION SUMMARY")
# print("=" * 70)

# print(f"Total subjects : {len(input_files)}")
# print(f"Successful     : {successful}")
# print(f"Skipped        : {skipped}")
# print(f"Failed         : {failed}")

# print("=" * 70)

# if failed == 0:
#     print("BATCH MNI AFFINE REGISTRATION COMPLETED SUCCESSFULLY")
# else:
#     print("BATCH MNI AFFINE REGISTRATION COMPLETED WITH ERRORS")

# print("=" * 70)


import os
import glob
import SimpleITK as sitk


# ================================================================
# COBRE sMRI BATCH MNI AFFINE REGISTRATION
# ================================================================

# ------------------------------------------------
# Input / Output paths
# ------------------------------------------------

# IMPORTANT:
# Use the intensity-normalized images as input.
INPUT_DIR = r"processed_data\smri\normalized"

# MNI152 2 mm template
MNI_PATH = r"processed_data\smri\mni\mni152_template_2mm.nii.gz"

# Registered images will be saved here
OUTPUT_DIR = r"processed_data\smri\registered"

# Affine transformation files will be saved here
TRANSFORM_DIR = r"processed_data\smri\transforms"


# ------------------------------------------------
# Create output directories
# ------------------------------------------------

os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(TRANSFORM_DIR, exist_ok=True)


# ------------------------------------------------
# Find normalized COBRE images
# ------------------------------------------------

input_files = sorted(
    glob.glob(
        os.path.join(
            INPUT_DIR,
            "A*_normalized.nii.gz"
        )
    )
)


# ------------------------------------------------
# Header
# ------------------------------------------------

print("=" * 70)
print("COBRE sMRI BATCH MNI AFFINE REGISTRATION")
print("=" * 70)

print(f"Input normalized images: {len(input_files)}")
print(f"Input directory        : {INPUT_DIR}")
print(f"MNI template           : {MNI_PATH}")
print(f"Output directory       : {OUTPUT_DIR}")
print(f"Transform directory    : {TRANSFORM_DIR}")
print()


# ------------------------------------------------
# Check input files
# ------------------------------------------------

if len(input_files) == 0:
    print("ERROR: No normalized COBRE images found.")
    print()
    print("Expected location:")
    print(INPUT_DIR)
    print()
    print("Expected filename pattern:")
    print("A*_normalized.nii.gz")
    raise SystemExit(1)


# ------------------------------------------------
# Check MNI template
# ------------------------------------------------

if not os.path.exists(MNI_PATH):
    print("ERROR: MNI152 template was not found.")
    print()
    print("Expected template:")
    print(MNI_PATH)
    print()
    print("Please verify that the MNI template exists before")
    print("running batch registration.")
    raise SystemExit(1)


# ------------------------------------------------
# Load fixed MNI template
# ------------------------------------------------

print("Loading MNI152 2 mm template...")

fixed = sitk.ReadImage(
    MNI_PATH,
    sitk.sitkFloat32
)

print("MNI size     :", fixed.GetSize())
print("MNI spacing  :", fixed.GetSpacing())
print("MNI origin   :", fixed.GetOrigin())
print()


# ------------------------------------------------
# Counters
# ------------------------------------------------

successful = 0
skipped = 0
failed = 0


# ------------------------------------------------
# Process every subject
# ------------------------------------------------

for moving_path in input_files:

    filename = os.path.basename(moving_path)

    # Example:
    # A00000300_normalized.nii.gz
    #
    # becomes:
    # A00000300

    subject = filename.replace(
        "_normalized.nii.gz",
        ""
    )

    # ------------------------------------------------
    # Output paths
    # ------------------------------------------------

    output_path = os.path.join(
        OUTPUT_DIR,
        f"{subject}_mni.nii.gz"
    )

    transform_path = os.path.join(
        TRANSFORM_DIR,
        f"{subject}_to_mni.tfm"
    )


    # ------------------------------------------------
    # Subject header
    # ------------------------------------------------

    print("-" * 70)
    print(f"Subject: {subject}")

    print()
    print("Input:")
    print(moving_path)

    print()
    print("Expected registered output:")
    print(output_path)


    # ------------------------------------------------
    # Skip if both outputs already exist
    # ------------------------------------------------

    if (
        os.path.exists(output_path)
        and os.path.exists(transform_path)
    ):

        print()
        print("MNI registration already exists.")
        print(f"Skipping: {output_path}")

        skipped += 1
        continue


    try:

        # ============================================================
        # LOAD MOVING IMAGE
        # ============================================================

        moving = sitk.ReadImage(
            moving_path,
            sitk.sitkFloat32
        )

        print()
        print("Moving image information:")
        print("Size     :", moving.GetSize())
        print("Spacing  :", moving.GetSpacing())
        print("Origin   :", moving.GetOrigin())


        # ============================================================
        # INITIAL AFFINE TRANSFORMATION
        # ============================================================

        print()
        print("Creating initial affine transformation...")

        initial_transform = sitk.CenteredTransformInitializer(
            fixed,
            moving,
            sitk.AffineTransform(3),
            sitk.CenteredTransformInitializerFilter.GEOMETRY
        )


        # ============================================================
        # REGISTRATION METHOD
        # ============================================================

        registration = sitk.ImageRegistrationMethod()


        # ------------------------------------------------
        # Similarity metric
        # ------------------------------------------------

        # Mattes Mutual Information is appropriate for
        # multimodal / intensity-variable registration.
        registration.SetMetricAsMattesMutualInformation(
            numberOfHistogramBins=50
        )


        # ------------------------------------------------
        # Random metric sampling
        # ------------------------------------------------

        registration.SetMetricSamplingStrategy(
            registration.RANDOM
        )

        registration.SetMetricSamplingPercentage(
            0.20
        )


        # ------------------------------------------------
        # Interpolation
        # ------------------------------------------------

        registration.SetInterpolator(
            sitk.sitkLinear
        )


        # ============================================================
        # MULTI-RESOLUTION REGISTRATION
        # ============================================================

        registration.SetShrinkFactorsPerLevel(
            shrinkFactors=[4, 2, 1]
        )

        registration.SetSmoothingSigmasPerLevel(
            smoothingSigmas=[2, 1, 0]
        )

        registration.SmoothingSigmasAreSpecifiedInPhysicalUnitsOn()


        # ============================================================
        # OPTIMIZER
        # ============================================================

        registration.SetOptimizerAsGradientDescent(
            learningRate=1.0,
            numberOfIterations=100,
            convergenceMinimumValue=1e-6,
            convergenceWindowSize=10
        )

        registration.SetOptimizerScalesFromPhysicalShift()


        # ============================================================
        # INITIAL TRANSFORM
        # ============================================================

        registration.SetInitialTransform(
            initial_transform,
            inPlace=False
        )


        # ============================================================
        # RUN REGISTRATION
        # ============================================================

        print()
        print("Starting affine registration...")
        print("CPU processing - please wait...")
        print()

        final_transform = registration.Execute(
            fixed,
            moving
        )


        # ============================================================
        # REGISTRATION INFORMATION
        # ============================================================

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


        # ============================================================
        # SAVE TRANSFORM
        # ============================================================

        sitk.WriteTransform(
            final_transform,
            transform_path
        )

        print()
        print("Transform saved:")
        print(transform_path)


        # ============================================================
        # RESAMPLE MOVING IMAGE INTO MNI SPACE
        # ============================================================

        print()
        print("Resampling image into MNI152 space...")

        registered = sitk.Resample(
            moving,
            fixed,
            final_transform,
            sitk.sitkLinear,
            0.0,
            sitk.sitkFloat32
        )


        # ============================================================
        # SAVE REGISTERED IMAGE
        # ============================================================

        sitk.WriteImage(
            registered,
            output_path,
            useCompression=True
        )

        print()
        print("Registered image saved:")
        print(output_path)

        print()
        print("Output size     :", registered.GetSize())
        print("Output spacing  :", registered.GetSpacing())
        print("Output origin   :", registered.GetOrigin())


        # ============================================================
        # VERIFY OUTPUT GEOMETRY
        # ============================================================

        print()
        print("Checking output geometry...")

        check = sitk.ReadImage(
            output_path,
            sitk.sitkFloat32
        )


        # ------------------------------------------------
        # Check size
        # ------------------------------------------------

        if check.GetSize() != fixed.GetSize():

            raise RuntimeError(
                "Output size does not match MNI template.\n"
                f"Expected: {fixed.GetSize()}\n"
                f"Got     : {check.GetSize()}"
            )


        # ------------------------------------------------
        # Check spacing
        # ------------------------------------------------

        if check.GetSpacing() != fixed.GetSpacing():

            raise RuntimeError(
                "Output spacing does not match MNI template.\n"
                f"Expected: {fixed.GetSpacing()}\n"
                f"Got     : {check.GetSpacing()}"
            )


        # ------------------------------------------------
        # Verification passed
        # ------------------------------------------------

        print("Geometry verification: PASSED")

        successful += 1


    except Exception as e:

        print()
        print("=" * 70)
        print("ERROR PROCESSING SUBJECT")
        print("=" * 70)

        print("Subject:", subject)
        print("Error  :", str(e))

        print("=" * 70)

        failed += 1


# ================================================================
# FINAL SUMMARY
# ================================================================

print()
print("=" * 70)
print("MNI REGISTRATION SUMMARY")
print("=" * 70)

print(f"Total subjects : {len(input_files)}")
print(f"Successful     : {successful}")
print(f"Skipped        : {skipped}")
print(f"Failed         : {failed}")

print("=" * 70)


if failed == 0:

    print(
        "BATCH MNI AFFINE REGISTRATION "
        "COMPLETED SUCCESSFULLY"
    )

else:

    print(
        "BATCH MNI AFFINE REGISTRATION "
        "COMPLETED WITH ERRORS"
    )

print("=" * 70)