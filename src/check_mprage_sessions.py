# # import os
# # import glob
# # import pydicom

# # ROOT = r"temp_folder\human\dicom\triotim\vcalhoun\cobre_07325"

# # subjects = [
# #     "A00002198",
# #     "A00003150",
# #     "A00004087",
# #     "A00007409",
# #     "A00010150",
# # ]

# # print("=" * 80)
# # print("MPRAGE DICOM SESSION CHECK")
# # print("=" * 80)

# # for subject in subjects:
# #     print(f"\n{'=' * 20} {subject} {'=' * 20}")

# #     for session in ["Session_1", "Session_2"]:

# #         session_path = os.path.join(ROOT, subject, session)

# #         if not os.path.isdir(session_path):
# #             continue

# #         for series in os.listdir(session_path):

# #             if "mprage_5e_RMS" not in series:
# #                 continue

# #             series_path = os.path.join(session_path, series)

# #             files = [
# #                 f for f in glob.glob(os.path.join(series_path, "*"))
# #                 if os.path.isfile(f)
# #             ]

# #             print(f"\nSession: {session}")
# #             print(f"Series : {series}")
# #             print(f"Files  : {len(files)}")

# #             if len(files) == 0:
# #                 continue

# #             try:
# #                 dcm = pydicom.dcmread(
# #                     files[0],
# #                     stop_before_pixels=True
# #                 )

# #                 print(
# #                     "Series Description:",
# #                     getattr(dcm, "SeriesDescription", "N/A")
# #                 )

# #                 print(
# #                     "Protocol Name:",
# #                     getattr(dcm, "ProtocolName", "N/A")
# #                 )

# #                 print(
# #                     "Study Date:",
# #                     getattr(dcm, "StudyDate", "N/A")
# #                 )

# #                 print(
# #                     "Acquisition Date:",
# #                     getattr(dcm, "AcquisitionDate", "N/A")
# #                 )

# #                 print(
# #                     "Rows:",
# #                     getattr(dcm, "Rows", "N/A")
# #                 )

# #                 print(
# #                     "Columns:",
# #                     getattr(dcm, "Columns", "N/A")
# #                 )

# #                 print(
# #                     "Number of Slices:",
# #                     getattr(dcm, "NumberOfSlices", "N/A")
# #                 )

# #             except Exception as e:
# #                 print("Could not read DICOM:", e)

# # print("\n" + "=" * 80)
# # print("CHECK COMPLETED")
# # print("=" * 80)

# import os
# import glob
# import pydicom


# # ================================================================
# # COBRE MPRAGE DICOM SESSION CHECK
# # Automatically detects subjects in current extracted dataset
# # ================================================================

# ROOT = r"temp_folder\human\dicom\triotim\vcalhoun\cobre_07325"


# print("=" * 80)
# print("MPRAGE DICOM SESSION CHECK")
# print("=" * 80)

# print("\nDataset root:")
# print(ROOT)


# # ------------------------------------------------
# # Check root
# # ------------------------------------------------

# if not os.path.isdir(ROOT):
#     raise FileNotFoundError(
#         f"Dataset root not found:\n{ROOT}"
#     )


# # ------------------------------------------------
# # Automatically discover subjects
# # ------------------------------------------------

# subjects = sorted(
#     [
#         name
#         for name in os.listdir(ROOT)
#         if os.path.isdir(os.path.join(ROOT, name))
#         and name.startswith("A")
#     ]
# )


# print("\nSubjects detected:", len(subjects))

# for subject in subjects:
#     print("  ", subject)


# # ------------------------------------------------
# # Counters
# # ------------------------------------------------

# subjects_with_mprage = 0
# subjects_without_mprage = 0
# total_mprage_series = 0


# # ------------------------------------------------
# # Check every subject
# # ------------------------------------------------

# for subject in subjects:

#     print("\n" + "=" * 80)
#     print(f"SUBJECT: {subject}")
#     print("=" * 80)

#     subject_path = os.path.join(
#         ROOT,
#         subject
#     )

#     found_for_subject = False


#     # ------------------------------------------------
#     # Check Session_1 and Session_2
#     # ------------------------------------------------

#     for session in ["Session_1", "Session_2"]:

#         session_path = os.path.join(
#             subject_path,
#             session
#         )

#         if not os.path.isdir(session_path):
#             continue


#         # ------------------------------------------------
#         # Find MPRAGE RMS series
#         # ------------------------------------------------

#         for series in sorted(os.listdir(session_path)):

#             if "mprage_5e_RMS" not in series:
#                 continue


#             series_path = os.path.join(
#                 session_path,
#                 series
#             )


#             if not os.path.isdir(series_path):
#                 continue


#             files = [
#                 f
#                 for f in glob.glob(
#                     os.path.join(series_path, "*")
#                 )
#                 if os.path.isfile(f)
#             ]


#             found_for_subject = True
#             total_mprage_series += 1


#             print("\nSession :", session)
#             print("Series  :", series)
#             print("Files   :", len(files))


