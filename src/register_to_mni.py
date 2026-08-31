# import os
# import nibabel as nib
# import numpy as np
# import SimpleITK as sitk
# from nilearn.datasets import load_mni152_template


# # ================================================================
# # COBRE MRI -> MNI152 SPATIAL NORMALIZATION
# # ================================================================

# print("=" * 70)
# print("COBRE MRI MNI152 SPATIAL NORMALIZATION")
# print("=" * 70)


# # ------------------------------------------------
# # Paths
# # ------------------------------------------------

# input_path = r"processed_data\smri\normalized\subject_001_normalized.nii.gz"

# mni_path = r"processed_data\smri\mni\mni152_template_2mm.nii.gz"

# output_path = r"processed_data\smri\mni\subject_001_mni.nii.gz"

# transform_path = r"processed_data\smri\transforms\subject_001_to_mni.tfm"


# # ------------------------------------------------
# # Create directories
# # ------------------------------------------------

# os.makedirs(os.path.dirname(mni_path), exist_ok=True)
# os.makedirs(os.path.dirname(output_path), exist_ok=True)
# os.makedirs(os.path.dirname(transform_path), exist_ok=True)


# # ------------------------------------------------
# # Load MNI152 template
# # ------------------------------------------------

# print("\nLoading MNI152 2 mm template...")

# mni_img = load_mni152_template(resolution=2)

# nib.save(mni_img, mni_path)

# print("MNI template saved:")
# print(mni_path)

# print("MNI shape:", mni_img.shape)
# print("MNI voxel size:", mni_img.header.get_zooms()[:3])


# # ------------------------------------------------
# # Load images using SimpleITK
# # ------------------------------------------------

# print("\nLoading MRI...")

# fixed = sitk.ReadImage(mni_path, sitk.sitkFloat32)
# moving = sitk.ReadImage(input_path, sitk.sitkFloat32)

# print("Moving MRI size:", moving.GetSize())
# print("Fixed MNI size:", fixed.GetSize())


# # ------------------------------------------------
# # Initial alignment
# # ------------------------------------------------

# print("\nInitializing registration...")

# initial_transform = sitk.CenteredTransformInitializer(
#     fixed,
#     moving,
#     sitk.AffineTransform(3),
#     sitk.CenteredTransformInitializerFilter.GEOMETRY
# )


# # ------------------------------------------------
# # Registration method
# # ------------------------------------------------

# registration = sitk.ImageRegistrationMethod()

# registration.SetMetricAsMattesMutualInformation(
#     numberOfHistogramBins=50
# )

# registration.SetMetricSamplingStrategy(
#     registration.RANDOM
# )

# registration.SetMetricSamplingPercentage(
#     0.01
# )

# registration.SetInterpolator(
#     sitk.sitkLinear
# )

# registration.SetOptimizerAsGradientDescent(
#     learningRate=1.0,
#     numberOfIterations=100,
#     convergenceMinimumValue=1e-6,
#     convergenceWindowSize=10
# )

# registration.SetOptimizerScalesFromPhysicalShift()

# registration.SetShrinkFactorsPerLevel(
#     shrinkFactors=[4, 2, 1]
# )

# registration.SetSmoothingSigmasPerLevel(
#     smoothingSigmas=[2, 1, 0]
# )

# registration.SmoothingSigmasAreSpecifiedInPhysicalUnitsOn()

# registration.SetInitialTransform(
#     initial_transform,
#     inPlace=False
# )


# # ------------------------------------------------
# # Execute registration
# # ------------------------------------------------

# print("\nRunning affine registration...")
# print("This may take several minutes on CPU.\n")

# final_transform = registration.Execute(
#     fixed,
#     moving
# )

# print("\nRegistration completed.")

# print("Final metric value:", registration.GetMetricValue())
# print("Optimizer iterations:", registration.GetOptimizerIteration())


# # ------------------------------------------------
# # Save transformation
# # ------------------------------------------------

# sitk.WriteTransform(
#     final_transform,
#     transform_path
# )

