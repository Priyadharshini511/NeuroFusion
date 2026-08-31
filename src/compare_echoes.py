from pathlib import Path
import nibabel as nib
import numpy as np

NIFTI_FOLDER = Path("processed_data/smri/mprage_5e")

print("=" * 70)
print("COBRE MPRAGE ECHO COMPARISON")
print("=" * 70)

nii_files = sorted(NIFTI_FOLDER.glob("*_echo*.nii.gz"))

if not nii_files:
    print("No echo NIfTI files found.")
    exit()

for nii_file in nii_files:

    img = nib.load(nii_file)
    data = img.get_fdata()

    nonzero = data[data > 0]

    print("\n" + "-" * 70)
    print(f"File: {nii_file.name}")

    print(f"Shape:              {data.shape}")
    print(f"Minimum intensity:  {data.min():.2f}")
    print(f"Maximum intensity:  {data.max():.2f}")
    print(f"Mean intensity:     {data.mean():.2f}")
    print(f"Std deviation:      {data.std():.2f}")

    if len(nonzero) > 0:
        print(f"Non-zero mean:      {nonzero.mean():.2f}")
        print(f"Non-zero std:       {nonzero.std():.2f}")
        print(f"Non-zero voxels:    {len(nonzero):,}")

print("\n" + "=" * 70)
print("Echo comparison completed.")
print("=" * 70)