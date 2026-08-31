# # # # from pathlib import Path
# # # # import pydicom

# # # # # First subject and MPRAGE series
# # # # MPRAGE_PATH = Path(
# # # #     "temp_folder/human/dicom/triotim/vcalhoun/cobre_07325/"
# # # #     "A00000300/Session_2/mprage_5e_0002"
# # # # )

# # # # print("=" * 70)
# # # # print("COBRE MPRAGE DICOM INSPECTION")
# # # # print("=" * 70)

# # # # if not MPRAGE_PATH.exists():
# # # #     print("\nERROR: MPRAGE folder not found:")
# # # #     print(MPRAGE_PATH.resolve())
# # # #     exit()

# # # # # Find DICOM files
# # # # dicom_files = sorted(MPRAGE_PATH.glob("*.dcm"))

# # # # print(f"\nMPRAGE folder:")
# # # # print(MPRAGE_PATH.resolve())

# # # # print(f"\nNumber of DICOM files: {len(dicom_files)}")

# # # # if len(dicom_files) == 0:
# # # #     print("No .dcm files found.")
# # # #     exit()

# # # # # Read first DICOM file
# # # # first_file = dicom_files[0]
# # # # ds = pydicom.dcmread(first_file)

# # # # print("\n" + "-" * 70)
# # # # print("DICOM METADATA")
# # # # print("-" * 70)

# # # # def show(name, value):
# # # #     print(f"{name:<25}: {value}")

# # # # show("File", first_file.name)
# # # # show("Modality", getattr(ds, "Modality", "Not available"))
# # # # show("Series Description", getattr(ds, "SeriesDescription", "Not available"))
# # # # show("Protocol Name", getattr(ds, "ProtocolName", "Not available"))
# # # # show("Rows", getattr(ds, "Rows", "Not available"))
# # # # show("Columns", getattr(ds, "Columns", "Not available"))
# # # # show("Pixel Spacing", getattr(ds, "PixelSpacing", "Not available"))
# # # # show("Slice Thickness", getattr(ds, "SliceThickness", "Not available"))
# # # # show("Spacing Between Slices", getattr(ds, "SpacingBetweenSlices", "Not available"))
# # # # show("Image Position", getattr(ds, "ImagePositionPatient", "Not available"))
# # # # show("Image Orientation", getattr(ds, "ImageOrientationPatient", "Not available"))
# # # # show("Acquisition Number", getattr(ds, "AcquisitionNumber", "Not available"))
# # # # show("Series Number", getattr(ds, "SeriesNumber", "Not available"))

# # # # print("\n" + "=" * 70)
# # # # print("Inspection completed.")
# # # # print("=" * 70)

# # # from pathlib import Path
# # # import pydicom


# # # # ================================================================
# # # # COBRE MPRAGE CANDIDATE INSPECTION
# # # # ================================================================

# # # ROOT = Path(
# # #     "temp_folder/human/dicom/triotim/vcalhoun/cobre_07325"
# # # )


# # # print("=" * 80)
# # # print("COBRE MPRAGE CANDIDATE INSPECTION")
# # # print("=" * 80)


# # # # ------------------------------------------------
# # # # Check dataset
# # # # ------------------------------------------------

# # # if not ROOT.exists():
# # #     print("\nERROR: Dataset folder not found:")
# # #     print(ROOT.resolve())
# # #     raise SystemExit(1)


# # # # ------------------------------------------------
# # # # Subjects without mprage_5e_RMS
# # # # from previous check
# # # # ------------------------------------------------

# # # subjects = [
# # #     "A00024546",
# # #     "A00024663",
# # #     "A00024820",
# # #     "A00024932",
# # #     "A00024955",
# # #     "A00025969",
# # #     "A00026907",
# # #     "A00026945",
# # #     "A00027787",
# # #     "A00028052",
# # # ]


# # # # ------------------------------------------------
# # # # Inspect every subject
# # # # ------------------------------------------------

# # # for subject in subjects:

# # #     subject_path = ROOT / subject