#             if len(files) == 0:
#                 print("WARNING: Series contains no files.")
#                 continue


#             # ------------------------------------------------
#             # Read first DICOM
#             # ------------------------------------------------

#             try:

#                 dcm = pydicom.dcmread(
#                     files[0],
#                     stop_before_pixels=True
#                 )


#                 print(
#                     "Series Description:",
#                     getattr(
#                         dcm,
#                         "SeriesDescription",
#                         "N/A"
#                     )
#                 )


#                 print(
#                     "Protocol Name:",
#                     getattr(
#                         dcm,
#                         "ProtocolName",
#                         "N/A"
#                     )
#                 )


#                 print(
#                     "Study Date:",
#                     getattr(
#                         dcm,
#                         "StudyDate",
#                         "N/A"
#                     )
#                 )


#                 print(
#                     "Acquisition Date:",
#                     getattr(
#                         dcm,
#                         "AcquisitionDate",
#                         "N/A"
#                     )
#                 )


#                 print(
#                     "Rows:",
#                     getattr(
#                         dcm,
#                         "Rows",
#                         "N/A"
#                     )
#                 )


#                 print(
#                     "Columns:",
#                     getattr(
#                         dcm,
#                         "Columns",
#                         "N/A"
#                     )
#                 )


#                 print(
#                     "Number of Slices:",
#                     getattr(
#                         dcm,
#                         "NumberOfSlices",
#                         "N/A"
#                     )
#                 )


#             except Exception as e:

#                 print(
#                     "Could not read DICOM:",
#                     e
#                 )


#     # ------------------------------------------------
#     # Subject summary
#     # ------------------------------------------------

#     if found_for_subject:

#         subjects_with_mprage += 1

#         print(
#             "\nMPRAGE RMS status: FOUND"
#         )

#     else:

#         subjects_without_mprage += 1

#         print(
#             "\nMPRAGE RMS status: NOT FOUND"
#         )


# # ------------------------------------------------
# # Final summary
# # ------------------------------------------------

# print("\n" + "=" * 80)
# print("MPRAGE CHECK SUMMARY")
# print("=" * 80)

# print(
#     "Total subjects          :",
#     len(subjects)
# )

# print(
#     "Subjects with MPRAGE RMS:",
#     subjects_with_mprage
# )

# print(
#     "Subjects without MPRAGE :",
#     subjects_without_mprage
# )

# print(
#     "Total MPRAGE RMS series  :",
#     total_mprage_series
# )

# print("=" * 80)
# print("CHECK COMPLETED")
# print("=" * 80)


import os
import glob
import argparse
import pydicom


# ================================================================
# COBRE MPRAGE DICOM SESSION CHECK
#
# Purpose:
#   Automatically detects COBRE subjects and MPRAGE series
#   inside a supplied extracted DICOM dataset.
#
# Important:
#   - Does NOT hardcode one ZIP file.
#   - Does NOT assume RMS series exist.
#   - Detects mprage_5e_* series such as:
#       mprage_5e_0003
#       mprage_5e_0005
#       mprage_5e_0013
#   - Also accepts series containing RMS if present.
#
# Usage:
#   python src\check_mprage_sessions.py
#
# Or:
#   python src\check_mprage_sessions.py --root "path\to\cobre_dataset"
# ================================================================


print("=" * 80)
print("COBRE MPRAGE DICOM SESSION CHECK")
print("=" * 80)


# ----------------------------------------------------------------
# Command-line arguments
# ----------------------------------------------------------------

parser = argparse.ArgumentParser(
    description=(
        "Check COBRE subjects, sessions and MPRAGE DICOM series."
    )
)

parser.add_argument(
    "--root",
    type=str,
    default=None,
    help=(
        "Root directory containing COBRE subject folders "
        "(for example A00028408, A00028805, ...)."
    )
)

args = parser.parse_args()


# ----------------------------------------------------------------
# Determine dataset root
# ----------------------------------------------------------------

if args.root is not None:

    ROOT = os.path.abspath(
        args.root
    )

else:

    # Default location for the currently extracted dataset.
    # This is only a fallback and can be overridden using --root.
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
# Check root
# ----------------------------------------------------------------

if not os.path.isdir(ROOT):

    raise FileNotFoundError(
        f"\nDataset root not found:\n{ROOT}\n\n"
        "Use --root to specify the extracted COBRE dataset."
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
    "\nSubjects detected:",
    len(subjects)
)


if len(subjects) == 0:

    raise RuntimeError(
        "No COBRE subject folders were detected."
    )


for subject in subjects:

    print(
        "  ",
        subject
    )


# ----------------------------------------------------------------
# Counters
# ----------------------------------------------------------------

subjects_with_mprage = 0
subjects_without_mprage = 0

total_mprage_series = 0
total_mprage_files = 0

subjects_with_session_1 = 0
subjects_with_session_2 = 0


# ----------------------------------------------------------------
# Check every subject
# ----------------------------------------------------------------

