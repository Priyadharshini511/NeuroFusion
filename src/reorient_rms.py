from pathlib import Path
import nibabel as nib


INPUT_FOLDER = Path("processed_data/smri/rms")
OUTPUT_FOLDER = Path("processed_data/smri/reoriented")

OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

nii_files = list(INPUT_FOLDER.glob("*.nii.gz"))

print("=" * 70)
print("COBRE RMS NIFTI REORIENTATION")
print("=" * 70)

if not nii_files:
    print("ERROR: No NIfTI file found.")
    exit()

input_file = nii_files[0]

print("\nInput:")
print(input_file.name)

# Load image
img = nib.load(input_file)

print("\nOriginal orientation:")
print(nib.aff2axcodes(img.affine))

# Convert to closest canonical orientation
canonical_img = nib.as_closest_canonical(img)

print("\nNew orientation:")
print(nib.aff2axcodes(canonical_img.affine))

# Save
output_file = OUTPUT_FOLDER / "subject_001_reoriented.nii.gz"

nib.save(canonical_img, output_file)

print("\nSaved:")
print(output_file)

print("\nOriginal shape:")
print(img.shape)

print("New shape:")
print(canonical_img.shape)

print("\n" + "=" * 70)
print("Reorientation completed.")
print("=" * 70)