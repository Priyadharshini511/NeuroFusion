from pathlib import Path
import nibabel as nib
import numpy as np


# ============================================================
# COBRE A00028408 - 5-ECHO MPRAGE NIFTI QC
# ============================================================

SUBJECT_ID = "A00028408"

INPUT_DIR = Path(
    f"temp_folder/{SUBJECT_ID}/mprage_5e"
)

EXPECTED_ECHOS = 5

EXPECTED_SHAPE = (256, 256, 192)
EXPECTED_VOXEL_SIZE = (1.0, 1.0, 1.0)

EXPECTED_TE = {
    1: 1.64,
    2: 3.50,
    3: 5.36,
    4: 7.22,
    5: 9.08,
}


print("=" * 70)
print("COBRE 5-ECHO MPRAGE NIFTI QC")
print("=" * 70)

print()
print("Subject:", SUBJECT_ID)
print("Input directory:", INPUT_DIR)

# ------------------------------------------------------------
# Check directory
# ------------------------------------------------------------

if not INPUT_DIR.exists():
    raise FileNotFoundError(
        f"MPRAGE NIfTI directory not found:\n{INPUT_DIR}"
    )

# ------------------------------------------------------------
# Find echo files
# ------------------------------------------------------------

echo_files = []

for echo in range(1, EXPECTED_ECHOS + 1):

    path = INPUT_DIR / f"{SUBJECT_ID}_echo{echo}.nii.gz"

    if path.exists():
        echo_files.append(path)
    else:
        print(f"\nMISSING: {path}")

print()
print("-" * 70)
print("ECHO FILE VERIFICATION")
print("-" * 70)

print("Expected echo volumes :", EXPECTED_ECHOS)
print("Found echo volumes    :", len(echo_files))

if len(echo_files) != EXPECTED_ECHOS:
    raise RuntimeError(
        "Not all five echo NIfTI volumes were found."
    )

print("All five echo files found.")

# ------------------------------------------------------------
# Load and verify each echo
# ------------------------------------------------------------

images = {}
data_arrays = {}

successful = 0
failed = 0

for echo in range(1, EXPECTED_ECHOS + 1):

    path = INPUT_DIR / f"{SUBJECT_ID}_echo{echo}.nii.gz"

    print()
    print("=" * 70)
    print(f"ECHO {echo}")
    print("=" * 70)

    print("File:", path)

    try:

        img = nib.load(path)

        data = img.get_fdata(dtype=np.float32)

        images[echo] = img
        data_arrays[echo] = data

        # ----------------------------------------------------
        # Geometry
        # ----------------------------------------------------

        shape = img.shape
        voxel_size = img.header.get_zooms()[:3]

        print()
        print("Geometry:")
        print("Shape       :", shape)
        print("Voxel size  :", voxel_size)

        shape_ok = shape == EXPECTED_SHAPE

        voxel_ok = np.allclose(
            voxel_size,
            EXPECTED_VOXEL_SIZE,
            atol=1e-5
        )

        print(
            "Shape check      :",
            "PASS" if shape_ok else "FAIL"
        )

        print(
            "Voxel size check :",
            "PASS" if voxel_ok else "FAIL"
        )

        if not shape_ok:
            raise ValueError(
                f"Unexpected shape: {shape}"
            )

        if not voxel_ok:
            raise ValueError(
                f"Unexpected voxel size: {voxel_size}"
            )

        # ----------------------------------------------------
        # Intensity statistics
        # ----------------------------------------------------

        finite = np.isfinite(data)

        if not np.all(finite):
            raise ValueError(
                "Image contains NaN or infinite values."
            )

        nonzero = data[data > 0]

        print()
        print("Intensity statistics:")
        print("Minimum          :", float(data.min()))
        print("Maximum          :", float(data.max()))
        print("Mean             :", float(data.mean()))
        print("Std              :", float(data.std()))
        print("Non-zero voxels  :", len(nonzero))

        if len(nonzero) > 0:

            print(
                "Non-zero mean   :",
                float(nonzero.mean())
            )

            print(
                "Non-zero std    :",
                float(nonzero.std())
            )

        # ----------------------------------------------------
        # Affine
        # ----------------------------------------------------

        print()
        print("Affine:")
        print(img.affine)

        successful += 1

        print()
        print(f"Echo {echo} QC: PASS")

    except Exception as e:

        failed += 1

        print()
        print(f"Echo {echo} QC: FAIL")
        print("Error:", str(e))


# ============================================================
# CROSS-ECHO GEOMETRY COMPARISON
# ============================================================

