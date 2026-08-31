from pathlib import Path

import nibabel as nib
import numpy as np
import matplotlib.pyplot as plt


NIFTI_FOLDER = Path("processed_data/smri")

nii_files = sorted(NIFTI_FOLDER.glob("*_e*.nii.gz"))

if not nii_files:
    print("No echo NIfTI files found.")
    exit()

fig, axes = plt.subplots(1, len(nii_files), figsize=(20, 5))

for ax, nii_file in zip(axes, nii_files):

    img = nib.load(nii_file)
    data = img.get_fdata()

    # Middle slice along the first dimension
    slice_index = data.shape[0] // 2
    image = data[slice_index, :, :]

    # Rotate for easier viewing
    image = np.rot90(image)

    ax.imshow(image, cmap="gray")
    ax.set_title(nii_file.stem[-7:])
    ax.axis("off")

plt.tight_layout()

output_path = Path("processed_data/smri/echo_comparison.png")
plt.savefig(output_path, dpi=150, bbox_inches="tight")

print(f"Comparison image saved to:")
print(output_path.resolve())

plt.show()