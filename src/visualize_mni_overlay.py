# import os
# import nibabel as nib
# import numpy as np
# import matplotlib.pyplot as plt


# print("=" * 70)
# print("COBRE MNI REGISTRATION OVERLAY QUALITY CHECK")
# print("=" * 70)


# mri_path = r"processed_data\smri\mni\subject_001_mni.nii.gz"
# mni_path = r"processed_data\smri\mni\mni152_template_2mm.nii.gz"

# output_path = r"processed_data\smri\qc\mni_overlay_quality_check.png"


# os.makedirs(os.path.dirname(output_path), exist_ok=True)


# print("\nLoading registered MRI...")
# mri = nib.load(mri_path).get_fdata()

# print("Loading MNI template...")
# mni = nib.load(mni_path).get_fdata()


# print("MRI shape:", mri.shape)
# print("MNI shape:", mni.shape)


# # ------------------------------------------------
# # Normalize intensities separately for visualization
# # ------------------------------------------------

# def normalize_image(img):
#     nonzero = img[img > 0]

#     if len(nonzero) == 0:
#         return img

#     p1 = np.percentile(nonzero, 1)
#     p99 = np.percentile(nonzero, 99)

#     img = np.clip(img, p1, p99)

#     return (img - p1) / (p99 - p1)


# mri_norm = normalize_image(mri)
# mni_norm = normalize_image(mni)


# # ------------------------------------------------
# # Middle slices
# # ------------------------------------------------

# x = mri.shape[0] // 2
# y = mri.shape[1] // 2
# z = mri.shape[2] // 2


# fig, axes = plt.subplots(
#     1,
#     3,
#     figsize=(15, 5)
# )


# # ------------------------------------------------
# # Sagittal overlay
# # ------------------------------------------------

# axes[0].imshow(
#     np.rot90(mni_norm[x, :, :]),
#     cmap="gray"
# )

# axes[0].imshow(
#     np.rot90(mri_norm[x, :, :]),
#     cmap="Reds",
#     alpha=0.45
# )

# axes[0].set_title("Sagittal Overlay")
# axes[0].axis("off")


# # ------------------------------------------------
# # Coronal overlay
# # ------------------------------------------------

# axes[1].imshow(
#     np.rot90(mni_norm[:, y, :]),
#     cmap="gray"
# )

# axes[1].imshow(
#     np.rot90(mri_norm[:, y, :]),
#     cmap="Reds",
#     alpha=0.45
# )

# axes[1].set_title("Coronal Overlay")
# axes[1].axis("off")


# # ------------------------------------------------
# # Axial overlay
# # ------------------------------------------------

# axes[2].imshow(
#     np.rot90(mni_norm[:, :, z]),
#     cmap="gray"
# )

# axes[2].imshow(
#     np.rot90(mri_norm[:, :, z]),
#     cmap="Reds",
#     alpha=0.45
# )

# axes[2].set_title("Axial Overlay")
# axes[2].axis("off")


# plt.suptitle(
#     "COBRE MRI vs MNI152 Template Overlay",
#     fontsize=15
# )

# plt.tight_layout()


# plt.savefig(
#     output_path,
#     dpi=150,
#     bbox_inches="tight"
# )

# plt.close()


# print("\nOverlay QC saved to:")
# print(output_path)


# print("\n" + "=" * 70)
# print("MNI OVERLAY QC COMPLETED")
# print("=" * 70)

import os
import nibabel as nib
import numpy as np
import matplotlib.pyplot as plt


# ============================================================
# COBRE A00028408 MNI REGISTRATION OVERLAY QUALITY CHECK
# ============================================================

print("=" * 70)
print("COBRE A00028408 MNI REGISTRATION OVERLAY QUALITY CHECK")
print("=" * 70)


# ------------------------------------------------------------
# FILE PATHS
# ------------------------------------------------------------

mri_path = r"processed_data\smri\registered\A00028408_mni.nii.gz"

mni_path = r"processed_data\smri\mni\mni152_template_2mm.nii.gz"

