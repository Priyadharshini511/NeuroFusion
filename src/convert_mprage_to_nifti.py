# # # import os
# # # import glob
# # # import SimpleITK as sitk

# # # ROOT = r"temp_folder\human\dicom\triotim\vcalhoun\cobre_07325"
# # # OUTPUT = r"processed_data\smri\dicom_nifti"

# # # # One session per subject.
# # # # Session 1 is preferred when available.
# # # SUBJECTS = {
# # #     "A00000300": "Session_2",
# # #     "A00002198": "Session_1",
# # #     "A00003150": "Session_1",
# # #     "A00004087": "Session_1",
# # #     "A00007409": "Session_1",
# # #     "A00009946": "Session_1",
# # #     "A00010150": "Session_1",
# # #     "A00010684": "Session_1",
# # #     "A00011265": "Session_1",
# # #     "A00011725": "Session_2",
# # #     "A00012995": "Session_1",
# # #     "A00013140": "Session_1",
# # #     "A00013363": "Session_1",
# # #     "A00013816": "Session_1",
# # #     "A00014120": "Session_1",
# # #     "A00014225": "Session_1",
# # #     "A00014522": "Session_1",
# # #     "A00014839": "Session_1",
# # #     "A00014898": "Session_2",
# # #     "A00015759": "Session_1",
# # #     "A00015826": "Session_1",
# # # }

# # # os.makedirs(OUTPUT, exist_ok=True)

# # # print("=" * 70)
# # # print("COBRE MPRAGE DICOM → NIFTI CONVERSION")
# # # print("=" * 70)

# # # successful = []
# # # failed = []

# # # for subject, session in SUBJECTS.items():

# # #     print("\n" + "-" * 70)
# # #     print("Subject :", subject)
# # #     print("Session :", session)

# # #     session_path = os.path.join(ROOT, subject, session)

# # #     if not os.path.isdir(session_path):
# # #         print("ERROR: Session folder not found")
# # #         failed.append(subject)
# # #         continue

# # #     # Find MPRAGE series
# # #     series_dirs = [
# # #         d for d in os.listdir(session_path)
# # #         if "mprage_5e_RMS" in d
# # #         and os.path.isdir(os.path.join(session_path, d))
# # #     ]

# # #     if not series_dirs:
# # #         print("ERROR: MPRAGE series not found")
# # #         failed.append(subject)
# # #         continue

# # #     # There should normally be exactly one
# # #     series_dir = os.path.join(session_path, series_dirs[0])

# # #     dicom_files = glob.glob(os.path.join(series_dir, "*"))

# # #     print("Series  :", series_dirs[0])
# # #     print("DICOMs  :", len(dicom_files))

# # #     if len(dicom_files) < 100:
# # #         print("WARNING: Unexpectedly small number of DICOM files")
# # #         failed.append(subject)
# # #         continue

# # #     try:
# # #         reader = sitk.ImageSeriesReader()

# # #         series_IDs = reader.GetGDCMSeriesIDs(series_dir)

# # #         if not series_IDs:
# # #             print("ERROR: No DICOM series detected by SimpleITK")
# # #             failed.append(subject)
# # #             continue

# # #         # Use the first detected series
# # #         series_files = reader.GetGDCMSeriesFileNames(
# # #             series_dir,
# # #             series_IDs[0]
# # #         )

# # #         reader.SetFileNames(series_files)

# # #         image = reader.Execute()

# # #         output_path = os.path.join(
# # #             OUTPUT,
# # #             f"{subject}_mprage.nii.gz"
# # #         )

# # #         sitk.WriteImage(image, output_path)

# # #         print("NIfTI saved:", output_path)
# # #         print("Size      :", image.GetSize())
# # #         print("Spacing   :", image.GetSpacing())

# # #         successful.append(subject)

# # #     except Exception as e:
# # #         print("ERROR:", e)
# # #         failed.append(subject)


# # # print("\n" + "=" * 70)
# # # print("CONVERSION SUMMARY")
# # # print("=" * 70)

# # # print("Total subjects :", len(SUBJECTS))
# # # print("Successful     :", len(successful))
# # # print("Failed         :", len(failed))

# # # if successful:
# # #     print("\nSuccessful subjects:")
# # #     for s in successful:
# # #         print("  ", s)

# # # if failed:
# # #     print("\nFailed subjects:")
# # #     for s in failed:
# # #         print("  ", s)

