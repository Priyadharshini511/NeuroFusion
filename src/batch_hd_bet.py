import os
import glob
import subprocess

INPUT_DIR = r"processed_data\smri\n4"
OUTPUT_DIR = r"processed_data\smri\hd_bet"

os.makedirs(OUTPUT_DIR, exist_ok=True)

files = sorted(glob.glob(os.path.join(INPUT_DIR, "A000*_n4.nii.gz")))

print("=" * 70)
print("COBRE sMRI BATCH HD-BET BRAIN EXTRACTION")
print("=" * 70)
print(f"Input NIfTI files: {len(files)}")

successful = 0
skipped = 0
failed = 0

for input_file in files:

    filename = os.path.basename(input_file)
    subject = filename.replace("_n4.nii.gz", "")

    output_file = os.path.join(
        OUTPUT_DIR,
        f"{subject}_brain.nii.gz"
    )

    mask_file = os.path.join(
        OUTPUT_DIR,
        f"{subject}_brain_bet.nii.gz"
    )

    print("\n" + "-" * 70)
    print(f"Subject: {subject}")

    if os.path.exists(output_file) and os.path.exists(mask_file):
        print("HD-BET output already exists.")
        print(f"Skipping: {output_file}")
        skipped += 1
        continue

    command = [
        "hd-bet",
        "-i", input_file,
        "-o", output_file,
        "-device", "cpu",
        "--disable_tta",
        "--save_bet_mask",
        "--verbose"
    ]

    print("Running HD-BET...")
    print("CPU processing - please wait...")

    try:
        result = subprocess.run(command, check=True)

        if os.path.exists(output_file) and os.path.exists(mask_file):
            print(f"Brain saved: {output_file}")
            print(f"Mask saved : {mask_file}")
            successful += 1
        else:
            print("ERROR: Expected HD-BET output files were not found.")
            failed += 1

    except subprocess.CalledProcessError as e:
        print(f"HD-BET failed for {subject}")
        print(f"Return code: {e.returncode}")
        failed += 1

print("\n" + "=" * 70)
print("HD-BET SUMMARY")
print("=" * 70)
print(f"Total subjects : {len(files)}")
print(f"Successful     : {successful}")
print(f"Skipped        : {skipped}")
print(f"Failed         : {failed}")

print("=" * 70)
print("BATCH HD-BET BRAIN EXTRACTION COMPLETED")
print("=" * 70)