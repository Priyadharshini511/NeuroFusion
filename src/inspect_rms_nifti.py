from pathlib import Path
import nibabel as nib
import numpy as np

RMS_FOLDER = Path("processed_data/smri/rms")

nii_files = list(RMS_FOLDER.glob("*.nii.gz"))

print("=" * 70)
print("COBRE RMS NIFTI INSPECTION")
print("=" * 70)

if not nii_files:
    print("ERROR: No RMS NIfTI file found.")
    exit()

nii_file = nii_files[0]

print("\nFile:")
print(nii_file.name)

img = nib.load(nii_file)
data = img.get_fdata()

print("\n" + "-" * 70)
print("NIFTI INFORMATION")
print("-" * 70)

print("Shape:", data.shape)
print("Data type:", img.get_data_dtype())
print("Voxel size:", img.header.get_zooms())

print("Minimum intensity:", data.min())
print("Maximum intensity:", data.max())
print("Mean intensity:", data.mean())
print("Standard deviation:", data.std())

nonzero = data[data > 0]

if len(nonzero) > 0:
    print("Non-zero mean:", nonzero.mean())
    print("Non-zero standard deviation:", nonzero.std())
    print("Non-zero voxels:", len(nonzero))

print("\nAffine:")
print(img.affine)

print("\n" + "=" * 70)
print("RMS NIfTI inspection completed.")
print("=" * 70)