# # # print("\n" + "=" * 70)
# # # print("DICOM → NIFTI CONVERSION COMPLETED")
# # # print("=" * 70)

# # import os
# # import glob
# # import SimpleITK as sitk

# # # ================================================================
# # # COBRE MPRAGE DICOM -> NIFTI CONVERSION
# # # ================================================================

# # ROOT = r"temp_folder\human\dicom\triotim\vcalhoun\cobre_07325"
# # OUTPUT = r"processed_data\smri\dicom_nifti"

# # os.makedirs(OUTPUT, exist_ok=True)

# # print("=" * 70)
# # print("COBRE MPRAGE DICOM -> NIFTI CONVERSION")
# # print("=" * 70)

# # # ------------------------------------------------
# # # Automatically detect subjects in current dataset
# # # ------------------------------------------------

# # subjects = sorted(
# #     d for d in os.listdir(ROOT)
# #     if os.path.isdir(os.path.join(ROOT, d))
# #     and d.startswith("A")
# # )

# # print("\nSubjects detected:", len(subjects))

# # for subject in subjects:
# #     print("  ", subject)

# # successful = []
# # failed = []
# # skipped = []

# # # ================================================================
# # # PROCESS EACH SUBJECT
# # # ================================================================

# # for subject in subjects:

# #     print("\n" + "-" * 70)
# #     print("Subject:", subject)

# #     subject_path = os.path.join(ROOT, subject)

# #     # ------------------------------------------------
# #     # Find available sessions
# #     # ------------------------------------------------

# #     sessions = []

# #     for session in ["Session_1", "Session_2"]:
# #         session_path = os.path.join(subject_path, session)

# #         if os.path.isdir(session_path):
# #             sessions.append(session)

# #     if not sessions:
# #         print("ERROR: No Session_1 or Session_2 found")
# #         failed.append(subject)
# #         continue

# #     # ------------------------------------------------
# #     # Prefer Session_1
# #     # ------------------------------------------------

# #     preferred_sessions = []

# #     if "Session_1" in sessions:
# #         preferred_sessions.append("Session_1")

# #     if "Session_2" in sessions:
# #         preferred_sessions.append("Session_2")

# #     selected_session = None
# #     selected_series = None

# #     # ------------------------------------------------
# #     # Find mprage_5e_RMS
# #     # ------------------------------------------------

# #     for session in preferred_sessions:

# #         session_path = os.path.join(
# #             subject_path,
# #             session
# #         )

# #         series_dirs = [
# #             d for d in os.listdir(session_path)
# #             if "mprage_5e_RMS" in d
# #             and os.path.isdir(
# #                 os.path.join(session_path, d)
# #             )
# #         ]

# #         if series_dirs:
# #             selected_session = session
# #             selected_series = sorted(series_dirs)[0]
# #             break

# #     # ------------------------------------------------
# #     # Check whether RMS series was found
# #     # ------------------------------------------------

# #     if selected_session is None:

# #         print("ERROR: mprage_5e_RMS series not found")
# #         failed.append(subject)
# #         continue

# #     series_path = os.path.join(
# #         ROOT,
# #         subject,
# #         selected_session,
# #         selected_series
# #     )

# #     dicom_files = [
# #         f for f in glob.glob(
# #             os.path.join(series_path, "*")
# #         )
# #         if os.path.isfile(f)
# #     ]

# #     print("Session :", selected_session)
# #     print("Series  :", selected_series)
# #     print("DICOMs  :", len(dicom_files))

# #     # ------------------------------------------------
# #     # Basic sanity check
# #     # ------------------------------------------------

# #     if len(dicom_files) < 100:

# #         print(
# #             "WARNING: Unexpectedly small number "
# #             "of DICOM files"
# #         )

# #         failed.append(subject)
# #         continue

# #     # ------------------------------------------------
# #     # Output
# #     # ------------------------------------------------

# #     output_path = os.path.join(
# #         OUTPUT,
# #         f"{subject}_mprage.nii.gz"
# #     )

# #     if os.path.exists(output_path):

# #         print("NIfTI already exists.")
# #         print("Skipping:", output_path)

# #         skipped.append(subject)
# #         continue

# #     # ------------------------------------------------
# #     # DICOM -> NIfTI
# #     # ------------------------------------------------

# #     try:

# #         reader = sitk.ImageSeriesReader()

# #         series_IDs = reader.GetGDCMSeriesIDs(
# #             series_path
# #         )

