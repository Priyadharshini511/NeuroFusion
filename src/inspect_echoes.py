from pathlib import Path

import nibabel as nib
import numpy as np
import matplotlib.pyplot as plt


# ================================================================
# COBRE MPRAGE 5-ECHO
# VISUAL QUALITY INSPECTION
# ================================================================

print("=" * 70)
print("COBRE MPRAGE 5-ECHO VISUAL INSPECTION")
print("=" * 70)


# ----------------------------------------------------------------
# Paths
# ----------------------------------------------------------------

NIFTI_FOLDER = Path(
    "processed_data/smri/mprage_5e"
)


# ----------------------------------------------------------------
# Select subject for inspection
# ----------------------------------------------------------------

SUBJECT_ID = "A00028408"


# ----------------------------------------------------------------
# Expected files
# ----------------------------------------------------------------

echo_files = [
    NIFTI_FOLDER / f"{SUBJECT_ID}_echo1.nii.gz",
    NIFTI_FOLDER / f"{SUBJECT_ID}_echo2.nii.gz",
    NIFTI_FOLDER / f"{SUBJECT_ID}_echo3.nii.gz",
    NIFTI_FOLDER / f"{SUBJECT_ID}_echo4.nii.gz",
    NIFTI_FOLDER / f"{SUBJECT_ID}_echo5.nii.gz",
]


# ================================================================
# CHECK NIFTI DIRECTORY
# ================================================================

print("\n" + "-" * 70)
print("CHECKING NIFTI DIRECTORY")
print("-" * 70)

if not NIFTI_FOLDER.is_dir():

    raise FileNotFoundError(
        f"NIfTI directory not found:\n"
        f"{NIFTI_FOLDER.resolve()}"
    )

print(
    "NIfTI directory:",
    NIFTI_FOLDER.resolve()
)


# ================================================================
# CHECK FIVE ECHO FILES
# ================================================================

print("\n" + "-" * 70)
print("CHECKING ECHO FILES")
print("-" * 70)

for echo_number, path in enumerate(
    echo_files,
    start=1
):

    if not path.exists():

        raise FileNotFoundError(
            f"Echo {echo_number} file not found:\n"
            f"{path}"
        )

    print(
        f"Echo {echo_number}:",
        path.name
    )


print("\nAll five echo files found.")


# ================================================================
# LOAD FIVE ECHOES
# ================================================================

print("\n" + "=" * 70)
print("LOADING FIVE ECHO VOLUMES")
print("=" * 70)

volumes = []


for echo_number, path in enumerate(
    echo_files,
    start=1
):

    print("\n" + "-" * 70)
    print(
        f"LOADING ECHO {echo_number}"
    )
    print("-" * 70)

    img = nib.load(path)

    data = img.get_fdata(
        dtype=np.float32
    )

    print(
        "File:",
        path.name
    )

    print(
        "Shape:",
        data.shape
    )

    print(
        "Voxel size:",
        img.header.get_zooms()[:3]
    )

    print(
        "Data type:",
        data.dtype
    )

    # ------------------------------------------------------------
    # Verify expected geometry
    # ------------------------------------------------------------

    if data.shape != (
        256,
        256,
        192
    ):

        raise RuntimeError(
            f"Unexpected shape for Echo {echo_number}: "
            f"{data.shape}"
        )

    voxel_size = img.header.get_zooms()[:3]

    if not np.allclose(
        voxel_size,
        (1.0, 1.0, 1.0),
        atol=0.01
    ):

        raise RuntimeError(
            f"Unexpected voxel size for Echo {echo_number}: "
            f"{voxel_size}"
        )

    volumes.append(data)


print("\nAll five echo volumes loaded successfully.")


# ================================================================
# SELECT CENTRAL SLICES
# ================================================================

# Volume shape:
#
# axis 0 = 256
# axis 1 = 256
# axis 2 = 192
#

AXIAL_SLICE = 96
CORONAL_SLICE = 128
SAGITTAL_SLICE = 128


print("\n" + "-" * 70)
print("INSPECTION SLICES")
print("-" * 70)

print(
    "Axial slice   :",
    AXIAL_SLICE
)

print(
    "Coronal slice :",
    CORONAL_SLICE
)

print(
    "Sagittal slice:",
    SAGITTAL_SLICE
)


# ================================================================
# FUNCTION: ROBUST DISPLAY RANGE
# ================================================================

def get_display_range(image):

    nonzero = image[
        image > 0
    ]

    if len(nonzero) == 0:

        return (
            float(image.min()),
            float(image.max())
        )

    vmin = float(
        np.percentile(
            nonzero,
            1
        )
    )

    vmax = float(
        np.percentile(
            nonzero,
            99
        )
    )

    return vmin, vmax


# ================================================================
# FUNCTION: GET SLICE
# ================================================================

def get_slice(
    volume,
    plane,
    slice_index
):

    if plane == "axial":

        image = volume[
            :,
            :,
            slice_index
        ]

    elif plane == "coronal":

        image = volume[
            :,
            slice_index,
            :
        ]

    elif plane == "sagittal":

        image = volume[
            slice_index,
            :,
            :
        ]

    else:

        raise ValueError(
            f"Unknown plane: {plane}"
        )

    return image


