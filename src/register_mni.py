import SimpleITK as sitk
import os

subject = "A00000300"

moving_path = (
    f"processed_data/smri/hd_bet/"
    f"{subject}_brain.nii.gz"
)

fixed_path = (
    "processed_data/smri/mni/"
    "mni152_template_2mm.nii.gz"
)

output_path = (
    f"processed_data/smri/registered/"
    f"{subject}_mni.nii.gz"
)

transform_path = (
    f"processed_data/smri/transforms/"
    f"{subject}_to_mni.tfm"
)

print("=" * 70)
print("MNI AFFINE REGISTRATION")
print("=" * 70)
print(f"Subject: {subject}")

fixed = sitk.ReadImage(fixed_path, sitk.sitkFloat32)
moving = sitk.ReadImage(moving_path, sitk.sitkFloat32)

print("Fixed MNI size     :", fixed.GetSize())
print("Fixed MNI spacing  :", fixed.GetSpacing())
print("Moving brain size  :", moving.GetSize())
print("Moving brain space :", moving.GetSpacing())

# Initial affine transformation
initial_transform = sitk.CenteredTransformInitializer(
    fixed,
    moving,
    sitk.AffineTransform(3),
    sitk.CenteredTransformInitializerFilter.GEOMETRY
)

registration = sitk.ImageRegistrationMethod()

# Mutual information is suitable for anatomical image registration
registration.SetMetricAsMattesMutualInformation(
    numberOfHistogramBins=50
)

registration.SetMetricSamplingStrategy(
    registration.RANDOM
)

registration.SetMetricSamplingPercentage(0.20)

registration.SetInterpolator(
    sitk.sitkLinear
)

# Multi-resolution registration
registration.SetShrinkFactorsPerLevel(
    shrinkFactors=[4, 2, 1]
)

registration.SetSmoothingSigmasPerLevel(
    smoothingSigmas=[2, 1, 0]
)

registration.SmoothingSigmasAreSpecifiedInPhysicalUnitsOn()

# Optimizer
registration.SetOptimizerAsGradientDescent(
    learningRate=1.0,
    numberOfIterations=100,
    convergenceMinimumValue=1e-6,
    convergenceWindowSize=10
)

registration.SetOptimizerScalesFromPhysicalShift()

registration.SetInitialTransform(
    initial_transform,
    inPlace=False
)

print("Starting affine registration...")
print("CPU processing - please wait...")

final_transform = registration.Execute(
    fixed,
    moving
)

print("Registration completed.")

print("Final metric value:", registration.GetMetricValue())
print("Optimizer iterations:", registration.GetOptimizerIteration())

# Save transform
sitk.WriteTransform(
    final_transform,
    transform_path
)

print("Transform saved:")
print(transform_path)

# Resample moving brain into MNI space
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
    output_path,
    useCompression=True
)

print("Registered image saved:")
print(output_path)

print("Output size    :", registered.GetSize())
print("Output spacing :", registered.GetSpacing())

print("=" * 70)
print("MNI REGISTRATION COMPLETED")
print("=" * 70)