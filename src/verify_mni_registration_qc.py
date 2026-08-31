from pathlib import Path
import SimpleITK as sitk
import numpy as np
import matplotlib.pyplot as plt


# ============================================================
# COBRE MPRAGE 5-ECHO MNI REGISTRATION VISUAL QC
# ============================================================

REGISTERED_DIR = Path(
    "processed_data/smri/mprage_5e_registered"
)

MNI_FILE = Path(
    "processed_data/smri/mni/mni152_template_2mm.nii.gz"
)

QC_DIR = Path(
    "processed_data/smri/mprage_5e_qc"
)

QC_DIR.mkdir(parents=True, exist_ok=True)


print("=" * 70)
print("COBRE MPRAGE 5-ECHO MNI REGISTRATION VISUAL QC")
print("=" * 70)


# ------------------------------------------------------------
# CHECK MNI TEMPLATE
# ------------------------------------------------------------

if not MNI_FILE.exists():
    raise FileNotFoundError(
        f"MNI template not found:\n{MNI_FILE}"
    )


# ------------------------------------------------------------
# FIND REGISTERED FILES
# ------------------------------------------------------------

registered_files = sorted(
    REGISTERED_DIR.glob(
        "A*_echo*_registered.nii.gz"
    )
)

print()
print("Registered files found:", len(registered_files))
print("Expected files        :", 75)


if len(registered_files) != 75:
    raise RuntimeError(
        f"Expected 75 registered echo files, "
        f"but found {len(registered_files)}."
    )


# ------------------------------------------------------------
# LOAD MNI TEMPLATE
# ------------------------------------------------------------

print()
print("Loading MNI152 template...")

mni = sitk.ReadImage(
    str(MNI_FILE),
    sitk.sitkFloat32
)

mni_array = sitk.GetArrayFromImage(mni)

print("MNI size    :", mni.GetSize())
print("MNI spacing :", mni.GetSpacing())


# ------------------------------------------------------------
# SELECT REPRESENTATIVE SUBJECTS
# ------------------------------------------------------------

subjects = sorted(
    {
        f.name.split("_echo")[0]
        for f in registered_files
    }
)

print()
print("Subjects found:", len(subjects))

# Select representative subjects:
# first, middle, and last

