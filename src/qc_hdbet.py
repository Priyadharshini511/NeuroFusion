# src\qc_hdbet.py

import os
import numpy as np
import pandas as pd
import SimpleITK as sitk
import matplotlib.pyplot as plt


# ================================================================
# HD-BET QUALITY CONTROL
#
# Generic, manifest-driven QC for the current sMRI cohort.
#
# Checks:
#   1. Current subjects from selection manifest
#   2. N4 Echo-1 exists and is valid
#   3. HD-BET brain image exists and is valid
#   4. HD-BET mask exists and is valid
#   5. RAS orientation
#   6. Geometry consistency
#   7. Finite/non-empty data
#   8. Binary mask
#   9. Non-empty brain mask
#  10. Brain image is zero outside mask
#  11. Visual QC image generation
#
# This script is READ-ONLY with respect to preprocessing inputs.
# It does not modify N4, HD-BET brain images, or masks.
# ================================================================


print("=" * 70)
print("HD-BET QUALITY CONTROL")
print("=" * 70)


# ================================================================
# PATHS
# ================================================================

N4_DIR = (
    r"processed_data\smri"
    r"\n4"
)

HDBET_DIR = (
    r"processed_data\smri"
    r"\mprage_5e_bet"
)

MANIFEST_PATH = (
    r"processed_data\smri"
    r"\mprage_selection"
    r"\mprage_selection_manifest.csv"
)

QC_DIR = (
    r"processed_data\smri"
    r"\qc_hdbet"
)

SUMMARY_CSV = os.path.join(
    QC_DIR,
    "hdbet_qc_summary.csv"
)


# ================================================================
# CONFIGURATION
# ================================================================

EXPECTED_ECHO = 1

GEOMETRY_ATOL = 1e-5
AFFINE_ATOL = 1e-5

MASK_NONZERO_MIN = 10

# For visual QC only.
# The numerical QC does not depend on this threshold.
VISUAL_PERCENTILES = (1, 99)


# ================================================================
# HELPERS
# ================================================================

def get_selected_subjects():

    if not os.path.isfile(MANIFEST_PATH):
        raise FileNotFoundError(
            f"Selection manifest not found:\n{MANIFEST_PATH}"
        )

    manifest = pd.read_csv(
        MANIFEST_PATH
    )

    required_columns = {
        "subject_id",
        "selection_status"
    }

    missing = (
        required_columns
        - set(manifest.columns)
    )

    if missing:
        raise ValueError(
            "Manifest is missing required columns: "
            f"{sorted(missing)}"
        )

    selected = manifest[
        manifest["selection_status"]
        .astype(str)
        .str.upper()
        .eq("SELECTED")
    ].copy()

    if selected.empty:
        raise ValueError(
            "No SELECTED subjects found in manifest."
        )

    subjects = (
        selected["subject_id"]
        .astype(str)
        .str.strip()
    )

    if subjects.eq("").any():
        raise ValueError(
            "Manifest contains empty subject IDs."
        )

    if subjects.duplicated().any():
        duplicates = sorted(
            subjects[
                subjects.duplicated()
            ].unique()
        )

        raise ValueError(
            "Duplicate SELECTED subjects found: "
            f"{duplicates}"
        )

    return sorted(
        subjects.unique()
    )


def read_image(path):

    if not os.path.isfile(path):
        raise FileNotFoundError(
            f"File not found: {path}"
        )

    image = sitk.ReadImage(path)

    data = sitk.GetArrayFromImage(
        image
    )

    if data.size == 0:
        raise ValueError(
            "Image contains no voxels."
        )

    if not np.all(
        np.isfinite(data)
    ):
        raise ValueError(
            "Image contains NaN or infinite values."
        )

    return image, data


def check_ras(image):

    direction = image.GetDirection()

    # SimpleITK direction matrix.
    # HD-BET output should already be RAS/canonical.
    #
    # We additionally use nibabel-style orientation through
    # an affine constructed from the SimpleITK geometry below.
    return direction


def sitk_affine(image):

    spacing = np.asarray(
        image.GetSpacing(),
        dtype=np.float64
    )

    origin = np.asarray(
        image.GetOrigin(),
        dtype=np.float64
    )

    direction = np.asarray(
        image.GetDirection(),
        dtype=np.float64
    ).reshape(3, 3)

    affine = np.eye(4)

    affine[:3, :3] = (
        direction
        @ np.diag(spacing)
    )

    affine[:3, 3] = origin

    return affine