# print("\nTransformation saved:")
# print(transform_path)


# # ------------------------------------------------
# # Resample MRI into MNI space
# # ------------------------------------------------

# print("\nResampling MRI into MNI space...")

# registered = sitk.Resample(
#     moving,
#     fixed,
#     final_transform,
#     sitk.sitkLinear,
#     0.0,
#     sitk.sitkFloat32
# )

# sitk.WriteImage(
#     registered,
#     output_path
# )

# print("\nMNI-normalized MRI saved:")
# print(output_path)


# # ------------------------------------------------
# # Verification
# # ------------------------------------------------

# check = sitk.ReadImage(output_path)

# print("\nVerification:")
# print("Output size:", check.GetSize())
# print("Output spacing:", check.GetSpacing())
# print("Output origin:", check.GetOrigin())


# print("\n" + "=" * 70)
# print("MNI REGISTRATION COMPLETED")
# print("=" * 70)

from pathlib import Path
import numpy as np
import SimpleITK as sitk


# ============================================================
# COBRE A00028408 -> MNI152 AFFINE REGISTRATION
# ============================================================

SUBJECT = "A00028408"

INPUT_FILE = Path(
    f"processed_data/smri/normalized/{SUBJECT}_normalized.nii.gz"
)

MNI_FILE = Path(
    "processed_data/smri/mni/mni152_template_2mm.nii.gz"
)

OUTPUT_DIR = Path("processed_data/smri/registered")
TRANSFORM_DIR = Path("processed_data/smri/transforms")

OUTPUT_FILE = OUTPUT_DIR / f"{SUBJECT}_mni.nii.gz"
TRANSFORM_FILE = TRANSFORM_DIR / f"{SUBJECT}_to_mni.tfm"


print("=" * 70)
print("COBRE A00028408 MNI152 SPATIAL NORMALIZATION")
print("=" * 70)


# ------------------------------------------------------------
# CHECK INPUTS
# ------------------------------------------------------------

print("\n" + "-" * 70)
print("CHECKING INPUT FILES")
print("-" * 70)

if not INPUT_FILE.exists():
    raise FileNotFoundError(
        f"Normalized MRI not found:\n{INPUT_FILE}"
    )

if not MNI_FILE.exists():
    raise FileNotFoundError(
        f"MNI template not found:\n{MNI_FILE}"
    )

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
TRANSFORM_DIR.mkdir(parents=True, exist_ok=True)

print("Normalized MRI found:")
print(INPUT_FILE)

print("\nMNI template found:")
print(MNI_FILE)


# ------------------------------------------------------------
# LOAD IMAGES
# ------------------------------------------------------------

print("\n" + "-" * 70)
print("LOADING IMAGES")
print("-" * 70)

fixed = sitk.ReadImage(str(MNI_FILE), sitk.sitkFloat32)
moving = sitk.ReadImage(str(INPUT_FILE), sitk.sitkFloat32)

print("Moving MRI:")
print("  Size    :", moving.GetSize())
print("  Spacing :", moving.GetSpacing())
print("  Origin  :", moving.GetOrigin())

print("\nFixed MNI:")
print("  Size    :", fixed.GetSize())
print("  Spacing :", fixed.GetSpacing())
print("  Origin  :", fixed.GetOrigin())


# ------------------------------------------------------------
# INITIAL TRANSFORM
# ------------------------------------------------------------

print("\nInitializing affine registration...")

initial_transform = sitk.CenteredTransformInitializer(
    fixed,
    moving,
    sitk.AffineTransform(3),
    sitk.CenteredTransformInitializerFilter.GEOMETRY
)


# ------------------------------------------------------------
# REGISTRATION METHOD
# ------------------------------------------------------------

registration = sitk.ImageRegistrationMethod()

registration.SetMetricAsMattesMutualInformation(
    numberOfHistogramBins=50
)

registration.SetMetricSamplingStrategy(
    registration.RANDOM
)

registration.SetMetricSamplingPercentage(
    0.20
)

registration.SetInterpolator(
    sitk.sitkLinear
)