if len(subjects) >= 3:
    selected_subjects = [
        subjects[0],
        subjects[len(subjects) // 2],
        subjects[-1]
    ]
else:
    selected_subjects = subjects


print("Subjects selected for visual QC:")
for subject in selected_subjects:
    print(" ", subject)


# ------------------------------------------------------------
# SLICE SELECTION
# ------------------------------------------------------------

# SimpleITK array order:
# [z, y, x]

z_center = mni_array.shape[0] // 2
y_center = mni_array.shape[1] // 2
x_center = mni_array.shape[2] // 2

print()
print("MNI center slices:")
print("  Axial     :", z_center)
print("  Coronal   :", y_center)
print("  Sagittal  :", x_center)


# ------------------------------------------------------------
# PROCESS EACH SELECTED SUBJECT
# ------------------------------------------------------------

for subject in selected_subjects:

    print()
    print("-" * 70)
    print(f"VISUAL QC: {subject}")
    print("-" * 70)


    echo1_file = (
        REGISTERED_DIR
        / f"{subject}_echo1_registered.nii.gz"
    )

    if not echo1_file.exists():
        print("Echo 1 not found. Skipping.")
        continue


    # --------------------------------------------------------
    # LOAD REGISTERED ECHO 1
    # --------------------------------------------------------

    registered = sitk.ReadImage(
        str(echo1_file),
        sitk.sitkFloat32
    )

    registered_array = sitk.GetArrayFromImage(
        registered
    )


    print("Registered image:")
    print("  Size    :", registered.GetSize())
    print("  Spacing :", registered.GetSpacing())


    # --------------------------------------------------------
    # CHECK GEOMETRY
    # --------------------------------------------------------

    size_match = (
        registered.GetSize()
        == mni.GetSize()
    )

    spacing_match = np.allclose(
        registered.GetSpacing(),
        mni.GetSpacing(),
        atol=1e-5
    )

    finite_check = np.isfinite(
        registered_array
    ).all()

    nonzero_check = (
        np.count_nonzero(registered_array) > 0
    )


    print()
    print("Geometry checks:")
    print(
        "  Size match    :",
        "PASS" if size_match else "FAIL"
    )

    print(
        "  Spacing match :",
        "PASS" if spacing_match else "FAIL"
    )

    print(
        "  Finite values :",
        "PASS" if finite_check else "FAIL"
    )

    print(
        "  Non-zero data :",
        "PASS" if nonzero_check else "FAIL"
    )


    # --------------------------------------------------------
    # NORMALIZE INTENSITIES FOR DISPLAY
    # --------------------------------------------------------

    def normalize_for_display(array):

        values = array[array > 0]

        if values.size == 0:
            return np.zeros_like(array)

        low = np.percentile(values, 1)
        high = np.percentile(values, 99)

        if high <= low:
            return np.zeros_like(array)

        normalized = (
            np.clip(array, low, high) - low
        ) / (high - low)

        return normalized


    mni_display = normalize_for_display(
        mni_array
    )

    registered_display = normalize_for_display(
        registered_array
    )


    # --------------------------------------------------------
    # CREATE VISUAL QC FIGURE
    # --------------------------------------------------------

    fig, axes = plt.subplots(
        3,
        3,
        figsize=(12, 12)
    )


    # --------------------------------------------------------
    # AXIAL
    # --------------------------------------------------------

    axes[0, 0].imshow(
        mni_display[z_center],
        cmap="gray",
        origin="lower"
    )

    axes[0, 0].set_title(
        "MNI - Axial"
    )

    axes[0, 0].axis("off")


    axes[0, 1].imshow(
        registered_display[z_center],
        cmap="gray",
        origin="lower"
    )

    axes[0, 1].set_title(
        f"{subject} - Axial"
    )

    axes[0, 1].axis("off")


    axes[0, 2].imshow(
        mni_display[z_center],
        cmap="gray",
        origin="lower"
    )

    axes[0, 2].imshow(
        registered_display[z_center],
        cmap="hot",
        alpha=0.35,
        origin="lower"
    )

    axes[0, 2].set_title(
        "Axial Overlay"
    )

    axes[0, 2].axis("off")


    # --------------------------------------------------------
    # CORONAL
    # --------------------------------------------------------

    axes[1, 0].imshow(
        np.rot90(mni_display[:, y_center, :]),
        cmap="gray"
    )

    axes[1, 0].set_title(
        "MNI - Coronal"
    )

    axes[1, 0].axis("off")


    axes[1, 1].imshow(
        np.rot90(
            registered_display[:, y_center, :]
        ),
        cmap="gray"
    )

    axes[1, 1].set_title(
        f"{subject} - Coronal"
    )

    axes[1, 1].axis("off")


    axes[1, 2].imshow(
        np.rot90(
            mni_display[:, y_center, :]
        ),
        cmap="gray"
    )

    axes[1, 2].imshow(
        np.rot90(
            registered_display[:, y_center, :]
        ),
        cmap="hot",
        alpha=0.35
    )

    axes[1, 2].set_title(
        "Coronal Overlay"
    )

    axes[1, 2].axis("off")


    # --------------------------------------------------------
    # SAGITTAL
    # --------------------------------------------------------

    axes[2, 0].imshow(
        np.rot90(mni_display[:, :, x_center]),
        cmap="gray"
    )

    axes[2, 0].set_title(
        "MNI - Sagittal"
    )

    axes[2, 0].axis("off")


    axes[2, 1].imshow(
        np.rot90(
            registered_display[:, :, x_center]
        ),
        cmap="gray"
    )

    axes[2, 1].set_title(
        f"{subject} - Sagittal"
    )

    axes[2, 1].axis("off")


    axes[2, 2].imshow(
        np.rot90(
            mni_display[:, :, x_center]
        ),
        cmap="gray"
    )

    axes[2, 2].imshow(
        np.rot90(
            registered_display[:, :, x_center]
        ),
        cmap="hot",
        alpha=0.35
    )

    axes[2, 2].set_title(
        "Sagittal Overlay"
    )

    axes[2, 2].axis("off")


    # --------------------------------------------------------
    # SAVE FIGURE
    # --------------------------------------------------------

    output_file = (
        QC_DIR
        / f"{subject}_mni_registration_qc.png"
    )

    plt.suptitle(
        f"COBRE {subject} - MNI152 Registration QC",
        fontsize=16
    )

    plt.tight_layout()

    plt.savefig(
        output_file,
        dpi=150,
        bbox_inches="tight"
    )

    plt.close()


    print()
    print("QC image saved:")
    print(output_file)


# ------------------------------------------------------------
# FINAL SUMMARY
# ------------------------------------------------------------

print()
print("=" * 70)
print("VISUAL MNI REGISTRATION QC PREPARATION COMPLETE")
print("=" * 70)

print("Registered files checked :", len(registered_files))
print("Subjects available       :", len(subjects))
print("Subjects visually sampled:", len(selected_subjects))

print()
print("QC output folder:")
print(QC_DIR)

print()
print("Open the generated PNG files and inspect the")
print("Axial, Coronal, and Sagittal overlay panels.")

print("=" * 70)