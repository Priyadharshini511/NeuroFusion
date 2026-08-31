import os
import glob
import SimpleITK as sitk
import numpy as np
import matplotlib.pyplot as plt


# ================================================================
# COBRE BATCH MNI REGISTRATION QC
# ================================================================

REGISTERED_DIR = r"processed_data\smri\registered"
MNI_PATH = r"processed_data\smri\mni\mni152_template_2mm.nii.gz"
QC_DIR = r"processed_data\smri\qc_registration_batch"

os.makedirs(QC_DIR, exist_ok=True)

print("=" * 70)
print("COBRE BATCH MNI REGISTRATION QC")
print("=" * 70)


# ------------------------------------------------
# Load MNI template
# ------------------------------------------------

mni = sitk.ReadImage(MNI_PATH, sitk.sitkFloat32)
mni_arr = sitk.GetArrayFromImage(mni)

print("MNI size:", mni.GetSize())
print("MNI spacing:", mni.GetSpacing())


# ------------------------------------------------
# Find registered subjects
# ------------------------------------------------

files = sorted(
    glob.glob(os.path.join(
        REGISTERED_DIR,
        "A*_mni.nii.gz"
    ))
)

print("Registered subjects:", len(files))


if len(files) == 0:
    raise RuntimeError("No registered MNI images found.")


# ------------------------------------------------
# Generate QC for each subject
# ------------------------------------------------

successful = 0
failed = []

for registered_path in files:

    filename = os.path.basename(registered_path)
    subject = filename.replace("_mni.nii.gz", "")

    print("-" * 70)
    print("Subject:", subject)

    try:

        registered = sitk.ReadImage(
            registered_path,
            sitk.sitkFloat32
        )

        # ----------------------------------------
        # Geometry check
        # ----------------------------------------

        if (
            registered.GetSize() != mni.GetSize()
            or registered.GetSpacing() != mni.GetSpacing()
        ):
            print("WARNING: Geometry mismatch")
            failed.append((subject, "geometry mismatch"))
            continue

        registered_arr = sitk.GetArrayFromImage(registered)

        # ----------------------------------------
        # Find useful slices
        # ----------------------------------------

        z = registered_arr.shape[0]
        y = registered_arr.shape[1]
        x = registered_arr.shape[2]

        axial = z // 2
        coronal = y // 2
        sagittal = x // 2

        # ----------------------------------------
        # Create figure
        # ----------------------------------------

        fig, axes = plt.subplots(
            3,
            3,
            figsize=(12, 12)
        )

        # ==============================
        # Axial
        # ==============================

        axes[0, 0].imshow(
            mni_arr[axial, :, :],
            cmap="gray",
            origin="lower"
        )
        axes[0, 0].set_title("MNI - Axial")

        axes[0, 1].imshow(
            registered_arr[axial, :, :],
            cmap="gray",
            origin="lower"
        )
        axes[0, 1].set_title("Registered - Axial")

        axes[0, 2].imshow(
            mni_arr[axial, :, :],
            cmap="gray",
            origin="lower"
        )
        axes[0, 2].imshow(
            registered_arr[axial, :, :],
            cmap="jet",
            alpha=0.35,
            origin="lower"
        )
        axes[0, 2].set_title("Overlay - Axial")

        # ==============================
        # Coronal
        # ==============================

        axes[1, 0].imshow(
            mni_arr[:, coronal, :],
            cmap="gray",
            origin="lower"
        )
        axes[1, 0].set_title("MNI - Coronal")

        axes[1, 1].imshow(
            registered_arr[:, coronal, :],
            cmap="gray",
            origin="lower"
        )
        axes[1, 1].set_title("Registered - Coronal")

        axes[1, 2].imshow(
            mni_arr[:, coronal, :],
            cmap="gray",
            origin="lower"
        )
        axes[1, 2].imshow(
            registered_arr[:, coronal, :],
            cmap="jet",
            alpha=0.35,
            origin="lower"
        )
        axes[1, 2].set_title("Overlay - Coronal")

        # ==============================
        # Sagittal
        # ==============================

        axes[2, 0].imshow(
            mni_arr[:, :, sagittal],
            cmap="gray",
            origin="lower"
        )
        axes[2, 0].set_title("MNI - Sagittal")

        axes[2, 1].imshow(
            registered_arr[:, :, sagittal],
            cmap="gray",
            origin="lower"
        )
        axes[2, 1].set_title("Registered - Sagittal")

        axes[2, 2].imshow(
            mni_arr[:, :, sagittal],
            cmap="gray",
            origin="lower"
        )
        axes[2, 2].imshow(
            registered_arr[:, :, sagittal],
            cmap="jet",
            alpha=0.35,
            origin="lower"
        )
        axes[2, 2].set_title("Overlay - Sagittal")

        # ----------------------------------------
        # Clean axes
        # ----------------------------------------

        for ax in axes.ravel():
            ax.axis("off")

        plt.suptitle(
            f"{subject} - MNI Registration QC",
            fontsize=16
        )

        plt.tight_layout()

        output_path = os.path.join(
            QC_DIR,
            f"{subject}_registration_qc.png"
        )

        plt.savefig(
            output_path,
            dpi=150,
            bbox_inches="tight"
        )

        plt.close()

        print("QC saved:", output_path)

        successful += 1

    except Exception as e:

        print("FAILED:", e)
        failed.append((subject, str(e)))


# ------------------------------------------------
# Summary
# ------------------------------------------------

print()
print("=" * 70)
print("REGISTRATION QC SUMMARY")
print("=" * 70)

print("Total registered:", len(files))
print("QC successful   :", successful)
print("QC failed       :", len(failed))

if failed:
    print()
    print("Problems:")
    for item in failed:
        print(item)

print("=" * 70)
print("BATCH REGISTRATION QC COMPLETED")
print("=" * 70)