# # #     print("\n" + "=" * 80)
# # #     print(f"SUBJECT: {subject}")
# # #     print("=" * 80)


# # #     if not subject_path.exists():

# # #         print("ERROR: Subject folder not found.")
# # #         continue


# # #     found = False


# # #     # ------------------------------------------------
# # #     # Check sessions
# # #     # ------------------------------------------------

# # #     for session_path in sorted(subject_path.glob("Session_*")):

# # #         if not session_path.is_dir():
# # #             continue


# # #         print(f"\nSession: {session_path.name}")


# # #         # ------------------------------------------------
# # #         # Find series containing MPRAGE
# # #         # ------------------------------------------------

# # #         mprage_series = [
# # #             p
# # #             for p in sorted(session_path.iterdir())
# # #             if p.is_dir()
# # #             and "mprage" in p.name.lower()
# # #         ]


# # #         if not mprage_series:

# # #             print("  No MPRAGE-named series found.")
# # #             continue


# # #         for series_path in mprage_series:

# # #             found = True


# # #             print("\n  ----------------------------------------")
# # #             print(
# # #                 "  Series:",
# # #                 series_path.name
# # #             )


# # #             # ------------------------------------------------
# # #             # Find DICOM files
# # #             # ------------------------------------------------

# # #             dicom_files = sorted(
# # #                 series_path.glob("*.dcm")
# # #             )


# # #             print(
# # #                 "  DICOM files:",
# # #                 len(dicom_files)
# # #             )


# # #             if len(dicom_files) == 0:

# # #                 print(
# # #                     "  WARNING: No .dcm files found."
# # #                 )

# # #                 continue


# # #             # ------------------------------------------------
# # #             # Read first DICOM
# # #             # ------------------------------------------------

# # #             try:

# # #                 ds = pydicom.dcmread(
# # #                     dicom_files[0],
# # #                     stop_before_pixels=True
# # #                 )


# # #                 def show(name, value):

# # #                     print(
# # #                         f"  {name:<25}: {value}"
# # #                     )


# # #                 show(
# # #                     "Modality",
# # #                     getattr(
# # #                         ds,
# # #                         "Modality",
# # #                         "N/A"
# # #                     )
# # #                 )


# # #                 show(
# # #                     "Series Description",
# # #                     getattr(
# # #                         ds,
# # #                         "SeriesDescription",
# # #                         "N/A"
# # #                     )
# # #                 )


# # #                 show(
# # #                     "Protocol Name",
# # #                     getattr(
# # #                         ds,
# # #                         "ProtocolName",
# # #                         "N/A"
# # #                     )
# # #                 )


# # #                 show(
# # #                     "Rows",
# # #                     getattr(
# # #                         ds,
# # #                         "Rows",
# # #                         "N/A"
# # #                     )
# # #                 )


# # #                 show(
# # #                     "Columns",
# # #                     getattr(
# # #                         ds,
# # #                         "Columns",
# # #                         "N/A"
# # #                     )
# # #                 )


# # #                 show(
# # #                     "Pixel Spacing",
# # #                     getattr(
# # #                         ds,
# # #                         "PixelSpacing",
# # #                         "N/A"
# # #                     )
# # #                 )


# # #                 show(
# # #                     "Slice Thickness",
# # #                     getattr(
# # #                         ds,
# # #                         "SliceThickness",
# # #                         "N/A"
# # #                     )
# # #                 )


# # #                 show(
# # #                     "Spacing Between Slices",
# # #                     getattr(
# # #                         ds,
# # #                         "SpacingBetweenSlices",
# # #                         "N/A"
# # #                     )
# # #                 )


# # #                 show(
# # #                     "Image Orientation",
# # #                     getattr(
# # #                         ds,
# # #                         "ImageOrientationPatient",
# # #                         "N/A"
# # #                     )
# # #                 )


# # #                 show(
# # #                     "Series Number",
# # #                     getattr(
# # #                         ds,
# # #                         "SeriesNumber",
# # #                         "N/A"
# # #                     )
# # #                 )


