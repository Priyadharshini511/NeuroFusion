import os
import glob
import numpy as np
import nibabel as nib

# ============================================================
# COBRE MPRAGE NIFTI VERIFICATION
# ============================================================

NIFTI_DIR = r"processed_data\smri\dicom_nifti"

print("=" * 70)
print("COBRE MPRAGE NIFTI VERIFICATION")
print("=" * 70)

# ------------------------------------------------------------
# Find converted NIfTI files
# ------------------------------------------------------------

nifti_files = sorted(
    glob.glob(
        os.path.join(
            NIFTI_DIR,
            "A*_mprage.nii.gz"
        )
    )
)

print("\nNIfTI files found:", len(nifti_files))

if len(nifti_files) == 0:
    raise FileNotFoundError(
        "No converted MPRAGE NIfTI files found."
    )

# ------------------------------------------------------------
# Counters
# ------------------------------------------------------------

successful = 0
failed = 0

# ------------------------------------------------------------
# Expected basic geometry
# ------------------------------------------------------------

EXPECTED_SHAPE = (256, 256, 192)
EXPECTED_SPACING = (1.0, 1.0, 1.0)

# ============================================================
# VERIFY EACH SUBJECT
# ============================================================

for nifti_path in nifti_files:

    subject_id = os.path.basename(
        nifti_path
    ).replace(
        "_mprage.nii.gz",
        ""
    )

    print("\n" + "-" * 70)
    print("Subject:", subject_id)
    print("-" * 70)

    try:

        # ----------------------------------------------------
        # Load NIfTI
        # ----------------------------------------------------

        img = nib.load(nifti_path)

        data = img.get_fdata()

        print("Shape   :", img.shape)
        print(
            "Spacing :",
            img.header.get_zooms()[:3]
        )

        print("Affine:")
        print(img.affine)

        # ----------------------------------------------------
        # Shape check
        # ----------------------------------------------------

        shape_ok = img.shape == EXPECTED_SHAPE

        print(
            "Shape check    :",
            "PASS" if shape_ok else "FAIL"
        )

        if not shape_ok:
            raise ValueError(
                f"Unexpected shape: {img.shape}"
            )

        # ----------------------------------------------------
        # Spacing check
        # ----------------------------------------------------

        spacing = img.header.get_zooms()[:3]

        spacing_ok = np.allclose(
            spacing,
            EXPECTED_SPACING,
            atol=1e-4
        )

        print(
            "Spacing check  :",
            "PASS" if spacing_ok else "FAIL"
        )

        if not spacing_ok:
            raise ValueError(
                f"Unexpected spacing: {spacing}"
            )

        # ----------------------------------------------------
        # NaN check
        # ----------------------------------------------------

        nan_count = np.isnan(data).sum()

        print(
            "NaN values     :",
            int(nan_count)
        )

        if nan_count > 0:
            raise ValueError(
                f"NIfTI contains {nan_count} NaN values"
            )

        # ----------------------------------------------------
        # Infinite check
        # ----------------------------------------------------

        inf_count = np.isinf(data).sum()

        print(
            "Infinite values:",
            int(inf_count)
        )

        if inf_count > 0:
            raise ValueError(
                f"NIfTI contains {inf_count} infinite values"
            )

        # ----------------------------------------------------
        # Non-zero voxel check
        # ----------------------------------------------------

        nonzero_count = np.count_nonzero(data)

        print(
            "Non-zero voxels:",
            int(nonzero_count)
        )

        if nonzero_count == 0:
            raise ValueError(
                "Image contains no non-zero voxels"
            )

        # ----------------------------------------------------
        # Intensity statistics
        # ----------------------------------------------------

        nonzero_data = data[data != 0]

        print(
            "Minimum intensity:",
            float(np.min(nonzero_data))
        )

        print(
            "Maximum intensity:",
            float(np.max(nonzero_data))
        )

        print(
            "Mean intensity   :",
            float(np.mean(nonzero_data))
        )

        print(
            "Median intensity :",
            float(np.median(nonzero_data))
        )

        # ----------------------------------------------------
        # Final subject status
        # ----------------------------------------------------

        successful += 1

        print("\nStatus: PASS")

    except Exception as e:

        failed += 1

        print("\nStatus: FAIL")
        print("Error:", str(e))


# ============================================================
# FINAL SUMMARY
# ============================================================

print("\n" + "=" * 70)
print("MPRAGE NIFTI VERIFICATION SUMMARY")
print("=" * 70)

print("Total files :", len(nifti_files))
print("Passed      :", successful)
print("Failed      :", failed)

print("=" * 70)

if failed == 0:

    print(
        "STATUS: ALL CONVERTED MPRAGE NIFTIs PASSED VERIFICATION"
    )

    print(
        "Safe to proceed to the next preprocessing step."
    )

else:

    print(
        "STATUS: NIFTI VERIFICATION FAILED"
    )

    print(
        "DO NOT proceed until failed subjects are investigated."
    )

print("=" * 70)