# import os
# import nibabel as nib
# import matplotlib.pyplot as plt
# import numpy as np

# print("=" * 70)
# print("COBRE MNI REGISTRATION VISUAL QUALITY CHECK")
# print("=" * 70)

# mri_path = r"processed_data\smri\mni\subject_001_mni.nii.gz"
# mni_path = r"processed_data\smri\mni\mni152_template_2mm.nii.gz"

# output_path = r"processed_data\smri\qc\mni_registration_quality_check.png"

# os.makedirs(os.path.dirname(output_path), exist_ok=True)

# print("\nLoading registered MRI...")
# mri = nib.load(mri_path).get_fdata()

# print("Loading MNI template...")
# mni = nib.load(mni_path).get_fdata()

# print("MRI shape:", mri.shape)
# print("MNI shape:", mni.shape)

# # Middle slices
# x = mri.shape[0] // 2
# y = mri.shape[1] // 2
# z = mri.shape[2] // 2

# fig, axes = plt.subplots(2, 3, figsize=(15, 9))

# # ------------------------------------------------
# # Registered MRI
# # ------------------------------------------------

# axes[0, 0].imshow(
#     np.rot90(mri[x, :, :]),
#     cmap="gray"
# )
# axes[0, 0].set_title("MRI - Sagittal")
# axes[0, 0].axis("off")

# axes[0, 1].imshow(
#     np.rot90(mri[:, y, :]),
#     cmap="gray"
# )
# axes[0, 1].set_title("MRI - Coronal")
# axes[0, 1].axis("off")

# axes[0, 2].imshow(
#     np.rot90(mri[:, :, z]),
#     cmap="gray"
# )
# axes[0, 2].set_title("MRI - Axial")
# axes[0, 2].axis("off")


# # ------------------------------------------------
# # MNI Template
# # ------------------------------------------------

# mx = mni.shape[0] // 2
# my = mni.shape[1] // 2
# mz = mni.shape[2] // 2

# axes[1, 0].imshow(
#     np.rot90(mni[mx, :, :]),
#     cmap="gray"
# )
# axes[1, 0].set_title("MNI Template - Sagittal")
# axes[1, 0].axis("off")

# axes[1, 1].imshow(
#     np.rot90(mni[:, my, :]),
#     cmap="gray"
# )
# axes[1, 1].set_title("MNI Template - Coronal")
# axes[1, 1].axis("off")

# axes[1, 2].imshow(
#     np.rot90(mni[:, :, mz]),
#     cmap="gray"
# )
# axes[1, 2].set_title("MNI Template - Axial")
# axes[1, 2].axis("off")

# plt.suptitle(
#     "COBRE MRI Registered to MNI152 Space",
#     fontsize=16
# )

# plt.tight_layout()

# plt.savefig(
#     output_path,
#     dpi=150,
#     bbox_inches="tight"
# )

# plt.close()

# print("\nQuality-check image saved to:")
# print(output_path)

# print("\n" + "=" * 70)
# print("MNI VISUALIZATION COMPLETED")
# print("=" * 70)

import os
import nibabel as nib
import matplotlib.pyplot as plt
import numpy as np


# ============================================================
# COBRE A00028408 MNI REGISTRATION VISUAL QUALITY CHECK
# ============================================================

print("=" * 70)
print("COBRE A00028408 MNI REGISTRATION VISUAL QUALITY CHECK")
print("=" * 70)


# ------------------------------------------------------------
# FILE PATHS
# ------------------------------------------------------------

mri_path = r"processed_data\smri\registered\A00028408_mni.nii.gz"

mni_path = r"processed_data\smri\mni\mni152_template_2mm.nii.gz"

output_path = (
    r"processed_data\smri\qc\mni_registration"
    r"\A00028408_mni_registration_quality_check.png"
)


# ------------------------------------------------------------
# CHECK FILES
# ------------------------------------------------------------

if not os.path.exists(mri_path):
    raise FileNotFoundError(
        f"\nRegistered MRI not found:\n{mri_path}"
    )

if not os.path.exists(mni_path):
    raise FileNotFoundError(
        f"\nMNI template not found:\n{mni_path}"
    )


os.makedirs(
    os.path.dirname(output_path),
    exist_ok=True
)


# ------------------------------------------------------------
# LOAD REGISTERED MRI
# ------------------------------------------------------------

print("\nLoading registered MRI...")

mri_img = nib.load(mri_path)
mri = mri_img.get_fdata()

print("MRI shape:", mri.shape)
print("MRI voxel size:", mri_img.header.get_zooms()[:3])


# ------------------------------------------------------------
# LOAD MNI TEMPLATE
# ------------------------------------------------------------

print("\nLoading MNI template...")

mni_img = nib.load(mni_path)
mni = mni_img.get_fdata()

print("MNI shape:", mni.shape)
print("MNI voxel size:", mni_img.header.get_zooms()[:3])


# ------------------------------------------------------------
# GEOMETRY CHECK
# ------------------------------------------------------------

print("\n" + "-" * 70)
print("GEOMETRY CHECK")
print("-" * 70)

shape_match = mri.shape == mni.shape

voxel_match = np.allclose(
    mri_img.header.get_zooms()[:3],
    mni_img.header.get_zooms()[:3],
    atol=1e-5
)

affine_match = np.allclose(
    mri_img.affine,
    mni_img.affine,
    atol=1e-3
)

print(
    "Shape match     :",
    "PASS" if shape_match else "FAIL"
)