# # #             except Exception as e:

# # #                 print(
# # #                     "  ERROR reading DICOM:",
# # #                     e
# # #                 )


# # #     # ------------------------------------------------
# # #     # Subject result
# # #     # ------------------------------------------------

# # #     if not found:

# # #         print(
# # #             "\nRESULT: No MPRAGE-named series found."
# # #         )

# # #     else:

# # #         print(
# # #             "\nRESULT: MPRAGE candidate(s) found."
# # #         )


# # # print("\n" + "=" * 80)
# # # print("MPRAGE CANDIDATE INSPECTION COMPLETED")
# # # print("=" * 80)

# # from pathlib import Path
# # import pydicom


# # # ================================================================
# # # COBRE MPRAGE RMS METADATA INSPECTION
# # # ================================================================

# # ROOT = Path(
# #     "temp_folder/human/dicom/triotim/vcalhoun/cobre_07325"
# # )


# # # Subjects with confirmed mprage_5e_RMS
# # subjects = [
# #     "A00024372",
# #     "A00024446",
# #     "A00024535",
# #     "A00027487",
# #     "A00028406",
# #     "A00028409",
# #     "A00029226",
# #     "A00029452",
# #     "A00031478",
# #     "A00031764",
# #     "A00033214",
# #     "A00037564",
# #     "A00037665",
# # ]


# # print("=" * 80)
# # print("COBRE MPRAGE RMS METADATA INSPECTION")
# # print("=" * 80)

# # print("\nSubjects to inspect:", len(subjects))


# # for subject in subjects:

# #     subject_path = ROOT / subject

# #     print("\n" + "=" * 80)
# #     print("SUBJECT:", subject)
# #     print("=" * 80)

# #     for session_path in sorted(subject_path.glob("Session_*")):

# #         if not session_path.is_dir():
# #             continue

# #         for series_path in sorted(session_path.iterdir()):

# #             if not series_path.is_dir():
# #                 continue

# #             if "mprage_5e_RMS" not in series_path.name:
# #                 continue

# #             dicom_files = sorted(
# #                 series_path.glob("*.dcm")
# #             )

# #             print("\nSession :", session_path.name)
# #             print("Series  :", series_path.name)
# #             print("Files   :", len(dicom_files))

# #             if len(dicom_files) == 0:
# #                 print("WARNING: No DICOM files.")
# #                 continue

# #             try:

# #                 # Read first DICOM
# #                 ds = pydicom.dcmread(
# #                     dicom_files[0],
# #                     stop_before_pixels=True
# #                 )

# #                 def show(name, value):
# #                     print(f"{name:<28}: {value}")

# #                 show(
# #                     "Series Description",
# #                     getattr(
# #                         ds,
# #                         "SeriesDescription",
# #                         "N/A"
# #                     )
# #                 )

# #                 show(
# #                     "Protocol Name",
# #                     getattr(
# #                         ds,
# #                         "ProtocolName",
# #                         "N/A"
# #                     )
# #                 )

# #                 show(
# #                     "Modality",
# #                     getattr(
# #                         ds,
# #                         "Modality",
# #                         "N/A"
# #                     )
# #                 )

# #                 show(
# #                     "Rows",
# #                     getattr(
# #                         ds,
# #                         "Rows",
# #                         "N/A"
# #                     )
# #                 )

# #                 show(
# #                     "Columns",
# #                     getattr(
# #                         ds,
# #                         "Columns",
# #                         "N/A"
# #                     )
# #                 )

# #                 show(
# #                     "Pixel Spacing",
# #                     getattr(
# #                         ds,
# #                         "PixelSpacing",
# #                         "N/A"
# #                     )
# #                 )

# #                 show(
# #                     "Slice Thickness",
# #                     getattr(
# #                         ds,
# #                         "SliceThickness",
# #                         "N/A"
# #                     )
# #                 )

# #                 show(
# #                     "Spacing Between Slices",
# #                     getattr(
# #                         ds,
# #                         "SpacingBetweenSlices",
# #                         "N/A"
# #                     )
# #                 )