# ================================================================
# FUNCTION: DISPLAY SINGLE ECHO
# ================================================================

def display_single_echo(
    volume,
    echo_number,
    plane,
    slice_index
):

    image = get_slice(
        volume,
        plane,
        slice_index
    )

    vmin, vmax = get_display_range(
        image
    )

    plt.figure(
        figsize=(7, 7)
    )

    plt.imshow(
        np.rot90(image),
        cmap="gray",
        vmin=vmin,
        vmax=vmax
    )

    plt.title(
        f"{SUBJECT_ID} | "
        f"Echo {echo_number} | "
        f"{plane.capitalize()} | "
        f"Slice {slice_index}"
    )

    plt.axis("off")

    plt.tight_layout()

    plt.show()


# ================================================================
# INDIVIDUAL ECHO INSPECTION
# ================================================================

print("\n" + "=" * 70)
print("INDIVIDUAL ECHO VISUAL INSPECTION")
print("=" * 70)

print(
    "\nEach echo will be displayed in:"
)

print("  1. Axial view")
print("  2. Coronal view")
print("  3. Sagittal view")


for echo_number, volume in enumerate(
    volumes,
    start=1
):

    print(
        f"\nDisplaying Echo {echo_number}..."
    )

    display_single_echo(
        volume,
        echo_number,
        "axial",
        AXIAL_SLICE
    )

    display_single_echo(
        volume,
        echo_number,
        "coronal",
        CORONAL_SLICE
    )

    display_single_echo(
        volume,
        echo_number,
        "sagittal",
        SAGITTAL_SLICE
    )


# ================================================================
# CROSS-ECHO AXIAL COMPARISON
# ================================================================

print("\n" + "=" * 70)
print("CROSS-ECHO AXIAL COMPARISON")
print("=" * 70)

fig, axes = plt.subplots(
    1,
    5,
    figsize=(18, 4)
)

for echo_number, volume in enumerate(
    volumes,
    start=1
):

    image = get_slice(
        volume,
        "axial",
        AXIAL_SLICE
    )

    vmin, vmax = get_display_range(
        image
    )

    axes[
        echo_number - 1
    ].imshow(
        np.rot90(image),
        cmap="gray",
        vmin=vmin,
        vmax=vmax
    )

    axes[
        echo_number - 1
    ].set_title(
        f"Echo {echo_number}"
    )

    axes[
        echo_number - 1
    ].axis("off")


fig.suptitle(
    f"{SUBJECT_ID} | "
    "Five-Echo Axial Comparison"
)

plt.tight_layout()

plt.show()


# ================================================================
# CROSS-ECHO CORONAL COMPARISON
# ================================================================

print("\n" + "=" * 70)
print("CROSS-ECHO CORONAL COMPARISON")
print("=" * 70)

fig, axes = plt.subplots(
    1,
    5,
    figsize=(18, 4)
)

for echo_number, volume in enumerate(
    volumes,
    start=1
):

    image = get_slice(
        volume,
        "coronal",
        CORONAL_SLICE
    )

    vmin, vmax = get_display_range(
        image
    )

    axes[
        echo_number - 1
    ].imshow(
        np.rot90(image),
        cmap="gray",
        vmin=vmin,
        vmax=vmax
    )

    axes[
        echo_number - 1
    ].set_title(
        f"Echo {echo_number}"
    )

    axes[
        echo_number - 1
    ].axis("off")


fig.suptitle(
    f"{SUBJECT_ID} | "
    "Five-Echo Coronal Comparison"
)

plt.tight_layout()

plt.show()


# ================================================================
# CROSS-ECHO SAGITTAL COMPARISON
# ================================================================

print("\n" + "=" * 70)
print("CROSS-ECHO SAGITTAL COMPARISON")
print("=" * 70)

fig, axes = plt.subplots(
    1,
    5,
    figsize=(18, 4)
)

for echo_number, volume in enumerate(
    volumes,
    start=1
):

    image = get_slice(
        volume,
        "sagittal",
        SAGITTAL_SLICE
    )

    vmin, vmax = get_display_range(
        image
    )

    axes[
        echo_number - 1
    ].imshow(
        np.rot90(image),
        cmap="gray",
        vmin=vmin,
        vmax=vmax
    )

    axes[
        echo_number - 1
    ].set_title(
        f"Echo {echo_number}"
    )

    axes[
        echo_number - 1
    ].axis("off")


fig.suptitle(
    f"{SUBJECT_ID} | "
    "Five-Echo Sagittal Comparison"
)

plt.tight_layout()

plt.show()


# ================================================================
# FINAL STATUS
# ================================================================

print("\n" + "=" * 70)
print("VISUAL INSPECTION COMPLETED")
print("=" * 70)

print("\nSubject:")
print(SUBJECT_ID)

print("\nFive echo volumes inspected.")

print("\nNo NIfTI files were modified.")

print("No new processed files were created.")

print(
    "No skull stripping, normalization, "
    "registration, or resampling was performed."
)

print("\n" + "=" * 70)