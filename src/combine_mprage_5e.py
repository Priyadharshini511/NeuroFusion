from pathlib import Path

import nibabel as nib
import numpy as np


# ================================================================
# COBRE 5-ECHO MPRAGE -> COMBINED ANATOMICAL IMAGE
# ================================================================

SUBJECT_ID = "A00028408"

INPUT_DIR = Path(
    f"temp_folder/{SUBJECT_ID}/mprage_5e"
)

OUTPUT_DIR = Path(
    f"temp_folder/{SUBJECT_ID}/mprage_5e"
)

OUTPUT_FILE = OUTPUT_DIR / f"{SUBJECT_ID}_mprage_5e_combined.nii.gz"

EXPECTED_ECHOS = 5


print("=" * 70)
print("COBRE 5-ECHO MPRAGE COMBINATION")
print("=" * 70)

print()
print("Subject :", SUBJECT_ID)
print("Input   :", INPUT_DIR)
print("Output  :", OUTPUT_FILE)


# ----------------------------------------------------------------
# Locate echo files
# ----------------------------------------------------------------

echo_files = [
    INPUT_DIR / f"{SUBJECT_ID}_echo{i}.nii.gz"
    for i in range(1, EXPECTED_ECHOS + 1)
]


print("\n" + "-" * 70)
print("CHECKING INPUT ECHO VOLUMES")
print("-" * 70)

for i, path in enumerate(echo_files, start=1):

    if not path.exists():
        raise FileNotFoundError(
            f"Echo {i} not found:\n{path}"
        )

    print(f"Echo {i}: FOUND")


print("\nAll five echo volumes found.")


# ----------------------------------------------------------------
# Load first echo
# ----------------------------------------------------------------

print("\n" + "-" * 70)
print("LOADING ECHO VOLUMES")
print("-" * 70)

images = []
data_arrays = []

reference_img = None
reference_shape = None
reference_affine = None
reference_zooms = None


for i, echo_path in enumerate(echo_files, start=1):

    print(f"\nLoading Echo {i}:")
    print(echo_path)

    img = nib.load(echo_path)

    data = img.get_fdata(dtype=np.float32)

    print("Shape      :", data.shape)
    print("Voxel size :", img.header.get_zooms()[:3])
    print("Minimum    :", float(data.min()))
    print("Maximum    :", float(data.max()))
    print("Mean       :", float(data.mean()))
    print("Non-zero   :", int(np.count_nonzero(data)))

    if reference_img is None:

        reference_img = img
        reference_shape = data.shape
        reference_affine = img.affine.copy()
        reference_zooms = img.header.get_zooms()[:3]

    else:

        # --------------------------------------------------------
        # Geometry verification
        # --------------------------------------------------------

        if data.shape != reference_shape:

            raise ValueError(
                f"Shape mismatch in Echo {i}: "
                f"{data.shape} != {reference_shape}"
            )

        if not np.allclose(
            img.header.get_zooms()[:3],
            reference_zooms,
            atol=1e-5
        ):

            raise ValueError(
                f"Voxel size mismatch in Echo {i}."
            )

        if not np.allclose(
            img.affine,
            reference_affine,
            atol=1e-4
        ):

            raise ValueError(
                f"Affine mismatch in Echo {i}."
            )

    images.append(img)
    data_arrays.append(data)


print("\nAll five echoes have matching geometry.")


# ----------------------------------------------------------------
# Check finite values
# ----------------------------------------------------------------

print("\n" + "-" * 70)
print("CHECKING ECHO DATA")
print("-" * 70)

for i, data in enumerate(data_arrays, start=1):

    nan_count = int(np.isnan(data).sum())
    inf_count = int(np.isinf(data).sum())

    print(
        f"Echo {i}: "
        f"NaN={nan_count}, "
        f"Inf={inf_count}"
    )

    if nan_count > 0 or inf_count > 0:

        raise ValueError(
            f"Echo {i} contains NaN or infinite values."
        )

print("\nAll echo data are finite.")


# ----------------------------------------------------------------
# Stack echoes
# ----------------------------------------------------------------

print("\n" + "-" * 70)
print("COMBINING FIVE ECHOES")
print("-" * 70)

print("Combination method:")
print("Voxel-wise arithmetic mean")

stacked = np.stack(
    data_arrays,
    axis=0
)

print("\nStacked data shape:")
print(stacked.shape)


# ----------------------------------------------------------------
# Mean combination
# ----------------------------------------------------------------