print(
    "Voxel size match:",
    "PASS" if voxel_match else "FAIL"
)

print(
    "Affine match    :",
    "PASS" if affine_match else "FAIL"
)


# ------------------------------------------------------------
# CHECK DATA
# ------------------------------------------------------------

print("\n" + "-" * 70)
print("IMAGE DATA CHECK")
print("-" * 70)

print("MRI NaN:", np.isnan(mri).sum())
print("MRI Inf:", np.isinf(mri).sum())

print("MNI NaN:", np.isnan(mni).sum())
print("MNI Inf:", np.isinf(mni).sum())

if not np.isfinite(mri).all():
    raise ValueError("Registered MRI contains NaN or Inf values.")

if not np.isfinite(mni).all():
    raise ValueError("MNI template contains NaN or Inf values.")


# ------------------------------------------------------------
# DISPLAY NORMALIZATION
# ------------------------------------------------------------

def normalize_for_display(image):

    values = image[np.isfinite(image)]

    values = values[values > 0]

    if len(values) == 0:
        return image

    p1 = np.percentile(values, 1)
    p99 = np.percentile(values, 99)

    if p99 <= p1:
        return image

    image = np.clip(
        image,
        p1,
        p99
    )

    return (image - p1) / (p99 - p1)


mri_norm = normalize_for_display(mri)
mni_norm = normalize_for_display(mni)


# ------------------------------------------------------------
# MIDDLE SLICES
# ------------------------------------------------------------

x = mri.shape[0] // 2
y = mri.shape[1] // 2
z = mri.shape[2] // 2

mx = mni.shape[0] // 2
my = mni.shape[1] // 2
mz = mni.shape[2] // 2


print("\nSelected MRI slices:")
print("Sagittal X:", x)
print("Coronal  Y:", y)
print("Axial    Z:", z)

print("\nSelected MNI slices:")
print("Sagittal X:", mx)
print("Coronal  Y:", my)
print("Axial    Z:", mz)


# ------------------------------------------------------------
# CREATE FIGURE
# ------------------------------------------------------------

print("\n" + "-" * 70)
print("CREATING VISUAL QC")
print("-" * 70)

fig, axes = plt.subplots(
    2,
    3,
    figsize=(15, 9)
)


# ============================================================
# ROW 1 — REGISTERED MRI
# ============================================================

axes[0, 0].imshow(
    np.rot90(mri_norm[x, :, :]),
    cmap="gray",
    vmin=0,
    vmax=1
)

axes[0, 0].set_title(
    f"A00028408 MRI - Sagittal\nX = {x}"
)

axes[0, 0].axis("off")


axes[0, 1].imshow(
    np.rot90(mri_norm[:, y, :]),
    cmap="gray",
    vmin=0,
    vmax=1
)

axes[0, 1].set_title(
    f"A00028408 MRI - Coronal\nY = {y}"
)

axes[0, 1].axis("off")


axes[0, 2].imshow(
    np.rot90(mri_norm[:, :, z]),
    cmap="gray",
    vmin=0,
    vmax=1
)

axes[0, 2].set_title(
    f"A00028408 MRI - Axial\nZ = {z}"
)

axes[0, 2].axis("off")


# ============================================================
# ROW 2 — MNI TEMPLATE
# ============================================================

axes[1, 0].imshow(
    np.rot90(mni_norm[mx, :, :]),
    cmap="gray",
    vmin=0,
    vmax=1
)

axes[1, 0].set_title(
    f"MNI152 Template - Sagittal\nX = {mx}"
)

axes[1, 0].axis("off")


axes[1, 1].imshow(
    np.rot90(mni_norm[:, my, :]),
    cmap="gray",
    vmin=0,
    vmax=1
)

axes[1, 1].set_title(
    f"MNI152 Template - Coronal\nY = {my}"
)

axes[1, 1].axis("off")


axes[1, 2].imshow(
    np.rot90(mni_norm[:, :, mz]),
    cmap="gray",
    vmin=0,
    vmax=1
)

axes[1, 2].set_title(
    f"MNI152 Template - Axial\nZ = {mz}"
)

axes[1, 2].axis("off")


# ------------------------------------------------------------
# TITLE
# ------------------------------------------------------------

plt.suptitle(
    "A00028408 MRI Registered to MNI152 Space",
    fontsize=16
)

plt.tight_layout()


# ------------------------------------------------------------
# SAVE
# ------------------------------------------------------------

plt.savefig(
    output_path,
    dpi=150,
    bbox_inches="tight"
)

plt.close()


# ------------------------------------------------------------
# FINAL OUTPUT
# ------------------------------------------------------------

print("\nQuality-check image saved to:")
print(output_path)

print("\n" + "=" * 70)
print("A00028408 MNI VISUALIZATION COMPLETED")
print("=" * 70)

print("\nMANUAL CHECK REQUIRED:")
print("1. MRI brain should be centered reasonably in MNI space.")
print("2. Overall brain shape should resemble the MNI template.")
print("3. No major left/right orientation problem.")
print("4. No severe superior/inferior displacement.")
print("5. No severe truncation.")
print("6. No major registration distortion.")

if shape_match and voxel_match and affine_match:
    print("\nSTATUS: SUCCESS")
else:
    print("\nSTATUS: WARNING")
    print("Geometry mismatch detected. Review before proceeding.")

print("\nNEXT STEP:")
print(
    "Review the generated image and then inspect the MNI overlay QC."
)