registration.SetOptimizerAsRegularStepGradientDescent(
    learningRate=1.0,
    minStep=0.001,
    numberOfIterations=100,
    gradientMagnitudeTolerance=1e-6
)

registration.SetOptimizerScalesFromPhysicalShift()

registration.SetShrinkFactorsPerLevel(
    shrinkFactors=[4, 2, 1]
)

registration.SetSmoothingSigmasPerLevel(
    smoothingSigmas=[2, 1, 0]
)

registration.SmoothingSigmasAreSpecifiedInPhysicalUnitsOn()

registration.SetInitialTransform(
    initial_transform,
    inPlace=False
)


# ------------------------------------------------------------
# RUN REGISTRATION
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("RUNNING AFFINE MNI REGISTRATION")
print("=" * 70)

print("\nThis may take several minutes on CPU.")

final_transform = registration.Execute(
    fixed,
    moving
)

print("\nRegistration completed.")

print(
    "Final metric value:",
    registration.GetMetricValue()
)

print(
    "Optimizer iterations:",
    registration.GetOptimizerIteration()
)

print(
    "Optimizer stop condition:",
    registration.GetOptimizerStopConditionDescription()
)


# ------------------------------------------------------------
# SAVE TRANSFORM
# ------------------------------------------------------------

sitk.WriteTransform(
    final_transform,
    str(TRANSFORM_FILE)
)

print("\nTransformation saved:")
print(TRANSFORM_FILE)


# ------------------------------------------------------------
# RESAMPLE INTO MNI SPACE
# ------------------------------------------------------------

print("\nResampling MRI into MNI space...")

registered = sitk.Resample(
    moving,
    fixed,
    final_transform,
    sitk.sitkLinear,
    0.0,
    sitk.sitkFloat32
)

sitk.WriteImage(
    registered,
    str(OUTPUT_FILE)
)

print("\nMNI-normalized MRI saved:")
print(OUTPUT_FILE)


# ------------------------------------------------------------
# VERIFY OUTPUT
# ------------------------------------------------------------

print("\n" + "-" * 70)
print("VERIFYING REGISTERED IMAGE")
print("-" * 70)

verification = sitk.ReadImage(
    str(OUTPUT_FILE),
    sitk.sitkFloat32
)

print("Output size    :", verification.GetSize())
print("Output spacing :", verification.GetSpacing())
print("Output origin  :", verification.GetOrigin())

fixed_size_match = (
    verification.GetSize() == fixed.GetSize()
)

fixed_spacing_match = np.allclose(
    verification.GetSpacing(),
    fixed.GetSpacing(),
    atol=1e-5
)

array = sitk.GetArrayFromImage(verification)

finite_check = np.isfinite(array).all()
nonzero_check = np.count_nonzero(array) > 0

print("\nVerification:")
print(
    "Size match     :",
    "PASS" if fixed_size_match else "FAIL"
)

print(
    "Spacing match  :",
    "PASS" if fixed_spacing_match else "FAIL"
)

print(
    "Finite values  :",
    "PASS" if finite_check else "FAIL"
)

print(
    "Non-zero data  :",
    "PASS" if nonzero_check else "FAIL"
)


# ------------------------------------------------------------
# FINAL STATUS
# ------------------------------------------------------------

success = (
    fixed_size_match
    and fixed_spacing_match
    and finite_check
    and nonzero_check
    and TRANSFORM_FILE.exists()
    and OUTPUT_FILE.exists()
)

print("\n" + "=" * 70)

if success:
    print("STATUS: SUCCESS")
    print("=" * 70)

    print("\nA00028408 MNI affine registration completed successfully.")

    print("\nRegistered MRI:")
    print(OUTPUT_FILE)

    print("\nTransform:")
    print(TRANSFORM_FILE)

    print("\nNEXT STEP:")
    print(
        "Run visual registration QC before AAL atlas registration "
        "and ROI feature extraction."
    )

else:
    print("STATUS: FAILED")
    print("=" * 70)

    raise RuntimeError(
        "MNI registration verification failed."
    )