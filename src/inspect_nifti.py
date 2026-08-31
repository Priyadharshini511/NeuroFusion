from pathlib import Path
import nibabel as nib

NIFTI_FOLDER = Path("processed_data/smri")

print("=" * 70)
print("COBRE NIFTI INSPECTION")
print("=" * 70)

nii_files = sorted(NIFTI_FOLDER.glob("*.nii.gz"))

print(f"\nNIfTI files found: {len(nii_files)}")

if not nii_files:
    print("ERROR: No NIfTI files found.")
    exit()

for nii_file in nii_files:

    print("\n" + "-" * 70)
    print(f"File: {nii_file.name}")

    img = nib.load(nii_file)

    print(f"Shape:       {img.shape}")
    print(f"Data type:   {img.get_data_dtype()}")
    print(f"Voxel size:  {img.header.get_zooms()}")
    print(f"Affine:")
    print(img.affine)

print("\n" + "=" * 70)
print("NIfTI inspection completed.")
print("=" * 70)