# #         if not series_IDs:

# #             print(
# #                 "ERROR: SimpleITK could not detect "
# #                 "a DICOM series"
# #             )

# #             failed.append(subject)
# #             continue

# #         # Usually only one series exists inside
# #         # the selected RMS directory.
# #         series_files = reader.GetGDCMSeriesFileNames(
# #             series_path,
# #             series_IDs[0]
# #         )

# #         print(
# #             "DICOM files used by SimpleITK:",
# #             len(series_files)
# #         )

# #         reader.SetFileNames(series_files)

# #         image = reader.Execute()

# #         # ------------------------------------------------
# #         # Save NIfTI
# #         # ------------------------------------------------

# #         sitk.WriteImage(
# #             image,
# #             output_path,
# #             useCompression=True
# #         )

# #         print("\nNIfTI saved:")
# #         print(output_path)

# #         print("Size    :", image.GetSize())
# #         print("Spacing :", image.GetSpacing())
# #         print("Origin  :", image.GetOrigin())

# #         successful.append(subject)

# #     except Exception as e:

# #         print("ERROR:", e)
# #         failed.append(subject)


# # # ================================================================
# # # SUMMARY
# # # ================================================================

# # print("\n" + "=" * 70)
# # print("DICOM -> NIFTI CONVERSION SUMMARY")
# # print("=" * 70)

# # print("Total subjects :", len(subjects))
# # print("Successful     :", len(successful))
# # print("Skipped        :", len(skipped))
# # print("Failed         :", len(failed))

# # if successful:

# #     print("\nSuccessful:")
# #     for subject in successful:
# #         print("  ", subject)

# # if skipped:

# #     print("\nSkipped:")
# #     for subject in skipped:
# #         print("  ", subject)

# # if failed:

# #     print("\nFailed:")
# #     for subject in failed:
# #         print("  ", subject)

# # print("\n" + "=" * 70)
# # print("DICOM -> NIFTI CONVERSION COMPLETED")
# # print("=" * 70)

# import os
# import glob
# import SimpleITK as sitk

# # ================================================================
# # COBRE MPRAGE DICOM -> NIFTI CONVERSION
# # CURRENT DATASET: cobre_07325
# # ================================================================

# ROOT = r"temp_folder\human\dicom\triotim\vcalhoun\cobre_07325"
# OUTPUT = r"processed_data\smri\dicom_nifti"

# os.makedirs(OUTPUT, exist_ok=True)

# print("=" * 70)
# print("COBRE MPRAGE DICOM -> NIFTI CONVERSION")
# print("=" * 70)

# # ------------------------------------------------
# # Explicitly selected VALID MPRAGE subjects
# # ------------------------------------------------

# SUBJECTS = {
#     "A00024372": ("Session_1", "mprage_5e_RMS_0003"),
#     "A00024446": ("Session_1", "mprage_5e_RMS_0003"),
#     "A00024535": ("Session_1", "mprage_5e_RMS_0003"),
#     "A00027487": ("Session_1", "mprage_5e_RMS_0004"),
#     "A00028406": ("Session_1", "mprage_5e_RMS_0004"),
#     "A00028409": ("Session_1", "mprage_5e_RMS_0004"),
#     "A00029226": ("Session_1", "mprage_5e_RMS_0004"),
#     "A00029452": ("Session_1", "mprage_5e_RMS_0004"),
#     "A00031478": ("Session_1", "mprage_5e_RMS_0004"),
#     "A00031764": ("Session_1", "mprage_5e_RMS_0004"),
#     "A00033214": ("Session_1", "mprage_5e_RMS_0004"),
#     "A00037564": ("Session_1", "mprage_5e_RMS_0004"),
#     "A00037665": ("Session_1", "mprage_5e_RMS_0004"),
# }

# print("\nSelected subjects:", len(SUBJECTS))

# for subject, (session, series) in SUBJECTS.items():
#     print(f"  {subject} -> {session} -> {series}")

# successful = []
# skipped = []
# failed = []

# # ================================================================
# # PROCESS EACH SELECTED SUBJECT
# # ================================================================

# for subject, (session, series) in SUBJECTS.items():

#     print("\n" + "-" * 70)
#     print("Subject:", subject)
#     print("Session:", session)
#     print("Series :", series)

#     # ------------------------------------------------
#     # Construct exact MPRAGE path
#     # ------------------------------------------------