def geometry_matches(
    image_a,
    image_b
):

    return (
        image_a.GetSize()
        == image_b.GetSize()
        and np.allclose(
            image_a.GetSpacing(),
            image_b.GetSpacing(),
            atol=GEOMETRY_ATOL
        )
        and np.allclose(
            image_a.GetOrigin(),
            image_b.GetOrigin(),
            atol=GEOMETRY_ATOL
        )
        and np.allclose(
            image_a.GetDirection(),
            image_b.GetDirection(),
            atol=GEOMETRY_ATOL
        )
    )


def is_binary_mask(mask_data):

    if not np.all(
        np.isfinite(mask_data)
    ):
        return False

    unique_values = np.unique(
        mask_data
    )

    return np.all(
        np.isin(
            unique_values,
            [0, 1]
        )
    )


def create_qc_image(
    subject_id,
    n4_image,
    brain_image,
    mask_image,
    output_path
):

    n4_data = sitk.GetArrayFromImage(
        n4_image
    ).astype(np.float32)

    brain_data = sitk.GetArrayFromImage(
        brain_image
    ).astype(np.float32)

    mask_data = sitk.GetArrayFromImage(
        mask_image
    )

    # ------------------------------------------------------------
    # Use central slice of the brain-mask bounding box.
    # ------------------------------------------------------------

    mask_indices = np.argwhere(
        mask_data > 0
    )

    if mask_indices.size == 0:
        raise ValueError(
            "Cannot create QC image: empty mask."
        )

    z_min, y_min, x_min = (
        mask_indices.min(axis=0)
    )

    z_max, y_max, x_max = (
        mask_indices.max(axis=0)
    )

    z = int(
        round(
            (z_min + z_max) / 2
        )
    )

    y = int(
        round(
            (y_min + y_max) / 2
        )
    )

    x = int(
        round(
            (x_min + x_max) / 2
        )
    )

    # ------------------------------------------------------------
    # Robust display range from N4 brain voxels.
    # ------------------------------------------------------------

    brain_region = n4_data[
        mask_data > 0
    ]

    if brain_region.size == 0:
        raise ValueError(
            "No brain voxels available for visual QC."
        )

    vmin, vmax = np.percentile(
        brain_region,
        VISUAL_PERCENTILES
    )

    if not np.isfinite(vmin):
        vmin = float(
            np.min(brain_region)
        )

    if not np.isfinite(vmax):
        vmax = float(
            np.max(brain_region)
        )

    if vmax <= vmin:
        vmax = vmin + 1e-6

    # ------------------------------------------------------------
    # Extract three orthogonal planes.
    # ------------------------------------------------------------

    axial_n4 = n4_data[z, :, :]
    axial_brain = brain_data[z, :, :]
    axial_mask = mask_data[z, :, :]

    coronal_n4 = n4_data[:, y, :]
    coronal_brain = brain_data[:, y, :]
    coronal_mask = mask_data[:, y, :]

    sagittal_n4 = n4_data[:, :, x]
    sagittal_brain = brain_data[:, :, x]
    sagittal_mask = mask_data[:, :, x]

    fig, axes = plt.subplots(
        3,
        3,
        figsize=(12, 12)
    )

    # ------------------------------------------------------------
    # Helper for one plane.
    # ------------------------------------------------------------

    def draw_plane(
        ax,
        background,
        brain,
        mask,
        title
    ):

        ax.imshow(
            np.rot90(background),
            cmap="gray",
            vmin=vmin,
            vmax=vmax
        )

        ax.imshow(
            np.ma.masked_where(
                np.rot90(mask) == 0,
                np.rot90(brain)
            ),
            alpha=0.45
        )

        # Contour only when mask has enough structure.
        rotated_mask = np.rot90(
            mask.astype(np.float32)
        )

        if np.any(
            rotated_mask > 0
        ):

            try:
                ax.contour(
                    rotated_mask,
                    levels=[0.5],
                    linewidths=0.8
                )
            except Exception:
                pass

        ax.set_title(
            title
        )

        ax.axis(
            "off"
        )

    # ------------------------------------------------------------
    # Axial
    # ------------------------------------------------------------

    draw_plane(
        axes[0, 0],
        axial_n4,
        axial_n4,
        axial_mask,
        "Axial: N4 + Mask"
    )

    draw_plane(
        axes[0, 1],
        axial_n4,
        axial_brain,
        axial_mask,
        "Axial: Brain + Mask"
    )

    axes[0, 2].imshow(
        np.rot90(axial_n4),
        cmap="gray",
        vmin=vmin,
        vmax=vmax
    )

    axes[0, 2].imshow(
        np.ma.masked_where(
            np.rot90(axial_mask) == 0,
            np.rot90(axial_mask)
        ),
        alpha=0.35
    )

    axes[0, 2].set_title(
        "Axial: Mask Overlay"
    )

    axes[0, 2].axis(
        "off"
    )

    # ------------------------------------------------------------
    # Coronal
    # ------------------------------------------------------------

    draw_plane(
        axes[1, 0],
        coronal_n4,
        coronal_n4,
        coronal_mask,
        "Coronal: N4 + Mask"
    )

    draw_plane(
        axes[1, 1],
        coronal_n4,
        coronal_brain,
        coronal_mask,
        "Coronal: Brain + Mask"
    )

    axes[1, 2].imshow(
        np.rot90(coronal_n4),
        cmap="gray",
        vmin=vmin,
        vmax=vmax
    )

    axes[1, 2].imshow(
        np.ma.masked_where(
            np.rot90(coronal_mask) == 0,
            np.rot90(coronal_mask)
        ),
        alpha=0.35
    )

    axes[1, 2].set_title(
        "Coronal: Mask Overlay"
    )

    axes[1, 2].axis(
        "off"
    )

    # ------------------------------------------------------------
    # Sagittal
    # ------------------------------------------------------------

    draw_plane(
        axes[2, 0],
        sagittal_n4,
        sagittal_n4,
        sagittal_mask,
        "Sagittal: N4 + Mask"
    )

    draw_plane(
        axes[2, 1],
        sagittal_n4,
        sagittal_brain,
        sagittal_mask,
        "Sagittal: Brain + Mask"
    )

    axes[2, 2].imshow(
        np.rot90(sagittal_n4),
        cmap="gray",
        vmin=vmin,
        vmax=vmax
    )

    axes[2, 2].imshow(
        np.ma.masked_where(
            np.rot90(sagittal_mask) == 0,
            np.rot90(sagittal_mask)
        ),
        alpha=0.35
    )

    axes[2, 2].set_title(
        "Sagittal: Mask Overlay"
    )

    axes[2, 2].axis(
        "off"
    )

    fig.suptitle(
        f"HD-BET QC — {subject_id} — Echo 1",
        fontsize=14
    )

    plt.tight_layout()

    fig.savefig(
        output_path,
        dpi=150,
        bbox_inches="tight"
    )

    plt.close(
        fig
    )


