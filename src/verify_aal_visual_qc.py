from pathlib import Path

import nibabel as nib
import numpy as np
import matplotlib.pyplot as plt


# ============================================================
# COBRE AAL ATLAS VISUAL QC
# ============================================================

MNI_TEMPLATE = Path(
    r"processed_data\smri\mni\mni152_template_2mm.nii.gz"
)

AAL_ATLAS = Path(
    r"processed_data\smri\atlas\aal_mni\AAL_MNI152_2mm.nii.gz"
)

REGISTERED_DIR = Path(
    r"processed_data\smri\mprage_5e_registered"
)

QC_DIR = Path(
    r"processed_data\smri\aal_visual_qc"
)

QC_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================
# HEADER
# ============================================================

print("=" * 70)
print("COBRE AAL MNI152 2mm VISUAL QC")
print("=" * 70)


# ============================================================
# CHECK INPUT FILES
# ============================================================

print("\n" + "-" * 70)
print("CHECKING INPUT FILES")
print("-" * 70)

if not MNI_TEMPLATE.exists():
    raise FileNotFoundError(
        f"MNI template not found:\n{MNI_TEMPLATE}"
    )

if not AAL_ATLAS.exists():
    raise FileNotFoundError(
        f"AAL atlas not found:\n{AAL_ATLAS}"
    )

print("MNI template : FOUND")
print(MNI_TEMPLATE)

print("\nAAL atlas    : FOUND")
print(AAL_ATLAS)


# ============================================================
# FIND REGISTERED SUBJECTS
# ============================================================

registered_files = sorted(
    REGISTERED_DIR.glob(
        "*_echo1_registered.nii.gz"
    )
)

print("\nRegistered Echo-1 files:", len(registered_files))

if len(registered_files) == 0:
    raise FileNotFoundError(
        "No registered Echo-1 files found."
    )


# ============================================================
# SELECT REPRESENTATIVE SUBJECTS
# ============================================================

# Use first, middle and last subjects for visual QC.
if len(registered_files) <= 3:

    selected_files = registered_files

else:

    indices = [
        0,
        len(registered_files) // 2,
        len(registered_files) - 1
    ]

    selected_files = [
        registered_files[i]
        for i in indices
    ]


print("\nSubjects selected for visual QC:")

for path in selected_files:
    subject = path.name.replace(
        "_echo1_registered.nii.gz",
        ""
    )
    print(" ", subject)


# ============================================================
# LOAD MNI
# ============================================================

print("\n" + "-" * 70)
print("LOADING MNI TEMPLATE")
print("-" * 70)

mni_img = nib.load(MNI_TEMPLATE)
mni = mni_img.get_fdata()

print("MNI shape :", mni.shape)
print(
    "MNI voxel :",
    mni_img.header.get_zooms()[:3]
)


# ============================================================
# LOAD AAL
# ============================================================

print("\n" + "-" * 70)
print("LOADING AAL ATLAS")
print("-" * 70)

aal_img = nib.load(AAL_ATLAS)
aal = aal_img.get_fdata()

aal = np.rint(aal).astype(np.int32)

print("AAL shape :", aal.shape)
print(
    "AAL voxel :",
    aal_img.header.get_zooms()[:3]
)

positive_labels = np.unique(aal[aal > 0])

print(
    "Positive labels :",
    len(positive_labels)
)


# ============================================================
# VERIFY MNI / AAL GEOMETRY
# ============================================================

print("\n" + "-" * 70)
print("VERIFYING MNI / AAL GEOMETRY")
print("-" * 70)

if mni.shape != aal.shape:
    raise RuntimeError(
        "MNI and AAL shapes do not match."
    )

if not np.allclose(
    mni_img.affine,
    aal_img.affine,
    atol=1e-4
):
    raise RuntimeError(
        "MNI and AAL affine matrices do not match."
    )

print("Shape match  : PASS")
print("Affine match : PASS")


# ============================================================
# CALCULATE MNI CENTER
# ============================================================

center_x = mni.shape[0] // 2
center_y = mni.shape[1] // 2
center_z = mni.shape[2] // 2

print("\nMNI center slices:")
print("  Sagittal :", center_x)
print("  Coronal  :", center_y)
print("  Axial    :", center_z)


# ============================================================
# VISUAL QC FUNCTION
# ============================================================