#     series_path = os.path.join(
#         ROOT,
#         subject,
#         session,
#         series
#     )

#     if not os.path.isdir(series_path):

#         print("ERROR: MPRAGE series folder not found:")
#         print(series_path)

#         failed.append(subject)
#         continue

#     # ------------------------------------------------
#     # Find files
#     # ------------------------------------------------

#     dicom_files = [
#         f for f in glob.glob(
#             os.path.join(series_path, "*")
#         )
#         if os.path.isfile(f)
#     ]

#     print("DICOM files found:", len(dicom_files))

#     if len(dicom_files) != 192:

#         print(
#             "WARNING: Expected 192 DICOM files "
#             "for this MPRAGE series."
#         )

#         failed.append(subject)
#         continue

#     # ------------------------------------------------
#     # Output path
#     # ------------------------------------------------

#     output_path = os.path.join(
#         OUTPUT,
#         f"{subject}_mprage.nii.gz"
#     )

#     if os.path.exists(output_path):

#         print("\nNIfTI already exists.")
#         print("Skipping:", output_path)

#         skipped.append(subject)
#         continue

#     # ------------------------------------------------
#     # DICOM -> NIfTI
#     # ------------------------------------------------

#     try:

#         reader = sitk.ImageSeriesReader()

#         series_IDs = reader.GetGDCMSeriesIDs(
#             series_path
#         )

#         if not series_IDs:

#             print(
#                 "ERROR: SimpleITK could not detect "
#                 "a DICOM series."
#             )

#             failed.append(subject)
#             continue

#         print(
#             "SimpleITK DICOM series detected:",
#             len(series_IDs)
#         )

#         # ------------------------------------------------
#         # Make sure exactly one series is present
#         # ------------------------------------------------

#         if len(series_IDs) != 1:

#             print(
#                 "ERROR: Expected exactly one DICOM "
#                 "series inside the selected folder."
#             )

#             failed.append(subject)
#             continue

#         series_files = reader.GetGDCMSeriesFileNames(
#             series_path,
#             series_IDs[0]
#         )

#         print(
#             "DICOM files used by SimpleITK:",
#             len(series_files)
#         )

#         if len(series_files) != 192:

#             print(
#                 "ERROR: SimpleITK did not return "
#                 "192 DICOM files."
#             )

#             failed.append(subject)
#             continue

#         reader.SetFileNames(series_files)

#         image = reader.Execute()

#         # ------------------------------------------------
#         # Verify expected geometry
#         # ------------------------------------------------

#         print("\nConverted image geometry:")

#         print("Size    :", image.GetSize())
#         print("Spacing :", image.GetSpacing())
#         print("Origin  :", image.GetOrigin())

#         expected_size = (256, 256, 192)

#         if image.GetSize() != expected_size:

#             print(
#                 "ERROR: Unexpected image size."
#             )

#             failed.append(subject)
#             continue

#         # ------------------------------------------------
#         # Save NIfTI
#         # ------------------------------------------------

#         sitk.WriteImage(
#             image,
#             output_path,
#             useCompression=True
#         )

#         print("\nNIfTI saved:")
#         print(output_path)

#         successful.append(subject)

#     except Exception as e:

#         print("\nERROR:", str(e))
#         failed.append(subject)


# # ================================================================
# # SUMMARY
# # ================================================================

# print("\n" + "=" * 70)
# print("DICOM -> NIFTI CONVERSION SUMMARY")
# print("=" * 70)

# print("Selected subjects :", len(SUBJECTS))
# print("Successful        :", len(successful))
# print("Skipped           :", len(skipped))
# print("Failed            :", len(failed))

# if successful:

#     print("\nSuccessful:")
#     for subject in successful:
#         print("  ", subject)

# if skipped:

#     print("\nSkipped:")
#     for subject in skipped:
#         print("  ", subject)

# if failed:

#     print("\nFailed:")
#     for subject in failed:
#         print("  ", subject)

# print("\n" + "=" * 70)

# if len(failed) == 0:
#     print("DICOM -> NIFTI CONVERSION COMPLETED SUCCESSFULLY")
# else:
#     print("DICOM -> NIFTI CONVERSION COMPLETED WITH ERRORS")

# print("=" * 70)

import os
import glob
import argparse
import SimpleITK as sitk
import pydicom


