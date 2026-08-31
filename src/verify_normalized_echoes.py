from pathlib import Path
import nibabel as nib
import numpy as np

NORMALIZED_FOLDER = Path(
    "processed_data/smri/mprage_5e_normalized"
)

EXPECTED_SUBJECTS = 15
EXPECTED_ECHOES = 5
EXPECTED_FILES = EXPECTED_SUBJECTS * EXPECTED_ECHOES

EXPECTED_SHAPE = (256, 256, 192)
EXPECTED_VOXEL_SIZE = (1.0, 1.0, 1.0)

print("=" * 70)
print("COBRE MPRAGE NORMALIZED ECHO VERIFICATION")
print("=" * 70)

files = sorted(
    NORMALIZED_FOLDER.glob("*_echo*_normalized.nii.gz")
)

print("\nNormalized files found:", len(files))
print("Expected files       :", EXPECTED_FILES)

if len(files) == EXPECTED_FILES:
    print("\nFile count: PASS")
else:
    print("\nFile count: FAIL")


# ------------------------------------------------------------
# Determine subjects
# ------------------------------------------------------------

subjects = sorted(
    {
        f.name.split("_echo")[0]
        for f in files
    }
)

print("\nSubjects found:", len(subjects))
print("Expected subjects:", EXPECTED_SUBJECTS)

if len(subjects) == EXPECTED_SUBJECTS:
    print("Subject count: PASS")
else:
    print("Subject count: FAIL")


errors = 0
checked = 0


print("\n" + "-" * 70)
print("VERIFYING EACH SUBJECT")
print("-" * 70)


for subject in subjects:

    print(f"\n{subject}")

    subject_status = "PASS"

    for echo in range(1, EXPECTED_ECHOES + 1):

        matching = [
            f for f in files
            if f.name == f"{subject}_echo{echo}_normalized.nii.gz"
        ]

        if len(matching) != 1:
            print(
                f"  Echo {echo}: FAIL | "
                f"Expected exactly one file"
            )
            errors += 1
            subject_status = "FAIL"
            continue

        file = matching[0]

        try:

            img = nib.load(file)

            data = img.get_fdata(dtype=np.float32)

            shape = data.shape
            voxel_size = img.header.get_zooms()[:3]

            finite = np.all(np.isfinite(data))

            nonzero = data[data > 0]

            if len(nonzero) == 0:
                raise ValueError(
                    "No non-zero normalized brain voxels"
                )

            min_value = float(np.min(nonzero))
            max_value = float(np.max(nonzero))

            shape_ok = shape == EXPECTED_SHAPE

            voxel_ok = np.allclose(
                voxel_size,
                EXPECTED_VOXEL_SIZE,
                atol=1e-5
            )

            range_ok = (
                min_value >= 0.0
                and max_value <= 1.0
            )

            if (
                shape_ok
                and voxel_ok
                and finite
                and range_ok
            ):
                status = "PASS"
            else:
                status = "FAIL"
                subject_status = "FAIL"
                errors += 1

            checked += 1

            print(
                f"  Echo {echo}: {status} | "
                f"Shape={shape} | "
                f"Voxel={voxel_size} | "
                f"Non-zero={len(nonzero)} | "
                f"Range={min_value:.6f} to {max_value:.6f}"
            )

        except Exception as e:

            print(
                f"  Echo {echo}: FAIL | "
                f"Error={e}"
            )

            errors += 1
            subject_status = "FAIL"

    print(
        f"  Subject status: {subject_status}"
    )


# ------------------------------------------------------------
# Final summary
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("FINAL NORMALIZATION VERIFICATION SUMMARY")
print("=" * 70)

print("Subjects expected :", EXPECTED_SUBJECTS)
print("Subjects found    :", len(subjects))
print("Files expected    :", EXPECTED_FILES)
print("Files found       :", len(files))
print("Files checked     :", checked)
print("Errors            :", errors)

print("\n" + "=" * 70)

if (
    len(subjects) == EXPECTED_SUBJECTS
    and len(files) == EXPECTED_FILES
    and checked == EXPECTED_FILES
    and errors == 0
):
    print("STATUS: NORMALIZED DATA VERIFICATION PASSED")
    print("All 75 normalized echo volumes are valid.")
else:
    print("STATUS: NORMALIZED DATA VERIFICATION FAILED")

print("=" * 70)