output_path = (
    r"processed_data\smri\qc\mni_overlay"
    r"\A00028408_mni_overlay_quality_check.png"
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

if not shape_match:
    raise ValueError(
        "MRI and MNI images do not have matching dimensions."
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
    raise ValueError(
        "Registered MRI contains NaN or Inf values."
    )

if not np.isfinite(mni).all():
    raise ValueError(
        "MNI template contains NaN or Inf values."
    )


# ------------------------------------------------------------
# NORMALIZATION FOR VISUALIZATION
# ------------------------------------------------------------

def normalize_image(image):

    values = image[np.isfinite(image)]

    values = values[values > 0]

    if len(values) == 0:
        return np.zeros_like(image)

    p1 = np.percentile(values, 1)
    p99 = np.percentile(values, 99)

    if p99 <= p1:
        return np.zeros_like(image)

    clipped = np.clip(
        image,
        p1,
        p99
    )

    normalized = (
        clipped - p1
    ) / (
        p99 - p1
    )

    normalized[image <= 0] = 0

    return normalized


mri_norm = normalize_image(mri)
mni_norm = normalize_image(mni)


# ------------------------------------------------------------
# SELECT MIDDLE SLICES
# ------------------------------------------------------------

x = mri.shape[0] // 2
y = mri.shape[1] // 2
z = mri.shape[2] // 2

print("\nSelected slices:")
print("Sagittal X:", x)
print("Coronal  Y:", y)
print("Axial    Z:", z)


# ------------------------------------------------------------
# CREATE OVERLAY FIGURE
# ------------------------------------------------------------

print("\n" + "-" * 70)
print("CREATING MNI OVERLAY QC")
print("-" * 70)

fig, axes = plt.subplots(
    1,
    3,
    figsize=(15, 5)
)


# ============================================================
# SAGITTAL
# ============================================================

axes[0].imshow(
    np.rot90(mni_norm[x, :, :]),
    cmap="gray",
    vmin=0,
    vmax=1
)

axes[0].imshow(
    np.rot90(mri_norm[x, :, :]),
    cmap="Reds",
    alpha=0.45,
    vmin=0,
    vmax=1
)

axes[0].set_title(
    f"Sagittal Overlay\nX = {x}"
)

axes[0].axis("off")


# ============================================================
# CORONAL
# ============================================================

axes[1].imshow(
    np.rot90(mni_norm[:, y, :]),
    cmap="gray",
    vmin=0,
    vmax=1
)

axes[1].imshow(
    np.rot90(mri_norm[:, y, :]),
    cmap="Reds",
    alpha=0.45,
    vmin=0,
    vmax=1
)

axes[1].set_title(
    f"Coronal Overlay\nY = {y}"
)

axes[1].axis("off")


# ============================================================
# AXIAL
# ============================================================

axes[2].imshow(
    np.rot90(mni_norm[:, :, z]),
    cmap="gray",
    vmin=0,
    vmax=1
)

axes[2].imshow(
    np.rot90(mri_norm[:, :, z]),
    cmap="Reds",
    alpha=0.45,
    vmin=0,
    vmax=1
)

axes[2].set_title(
    f"Axial Overlay\nZ = {z}"
)

axes[2].axis("off")


# ------------------------------------------------------------
# TITLE
# ------------------------------------------------------------

plt.suptitle(
    "A00028408 MRI vs MNI152 Template Overlay",
    fontsize=15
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

print("\nOverlay QC saved to:")
print(output_path)

print("\n" + "=" * 70)
print("A00028408 MNI OVERLAY QC COMPLETED")
print("=" * 70)

print("\nMANUAL CHECK REQUIRED:")
print("1. MRI brain boundary should approximately follow the MNI brain.")
print("2. Left and right hemispheres should overlap reasonably.")
print("3. Anterior/posterior position should be reasonable.")
print("4. Superior/inferior position should be reasonable.")
print("5. No major displacement should be visible.")
print("6. No severe stretching or compression should be visible.")
print("7. Major anatomical structures should approximately overlap.")

if shape_match and voxel_match and affine_match:
    print("\nSTATUS: SUCCESS")
else:
    print("\nSTATUS: WARNING")

print("\nNEXT STEP:")
print(
    "Review this overlay carefully before proceeding to AAL atlas "
    "alignment and ROI extraction."
)