# ================================================================
# COBRE MPRAGE DICOM -> NIFTI CONVERSION
#
# Purpose:
#   Automatically discover valid mprage_5e series and convert them
#   to NIfTI.
#
# Important:
#   - No hardcoded subject IDs
#   - No hardcoded session names
#   - No hardcoded series numbers
#   - No hardcoded DICOM slice count
#   - Supports mprage_5e_0003, _0005, _0013, etc.
#   - Supports RMS and non-RMS MPRAGE series
#   - Existing valid outputs are NOT overwritten
#   - All generated files go under processed_data
#   - Multiple MPRAGE candidates are NOT silently selected
# ================================================================


print("=" * 80)
print("COBRE MPRAGE DICOM -> NIFTI CONVERSION")
print("=" * 80)


# ----------------------------------------------------------------
# Command-line arguments
# ----------------------------------------------------------------

parser = argparse.ArgumentParser(
    description=(
        "Automatically discover and convert COBRE mprage_5e "
        "DICOM series to NIfTI."
    )
)

parser.add_argument(
    "--root",
    type=str,
    default=None,
    help="Extracted COBRE dataset root."
)

parser.add_argument(
    "--output",
    type=str,
    default=None,
    help="Output directory for converted NIfTI files."
)

args = parser.parse_args()


# ----------------------------------------------------------------
# Dataset root
# ----------------------------------------------------------------

if args.root is not None:

    ROOT = os.path.abspath(args.root)

else:

    ROOT = os.path.abspath(
        os.path.join(
            "temp_folder",
            "human",
            "dicom",
            "triotim",
            "vcalhoun",
            "cobre_07325"
        )
    )


# ----------------------------------------------------------------
# Output directory
# ----------------------------------------------------------------

if args.output is not None:

    OUTPUT = os.path.abspath(args.output)

else:

    OUTPUT = os.path.abspath(
        os.path.join(
            "processed_data",
            "smri",
            "dicom_nifti"
        )
    )


os.makedirs(
    OUTPUT,
    exist_ok=True
)


print("\nInput dataset:")
print(ROOT)

print("\nOutput directory:")
print(OUTPUT)


# ----------------------------------------------------------------
# Verify input root
# ----------------------------------------------------------------

if not os.path.isdir(ROOT):

    raise FileNotFoundError(
        f"\nDataset root not found:\n{ROOT}\n\n"
        "Use --root to specify the extracted dataset."
    )


# ================================================================
# DISCOVER SUBJECTS
# ================================================================

subjects = sorted(
    [
        name
        for name in os.listdir(ROOT)
        if os.path.isdir(
            os.path.join(ROOT, name)
        )
        and name.upper().startswith("A")
    ]
)


print("\nSubjects detected:", len(subjects))

for subject in subjects:

    print("  ", subject)


if not subjects:

    raise RuntimeError(
        "No COBRE subject folders detected."
    )


# ================================================================
# DISCOVER MPRAGE SERIES
# ================================================================

print("\n" + "=" * 80)
print("DISCOVERING MPRAGE 5e SERIES")
print("=" * 80)


subject_candidates = {}

total_candidates = 0


for subject in subjects:

    subject_path = os.path.join(
        ROOT,
        subject
    )

    candidates = []


    # ------------------------------------------------------------
    # Search recursively through subject
    # ------------------------------------------------------------

    for current_root, dirs, files in os.walk(
        subject_path
    ):

        for directory in dirs:

            if "mprage_5e" not in directory.lower():

                continue


            series_path = os.path.join(
                current_root,
                directory
            )


            dicom_files = [
                f
                for f in glob.glob(
                    os.path.join(
                        series_path,
                        "*"
                    )
                )
                if os.path.isfile(f)
            ]


            if not dicom_files:

                continue


            # ----------------------------------------------------
            # Verify that the directory actually contains DICOM
            # ----------------------------------------------------

            try:

                ds = pydicom.dcmread(
                    dicom_files[0],
                    stop_before_pixels=True
                )

            except Exception:

                print(
                    "\nWARNING: Could not read candidate:"
                )

                print(
                    series_path
                )

                continue


            # ----------------------------------------------------
            # Store candidate information
            # ----------------------------------------------------

            candidates.append(
                {
                    "session": os.path.basename(
                        os.path.dirname(
                            series_path
                        )
                    ),
                    "series": directory,
                    "path": series_path,
                    "files": dicom_files,
                    "description": getattr(
                        ds,
                        "SeriesDescription",
                        "N/A"
                    ),
                    "protocol": getattr(
                        ds,
                        "ProtocolName",
                        "N/A"
                    ),
                    "series_number": getattr(
                        ds,
                        "SeriesNumber",
                        "N/A"
                    ),
                    "rows": getattr(
                        ds,
                        "Rows",
                        "N/A"
                    ),
                    "columns": getattr(
                        ds,
                        "Columns",
                        "N/A"
                    ),
                }
            )


    subject_candidates[subject] = candidates

    total_candidates += len(candidates)