def create_qc(subject, registered_path):

    print("\n" + "=" * 70)
    print(f"VISUAL QC: {subject}")
    print("=" * 70)

    print("\nRegistered MRI:")
    print(registered_path)

    # --------------------------------------------------------
    # Load registered MRI
    # --------------------------------------------------------

    mri_img = nib.load(registered_path)
    mri = mri_img.get_fdata()

    print("\nMRI shape :", mri.shape)
    print(
        "MRI voxel :",
        mri_img.header.get_zooms()[:3]
    )

    # --------------------------------------------------------
    # Geometry
    # --------------------------------------------------------

    if mri.shape != mni.shape:

        raise RuntimeError(
            f"{subject}: MRI shape does not match MNI."
        )

    if not np.allclose(
        mri_img.affine,
        mni_img.affine,
        atol=1e-4
    ):

        raise RuntimeError(
            f"{subject}: MRI affine does not match MNI."
        )

    print("\nGeometry:")
    print("  Shape  : PASS")
    print("  Affine : PASS")

    # --------------------------------------------------------
    # Extract slices
    # --------------------------------------------------------

    axial_mri = np.rot90(
        mri[:, :, center_z]
    )

    coronal_mri = np.rot90(
        mri[:, center_y, :]
    )

    sagittal_mri = np.rot90(
        mri[center_x, :, :]
    )

    # AAL boundaries/labels
    axial_aal = np.rot90(
        aal[:, :, center_z]
    )

    coronal_aal = np.rot90(
        aal[:, center_y, :]
    )

    sagittal_aal = np.rot90(
        aal[center_x, :, :]
    )

    # --------------------------------------------------------
    # Create figure
    # --------------------------------------------------------

    fig, axes = plt.subplots(
        1,
        3,
        figsize=(18, 6)
    )

    # --------------------------------------------------------
    # Axial
    # --------------------------------------------------------

    axes[0].imshow(
        axial_mri,
        cmap="gray",
        origin="lower"
    )

    axes[0].imshow(
        np.ma.masked_where(
            axial_aal == 0,
            axial_aal
        ),
        cmap="nipy_spectral",
        alpha=0.35,
        origin="lower"
    )

    axes[0].set_title(
        f"Axial\nz = {center_z}"
    )

    axes[0].axis("off")

    # --------------------------------------------------------
    # Coronal
    # --------------------------------------------------------

    axes[1].imshow(
        coronal_mri,
        cmap="gray",
        origin="lower"
    )

    axes[1].imshow(
        np.ma.masked_where(
            coronal_aal == 0,
            coronal_aal
        ),
        cmap="nipy_spectral",
        alpha=0.35,
        origin="lower"
    )

    axes[1].set_title(
        f"Coronal\ny = {center_y}"
    )

    axes[1].axis("off")

    # --------------------------------------------------------
    # Sagittal
    # --------------------------------------------------------

    axes[2].imshow(
        sagittal_mri,
        cmap="gray",
        origin="lower"
    )

    axes[2].imshow(
        np.ma.masked_where(
            sagittal_aal == 0,
            sagittal_aal
        ),
        cmap="nipy_spectral",
        alpha=0.35,
        origin="lower"
    )

    axes[2].set_title(
        f"Sagittal\nx = {center_x}"
    )

    axes[2].axis("off")

    # --------------------------------------------------------
    # Figure title
    # --------------------------------------------------------

    fig.suptitle(
        f"{subject} — Registered MRI + AAL Atlas",
        fontsize=16
    )

    plt.tight_layout()

    # --------------------------------------------------------
    # Save
    # --------------------------------------------------------

    output_path = (
        QC_DIR /
        f"{subject}_aal_visual_qc.png"
    )

    fig.savefig(
        output_path,
        dpi=150,
        bbox_inches="tight"
    )

    plt.close(fig)

    print("\nQC image saved:")
    print(output_path)

    return output_path


# ============================================================
# RUN VISUAL QC
# ============================================================

qc_outputs = []

for registered_path in selected_files:

    subject = registered_path.name.replace(
        "_echo1_registered.nii.gz",
        ""
    )

    output = create_qc(
        subject,
        registered_path
    )

    qc_outputs.append(output)


# ============================================================
# FINAL SUMMARY
# ============================================================

print("\n" + "=" * 70)
print("AAL VISUAL QC PREPARATION COMPLETE")
print("=" * 70)

print(
    "Subjects visually sampled:",
    len(selected_files)
)

print(
    "QC images generated:",
    len(qc_outputs)
)

print("\nQC output folder:")
print(QC_DIR)

print("\nGenerated files:")

for path in qc_outputs:
    print(" ", path)

print("\n" + "=" * 70)
print("STATUS: AAL VISUAL QC IMAGES GENERATED")
print("=" * 70)

print(
    "\nOpen the generated PNG files and inspect:"
)

print("  1. Axial view")
print("  2. Coronal view")
print("  3. Sagittal view")

print(
    "\nCheck whether the AAL overlay is located "
    "inside the anatomical brain regions."
)

print(
    "\nDo not start ROI feature extraction until "
    "the visual QC looks acceptable."
)

print("=" * 70)