for subject in subjects:

    print("\n" + "=" * 80)
    print(
        f"SUBJECT: {subject}"
    )
    print("=" * 80)


    subject_path = os.path.join(
        ROOT,
        subject
    )


    found_for_subject = False


    # ------------------------------------------------------------
    # Check available sessions automatically
    # ------------------------------------------------------------

    sessions = sorted(
        [
            name
            for name in os.listdir(subject_path)
            if os.path.isdir(
                os.path.join(
                    subject_path,
                    name
                )
            )
            and name.lower().startswith("session_")
        ]
    )


    if not sessions:

        print(
            "\nNo Session_* directories found."
        )

        subjects_without_mprage += 1

        continue


    print(
        "\nSessions found:",
        ", ".join(sessions)
    )


    # ------------------------------------------------------------
    # Session counters
    # ------------------------------------------------------------

    if any(
        session.lower() == "session_1"
        for session in sessions
    ):

        subjects_with_session_1 += 1


    if any(
        session.lower() == "session_2"
        for session in sessions
    ):

        subjects_with_session_2 += 1


    # ------------------------------------------------------------
    # Inspect every session
    # ------------------------------------------------------------

    for session in sessions:

        session_path = os.path.join(
            subject_path,
            session
        )


        # --------------------------------------------------------
        # Find all MPRAGE 5e series
        #
        # Examples:
        #   mprage_5e_0003
        #   mprage_5e_0005
        #   mprage_5e_0013
        #   mprage_5e_RMS
        # --------------------------------------------------------

        series_candidates = sorted(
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
                and "mprage_5e" in name.lower()
            ]
        )


        if not series_candidates:

            print(
                f"\nSession : {session}"
            )

            print(
                "MPRAGE 5e series: NOT FOUND"
            )

            continue


        print(
            f"\nSession : {session}"
        )

        print(
            "MPRAGE 5e series found:",
            len(series_candidates)
        )


        # --------------------------------------------------------
        # Inspect every MPRAGE series
        # --------------------------------------------------------

        for series in series_candidates:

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


            found_for_subject = True

            total_mprage_series += 1
            total_mprage_files += len(files)


            print(
                "\n  Series :",
                series
            )

            print(
                "  Path   :",
                series_path
            )

            print(
                "  Files  :",
                len(files)
            )


            if len(files) == 0:

                print(
                    "  WARNING: Series contains no files."
                )

                continue


            # ----------------------------------------------------
            # Read first DICOM
            # ----------------------------------------------------

            try:

                dcm = pydicom.dcmread(
                    files[0],
                    stop_before_pixels=True
                )


                print(
                    "  Series Description:",
                    getattr(
                        dcm,
                        "SeriesDescription",
                        "N/A"
                    )
                )


                print(
                    "  Protocol Name:",
                    getattr(
                        dcm,
                        "ProtocolName",
                        "N/A"
                    )
                )


                print(
                    "  Study Date:",
                    getattr(
                        dcm,
                        "StudyDate",
                        "N/A"
                    )
                )


                print(
                    "  Acquisition Date:",
                    getattr(
                        dcm,
                        "AcquisitionDate",
                        "N/A"
                    )
                )


                print(
                    "  Series Number:",
                    getattr(
                        dcm,
                        "SeriesNumber",
                        "N/A"
                    )
                )


                print(
                    "  Rows:",
                    getattr(
                        dcm,
                        "Rows",
                        "N/A"
                    )
                )


                print(
                    "  Columns:",
                    getattr(
                        dcm,
                        "Columns",
                        "N/A"
                    )
                )


                print(
                    "  Number of Slices:",
                    getattr(
                        dcm,
                        "NumberOfSlices",
                        "N/A"
                    )
                )


                print(
                    "  Echo Number:",
                    getattr(
                        dcm,
                        "EchoNumbers",
                        "N/A"
                    )
                )


            except Exception as e:

                print(
                    "  WARNING: Could not read first DICOM:"
                )

                print(
                    "  ",
                    e
                )


    # ------------------------------------------------------------
    # Subject summary
    # ------------------------------------------------------------

    if found_for_subject:

        subjects_with_mprage += 1

        print(
            "\nMPRAGE 5e status: FOUND"
        )

    else:

        subjects_without_mprage += 1

        print(
            "\nMPRAGE 5e status: NOT FOUND"
        )


# ----------------------------------------------------------------
# Final summary
# ----------------------------------------------------------------

print("\n" + "=" * 80)
print("MPRAGE CHECK SUMMARY")
print("=" * 80)


print(
    "Total subjects          :",
    len(subjects)
)


print(
    "Subjects with MPRAGE    :",
    subjects_with_mprage
)


print(
    "Subjects without MPRAGE :",
    subjects_without_mprage
)


print(
    "Session_1 subjects      :",
    subjects_with_session_1
)


print(
    "Session_2 subjects      :",
    subjects_with_session_2
)


print(
    "Total MPRAGE 5e series  :",
    total_mprage_series
)


print(
    "Total MPRAGE DICOM files:",
    total_mprage_files
)


print("=" * 80)
print("CHECK COMPLETED")
print("=" * 80)