import os
import glob
import SimpleITK as sitk


# ================================================================
# COBRE sMRI BATCH N4 BIAS FIELD CORRECTION
# ================================================================

INPUT_DIR = r"processed_data\smri\reoriented"
OUTPUT_DIR = r"processed_data\smri\n4"

os.makedirs(OUTPUT_DIR, exist_ok=True)

files = sorted(
    glob.glob(os.path.join(INPUT_DIR, "*_reoriented.nii.gz"))
)

print("=" * 70)
print("COBRE sMRI BATCH N4 BIAS FIELD CORRECTION")
print("=" * 70)
print(f"Input NIfTI files: {len(files)}")

successful = 0
skipped = 0
failed = 0


for input_path in files:

    filename = os.path.basename(input_path)
    subject = filename.replace("_reoriented.nii.gz", "")

    output_path = os.path.join(
        OUTPUT_DIR,
        f"{subject}_n4.nii.gz"
    )

    print("\n" + "-" * 70)
    print(f"Subject: {subject}")

    # ------------------------------------------------------------
    # Skip if already processed
    # ------------------------------------------------------------

    if os.path.exists(output_path):

        print("N4 output already exists.")
        print(f"Skipping: {output_path}")

        skipped += 1
        continue

    try:

        # --------------------------------------------------------
        # Load image
        # --------------------------------------------------------

        image = sitk.ReadImage(input_path)

        print(f"Input size: {image.GetSize()}")
        print(f"Input spacing: {image.GetSpacing()}")

        # --------------------------------------------------------
        # Convert to Float32
        # --------------------------------------------------------

        image = sitk.Cast(image, sitk.sitkFloat32)

        # --------------------------------------------------------
        # Otsu brain/body mask
        # --------------------------------------------------------

        mask = sitk.OtsuThreshold(
            image,
            0,
            1,
            200
        )

        # Morphological cleanup
        mask = sitk.BinaryMorphologicalClosing(
            mask,
            [2, 2, 2]
        )

        # --------------------------------------------------------
        # Faster N4 configuration
        # --------------------------------------------------------

        corrector = sitk.N4BiasFieldCorrectionImageFilter()

        # Fewer iterations for practical CPU processing
        corrector.SetMaximumNumberOfIterations(
            [30, 20, 10]
        )

        # Larger fitting distance = faster processing
        corrector.SetNumberOfControlPoints(
            [4, 4, 4]
        )

        # --------------------------------------------------------
        # N4 correction
        # --------------------------------------------------------

        print("Running N4 bias correction...")
        print("CPU processing - please wait...")

        corrected = corrector.Execute(
            image,
            mask
        )

        # --------------------------------------------------------
        # Save
        # --------------------------------------------------------

        sitk.WriteImage(
            corrected,
            output_path,
            True
        )

        print(f"N4 saved: {output_path}")
        print(f"Output size: {corrected.GetSize()}")
        print(f"Output spacing: {corrected.GetSpacing()}")

        successful += 1

    except Exception as e:

        print(f"FAILED: {subject}")
        print(f"Error: {e}")

        failed += 1


# ================================================================
# SUMMARY
# ================================================================

print("\n" + "=" * 70)
print("N4 CORRECTION SUMMARY")
print("=" * 70)

print(f"Total subjects : {len(files)}")
print(f"Successful     : {successful}")
print(f"Skipped        : {skipped}")
print(f"Failed         : {failed}")

print("\n" + "=" * 70)
print("BATCH N4 BIAS FIELD CORRECTION COMPLETED")
print("=" * 70)