combined_data = np.mean(
    stacked,
    axis=0,
    dtype=np.float32
)


# ----------------------------------------------------------------
# Verify combined image
# ----------------------------------------------------------------

print("\n" + "-" * 70)
print("COMBINED IMAGE STATISTICS")
print("-" * 70)

print("Shape              :", combined_data.shape)
print("Minimum intensity  :", float(combined_data.min()))
print("Maximum intensity  :", float(combined_data.max()))
print("Mean intensity     :", float(combined_data.mean()))
print("Std deviation      :", float(combined_data.std()))
print("Non-zero voxels    :", int(np.count_nonzero(combined_data)))


nonzero = combined_data[combined_data > 0]

if len(nonzero) > 0:

    print(
        "Non-zero mean      :",
        float(nonzero.mean())
    )

    print(
        "Non-zero std       :",
        float(nonzero.std())
    )


# ----------------------------------------------------------------
# Verify output values
# ----------------------------------------------------------------

if not np.all(np.isfinite(combined_data)):

    raise ValueError(
        "Combined image contains NaN or infinite values."
    )

if np.count_nonzero(combined_data) == 0:

    raise ValueError(
        "Combined image contains no non-zero voxels."
    )


# ----------------------------------------------------------------
# Create NIfTI image
# ----------------------------------------------------------------

combined_img = nib.Nifti1Image(
    combined_data,
    reference_affine,
    header=reference_img.header.copy()
)

combined_img.set_data_dtype(np.float32)


# ----------------------------------------------------------------
# Save
# ----------------------------------------------------------------

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

print("\n" + "-" * 70)
print("SAVING COMBINED ANATOMICAL IMAGE")
print("-" * 70)

print("Output:")
print(OUTPUT_FILE)

nib.save(
    combined_img,
    OUTPUT_FILE
)

print("\nCombined image saved successfully.")


# ----------------------------------------------------------------
# Reload and verify
# ----------------------------------------------------------------

print("\n" + "-" * 70)
print("VERIFYING SAVED COMBINED IMAGE")
print("-" * 70)

check_img = nib.load(OUTPUT_FILE)

check_data = check_img.get_fdata(
    dtype=np.float32
)

print("Shape      :", check_data.shape)
print("Voxel size :", check_img.header.get_zooms()[:3])
print("Data type  :", check_data.dtype)
print("Minimum    :", float(check_data.min()))
print("Maximum    :", float(check_data.max()))
print("Mean       :", float(check_data.mean()))
print("Std        :", float(check_data.std()))
print(
    "Non-zero   :",
    int(np.count_nonzero(check_data))
)


# ----------------------------------------------------------------
# Final geometry verification
# ----------------------------------------------------------------

shape_ok = (
    check_data.shape == reference_shape
)

voxel_ok = np.allclose(
    check_img.header.get_zooms()[:3],
    reference_zooms,
    atol=1e-5
)

affine_ok = np.allclose(
    check_img.affine,
    reference_affine,
    atol=1e-4
)

finite_ok = np.all(
    np.isfinite(check_data)
)

nonzero_ok = (
    np.count_nonzero(check_data) > 0
)


print("\n" + "-" * 70)
print("FINAL VERIFICATION")
print("-" * 70)

print(
    "Shape verification     :",
    "PASS" if shape_ok else "FAIL"
)

print(
    "Voxel size verification:",
    "PASS" if voxel_ok else "FAIL"
)

print(
    "Affine verification    :",
    "PASS" if affine_ok else "FAIL"
)

print(
    "Finite values          :",
    "PASS" if finite_ok else "FAIL"
)

print(
    "Non-zero data          :",
    "PASS" if nonzero_ok else "FAIL"
)


# ----------------------------------------------------------------
# Final status
# ----------------------------------------------------------------

print("\n" + "=" * 70)

if (
    shape_ok
    and voxel_ok
    and affine_ok
    and finite_ok
    and nonzero_ok
):

    print("STATUS: SUCCESS")
    print()
    print(
        "The five MPRAGE echoes were successfully "
        "combined into one anatomical image."
    )
    print()
    print("Combined image:")
    print(OUTPUT_FILE)
    print()
    print(
        "NEXT STEP:"
    )
    print(
        "Run visual/QC inspection of the combined "
        "anatomical image before brain extraction."
    )

else:

    print("STATUS: FAILED")
    print()
    print(
        "Do NOT continue to brain extraction."
    )

print("=" * 70)