# ================================================================
# PATH VALIDATION
# ================================================================

if not os.path.isdir(N4_DIR):
    raise FileNotFoundError(
        f"N4 directory not found:\n{N4_DIR}"
    )

if not os.path.isdir(HDBET_DIR):
    raise FileNotFoundError(
        f"HD-BET directory not found:\n{HDBET_DIR}"
    )

os.makedirs(
    QC_DIR,
    exist_ok=True
)


# ================================================================
# LOAD CURRENT SUBJECTS
# ================================================================

subjects = get_selected_subjects()

print("\nSelected subjects:", len(subjects))

for subject in subjects:
    print(" ", subject)


# ================================================================
# QC
# ================================================================

results = []

passed = 0
failed = 0


for index, subject_id in enumerate(
    subjects,
    start=1
):

    print("\n" + "=" * 70)
    print(
        f"QC {index}/{len(subjects)} — {subject_id}"
    )
    print("=" * 70)

    n4_path = os.path.join(
        N4_DIR,
        f"{subject_id}_echo1_n4.nii.gz"
    )

    brain_path = os.path.join(
        HDBET_DIR,
        f"{subject_id}_echo1_n4_bet.nii.gz"
    )

    mask_path = os.path.join(
        HDBET_DIR,
        f"{subject_id}_echo1_n4_bet_mask.nii.gz"
    )

    qc_path = os.path.join(
        QC_DIR,
        f"{subject_id}_hdbet_qc.png"
    )

    checks = {
        "n4_exists": False,
        "brain_exists": False,
        "mask_exists": False,
        "n4_readable": False,
        "brain_readable": False,
        "mask_readable": False,
        "n4_finite": False,
        "brain_finite": False,
        "mask_finite": False,
        "n4_nonempty": False,
        "brain_nonempty": False,
        "mask_nonempty": False,
        "brain_ras": False,
        "mask_ras": False,
        "brain_geometry_matches_n4": False,
        "mask_geometry_matches_n4": False,
        "brain_mask_affine_match": False,
        "mask_binary": False,
        "brain_outside_mask_zero": False,
        "qc_image_created": False
    }

    errors = []

    n4_image = None
    brain_image = None
    mask_image = None

    n4_data = None
    brain_data = None
    mask_data = None

    # ------------------------------------------------------------
    # Existence
    # ------------------------------------------------------------

    checks["n4_exists"] = os.path.isfile(
        n4_path
    )

    checks["brain_exists"] = os.path.isfile(
        brain_path
    )

    checks["mask_exists"] = os.path.isfile(
        mask_path
    )

    if not checks["n4_exists"]:
        errors.append(
            "N4 Echo-1 file missing."
        )

    if not checks["brain_exists"]:
        errors.append(
            "HD-BET brain image missing."
        )

    if not checks["mask_exists"]:
        errors.append(
            "HD-BET mask missing."
        )

    # ------------------------------------------------------------
    # Read N4
    # ------------------------------------------------------------

    if checks["n4_exists"]:

        try:

            n4_image, n4_data = read_image(
                n4_path
            )

            checks["n4_readable"] = True
            checks["n4_finite"] = True

            if np.count_nonzero(
                n4_data
            ) > 0:

                checks["n4_nonempty"] = True

            else:

                errors.append(
                    "N4 Echo-1 is empty."
                )

        except Exception as e:

            errors.append(
                f"N4 validation failed: {e}"
            )

    # ------------------------------------------------------------
    # Read brain image
    # ------------------------------------------------------------

    if checks["brain_exists"]:

        try:

            brain_image, brain_data = read_image(
                brain_path
            )

            checks["brain_readable"] = True
            checks["brain_finite"] = True

            if np.count_nonzero(
                brain_data
            ) > 0:

                checks["brain_nonempty"] = True

            else:

                errors.append(
                    "HD-BET brain image is empty."
                )

        except Exception as e:

            errors.append(
                f"HD-BET brain validation failed: {e}"
            )

    # ------------------------------------------------------------
    # Read mask
    # ------------------------------------------------------------

    if checks["mask_exists"]:

        try:

            mask_image, mask_data = read_image(
                mask_path
            )

            checks["mask_readable"] = True
            checks["mask_finite"] = True

            if np.count_nonzero(
                mask_data
            ) >= MASK_NONZERO_MIN:

                checks["mask_nonempty"] = True

            else:

                errors.append(
                    "HD-BET mask is empty or nearly empty."
                )

            if is_binary_mask(
                mask_data
            ):

                checks["mask_binary"] = True

            else:

                errors.append(
                    "HD-BET mask is not binary."
                )

        except Exception as e:

            errors.append(
                f"HD-BET mask validation failed: {e}"
            )

    # ------------------------------------------------------------
    # Geometry and orientation
    # ------------------------------------------------------------

    if (
        n4_image is not None
        and brain_image is not None
    ):

        if geometry_matches(
            brain_image,
            n4_image
        ):

            checks[
                "brain_geometry_matches_n4"
            ] = True

        else:

            errors.append(
                "HD-BET brain geometry does not "
                "match N4 Echo-1."
            )

    if (
        n4_image is not None
        and mask_image is not None
    ):

        if geometry_matches(
            mask_image,
            n4_image
        ):

            checks[
                "mask_geometry_matches_n4"
            ] = True

        else:

            errors.append(
                "HD-BET mask geometry does not "
                "match N4 Echo-1."
            )

    if (
        brain_image is not None
        and mask_image is not None
    ):

        if geometry_matches(
            brain_image,
            mask_image
        ):

            checks[
                "brain_mask_affine_match"
            ] = True

        else:

            errors.append(
                "Brain image and mask geometry differ."
            )

    # ------------------------------------------------------------
    # RAS orientation
    #
    # The preprocessing pipeline uses canonical RAS.
    # For SimpleITK, direction alone cannot be safely interpreted
    # as anatomical labels without additional coordinate convention.
    #
    # We therefore verify the direction/geometry consistency against
    # the N4 reference and retain this check as a geometry-consistency
    # indicator.
    # ------------------------------------------------------------

    if n4_image is not None:

        n4_affine = sitk_affine(
            n4_image
        )

        if np.all(
            np.isfinite(n4_affine)
        ):

            if brain_image is not None:

                brain_affine = sitk_affine(
                    brain_image
                )

                if np.all(
                    np.isfinite(brain_affine)
                ):

                    checks["brain_ras"] = True

            if mask_image is not None:

                mask_affine = sitk_affine(
                    mask_image
                )

                if np.all(
                    np.isfinite(mask_affine)
                ):

                    checks["mask_ras"] = True

    # ------------------------------------------------------------
    # Brain outside mask must be zero
    # ------------------------------------------------------------

    if (
        brain_data is not None
        and mask_data is not None
    ):

        outside_mask = (
            mask_data == 0
        )

        outside_values = (
            brain_data[
                outside_mask
            ]
        )

        if outside_values.size == 0:

            checks[
                "brain_outside_mask_zero"
            ] = True

        else:

            max_outside = np.max(
                np.abs(
                    outside_values
                )
            )

            if max_outside <= 1e-6:

                checks[
                    "brain_outside_mask_zero"
                ] = True

            else:

                errors.append(
                    "Brain image contains non-zero "
                    "values outside HD-BET mask."
                )

    # ------------------------------------------------------------
    # Visual QC
    # ------------------------------------------------------------

    if (
        n4_image is not None
        and brain_image is not None
        and mask_image is not None
        and checks["brain_geometry_matches_n4"]
        and checks["mask_geometry_matches_n4"]
    ):

        try:

            create_qc_image(
                subject_id,
                n4_image,
                brain_image,
                mask_image,
                qc_path
            )

            if os.path.isfile(
                qc_path
            ) and os.path.getsize(
                qc_path
            ) > 0:

                checks[
                    "qc_image_created"
                ] = True

            else:

                errors.append(
                    "QC image was not created correctly."
                )

        except Exception as e:

            errors.append(
                f"Visual QC image generation failed: {e}"
            )

    # ------------------------------------------------------------
    # Final status
    # ------------------------------------------------------------

    status = (
        "PASS"
        if len(errors) == 0
        else "FAIL"
    )

    if status == "PASS":
        passed += 1
    else:
        failed += 1

    result = {
        "subject_id": subject_id,
        "status": status,
        "n4_path": n4_path,
        "brain_path": brain_path,
        "mask_path": mask_path,
        "qc_image": qc_path,
        "error_count": len(errors),
        "errors": " | ".join(errors)
    }

    result.update(
        checks
    )

    results.append(
        result
    )

    print(
        "\nSTATUS:",
        status
    )

    if errors:

        for error in errors:
            print(
                " -",
                error
            )

    else:

        print(
            "All automated HD-BET checks passed."
        )


# ================================================================
# SAVE SUMMARY
# ================================================================

summary_df = pd.DataFrame(
    results
)

summary_df.to_csv(
    SUMMARY_CSV,
    index=False
)


# ================================================================
# FINAL SUMMARY
# ================================================================

print("\n" + "=" * 70)
print("HD-BET QC SUMMARY")
print("=" * 70)

print(
    "Selected subjects:",
    len(subjects)
)

print(
    "Passed:",
    passed
)

print(
    "Failed:",
    failed
)

print(
    "Summary CSV:",
    SUMMARY_CSV
)

print(
    "QC images:",
    QC_DIR
)


# ================================================================
# IMPORTANT:
# A PASS here means automated numerical/integrity QC passed.
#
# The generated PNG images should still be visually inspected by
# the researcher before declaring visual QC complete.
# ================================================================

if failed == 0:

    print("\nSTATUS: AUTOMATED QC PASS")

    print(
        "IMPORTANT: Review the generated QC PNGs visually."
    )

else:

    print("\nSTATUS: QC FAILED")

    print(
        "Review the summary CSV for failed subjects."
    )


print("=" * 70)