# #                 show(
# #                     "Image Orientation",
# #                     getattr(
# #                         ds,
# #                         "ImageOrientationPatient",
# #                         "N/A"
# #                     )
# #                 )

# #                 show(
# #                     "Acquisition Number",
# #                     getattr(
# #                         ds,
# #                         "AcquisitionNumber",
# #                         "N/A"
# #                     )
# #                 )

# #                 show(
# #                     "Series Number",
# #                     getattr(
# #                         ds,
# #                         "SeriesNumber",
# #                         "N/A"
# #                     )
# #                 )

# #                 show(
# #                     "Study Instance UID",
# #                     getattr(
# #                         ds,
# #                         "StudyInstanceUID",
# #                         "N/A"
# #                     )
# #                 )

# #                 show(
# #                     "Series Instance UID",
# #                     getattr(
# #                         ds,
# #                         "SeriesInstanceUID",
# #                         "N/A"
# #                     )
# #                 )

# #             except Exception as e:

# #                 print(
# #                     "ERROR reading DICOM:",
# #                     e
# #                 )


# # print("\n" + "=" * 80)
# # print("MPRAGE RMS METADATA INSPECTION COMPLETED")
# # print("=" * 80)

# import os
# import glob
# import pydicom

# ROOT = r"temp_folder\human\dicom\triotim\vcalhoun\cobre_07325"

# SUBJECTS = [
#     "A00024546",
#     "A00024663",
#     "A00024820",
#     "A00024932",
#     "A00024955",
#     "A00025969",
#     "A00026907",
#     "A00026945",
#     "A00027787",
#     "A00028052",
# ]

# print("=" * 80)
# print("INSPECTION OF SUBJECTS WITHOUT MPRAGE RMS")
# print("=" * 80)

# for subject in SUBJECTS:

#     subject_path = os.path.join(ROOT, subject)

#     print("\n" + "=" * 80)
#     print("SUBJECT:", subject)
#     print("=" * 80)

#     if not os.path.isdir(subject_path):
#         print("Subject folder not found.")
#         continue

#     found_series = False

#     for session in sorted(os.listdir(subject_path)):

#         session_path = os.path.join(
#             subject_path,
#             session
#         )

#         if not os.path.isdir(session_path):
#             continue

#         print("\nSession:", session)

#         for series in sorted(os.listdir(session_path)):

#             series_path = os.path.join(
#                 session_path,
#                 series
#             )

#             if not os.path.isdir(series_path):
#                 continue

#             files = [
#                 f for f in glob.glob(
#                     os.path.join(series_path, "*")
#                 )
#                 if os.path.isfile(f)
#             ]

#             if len(files) == 0:
#                 continue

#             # Read first DICOM
#             try:
#                 ds = pydicom.dcmread(
#                     files[0],
#                     stop_before_pixels=True
#                 )

#             except Exception:
#                 continue

#             found_series = True

#             print("\n  Series:", series)
#             print("    Files:", len(files))
#             print(
#                 "    Series Description:",
#                 getattr(ds, "SeriesDescription", "N/A")
#             )
#             print(
#                 "    Protocol Name:",
#                 getattr(ds, "ProtocolName", "N/A")
#             )
#             print(
#                 "    Modality:",
#                 getattr(ds, "Modality", "N/A")
#             )
#             print(
#                 "    Rows:",
#                 getattr(ds, "Rows", "N/A")
#             )
#             print(
#                 "    Columns:",
#                 getattr(ds, "Columns", "N/A")
#             )
#             print(
#                 "    Pixel Spacing:",
#                 getattr(ds, "PixelSpacing", "N/A")
#             )
#             print(
#                 "    Slice Thickness:",
#                 getattr(ds, "SliceThickness", "N/A")
#             )
#             print(
#                 "    Image Orientation:",
#                 getattr(ds, "ImageOrientationPatient", "N/A")
#             )
#             print(
#                 "    Series Number:",
#                 getattr(ds, "SeriesNumber", "N/A")
#             )

