import os
import glob
import nibabel as nib
import numpy as np


# ==============================================================
# COBRE sMRI BATCH INTENSITY NORMALIZATION
# ==============================================================

INPUT_DIR = r"processed_data\smri\n4"
MASK_DIR = r"processed_data\smri\hd_bet"
OUTPUT_DIR = r"processed_data\smri\normalized"

os.makedirs(OUTPUT_DIR, exist_ok=True)

# Only process the 53 COBRE subjects
files = sorted(
    glob.glob(os.path.join(INPUT_DIR, "A000*_n4.nii.gz"))
)

print("=" * 70)
print("COBRE sMRI BATCH INTENSITY NORMALIZATION")
print("=" * 70)

print(f"Input NIfTI files: {len(files)}")

successful = 0
skipped = 0
failed = 0


for input_path in files:

    filename = os.path.basename(input_path)
    subject = filename.replace("_n4.nii.gz", "")

    mask_path = os.path.join(
        MASK_DIR,
        f"{subject}_brain_bet.nii.gz"
    )

    output_path = os.path.join(
        OUTPUT_DIR,
        f"{subject}_normalized.nii.gz"
    )

    print("\n" + "-" * 70)
    print(f"Subject: {subject}")

    # ----------------------------------------------------------
    # Check mask
    # ----------------------------------------------------------

    if not os.path.exists(mask_path):
        print("ERROR: HD-BET mask not found.")
        print(f"Expected: {mask_path}")
        failed += 1
        continue

    # ----------------------------------------------------------
    # Skip existing output
    # ----------------------------------------------------------

    if os.path.exists(output_path):
        print("Normalized output already exists.")
        print(f"Skipping: {output_path}")
        skipped += 1
        continue

    try:

        # ------------------------------------------------------
        # Load N4-corrected MRI
        # ------------------------------------------------------

        img = nib.load(input_path)
        data = img.get_fdata(dtype=np.float32)

        # ------------------------------------------------------
        # Load HD-BET brain mask
        # ------------------------------------------------------

        mask_img = nib.load(mask_path)
        mask = mask_img.get_fdata() > 0

        print("\nInput:")
        print(input_path)

        print("\nMask:")
        print(mask_path)

        print("\nShape:", data.shape)
        print("Mask shape:", mask.shape)

        # ------------------------------------------------------
        # Check dimensions
        # ------------------------------------------------------

        if data.shape != mask.shape:
            raise ValueError(
                f"MRI and mask shapes do not match: "
                f"{data.shape} vs {mask.shape}"
            )

        # ------------------------------------------------------
        # Extract brain intensities
        # ------------------------------------------------------

        brain_values = data[mask]

        if brain_values.size == 0:
            raise ValueError(
                "Brain mask contains no non-zero voxels."
            )

        # ------------------------------------------------------
        # Calculate mean and standard deviation
        # ------------------------------------------------------

        mean = np.mean(brain_values)
        std = np.std(brain_values)

        print("\nBrain intensity statistics BEFORE normalization:")
        print("Mean:", mean)
        print("Standard deviation:", std)
        print("Minimum:", brain_values.min())
        print("Maximum:", brain_values.max())
        print("Brain voxels:", brain_values.size)

        if not np.isfinite(mean) or not np.isfinite(std):
            raise ValueError(
                "Brain intensity statistics contain NaN or Inf."
            )

        if std == 0:
            raise ValueError(
                "Brain intensity standard deviation is zero."
            )

        # ------------------------------------------------------
        # Z-score normalization inside brain
        # ------------------------------------------------------

        normalized = np.zeros_like(
            data,
            dtype=np.float32
        )

        normalized[mask] = (
            (data[mask] - mean) / std
        )

        # ------------------------------------------------------
        # Preserve original NIfTI spatial information
        # ------------------------------------------------------

        header = img.header.copy()
        header.set_data_dtype(np.float32)

        normalized_img = nib.Nifti1Image(
            normalized,
            img.affine,
            header
        )

        nib.save(
            normalized_img,
            output_path
        )

        # ------------------------------------------------------
        # Verification
        # ------------------------------------------------------

        check = nib.load(output_path)
        check_data = check.get_fdata(dtype=np.float32)

        normalized_brain = check_data[mask]

        print("\nAFTER normalization:")
        print("Minimum:", check_data.min())
        print("Maximum:", check_data.max())
        print(
            "Mean inside brain:",
            normalized_brain.mean()
        )
        print(
            "Std inside brain:",
            normalized_brain.std()
        )
        print(
            "Non-zero voxels:",
            np.count_nonzero(check_data)
        )

        print("\nSaved:")
        print(output_path)

        successful += 1

    except Exception as e:

        print("\nERROR:")
        print(str(e))

        failed += 1


# ==============================================================
# SUMMARY
# ==============================================================

print("\n" + "=" * 70)
print("INTENSITY NORMALIZATION SUMMARY")
print("=" * 70)

print(f"Total subjects : {len(files)}")
print(f"Successful     : {successful}")
print(f"Skipped        : {skipped}")
print(f"Failed         : {failed}")

print("=" * 70)
print("BATCH INTENSITY NORMALIZATION COMPLETED")
print("=" * 70)