# ----------------------------------------------------------------
# Print discovered candidates
# ----------------------------------------------------------------

for subject in subjects:

    candidates = subject_candidates[subject]


    print("\n" + "-" * 80)
    print("Subject:", subject)
    print("MPRAGE candidates:", len(candidates))


    for candidate in candidates:

        print(
            "\n  Session :",
            candidate["session"]
        )

        print(
            "  Series  :",
            candidate["series"]
        )

        print(
            "  Files   :",
            len(candidate["files"])
        )

        print(
            "  Description:",
            candidate["description"]
        )

        print(
            "  Protocol:",
            candidate["protocol"]
        )

        print(
            "  Series number:",
            candidate["series_number"]
        )

        print(
            "  Dimensions:",
            candidate["rows"],
            "x",
            candidate["columns"]
        )


print(
    "\nTotal MPRAGE candidates:",
    total_candidates
)


# ================================================================
# CONVERSION
# ================================================================

print("\n" + "=" * 80)
print("STARTING MPRAGE DICOM -> NIFTI CONVERSION")
print("=" * 80)


successful = []
skipped = []
review = []
failed = []


for subject in subjects:

    candidates = subject_candidates[subject]


    print("\n" + "-" * 80)
    print("Subject:", subject)
    print("-" * 80)


    # ------------------------------------------------------------
    # No MPRAGE
    # ------------------------------------------------------------

    if len(candidates) == 0:

        print(
            "STATUS: FAILED - No MPRAGE candidate found."
        )

        failed.append(subject)

        continue


    # ------------------------------------------------------------
    # Multiple MPRAGE candidates
    #
    # Do NOT silently choose one.
    # ------------------------------------------------------------

    if len(candidates) > 1:

        print(
            "STATUS: REVIEW - Multiple MPRAGE candidates found."
        )

        for candidate in candidates:

            print(
                "  Candidate:",
                candidate["session"],
                "->",
                candidate["series"],
                "| Files:",
                len(candidate["files"])
            )

        review.append(subject)

        continue


    # ------------------------------------------------------------
    # Exactly one candidate
    # ------------------------------------------------------------

    candidate = candidates[0]

    session = candidate["session"]
    series = candidate["series"]
    series_path = candidate["path"]
    dicom_files = candidate["files"]


    print(
        "Session:",
        session
    )

    print(
        "Series:",
        series
    )

    print(
        "DICOM files:",
        len(dicom_files)
    )


    # ------------------------------------------------------------
    # Output path
    # ------------------------------------------------------------

    output_path = os.path.join(
        OUTPUT,
        f"{subject}_mprage.nii.gz"
    )


    # ------------------------------------------------------------
    # Existing output
    # ------------------------------------------------------------

    if os.path.exists(output_path):

        print(
            "\nNIfTI already exists."
        )

        print(
            "Existing file:",
            output_path
        )

        print(
            "STATUS: SKIPPED"
        )

        skipped.append(subject)

        continue


    # ============================================================
    # SimpleITK DICOM SERIES
    # ============================================================

    try:

        reader = sitk.ImageSeriesReader()


        series_ids = (
            reader.GetGDCMSeriesIDs(
                series_path
            )
        )


        if not series_ids:

            print(
                "ERROR: SimpleITK could not detect "
                "a DICOM series."
            )

            failed.append(subject)

            continue


        print(
            "SimpleITK series detected:",
            len(series_ids)
        )


        # --------------------------------------------------------
        # The selected directory should contain one DICOM series
        # --------------------------------------------------------

        if len(series_ids) != 1:

            print(
                "ERROR: Expected exactly one DICOM "
                "series inside selected folder."
            )

            failed.append(subject)

            continue


        series_files = (
            reader.GetGDCMSeriesFileNames(
                series_path,
                series_ids[0]
            )
        )


        print(
            "DICOM files used by SimpleITK:",
            len(series_files)
        )


        if len(series_files) == 0:

            print(
                "ERROR: SimpleITK returned zero files."
            )

            failed.append(subject)

            continue


        # --------------------------------------------------------
        # Important:
        # Do NOT assume 192 or 960.
        #
        # We accept the complete detected series.
        # --------------------------------------------------------

        reader.SetFileNames(
            series_files
        )


        print(
            "\nReading DICOM series..."
        )


        image = reader.Execute()


        # ========================================================
        # VERIFY CONVERTED IMAGE
        # ========================================================

        print(
            "\nConverted image geometry:"
        )

        print(
            "Size    :",
            image.GetSize()
        )

        print(
            "Spacing :",
            image.GetSpacing()
        )

        print(
            "Origin  :",
            image.GetOrigin()
        )

        print(
            "Direction:",
            image.GetDirection()
        )


        # --------------------------------------------------------
        # Basic dimensional validation
        # --------------------------------------------------------

        size = image.GetSize()


        if len(size) != 3:

            print(
                "ERROR: Converted image is not 3D."
            )

            failed.append(subject)

            continue


        if size[0] <= 0 or size[1] <= 0 or size[2] <= 0:

            print(
                "ERROR: Invalid image dimensions."
            )

            failed.append(subject)

            continue


        # --------------------------------------------------------
        # Expected in-plane dimensions
        # --------------------------------------------------------

        if size[0] != 256 or size[1] != 256:

            print(
                "WARNING: In-plane dimensions are not 256 x 256."
            )

            print(
                "Actual:",
                size[0],
                "x",
                size[1]
            )


        # --------------------------------------------------------
        # Verify number of slices against detected image
        # --------------------------------------------------------

        print(
            "Number of slices in converted image:",
            size[2]
        )


        if size[2] <= 1:

            print(
                "ERROR: Insufficient number of slices."
            )

            failed.append(subject)

            continue


        # ========================================================
        # SAVE NIFTI
        # ========================================================

        print(
            "\nSaving NIfTI..."
        )


        sitk.WriteImage(
            image,
            output_path,
            useCompression=True
        )


        # --------------------------------------------------------
        # Verify output exists
        # --------------------------------------------------------

        if not os.path.exists(output_path):

            print(
                "ERROR: Output file was not created."
            )

            failed.append(subject)

            continue


        # --------------------------------------------------------
        # Re-open output for verification
        # --------------------------------------------------------

        saved_image = sitk.ReadImage(
            output_path
        )


        print(
            "\nSaved NIfTI verification:"
        )

        print(
            "Size    :",
            saved_image.GetSize()
        )

        print(
            "Spacing :",
            saved_image.GetSpacing()
        )


        if saved_image.GetSize() != image.GetSize():

            print(
                "ERROR: Saved image size differs "
                "from converted image."
            )

            failed.append(subject)

            continue


        print(
            "\nNIfTI saved:"
        )

        print(
            output_path
        )

        print(
            "STATUS: SUCCESS"
        )


        successful.append(subject)


    except Exception as e:

        print(
            "\nERROR:",
            str(e)
        )

        failed.append(subject)