#     if not found_series:
#         print("\nNo readable DICOM series found.")

# print("\n" + "=" * 80)
# print("NON-MPRAGE SUBJECT INSPECTION COMPLETED")
# print("=" * 80)

import os
import glob
import argparse
import pydicom


# ================================================================
# COBRE NON-MPRAGE SUBJECT INSPECTION
#
# Purpose:
#   Automatically identify subjects that do not contain an
#   mprage_5e series and inspect all readable DICOM series
#   belonging to those subjects.
#
# Important:
#   - No hardcoded subject IDs
#   - No dependence on MPRAGE RMS
#   - Automatically discovers subjects
#   - Automatically identifies subjects without mprage_5e
#   - Reusable for the remaining ZIP files
# ================================================================


print("=" * 80)
print("COBRE NON-MPRAGE SUBJECT INSPECTION")
print("=" * 80)


# ----------------------------------------------------------------
# Command-line arguments
# ----------------------------------------------------------------

parser = argparse.ArgumentParser(
    description=(
        "Inspect COBRE subjects that do not contain an "
        "mprage_5e DICOM series."
    )
)

parser.add_argument(
    "--root",
    type=str,
    default=None,
    help=(
        "Root directory containing COBRE subject folders."
    )
)

args = parser.parse_args()


# ----------------------------------------------------------------
# Dataset root
# ----------------------------------------------------------------

if args.root:

    ROOT = os.path.abspath(
        args.root
    )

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


print("\nDataset root:")
print(ROOT)


# ----------------------------------------------------------------
# Verify root
# ----------------------------------------------------------------

if not os.path.isdir(ROOT):

    raise FileNotFoundError(
        f"\nDataset root not found:\n{ROOT}\n\n"
        "Use --root to specify the extracted dataset."
    )


# ----------------------------------------------------------------
# Automatically discover subjects
# ----------------------------------------------------------------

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


print(
    "\nTotal subjects detected:",
    len(subjects)
)


if len(subjects) == 0:

    raise RuntimeError(
        "No COBRE subject folders were detected."
    )


# ----------------------------------------------------------------
# First pass:
# Identify subjects containing mprage_5e
# ----------------------------------------------------------------

subjects_with_mprage = []
subjects_without_mprage = []


for subject in subjects:

    subject_path = os.path.join(
        ROOT,
        subject
    )

    found_mprage = False


    # ------------------------------------------------------------
    # Search all sessions
    # ------------------------------------------------------------

    for current_root, dirs, files in os.walk(
        subject_path
    ):

        for directory in dirs:

            if "mprage_5e" in directory.lower():

                found_mprage = True
                break


        if found_mprage:
            break


    if found_mprage:

        subjects_with_mprage.append(
            subject
        )

    else:

        subjects_without_mprage.append(
            subject
        )


# ----------------------------------------------------------------
# Print automatic classification
# ----------------------------------------------------------------

print("\n" + "=" * 80)
print("AUTOMATIC MPRAGE CLASSIFICATION")
print("=" * 80)


print(
    "\nSubjects WITH mprage_5e:",
    len(subjects_with_mprage)
)

for subject in subjects_with_mprage:

    print(
        "  ",
        subject
    )


print(
    "\nSubjects WITHOUT mprage_5e:",
    len(subjects_without_mprage)
)

for subject in subjects_without_mprage:

    print(
        "  ",
        subject
    )


# ----------------------------------------------------------------
# Counters
# ----------------------------------------------------------------

total_series = 0
total_dicom_files = 0
total_readable_series = 0


# ----------------------------------------------------------------
# Inspect subjects WITHOUT MPRAGE
# ----------------------------------------------------------------

print("\n" + "=" * 80)
print("INSPECTING SUBJECTS WITHOUT MPRAGE")
print("=" * 80)


