# import os
# import glob
# import nibabel as nib
# from nibabel.orientations import (
#     io_orientation,
#     axcodes2ornt,
#     ornt_transform,
#     apply_orientation,
#     inv_ornt_aff
# )

# INPUT_DIR = r"processed_data\smri\dicom_nifti"
# OUTPUT_DIR = r"processed_data\smri\reoriented"

# os.makedirs(OUTPUT_DIR, exist_ok=True)

# print("=" * 70)
# print("COBRE sMRI BATCH REORIENTATION")
# print("=" * 70)

# files = sorted(
#     glob.glob(os.path.join(INPUT_DIR, "*.nii.gz"))
# )

# print("Input NIfTI files:", len(files))

# successful = []
# failed = []

# for input_path in files:

#     filename = os.path.basename(input_path)
#     subject = filename.replace("_mprage.nii.gz", "")

#     print("\n" + "-" * 70)
#     print("Subject:", subject)

#     try:
#         img = nib.load(input_path)

#         print("Original shape:", img.shape)
#         print("Original orientation:",
#               nib.aff2axcodes(img.affine))

#         # Target orientation: RAS
#         current_ornt = io_orientation(img.affine)
#         target_ornt = axcodes2ornt(("R", "A", "S"))

#         transform = ornt_transform(
#             current_ornt,
#             target_ornt
#         )

#         data = img.get_fdata()
#         reoriented_data = apply_orientation(
#             data,
#             transform
#         )

#         new_affine = img.affine @ inv_ornt_aff(
#             transform,
#             img.shape
#         )

#         output_img = nib.Nifti1Image(
#             reoriented_data.astype("float32"),
#             new_affine,
#             img.header
#         )

#         output_path = os.path.join(
#             OUTPUT_DIR,
#             f"{subject}_reoriented.nii.gz"
#         )

#         nib.save(output_img, output_path)

#         # Verify
#         check = nib.load(output_path)

#         print("New shape:", check.shape)
#         print("New orientation:",
#               nib.aff2axcodes(check.affine))
#         print("Saved:", output_path)

#         successful.append(subject)

#     except Exception as e:

#         print("ERROR:", e)
#         failed.append(subject)


# print("\n" + "=" * 70)
# print("REORIENTATION SUMMARY")
# print("=" * 70)

# print("Total subjects :", len(files))
# print("Successful     :", len(successful))
# print("Failed         :", len(failed))

# if failed:
#     print("\nFailed subjects:")
#     for subject in failed:
#         print(" ", subject)

# print("\n" + "=" * 70)
# print("BATCH REORIENTATION COMPLETED")
# print("=" * 70)

import os
import glob
import nibabel as nib

from nibabel.orientations import (
    io_orientation,
    axcodes2ornt,
    ornt_transform,
    apply_orientation,
    inv_ornt_aff
)

# ================================================================
# COBRE sMRI BATCH REORIENTATION
# ================================================================

INPUT_DIR = r"processed_data\smri\dicom_nifti"
OUTPUT_DIR = r"processed_data\smri\reoriented"

os.makedirs(OUTPUT_DIR, exist_ok=True)

print("=" * 70)
print("COBRE sMRI BATCH REORIENTATION")
print("=" * 70)

# ------------------------------------------------
# Find current MPRAGE NIfTI files
# ------------------------------------------------

files = sorted(
    glob.glob(
        os.path.join(
            INPUT_DIR,
            "A*_mprage.nii.gz"
        )
    )
)

print("MPRAGE NIfTI files found:", len(files))

# ------------------------------------------------
# IMPORTANT:
# We only process files that do NOT already have
# a reoriented output.
#
# Existing ScanData001 outputs remain untouched.
# ------------------------------------------------

to_process = []

for input_path in files:

    filename = os.path.basename(input_path)

    subject = filename.replace(
        "_mprage.nii.gz",
        ""
    )

    output_path = os.path.join(
        OUTPUT_DIR,
        f"{subject}_reoriented.nii.gz"
    )

    if os.path.exists(output_path):

        print(
            "Already reoriented - skipping:",
            subject
        )

    else:

        to_process.append(
            (subject, input_path, output_path)
        )


print("\nNew subjects to process:", len(to_process))

if to_process:

    for subject, _, _ in to_process:
        print("  ", subject)

successful = []
failed = []

# ================================================================
# PROCESS
# ================================================================

for subject, input_path, output_path in to_process:

    print("\n" + "-" * 70)
    print("Subject:", subject)

    try:

        # ------------------------------------------------
        # Load image
        # ------------------------------------------------

        img = nib.load(input_path)

        print(
            "Original shape:",
            img.shape
        )

        original_orientation = nib.aff2axcodes(
            img.affine
        )

        print(
            "Original orientation:",
            original_orientation
        )

        # ------------------------------------------------
        # Target orientation = RAS
        # ------------------------------------------------

        current_ornt = io_orientation(
            img.affine
        )

        target_ornt = axcodes2ornt(
            ("R", "A", "S")
        )

        transform = ornt_transform(
            current_ornt,
            target_ornt
        )

        # ------------------------------------------------
        # Reorient image
        # ------------------------------------------------

        data = img.get_fdata()

        reoriented_data = apply_orientation(
            data,
            transform
        )

        new_affine = (
            img.affine
            @ inv_ornt_aff(
                transform,
                img.shape
            )
        )

        output_img = nib.Nifti1Image(
            reoriented_data.astype("float32"),
            new_affine,
            img.header
        )

        # ------------------------------------------------
        # Save
        # ------------------------------------------------

        nib.save(
            output_img,
            output_path
        )

        # ------------------------------------------------
        # Verify
        # ------------------------------------------------

        check = nib.load(
            output_path
        )

        new_orientation = nib.aff2axcodes(
            check.affine
        )

        print(
            "New shape:",
            check.shape
        )

        print(
            "New orientation:",
            new_orientation
        )

        if new_orientation != ("R", "A", "S"):

            raise RuntimeError(
                "Reorientation verification failed: "
                f"expected RAS, got {new_orientation}"
            )

        print(
            "Saved:",
            output_path
        )

        successful.append(subject)

    except Exception as e:

        print(
            "ERROR:",
            e
        )

        failed.append(subject)


# ================================================================
# SUMMARY
# ================================================================

print("\n" + "=" * 70)
print("REORIENTATION SUMMARY")
print("=" * 70)

print(
    "MPRAGE NIfTIs found :",
    len(files)
)

print(
    "Already completed   :",
    len(files) - len(to_process)
)

print(
    "Processed now       :",
    len(successful)
)

print(
    "Failed              :",
    len(failed)
)

if successful:

    print("\nSuccessfully reoriented:")

    for subject in successful:
        print("  ", subject)

if failed:

    print("\nFailed subjects:")

    for subject in failed:
        print("  ", subject)

print("\n" + "=" * 70)
print("BATCH REORIENTATION COMPLETED")
print("=" * 70)