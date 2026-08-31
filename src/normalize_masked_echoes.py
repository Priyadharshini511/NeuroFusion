from pathlib import Path
import nibabel as nib
import numpy as np


INPUT_FOLDER = Path("processed_data/smri/mprage_5e_masked")
OUTPUT_FOLDER = Path("processed_data/smri/mprage_5e_normalized")

OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)


print("=" * 70)
print("COBRE MPRAGE 5-ECHO INTENSITY NORMALIZATION")
print("=" * 70)

files = sorted(INPUT_FOLDER.glob("*_echo*_masked.nii.gz"))

print("\nInput folder:")
print(INPUT_FOLDER.resolve())

print("\nOutput folder:")
print(OUTPUT_FOLDER.resolve())

print("\nMasked echo files found:", len(files))
print("Expected:", 75)

if len(files) != 75:
    raise RuntimeError(
        f"Expected 75 masked echo files, but found {len(files)}"
    )


successful = 0
failed = 0


for index, input_file in enumerate(files, start=1):

    print("\n" + "-" * 70)
    print(f"FILE {index}/{len(files)}")
    print("-" * 70)

    print("Input:")
    print(input_file)

    try:
        img = nib.load(input_file)

        data = img.get_fdata(dtype=np.float32)

        print("Shape:", data.shape)
        print("Voxel size:", img.header.get_zooms()[:3])

        # Brain mask is represented by non-zero voxels.
        brain_voxels = data > 0

        if not np.any(brain_voxels):
            raise ValueError("No non-zero brain voxels found.")

        brain_values = data[brain_voxels]

        # Robust percentile normalization.
        # This avoids letting a few extreme voxels determine the scale.
        lower = np.percentile(brain_values, 1)
        upper = np.percentile(brain_values, 99)

        print("1st percentile :", float(lower))
        print("99th percentile:", float(upper))

        if upper <= lower:
            raise ValueError(
                "Invalid intensity range for normalization."
            )

        # Clip only the brain region to the 1st–99th percentile range.
        normalized = np.zeros_like(data, dtype=np.float32)

        brain_clipped = np.clip(
            brain_values,
            lower,
            upper
        )

        # Scale brain intensities to [0, 1].
        brain_normalized = (
            (brain_clipped - lower)
            / (upper - lower)
        )

        normalized[brain_voxels] = brain_normalized

        # Preserve the original affine and header geometry.
        output_name = (
            input_file.name
            .replace(
                "_masked.nii.gz",
                "_normalized.nii.gz"
            )
        )

        output_file = OUTPUT_FOLDER / output_name

        output_img = nib.Nifti1Image(
            normalized,
            img.affine,
            img.header.copy()
        )

        # Store normalized data as float32.
        output_img.set_data_dtype(np.float32)

        nib.save(output_img, output_file)

        print("Original brain minimum:",
              float(np.min(brain_values)))

        print("Original brain maximum:",
              float(np.max(brain_values)))

        print("Normalized minimum:",
              float(np.min(normalized[brain_voxels])))

        print("Normalized maximum:",
              float(np.max(normalized[brain_voxels])))

        print("Saved:")
        print(output_file)

        successful += 1

    except Exception as e:

        print("ERROR:", e)
        failed += 1


print("\n" + "=" * 70)
print("NORMALIZATION SUMMARY")
print("=" * 70)

print("Input files expected :", 75)
print("Input files found   :", len(files))
print("Successfully saved  :", successful)
print("Failed              :", failed)

print("\nOutput folder:")
print(OUTPUT_FOLDER.resolve())

print("\n" + "=" * 70)

if successful == 75 and failed == 0:
    print("STATUS: ALL 75 ECHOES NORMALIZED SUCCESSFULLY")
else:
    print("STATUS: NORMALIZATION INCOMPLETE")

print("=" * 70)