for subject in subjects_without_mprage:

    subject_path = os.path.join(
        ROOT,
        subject
    )


    print("\n" + "=" * 80)
    print(
        "SUBJECT:",
        subject
    )
    print("=" * 80)


    # ------------------------------------------------------------
    # Discover sessions automatically
    # ------------------------------------------------------------

    sessions = sorted(
        [
            name
            for name in os.listdir(
                subject_path
            )
            if os.path.isdir(
                os.path.join(
                    subject_path,
                    name
                )
            )
        ]
    )


    if not sessions:

        print(
            "\nNo session directories found."
        )

        continue


    for session in sessions:

        session_path = os.path.join(
            subject_path,
            session
        )


        print(
            "\nSession:",
            session
        )


        # --------------------------------------------------------
        # Discover all series directories
        # --------------------------------------------------------

        series_list = sorted(
            [
                name
                for name in os.listdir(
                    session_path
                )
                if os.path.isdir(
                    os.path.join(
                        session_path,
                        name
                    )
                )
            ]
        )


        if not series_list:

            print(
                "  No series directories found."
            )

            continue


        for series in series_list:

            series_path = os.path.join(
                session_path,
                series
            )


            files = [
                f
                for f in glob.glob(
                    os.path.join(
                        series_path,
                        "*"
                    )
                )
                if os.path.isfile(f)
            ]


            if len(files) == 0:

                continue


            total_series += 1

            total_dicom_files += len(files)


            # ----------------------------------------------------
            # Read first DICOM
            # ----------------------------------------------------

            try:

                ds = pydicom.dcmread(
                    files[0],
                    stop_before_pixels=True
                )

                total_readable_series += 1


            except Exception:

                print(
                    "\n  Series:",
                    series
                )

                print(
                    "    Files:",
                    len(files)
                )

                print(
                    "    DICOM read: FAILED"
                )

                continue


            # ----------------------------------------------------
            # Print metadata
            # ----------------------------------------------------

            print(
                "\n  Series:",
                series
            )


            print(
                "    Files:",
                len(files)
            )


            print(
                "    Series Description:",
                getattr(
                    ds,
                    "SeriesDescription",
                    "N/A"
                )
            )


            print(
                "    Protocol Name:",
                getattr(
                    ds,
                    "ProtocolName",
                    "N/A"
                )
            )


            print(
                "    Modality:",
                getattr(
                    ds,
                    "Modality",
                    "N/A"
                )
            )


            print(
                "    Series Number:",
                getattr(
                    ds,
                    "SeriesNumber",
                    "N/A"
                )
            )


            print(
                "    Rows:",
                getattr(
                    ds,
                    "Rows",
                    "N/A"
                )
            )


            print(
                "    Columns:",
                getattr(
                    ds,
                    "Columns",
                    "N/A"
                )
            )


            print(
                "    Pixel Spacing:",
                getattr(
                    ds,
                    "PixelSpacing",
                    "N/A"
                )
            )


            print(
                "    Slice Thickness:",
                getattr(
                    ds,
                    "SliceThickness",
                    "N/A"
                )
            )


            print(
                "    Image Orientation:",
                getattr(
                    ds,
                    "ImageOrientationPatient",
                    "N/A"
                )
            )


            print(
                "    Study Date:",
                getattr(
                    ds,
                    "StudyDate",
                    "N/A"
                )
            )


            print(
                "    Acquisition Date:",
                getattr(
                    ds,
                    "AcquisitionDate",
                    "N/A"
                )
            )


# ----------------------------------------------------------------
# Final summary
# ----------------------------------------------------------------

print("\n" + "=" * 80)
print("NON-MPRAGE SUBJECT INSPECTION SUMMARY")
print("=" * 80)


print(
    "Total subjects:",
    len(subjects)
)


print(
    "Subjects with mprage_5e:",
    len(subjects_with_mprage)
)


print(
    "Subjects without mprage_5e:",
    len(subjects_without_mprage)
)


print(
    "Readable series inspected:",
    total_readable_series
)


print(
    "Total series encountered:",
    total_series
)


print(
    "Total DICOM files encountered:",
    total_dicom_files
)


print("=" * 80)
print("NON-MPRAGE SUBJECT INSPECTION COMPLETED")
print("=" * 80)