print()
print("=" * 70)
print("CROSS-ECHO GEOMETRY COMPARISON")
print("=" * 70)

reference_img = images[1]

geometry_pass = True

for echo in range(2, EXPECTED_ECHOS + 1):

    img = images[echo]

    shape_match = (
        img.shape == reference_img.shape
    )

    voxel_match = np.allclose(
        img.header.get_zooms()[:3],
        reference_img.header.get_zooms()[:3],
        atol=1e-5
    )

    affine_match = np.allclose(
        img.affine,
        reference_img.affine,
        atol=1e-4
    )

    print()
    print(f"Echo 1 vs Echo {echo}")

    print(
        "Shape      :",
        "MATCH" if shape_match else "DIFFERENT"
    )

    print(
        "Voxel size :",
        "MATCH" if voxel_match else "DIFFERENT"
    )

    print(
        "Affine     :",
        "MATCH" if affine_match else "DIFFERENT"
    )

    if not (
        shape_match
        and voxel_match
        and affine_match
    ):
        geometry_pass = False


# ============================================================
# INTENSITY COMPARISON
# ============================================================

print()
print("=" * 70)
print("CROSS-ECHO INTENSITY COMPARISON")
print("=" * 70)

print()
print(
    f"{'Echo':<8}"
    f"{'TE (ms)':<12}"
    f"{'Mean':<15}"
    f"{'Std':<15}"
    f"{'Max':<12}"
)

print("-" * 70)

for echo in range(1, EXPECTED_ECHOS + 1):

    data = data_arrays[echo]

    nonzero = data[data > 0]

    if len(nonzero) > 0:

        mean_value = float(nonzero.mean())
        std_value = float(nonzero.std())

    else:

        mean_value = 0.0
        std_value = 0.0

    maximum = float(data.max())

    print(
        f"{echo:<8}"
        f"{EXPECTED_TE[echo]:<12.2f}"
        f"{mean_value:<15.4f}"
        f"{std_value:<15.4f}"
        f"{maximum:<12.2f}"
    )


# ============================================================
# CHECK THAT INTENSITIES DIFFER ACROSS ECHOES
# ============================================================

print()
print("-" * 70)
print("ECHO INTENSITY DIFFERENCE CHECK")
print("-" * 70)

echo_means = []

for echo in range(1, EXPECTED_ECHOS + 1):

    data = data_arrays[echo]

    nonzero = data[data > 0]

    if len(nonzero) > 0:
        echo_means.append(float(nonzero.mean()))

unique_means = len(
    set(round(x, 4) for x in echo_means)
)

print("Echo mean intensities:", echo_means)

if unique_means == EXPECTED_ECHOS:

    print(
        "Echo intensity distinction: PASS"
    )

else:

    print(
        "Echo intensity distinction: WARNING"
    )


# ============================================================
# AFFINE DETERMINANT CHECK
# ============================================================

print()
print("-" * 70)
print("AFFINE ORIENTATION CHECK")
print("-" * 70)

for echo in range(1, EXPECTED_ECHOS + 1):

    img = images[echo]

    determinant = np.linalg.det(
        img.affine[:3, :3]
    )

    print(
        f"Echo {echo} affine determinant:",
        float(determinant)
    )

    if abs(determinant) < 1e-6:

        print(
            f"WARNING: Echo {echo} has "
            "near-singular affine."
        )


# ============================================================
# FINAL STATUS
# ============================================================

print()
print("=" * 70)
print("FINAL 5-ECHO MPRAGE QC STATUS")
print("=" * 70)

print()
print("Expected echoes       :", EXPECTED_ECHOS)
print("Successfully loaded   :", successful)
print("Failed                :", failed)
print("Geometry consistency  :",
      "PASS" if geometry_pass else "FAIL")

print()

if (
    successful == EXPECTED_ECHOS
    and failed == 0
    and geometry_pass
):

    print("STATUS: SUCCESS")

    print()
    print(
        "All five MPRAGE echo NIfTI volumes are "
        "structurally valid."
    )

    print(
        "All five echoes have consistent geometry."
    )

    print()
    print(
        "NEXT STEP:"
    )

    print(
        "Do NOT run BET/HD-BET or MNI registration yet."
    )

    print(
        "The five echoes should first be combined "
        "into an appropriate anatomical image."
    )

else:

    print("STATUS: FAILED")

    print()
    print(
        "Do NOT continue to preprocessing."
    )

print()
print("=" * 70)
print("5-ECHO MPRAGE QC COMPLETED")
print("=" * 70)