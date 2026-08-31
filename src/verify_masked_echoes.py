from pathlib import Path
import nibabel as nib
import numpy as np


INPUT_FOLDER = Path("processed_data/smri/mprage_5e_masked")

ECHOES = [1, 2, 3, 4, 5]

print("=" * 70)
print("COBRE MPRAGE MASKED ECHO VERIFICATION")
print("=" * 70)

files = sorted(INPUT_FOLDER.glob("*_echo*_masked.nii.gz"))

print("\nMasked files found:", len(files))
print("Expected files    :", 75)

if len(files) != 75:
    print("\nWARNING: Expected exactly 75 files.")
else:
    print("\nFile count: PASS")

subjects = sorted({
    f.name.split("_echo")[0]
    for f in files
})

print("\nSubjects found:", len(subjects))
print("Expected subjects:", 15)

if len(subjects) != 15:
    print("WARNING: Expected 15 subjects.")
else:
    print("Subject count: PASS")


total_checked = 0
errors = 0

print("\n" + "-" * 70)
print("VERIFYING EACH SUBJECT")
print("-" * 70)

for subject in subjects:

    print(f"\n{subject}")

    subject_ok = True

    for echo in ECHOES:

        filename = (
            f"{subject}_echo{echo}_masked.nii.gz"
        )

        file = INPUT_FOLDER / filename

        if not file.exists():
            print(f"  Echo {echo}: MISSING")
            errors += 1
            subject_ok = False
            continue

        try:
            img = nib.load(file)

            data = img.get_fdata()

            shape = img.shape
            zooms = img.header.get_zooms()[:3]

            nonzero = np.count_nonzero(data)
            maximum = float(np.max(data))
            minimum = float(np.min(data))

            print(
                f"  Echo {echo}: PASS | "
                f"Shape={shape} | "
                f"Voxel={zooms} | "
                f"Non-zero={nonzero} | "
                f"Range={minimum:.1f} to {maximum:.1f}"
            )

            if shape != (256, 256, 192):
                print("     ERROR: Unexpected shape")
                errors += 1
                subject_ok = False

            if not np.allclose(
                zooms,
                (1.0, 1.0, 1.0),
                atol=1e-5
            ):
                print("     ERROR: Unexpected voxel size")
                errors += 1
                subject_ok = False

            if not np.isfinite(data).all():
                print("     ERROR: NaN or Inf detected")
                errors += 1
                subject_ok = False

            total_checked += 1

        except Exception as e:

            print(f"  Echo {echo}: ERROR - {e}")
            errors += 1
            subject_ok = False

    if subject_ok:
        print("  Subject status: PASS")
    else:
        print("  Subject status: CHECK REQUIRED")


print("\n" + "=" * 70)
print("FINAL VERIFICATION SUMMARY")
print("=" * 70)

print("Subjects expected :", 15)
print("Subjects found   :", len(subjects))
print("Files expected   :", 75)
print("Files found      :", len(files))
print("Files checked    :", total_checked)
print("Errors           :", errors)

print("\n" + "=" * 70)

if (
    len(subjects) == 15
    and len(files) == 75
    and total_checked == 75
    and errors == 0
):
    print("STATUS: MASKED DATA VERIFICATION PASSED")
    print("All 75 masked echo volumes are valid.")
else:
    print("STATUS: VERIFICATION FAILED")
    print("Review the errors above before continuing.")

print("=" * 70)