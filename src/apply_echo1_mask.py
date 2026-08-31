from pathlib import Path
import nibabel as nib
import numpy as np


# ============================================================
# PATHS
# ============================================================

INPUT_FOLDER = Path("processed_data/smri/mprage_5e")
MASK_FOLDER = Path("processed_data/smri/mprage_5e_bet")
OUTPUT_FOLDER = Path("processed_data/smri/mprage_5e_masked")

OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)


# ============================================================
# SETTINGS
# ============================================================

ECHOES = [1, 2, 3, 4, 5]


print("=" * 70)
print("COBRE MPRAGE 5-ECHO MASK APPLICATION")
print("=" * 70)

print("\nInput folder:")
print(INPUT_FOLDER.resolve())

print("\nMask folder:")
print(MASK_FOLDER.resolve())

print("\nOutput folder:")
print(OUTPUT_FOLDER.resolve())


# ============================================================
# FIND SUBJECTS
# ============================================================

echo1_files = sorted(INPUT_FOLDER.glob("*_echo1.nii.gz"))

if not echo1_files:
    raise FileNotFoundError(
        f"No Echo 1 files found in: {INPUT_FOLDER}"
    )

print("\n" + "-" * 70)
print("SUBJECTS FOUND")
print("-" * 70)

subjects = []

for echo1_file in echo1_files:
    subject_id = echo1_file.name.replace("_echo1.nii.gz", "")
    subjects.append(subject_id)
    print(" ", subject_id)

print(f"\nTotal subjects: {len(subjects)}")


# ============================================================
# PROCESS EACH SUBJECT
# ============================================================

successful = 0
failed = 0

for index, subject_id in enumerate(subjects, start=1):

    print("\n" + "=" * 70)
    print(f"SUBJECT {index}/{len(subjects)}: {subject_id}")
    print("=" * 70)

    # --------------------------------------------------------
    # Locate Echo 1 HD-BET mask
    # --------------------------------------------------------

    mask_file = MASK_FOLDER / f"{subject_id}_echo1_bet_bet.nii.gz"

    print("\nChecking mask:")
    print(" ", mask_file)

    if not mask_file.exists():
        print("ERROR: Mask not found.")
        failed += 1
        continue

    # --------------------------------------------------------
    # Load mask
    # --------------------------------------------------------

    try:
        mask_img = nib.load(mask_file)
        mask = mask_img.get_fdata()

        print("Mask shape:", mask.shape)
        print("Mask voxel size:", mask_img.header.get_zooms()[:3])

        # Convert mask to binary
        mask = mask > 0

    except Exception as e:
        print("ERROR loading mask:", e)
        failed += 1
        continue

    subject_success = True

    # --------------------------------------------------------
    # Apply same mask to all five echoes
    # --------------------------------------------------------

    for echo in ECHOES:

        input_file = INPUT_FOLDER / f"{subject_id}_echo{echo}.nii.gz"

        output_file = (
            OUTPUT_FOLDER /
            f"{subject_id}_echo{echo}_masked.nii.gz"
        )

        print("\n" + "-" * 70)
        print(f"ECHO {echo}")
        print("-" * 70)

        print("Input:")
        print(" ", input_file)

        print("Output:")
        print(" ", output_file)

        # ----------------------------------------------------
        # Check input
        # ----------------------------------------------------

        if not input_file.exists():
            print("ERROR: Input Echo file not found.")
            subject_success = False
            continue

        # ----------------------------------------------------
        # Load echo
        # ----------------------------------------------------

        try:
            echo_img = nib.load(input_file)
            echo_data = echo_img.get_fdata()

            print("Echo shape:", echo_data.shape)
            print(
                "Echo voxel size:",
                echo_img.header.get_zooms()[:3]
            )

        except Exception as e:
            print("ERROR loading Echo:", e)
            subject_success = False
            continue

        # ----------------------------------------------------
        # Verify geometry
        # ----------------------------------------------------

        if echo_data.shape != mask.shape:

            print(
                "ERROR: Echo and mask shapes do not match!"
            )

            print("Echo :", echo_data.shape)
            print("Mask :", mask.shape)

            subject_success = False
            continue

        if not np.allclose(
            echo_img.affine,
            mask_img.affine,
            atol=1e-5
        ):

            print(
                "ERROR: Echo and mask affine matrices do not match!"
            )

            subject_success = False
            continue

        # ----------------------------------------------------
        # Apply mask
        # ----------------------------------------------------

        masked_data = echo_data * mask

        # ----------------------------------------------------
        # Verification
        # ----------------------------------------------------

        original_nonzero = np.count_nonzero(echo_data)
        masked_nonzero = np.count_nonzero(masked_data)

        print("\nMask application:")
        print("Original non-zero voxels:", original_nonzero)
        print("Masked non-zero voxels  :", masked_nonzero)

        print(
            "Original maximum:",
            float(np.max(echo_data))
        )

        print(
            "Masked maximum:",
            float(np.max(masked_data))
        )

        # ----------------------------------------------------
        # Preserve original image geometry
        # ----------------------------------------------------

        masked_img = nib.Nifti1Image(
            masked_data.astype(np.float32),
            echo_img.affine,
            echo_img.header.copy()
        )

        # ----------------------------------------------------
        # Save
        # ----------------------------------------------------

        nib.save(masked_img, output_file)

        if output_file.exists():

            print("\nSaved successfully.")

        else:

            print("\nERROR: Output file was not created.")
            subject_success = False

    # --------------------------------------------------------
    # Subject result
    # --------------------------------------------------------

    if subject_success:

        successful += 1
        print(
            f"\nSUCCESS: {subject_id} "
            "— all five echoes masked."
        )

    else:

        failed += 1
        print(
            f"\nFAILED/PARTIAL: {subject_id}"
        )


# ============================================================
# FINAL SUMMARY
# ============================================================

print("\n" + "=" * 70)
print("MASK APPLICATION SUMMARY")
print("=" * 70)

print(f"Total subjects : {len(subjects)}")
print(f"Successful     : {successful}")
print(f"Failed/partial : {failed}")

print("\nOutput folder:")
print(OUTPUT_FOLDER.resolve())

print("\nExpected:")
print(f"  {len(subjects)} subjects × 5 echoes")
print(f"  = {len(subjects) * 5} masked NIfTI files")

print("\n" + "=" * 70)

if failed == 0:
    print("STATUS: ALL FIVE ECHOES MASKED SUCCESSFULLY")
else:
    print("STATUS: SOME SUBJECTS/FILES NEED ATTENTION")

print("=" * 70)