from pathlib import Path
import subprocess
import sys


# ==============================================================
# COBRE MPRAGE 5-ECHO
# HD-BET BRAIN EXTRACTION - ECHO 1
# ==============================================================

NIFTI_FOLDER = Path("processed_data/smri/mprage_5e")
BET_FOLDER = Path("processed_data/smri/mprage_5e_bet")

BET_FOLDER.mkdir(parents=True, exist_ok=True)


print("=" * 70)
print("COBRE MPRAGE HD-BET BATCH PROCESSING")
print("=" * 70)

print()
print("Input folder:")
print(NIFTI_FOLDER.resolve())

print()
print("Output folder:")
print(BET_FOLDER.resolve())


# --------------------------------------------------------------
# FIND ALL ECHO 1 FILES
# --------------------------------------------------------------

echo1_files = sorted(NIFTI_FOLDER.glob("*_echo1.nii.gz"))

if not echo1_files:
    raise FileNotFoundError(
        f"No Echo 1 NIfTI files found in:\n{NIFTI_FOLDER.resolve()}"
    )


print()
print("-" * 70)
print("ECHO 1 FILES FOUND")
print("-" * 70)

for f in echo1_files:
    print(" ", f.name)

print()
print(f"Total Echo 1 subjects found: {len(echo1_files)}")


# --------------------------------------------------------------
# PROCESS EACH SUBJECT
# --------------------------------------------------------------

processed = []
skipped = []
failed = []


for index, input_file in enumerate(echo1_files, start=1):

    subject = input_file.name.replace("_echo1.nii.gz", "")

    output_file = BET_FOLDER / f"{subject}_echo1_bet.nii.gz"
    mask_file = BET_FOLDER / f"{subject}_echo1_bet_bet.nii.gz"

    print()
    print("=" * 70)
    print(f"SUBJECT {index}/{len(echo1_files)}: {subject}")
    print("=" * 70)

    print("Input:")
    print(f"  {input_file}")

    print("Expected brain-extracted output:")
    print(f"  {output_file}")

    print("Expected mask:")
    print(f"  {mask_file}")

    # ----------------------------------------------------------
    # ALREADY COMPLETED?
    # ----------------------------------------------------------

    if output_file.exists() and mask_file.exists():

        print()
        print("HD-BET output already exists.")
        print("Skipping this subject.")

        skipped.append(subject)
        continue

    # ----------------------------------------------------------
    # RUN HD-BET
    # ----------------------------------------------------------

    command = [
        "hd-bet",
        "-i",
        str(input_file),
        "-o",
        str(output_file),
        "-device",
        "cpu",
        "--disable_tta",
        "--save_bet_mask",
    ]

    print()
    print("Running HD-BET:")
    print(" ".join(command))

    try:

        result = subprocess.run(
            command,
            check=False
        )

        if result.returncode != 0:

            print()
            print(f"HD-BET FAILED for {subject}")
            print(f"Return code: {result.returncode}")

            failed.append(subject)
            continue

    except FileNotFoundError:

        print()
        print("ERROR: 'hd-bet' command was not found.")
        print()
        print("Make sure the .venv is activated and HD-BET is installed.")

        sys.exit(1)

    # ----------------------------------------------------------
    # VERIFY OUTPUTS
    # ----------------------------------------------------------

    print()
    print("Verifying HD-BET outputs...")

    if output_file.exists():
        print(f"  Brain-extracted image: FOUND")
    else:
        print(f"  Brain-extracted image: MISSING")

    if mask_file.exists():
        print(f"  Brain mask: FOUND")
    else:
        print(f"  Brain mask: MISSING")

    if output_file.exists() and mask_file.exists():

        print()
        print(f"HD-BET completed successfully: {subject}")
        processed.append(subject)

    else:

        print()
        print(f"HD-BET output verification FAILED: {subject}")
        failed.append(subject)


# --------------------------------------------------------------
# FINAL SUMMARY
# --------------------------------------------------------------

print()
print()
print("=" * 70)
print("HD-BET BATCH PROCESSING SUMMARY")
print("=" * 70)

print(f"Total Echo 1 subjects found : {len(echo1_files)}")
print(f"Successfully processed      : {len(processed)}")
print(f"Already completed/skipped   : {len(skipped)}")
print(f"Failed                      : {len(failed)}")

print()
print("Output directory:")
print(f"  {BET_FOLDER.resolve()}")


if processed:

    print()
    print("Successfully processed:")

    for subject in processed:
        print(f"   {subject}")


if skipped:

    print()
    print("Skipped because output already existed:")

    for subject in skipped:
        print(f"   {subject}")


if failed:

    print()
    print("FAILED subjects:")

    for subject in failed:
        print(f"   {subject}")


print()
print("=" * 70)

if failed:
    print("STATUS: HD-BET COMPLETED WITH FAILURES")
else:
    print("STATUS: HD-BET ECHO 1 PROCESSING COMPLETED SUCCESSFULLY")

print("=" * 70)