# ================================================================
# FINAL SUMMARY
# ================================================================

print("\n" + "=" * 80)
print("DICOM -> NIFTI CONVERSION SUMMARY")
print("=" * 80)


print(
    "Subjects detected       :",
    len(subjects)
)

print(
    "MPRAGE candidates       :",
    total_candidates
)

print(
    "Successful              :",
    len(successful)
)

print(
    "Skipped                 :",
    len(skipped)
)

print(
    "Needs review            :",
    len(review)
)

print(
    "Failed                  :",
    len(failed)
)


if successful:

    print("\nSuccessful:")

    for subject in successful:

        print(
            "  ",
            subject
        )


if skipped:

    print("\nSkipped:")

    for subject in skipped:

        print(
            "  ",
            subject
        )


if review:

    print("\nNeeds review:")

    for subject in review:

        print(
            "  ",
            subject
        )


if failed:

    print("\nFailed:")

    for subject in failed:

        print(
            "  ",
            subject
        )


print("\n" + "=" * 80)


if (
    len(failed) == 0
    and len(review) == 0
):

    print(
        "DICOM -> NIFTI CONVERSION COMPLETED SUCCESSFULLY"
    )

else:

    print(
        "DICOM -> NIFTI CONVERSION COMPLETED WITH "
        "REVIEW/ERRORS"
    )


print("=" * 80)