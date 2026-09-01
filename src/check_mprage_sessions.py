# # # import os
# # # import glob
# # # import pydicom

# # # ROOT = r"temp_folder\human\dicom\triotim\vcalhoun\cobre_07325"

# # # subjects = [
# # #     "A00002198",
# # #     "A00003150",
# # #     "A00004087",
# # #     "A00007409",
# # #     "A00010150",
# # # ]

# # # print("=" * 80)
# # # print("MPRAGE DICOM SESSION CHECK")
# # # print("=" * 80)

# # # for subject in subjects:
# # #     print(f"\n{'=' * 20} {subject} {'=' * 20}")

# # #     for session in ["Session_1", "Session_2"]:

# # #         session_path = os.path.join(ROOT, subject, session)

# # #         if not os.path.isdir(session_path):
# # #             continue

# # #         for series in os.listdir(session_path):

# # #             if "mprage_5e_RMS" not in series:
# # #                 continue

# # #             series_path = os.path.join(session_path, series)

# # #             files = [
# # #                 f for f in glob.glob(os.path.join(series_path, "*"))
# # #                 if os.path.isfile(f)
# # #             ]

# # #             print(f"\nSession: {session}")
# # #             print(f"Series : {series}")
# # #             print(f"Files  : {len(files)}")

# # #             if len(files) == 0:
# # #                 continue

# # #             try:
# # #                 dcm = pydicom.dcmread(
# # #                     files[0],
# # #                     stop_before_pixels=True
# # #                 )

# # #                 print(
# # #                     "Series Description:",
# # #                     getattr(dcm, "SeriesDescription", "N/A")
# # #                 )

# # #                 print(
# # #                     "Protocol Name:",
# # #                     getattr(dcm, "ProtocolName", "N/A")
# # #                 )

# # #                 print(
# # #                     "Study Date:",
# # #                     getattr(dcm, "StudyDate", "N/A")
# # #                 )

# # #                 print(
# # #                     "Acquisition Date:",
# # #                     getattr(dcm, "AcquisitionDate", "N/A")
# # #                 )

# # #                 print(
# # #                     "Rows:",
# # #                     getattr(dcm, "Rows", "N/A")
# # #                 )

# # #                 print(
# # #                     "Columns:",
# # #                     getattr(dcm, "Columns", "N/A")
# # #                 )

# # #                 print(
# # #                     "Number of Slices:",
# # #                     getattr(dcm, "NumberOfSlices", "N/A")
# # #                 )

# # #             except Exception as e:
# # #                 print("Could not read DICOM:", e)

# # # print("\n" + "=" * 80)
# # # print("CHECK COMPLETED")
# # # print("=" * 80)

# # import os
# # import glob
# # import pydicom


# # # ================================================================
# # # COBRE MPRAGE DICOM SESSION CHECK
# # # Automatically detects subjects in current extracted dataset
# # # ================================================================

# # ROOT = r"temp_folder\human\dicom\triotim\vcalhoun\cobre_07325"


# # print("=" * 80)
# # print("MPRAGE DICOM SESSION CHECK")
# # print("=" * 80)

# # print("\nDataset root:")
# # print(ROOT)


# # # ------------------------------------------------
# # # Check root
# # # ------------------------------------------------

# # if not os.path.isdir(ROOT):
# #     raise FileNotFoundError(
# #         f"Dataset root not found:\n{ROOT}"
# #     )


# # # ------------------------------------------------
# # # Automatically discover subjects
# # # ------------------------------------------------

# # subjects = sorted(
# #     [
# #         name
# #         for name in os.listdir(ROOT)
# #         if os.path.isdir(os.path.join(ROOT, name))
# #         and name.startswith("A")
# #     ]
# # )


# # print("\nSubjects detected:", len(subjects))

# # for subject in subjects:
# #     print("  ", subject)


# # # ------------------------------------------------
# # # Counters
# # # ------------------------------------------------

# # subjects_with_mprage = 0
# # subjects_without_mprage = 0
# # total_mprage_series = 0


# # # ------------------------------------------------
# # # Check every subject
# # # ------------------------------------------------

# # for subject in subjects:

# #     print("\n" + "=" * 80)
# #     print(f"SUBJECT: {subject}")
# #     print("=" * 80)

# #     subject_path = os.path.join(
# #         ROOT,
# #         subject
# #     )

# #     found_for_subject = False


# #     # ------------------------------------------------
# #     # Check Session_1 and Session_2
# #     # ------------------------------------------------

# #     for session in ["Session_1", "Session_2"]:

# #         session_path = os.path.join(
# #             subject_path,
# #             session
# #         )

# #         if not os.path.isdir(session_path):
# #             continue


# #         # ------------------------------------------------
# #         # Find MPRAGE RMS series
# #         # ------------------------------------------------

# #         for series in sorted(os.listdir(session_path)):

# #             if "mprage_5e_RMS" not in series:
# #                 continue


# #             series_path = os.path.join(
# #                 session_path,
# #                 series
# #             )


# #             if not os.path.isdir(series_path):
# #                 continue


# #             files = [
# #                 f
# #                 for f in glob.glob(
# #                     os.path.join(series_path, "*")
# #                 )
# #                 if os.path.isfile(f)
# #             ]


# #             found_for_subject = True
# #             total_mprage_series += 1


# #             print("\nSession :", session)
# #             print("Series  :", series)
# #             print("Files   :", len(files))


# #             if len(files) == 0:
# #                 print("WARNING: Series contains no files.")
# #                 continue


# #             # ------------------------------------------------
# #             # Read first DICOM
# #             # ------------------------------------------------

# #             try:

# #                 dcm = pydicom.dcmread(
# #                     files[0],
# #                     stop_before_pixels=True
# #                 )


# #                 print(
# #                     "Series Description:",
# #                     getattr(
# #                         dcm,
# #                         "SeriesDescription",
# #                         "N/A"
# #                     )
# #                 )


# #                 print(
# #                     "Protocol Name:",
# #                     getattr(
# #                         dcm,
# #                         "ProtocolName",
# #                         "N/A"
# #                     )
# #                 )


# #                 print(
# #                     "Study Date:",
# #                     getattr(
# #                         dcm,
# #                         "StudyDate",
# #                         "N/A"
# #                     )
# #                 )


# #                 print(
# #                     "Acquisition Date:",
# #                     getattr(
# #                         dcm,
# #                         "AcquisitionDate",
# #                         "N/A"
# #                     )
# #                 )


# #                 print(
# #                     "Rows:",
# #                     getattr(
# #                         dcm,
# #                         "Rows",
# #                         "N/A"
# #                     )
# #                 )


# #                 print(
# #                     "Columns:",
# #                     getattr(
# #                         dcm,
# #                         "Columns",
# #                         "N/A"
# #                     )
# #                 )


# #                 print(
# #                     "Number of Slices:",
# #                     getattr(
# #                         dcm,
# #                         "NumberOfSlices",
# #                         "N/A"
# #                     )
# #                 )


# #             except Exception as e:

# #                 print(
# #                     "Could not read DICOM:",
# #                     e
# #                 )


# #     # ------------------------------------------------
# #     # Subject summary
# #     # ------------------------------------------------

# #     if found_for_subject:

# #         subjects_with_mprage += 1

# #         print(
# #             "\nMPRAGE RMS status: FOUND"
# #         )

# #     else:

# #         subjects_without_mprage += 1

# #         print(
# #             "\nMPRAGE RMS status: NOT FOUND"
# #         )


# # # ------------------------------------------------
# # # Final summary
# # # ------------------------------------------------

# # print("\n" + "=" * 80)
# # print("MPRAGE CHECK SUMMARY")
# # print("=" * 80)

# # print(
# #     "Total subjects          :",
# #     len(subjects)
# # )

# # print(
# #     "Subjects with MPRAGE RMS:",
# #     subjects_with_mprage
# # )

# # print(
# #     "Subjects without MPRAGE :",
# #     subjects_without_mprage
# # )

# # print(
# #     "Total MPRAGE RMS series  :",
# #     total_mprage_series
# # )

# # print("=" * 80)
# # print("CHECK COMPLETED")
# # print("=" * 80)

# #src\check_mprage_sessions.py
# import os
# import glob
# import argparse
# import pydicom


# # ================================================================
# # COBRE MPRAGE DICOM SESSION CHECK
# #
# # Purpose:
# #   Automatically detects COBRE subjects and MPRAGE series
# #   inside a supplied extracted DICOM dataset.
# #
# # Important:
# #   - Does NOT hardcode one ZIP file.
# #   - Does NOT assume RMS series exist.
# #   - Detects mprage_5e_* series such as:
# #       mprage_5e_0003
# #       mprage_5e_0005
# #       mprage_5e_0013
# #   - Also accepts series containing RMS if present.
# #
# # Usage:
# #   python src\check_mprage_sessions.py
# #
# # Or:
# #   python src\check_mprage_sessions.py --root "path\to\cobre_dataset"
# # ================================================================


# print("=" * 80)
# print("COBRE MPRAGE DICOM SESSION CHECK")
# print("=" * 80)


# # ----------------------------------------------------------------
# # Command-line arguments
# # ----------------------------------------------------------------

# parser = argparse.ArgumentParser(
#     description=(
#         "Check COBRE subjects, sessions and MPRAGE DICOM series."
#     )
# )

# parser.add_argument(
#     "--root",
#     type=str,
#     default=None,
#     help=(
#         "Root directory containing COBRE subject folders "
#         "(for example A00028408, A00028805, ...)."
#     )
# )

# args = parser.parse_args()


# # ----------------------------------------------------------------
# # Determine dataset root
# # ----------------------------------------------------------------

# if args.root is not None:

#     ROOT = os.path.abspath(
#         args.root
#     )

# else:

#     # Default location for the currently extracted dataset.
#     # This is only a fallback and can be overridden using --root.
#     ROOT = os.path.abspath(
#         os.path.join(
#             "temp_folder",
#             "human",
#             "dicom",
#             "triotim",
#             "vcalhoun",
#             "cobre_07325"
#         )
#     )


# print("\nDataset root:")
# print(ROOT)


# # ----------------------------------------------------------------
# # Check root
# # ----------------------------------------------------------------

# if not os.path.isdir(ROOT):

#     raise FileNotFoundError(
#         f"\nDataset root not found:\n{ROOT}\n\n"
#         "Use --root to specify the extracted COBRE dataset."
#     )


# # ----------------------------------------------------------------
# # Automatically discover subjects
# # ----------------------------------------------------------------

# subjects = sorted(
#     [
#         name
#         for name in os.listdir(ROOT)
#         if os.path.isdir(
#             os.path.join(ROOT, name)
#         )
#         and name.upper().startswith("A")
#     ]
# )


# print(
#     "\nSubjects detected:",
#     len(subjects)
# )


# if len(subjects) == 0:

#     raise RuntimeError(
#         "No COBRE subject folders were detected."
#     )


# for subject in subjects:

#     print(
#         "  ",
#         subject
#     )


# # ----------------------------------------------------------------
# # Counters
# # ----------------------------------------------------------------

# subjects_with_mprage = 0
# subjects_without_mprage = 0

# total_mprage_series = 0
# total_mprage_files = 0

# subjects_with_session_1 = 0
# subjects_with_session_2 = 0


# # ----------------------------------------------------------------
# # Check every subject
# # ----------------------------------------------------------------

# for subject in subjects:

#     print("\n" + "=" * 80)
#     print(
#         f"SUBJECT: {subject}"
#     )
#     print("=" * 80)


#     subject_path = os.path.join(
#         ROOT,
#         subject
#     )


#     found_for_subject = False


#     # ------------------------------------------------------------
#     # Check available sessions automatically
#     # ------------------------------------------------------------

#     sessions = sorted(
#         [
#             name
#             for name in os.listdir(subject_path)
#             if os.path.isdir(
#                 os.path.join(
#                     subject_path,
#                     name
#                 )
#             )
#             and name.lower().startswith("session_")
#         ]
#     )


#     if not sessions:

#         print(
#             "\nNo Session_* directories found."
#         )

#         subjects_without_mprage += 1

#         continue


#     print(
#         "\nSessions found:",
#         ", ".join(sessions)
#     )


#     # ------------------------------------------------------------
#     # Session counters
#     # ------------------------------------------------------------

#     if any(
#         session.lower() == "session_1"
#         for session in sessions
#     ):

#         subjects_with_session_1 += 1


#     if any(
#         session.lower() == "session_2"
#         for session in sessions
#     ):

#         subjects_with_session_2 += 1


#     # ------------------------------------------------------------
#     # Inspect every session
#     # ------------------------------------------------------------

#     for session in sessions:

#         session_path = os.path.join(
#             subject_path,
#             session
#         )


#         # --------------------------------------------------------
#         # Find all MPRAGE 5e series
#         #
#         # Examples:
#         #   mprage_5e_0003
#         #   mprage_5e_0005
#         #   mprage_5e_0013
#         #   mprage_5e_RMS
#         # --------------------------------------------------------

#         series_candidates = sorted(
#             [
#                 name
#                 for name in os.listdir(
#                     session_path
#                 )
#                 if os.path.isdir(
#                     os.path.join(
#                         session_path,
#                         name
#                     )
#                 )
#                 and "mprage_5e" in name.lower()
#             ]
#         )


#         if not series_candidates:

#             print(
#                 f"\nSession : {session}"
#             )

#             print(
#                 "MPRAGE 5e series: NOT FOUND"
#             )

#             continue


#         print(
#             f"\nSession : {session}"
#         )

#         print(
#             "MPRAGE 5e series found:",
#             len(series_candidates)
#         )


#         # --------------------------------------------------------
#         # Inspect every MPRAGE series
#         # --------------------------------------------------------

#         for series in series_candidates:

#             series_path = os.path.join(
#                 session_path,
#                 series
#             )


#             files = [
#                 f
#                 for f in glob.glob(
#                     os.path.join(
#                         series_path,
#                         "*"
#                     )
#                 )
#                 if os.path.isfile(f)
#             ]


#             found_for_subject = True

#             total_mprage_series += 1
#             total_mprage_files += len(files)


#             print(
#                 "\n  Series :",
#                 series
#             )

#             print(
#                 "  Path   :",
#                 series_path
#             )

#             print(
#                 "  Files  :",
#                 len(files)
#             )


#             if len(files) == 0:

#                 print(
#                     "  WARNING: Series contains no files."
#                 )

#                 continue


#             # ----------------------------------------------------
#             # Read first DICOM
#             # ----------------------------------------------------

#             try:

#                 dcm = pydicom.dcmread(
#                     files[0],
#                     stop_before_pixels=True
#                 )


#                 print(
#                     "  Series Description:",
#                     getattr(
#                         dcm,
#                         "SeriesDescription",
#                         "N/A"
#                     )
#                 )


#                 print(
#                     "  Protocol Name:",
#                     getattr(
#                         dcm,
#                         "ProtocolName",
#                         "N/A"
#                     )
#                 )


#                 print(
#                     "  Study Date:",
#                     getattr(
#                         dcm,
#                         "StudyDate",
#                         "N/A"
#                     )
#                 )


#                 print(
#                     "  Acquisition Date:",
#                     getattr(
#                         dcm,
#                         "AcquisitionDate",
#                         "N/A"
#                     )
#                 )


#                 print(
#                     "  Series Number:",
#                     getattr(
#                         dcm,
#                         "SeriesNumber",
#                         "N/A"
#                     )
#                 )


#                 print(
#                     "  Rows:",
#                     getattr(
#                         dcm,
#                         "Rows",
#                         "N/A"
#                     )
#                 )


#                 print(
#                     "  Columns:",
#                     getattr(
#                         dcm,
#                         "Columns",
#                         "N/A"
#                     )
#                 )


#                 print(
#                     "  Number of Slices:",
#                     getattr(
#                         dcm,
#                         "NumberOfSlices",
#                         "N/A"
#                     )
#                 )


#                 print(
#                     "  Echo Number:",
#                     getattr(
#                         dcm,
#                         "EchoNumbers",
#                         "N/A"
#                     )
#                 )


#             except Exception as e:

#                 print(
#                     "  WARNING: Could not read first DICOM:"
#                 )

#                 print(
#                     "  ",
#                     e
#                 )


#     # ------------------------------------------------------------
#     # Subject summary
#     # ------------------------------------------------------------

#     if found_for_subject:

#         subjects_with_mprage += 1

#         print(
#             "\nMPRAGE 5e status: FOUND"
#         )

#     else:

#         subjects_without_mprage += 1

#         print(
#             "\nMPRAGE 5e status: NOT FOUND"
#         )


# # ----------------------------------------------------------------
# # Final summary
# # ----------------------------------------------------------------

# print("\n" + "=" * 80)
# print("MPRAGE CHECK SUMMARY")
# print("=" * 80)


# print(
#     "Total subjects          :",
#     len(subjects)
# )


# print(
#     "Subjects with MPRAGE    :",
#     subjects_with_mprage
# )


# print(
#     "Subjects without MPRAGE :",
#     subjects_without_mprage
# )


# print(
#     "Session_1 subjects      :",
#     subjects_with_session_1
# )


# print(
#     "Session_2 subjects      :",
#     subjects_with_session_2
# )


# print(
#     "Total MPRAGE 5e series  :",
#     total_mprage_series
# )


# print(
#     "Total MPRAGE DICOM files:",
#     total_mprage_files
# )


# print("=" * 80)
# print("CHECK COMPLETED")
# print("=" * 80)


# src\check_mprage_sessions.py

"""
======================================================================
COBRE MPRAGE 5-ECHO INSPECTION AND SELECTION
======================================================================

Purpose
-------
Inspect an extracted COBRE DICOM dataset, validate all candidate
5-echo MPRAGE acquisitions, and select exactly ONE valid MPRAGE
acquisition per subject for downstream preprocessing.

This script is GENERIC and is NOT tied to one ZIP file, one subject,
one session number, or one series number.

Selection rule
--------------
For each subject:

1. Find all Session_* directories automatically.
2. Find all directories containing "mprage_5e".
3. Validate each candidate.
4. Prefer the EARLIEST session containing a complete valid
   5-echo MPRAGE:
       Session_1 -> Session_2 -> Session_3 -> Session_4 -> ...
5. If multiple valid MPRAGE acquisitions exist within the selected
   session, choose the lowest SeriesNumber.
6. If SeriesNumber cannot be determined, use deterministic
   alphabetical path ordering.
7. Select exactly one acquisition per subject.

Expected MPRAGE properties
--------------------------
- 5 echoes
- EchoNumbers: 1, 2, 3, 4, 5
- EchoTimes approximately:
      1.64
      3.50
      5.36
      7.22
      9.08 ms
- 192 slices per echo
- 960 DICOM files total
- 256 x 256 matrix
- 1 mm isotropic voxels
- One SeriesInstanceUID
- One StudyInstanceUID
- Consistent geometry across echoes
- No unreadable/corrupt DICOM files

Output
------
The script creates:

processed_data/smri/mprage_selection/
    mprage_selection_manifest.csv

The manifest contains the selected MPRAGE series for each subject
and the validation status of all candidates.

The original DICOM dataset is NEVER modified.

Usage
-----
Default:
    python src\check_mprage_sessions.py

Custom extracted dataset:
    python src\check_mprage_sessions.py --root "path\to\extracted\dataset"

Custom tolerance:
    python src\check_mprage_sessions.py --te-tolerance 0.15
======================================================================
"""

import os
import csv
import glob
import argparse
from collections import defaultdict

import numpy as np
import pydicom


# ======================================================================
# CONSTANTS
# ======================================================================

EXPECTED_ECHO_NUMBERS = {1, 2, 3, 4, 5}

EXPECTED_ECHO_TIMES = {
    1: 1.64,
    2: 3.50,
    3: 5.36,
    4: 7.22,
    5: 9.08,
}

EXPECTED_ROWS = 256
EXPECTED_COLUMNS = 256

EXPECTED_SLICES_PER_ECHO = 192
EXPECTED_TOTAL_FILES = 960

EXPECTED_PIXEL_SPACING = (1.0, 1.0)
EXPECTED_SLICE_THICKNESS = 1.0

TE_TOLERANCE_DEFAULT = 0.15
GEOMETRY_TOLERANCE = 1e-3


# ======================================================================
# COMMAND-LINE ARGUMENTS
# ======================================================================

parser = argparse.ArgumentParser(
    description=(
        "Inspect and select one valid 5-echo MPRAGE acquisition "
        "per COBRE subject."
    )
)

parser.add_argument(
    "--root",
    type=str,
    default=None,
    help=(
        "Root directory containing COBRE subject folders. "
        "If omitted, the standard extracted COBRE location is used "
        "only as a fallback."
    ),
)

parser.add_argument(
    "--output",
    type=str,
    default=None,
    help=(
        "Optional output directory for the selection manifest."
    ),
)

parser.add_argument(
    "--te-tolerance",
    type=float,
    default=TE_TOLERANCE_DEFAULT,
    help=(
        "Allowed absolute EchoTime difference in milliseconds. "
        "Default: 0.15 ms."
    ),
)

args = parser.parse_args()


# ======================================================================
# DATASET ROOT
# ======================================================================

if args.root is not None:

    ROOT = os.path.abspath(args.root)

else:

    # Generic fallback for the currently extracted COBRE dataset.
    # This is NOT tied to a particular ZIP logically; --root can be
    # used for any extracted COBRE dataset.
    ROOT = os.path.abspath(
        os.path.join(
            "temp_folder",
            "human",
            "dicom",
            "triotim",
            "vcalhoun",
        )
    )

    # Automatically discover the COBRE dataset folder below vcalhoun.
    if os.path.isdir(ROOT):

        cobre_candidates = sorted(
            [
                os.path.join(ROOT, name)
                for name in os.listdir(ROOT)
                if os.path.isdir(
                    os.path.join(ROOT, name)
                )
                and name.lower().startswith("cobre_")
            ]
        )

        if len(cobre_candidates) == 1:
            ROOT = cobre_candidates[0]

        elif len(cobre_candidates) > 1:

            raise RuntimeError(
                "\nMultiple COBRE datasets were found below:\n"
                f"{ROOT}\n\n"
                "Please specify the dataset explicitly using:\n"
                "  --root \"path\\to\\cobre_dataset\""
            )


# ======================================================================
# OUTPUT DIRECTORY
# ======================================================================

if args.output is not None:

    OUTPUT_DIR = os.path.abspath(args.output)

else:

    OUTPUT_DIR = os.path.abspath(
        os.path.join(
            "processed_data",
            "smri",
            "mprage_selection",
        )
    )


MANIFEST_PATH = os.path.join(
    OUTPUT_DIR,
    "mprage_selection_manifest.csv",
)


# ======================================================================
# HEADER
# ======================================================================

print("=" * 80)
print("COBRE MPRAGE 5-ECHO INSPECTION AND SELECTION")
print("=" * 80)

print("\nDataset root:")
print(ROOT)

print("\nSelection rule:")
print("  Earliest session with a complete valid 5-echo MPRAGE.")
print("  Multiple valid series in that session -> lowest SeriesNumber.")
print("  If SeriesNumber is unavailable -> alphabetical path order.")


# ======================================================================
# ROOT VALIDATION
# ======================================================================

if not os.path.isdir(ROOT):

    raise FileNotFoundError(
        f"\nDataset root not found:\n{ROOT}\n\n"
        "Use --root to specify the extracted COBRE dataset."
    )


# ======================================================================
# SUBJECT DISCOVERY
# ======================================================================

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


if not subjects:

    raise RuntimeError(
        "\nNo COBRE subject folders were detected under:\n"
        f"{ROOT}"
    )


print("\nSubjects detected:", len(subjects))


# ======================================================================
# HELPER FUNCTIONS
# ======================================================================

def natural_session_key(session_name):
    """
    Sort Session_1, Session_2, Session_10 numerically.
    """

    lower = session_name.lower()

    if lower.startswith("session_"):

        suffix = lower.replace(
            "session_",
            "",
            1,
        )

        try:
            return (
                0,
                int(suffix),
                lower,
            )

        except ValueError:
            pass

    return (
        1,
        lower,
    )


def safe_float(value):
    """
    Convert a DICOM value to float when possible.
    """

    try:
        return float(value)

    except Exception:
        return None


def get_series_number(files):
    """
    Obtain the most common SeriesNumber among readable DICOM files.
    """

    values = []

    for path in files:

        try:

            dcm = pydicom.dcmread(
                path,
                stop_before_pixels=True,
                force=True,
            )

            value = getattr(
                dcm,
                "SeriesNumber",
                None,
            )

            if value is not None:

                try:
                    values.append(int(value))

                except Exception:
                    pass

        except Exception:
            continue

    if not values:
        return None

    counts = defaultdict(int)

    for value in values:
        counts[value] += 1

    return sorted(
        counts,
        key=lambda x: (-counts[x], x),
    )[0]


def validate_candidate(series_path):
    """
    Validate one candidate MPRAGE 5-echo DICOM series.

    Returns a dictionary containing validation information.
    """

    result = {
        "valid": False,
        "reason": "",
        "series_path": series_path,
        "file_count": 0,
        "series_number": "",
        "study_uid": "",
        "series_uid": "",
        "echo_counts": {},
        "echo_times": {},
        "rows": "",
        "columns": "",
        "slice_counts": {},
        "pixel_spacing": "",
        "slice_thickness": "",
        "corrupt_files": 0,
    }

    files = sorted(
        [
            f
            for f in glob.glob(
                os.path.join(
                    series_path,
                    "*",
                )
            )
            if os.path.isfile(f)
        ]
    )

    result["file_count"] = len(files)

    if len(files) == 0:

        result["reason"] = "EMPTY_SERIES"

        return result

    # --------------------------------------------------------------
    # Basic containers
    # --------------------------------------------------------------

    echo_counts = defaultdict(int)
    echo_times = defaultdict(list)
    echo_positions = defaultdict(list)

    series_uids = set()
    study_uids = set()

    rows_values = set()
    columns_values = set()
    pixel_spacing_values = set()
    slice_thickness_values = set()

    readable_files = 0

    # --------------------------------------------------------------
    # Read every DICOM header
    # --------------------------------------------------------------

    for path in files:

        try:

            dcm = pydicom.dcmread(
                path,
                stop_before_pixels=True,
                force=True,
            )

            readable_files += 1

        except Exception:

            result["corrupt_files"] += 1

            continue

        # ----------------------------------------------------------
        # UIDs
        # ----------------------------------------------------------

        series_uid = getattr(
            dcm,
            "SeriesInstanceUID",
            None,
        )

        if series_uid is not None:
            series_uids.add(str(series_uid))

        study_uid = getattr(
            dcm,
            "StudyInstanceUID",
            None,
        )

        if study_uid is not None:
            study_uids.add(str(study_uid))

        # ----------------------------------------------------------
        # Echo number
        # ----------------------------------------------------------

        echo_number = getattr(
            dcm,
            "EchoNumbers",
            None,
        )

        try:
            echo_number = int(echo_number)
        except Exception:
            echo_number = None

        if echo_number is None:

            continue

        echo_counts[echo_number] += 1

        # ----------------------------------------------------------
        # Echo time
        # ----------------------------------------------------------

        echo_time = safe_float(
            getattr(
                dcm,
                "EchoTime",
                None,
            )
        )

        if echo_time is not None:

            echo_times[echo_number].append(
                echo_time
            )

        # ----------------------------------------------------------
        # Geometry
        # ----------------------------------------------------------

        rows = getattr(
            dcm,
            "Rows",
            None,
        )

        columns = getattr(
            dcm,
            "Columns",
            None,
        )

        if rows is not None:
            rows_values.add(int(rows))

        if columns is not None:
            columns_values.add(int(columns))

        pixel_spacing = getattr(
            dcm,
            "PixelSpacing",
            None,
        )

        if pixel_spacing is not None:

            try:

                pixel_spacing_values.add(
                    (
                        round(float(pixel_spacing[0]), 6),
                        round(float(pixel_spacing[1]), 6),
                    )
                )

            except Exception:
                pass

        slice_thickness = safe_float(
            getattr(
                dcm,
                "SliceThickness",
                None,
            )
        )

        if slice_thickness is not None:

            slice_thickness_values.add(
                round(
                    slice_thickness,
                    6,
                )
            )

        # ----------------------------------------------------------
        # Slice position
        # ----------------------------------------------------------

        image_position = getattr(
            dcm,
            "ImagePositionPatient",
            None,
        )

        if image_position is not None:

            try:

                position = tuple(
                    round(float(x), 5)
                    for x in image_position
                )

                echo_positions[
                    echo_number
                ].append(position)

            except Exception:
                pass

    # ==================================================================
    # VALIDATION
    # ==================================================================

    if result["corrupt_files"] > 0:

        result["reason"] = (
            f"CORRUPT_OR_UNREADABLE_FILES:"
            f"{result['corrupt_files']}"
        )

        return result

    if readable_files != len(files):

        result["reason"] = "NOT_ALL_FILES_READABLE"

        return result

    if len(files) != EXPECTED_TOTAL_FILES:

        result["reason"] = (
            f"EXPECTED_{EXPECTED_TOTAL_FILES}_FILES_"
            f"FOUND_{len(files)}"
        )

        return result

    # --------------------------------------------------------------
    # Echo numbers
    # --------------------------------------------------------------

    found_echoes = set(
        echo_counts.keys()
    )

    if found_echoes != EXPECTED_ECHO_NUMBERS:

        result["reason"] = (
            "INVALID_ECHO_NUMBERS:"
            f"{sorted(found_echoes)}"
        )

        return result

    # --------------------------------------------------------------
    # Equal number of slices per echo
    # --------------------------------------------------------------

    for echo_number in sorted(
        EXPECTED_ECHO_NUMBERS
    ):

        count = echo_counts[
            echo_number
        ]

        result["slice_counts"][
            echo_number
        ] = count

        if count != EXPECTED_SLICES_PER_ECHO:

            result["reason"] = (
                f"ECHO_{echo_number}_HAS_"
                f"{count}_FILES_EXPECTED_"
                f"{EXPECTED_SLICES_PER_ECHO}"
            )

            return result

    # --------------------------------------------------------------
    # Echo times
    # --------------------------------------------------------------

    for echo_number in sorted(
        EXPECTED_ECHO_NUMBERS
    ):

        values = echo_times[
            echo_number
        ]

        if not values:

            result["reason"] = (
                f"ECHO_{echo_number}_MISSING_ECHOTIME"
            )

            return result

        minimum = min(values)
        maximum = max(values)

        if (
            abs(minimum - maximum)
            > args.te_tolerance
        ):

            result["reason"] = (
                f"ECHO_{echo_number}_INCONSISTENT_ECHOTIME"
            )

            return result

        measured = float(
            np.median(values)
        )

        result["echo_times"][
            echo_number
        ] = measured

        expected = EXPECTED_ECHO_TIMES[
            echo_number
        ]

        if (
            abs(measured - expected)
            > args.te_tolerance
        ):

            result["reason"] = (
                f"ECHO_{echo_number}_TE_"
                f"{measured:.3f}_EXPECTED_"
                f"{expected:.3f}"
            )

            return result

    # --------------------------------------------------------------
    # TE ordering
    # --------------------------------------------------------------

    measured_te = [
        result["echo_times"][echo]
        for echo in sorted(
            EXPECTED_ECHO_NUMBERS
        )
    ]

    if any(
        measured_te[i]
        >= measured_te[i + 1]
        for i in range(
            len(measured_te) - 1
        )
    ):

        result["reason"] = (
            "ECHO_TIMES_NOT_STRICTLY_INCREASING"
        )

        return result

    # --------------------------------------------------------------
    # Matrix
    # --------------------------------------------------------------

    if rows_values != {EXPECTED_ROWS}:

        result["reason"] = (
            f"INVALID_ROWS:{sorted(rows_values)}"
        )

        return result

    if columns_values != {EXPECTED_COLUMNS}:

        result["reason"] = (
            f"INVALID_COLUMNS:{sorted(columns_values)}"
        )

        return result

    result["rows"] = EXPECTED_ROWS
    result["columns"] = EXPECTED_COLUMNS

    # --------------------------------------------------------------
    # Pixel spacing
    # --------------------------------------------------------------

    if len(pixel_spacing_values) != 1:

        result["reason"] = (
            "INCONSISTENT_PIXEL_SPACING"
        )

        return result

    pixel_spacing = next(
        iter(pixel_spacing_values)
    )

    result["pixel_spacing"] = (
        f"{pixel_spacing[0]:.6f},"
        f"{pixel_spacing[1]:.6f}"
    )

    if (
        abs(pixel_spacing[0] - 1.0)
        > GEOMETRY_TOLERANCE
        or
        abs(pixel_spacing[1] - 1.0)
        > GEOMETRY_TOLERANCE
    ):

        result["reason"] = (
            f"PIXEL_SPACING_NOT_1MM:"
            f"{pixel_spacing}"
        )

        return result

    # --------------------------------------------------------------
    # Slice thickness
    # --------------------------------------------------------------

    if len(slice_thickness_values) != 1:

        result["reason"] = (
            "INCONSISTENT_SLICE_THICKNESS"
        )

        return result

    slice_thickness = next(
        iter(slice_thickness_values)
    )

    result["slice_thickness"] = (
        f"{slice_thickness:.6f}"
    )

    if (
        abs(
            slice_thickness
            - EXPECTED_SLICE_THICKNESS
        )
        > GEOMETRY_TOLERANCE
    ):

        result["reason"] = (
            f"SLICE_THICKNESS_NOT_1MM:"
            f"{slice_thickness}"
        )

        return result

    # --------------------------------------------------------------
    # UID consistency
    # --------------------------------------------------------------

    if len(series_uids) != 1:

        result["reason"] = (
            f"INVALID_SERIES_UID_COUNT:"
            f"{len(series_uids)}"
        )

        return result

    if len(study_uids) != 1:

        result["reason"] = (
            f"INVALID_STUDY_UID_COUNT:"
            f"{len(study_uids)}"
        )

        return result

    result["series_uid"] = next(
        iter(series_uids)
    )

    result["study_uid"] = next(
        iter(study_uids)
    )

    # --------------------------------------------------------------
    # Cross-echo spatial consistency
    # --------------------------------------------------------------

    position_sets = {}

    for echo_number in sorted(
        EXPECTED_ECHO_NUMBERS
    ):

        positions = echo_positions[
            echo_number
        ]

        if len(positions) != EXPECTED_SLICES_PER_ECHO:

            result["reason"] = (
                f"ECHO_{echo_number}_INVALID_POSITION_COUNT:"
                f"{len(positions)}"
            )

            return result

        position_sets[
            echo_number
        ] = set(positions)

    reference_positions = position_sets[1]

    if len(reference_positions) != EXPECTED_SLICES_PER_ECHO:

        result["reason"] = (
            "ECHO_1_HAS_DUPLICATE_SLICE_POSITIONS"
        )

        return result

    for echo_number in sorted(
        EXPECTED_ECHO_NUMBERS
    )[1:]:

        if (
            position_sets[echo_number]
            != reference_positions
        ):

            result["reason"] = (
                "CROSS_ECHO_SLICE_POSITIONS_MISMATCH"
            )

            return result

    # --------------------------------------------------------------
    # Series number
    # --------------------------------------------------------------

    result["series_number"] = (
        get_series_number(files)
        if files
        else None
    )

    # --------------------------------------------------------------
    # PASS
    # --------------------------------------------------------------

    result["valid"] = True
    result["reason"] = "PASS"

    return result


# ======================================================================
# DISCOVER ALL CANDIDATES
# ======================================================================

all_candidates = []
selected_candidates = []

subjects_with_mprage = 0
subjects_without_mprage = 0

valid_candidates_count = 0
invalid_candidates_count = 0


print("\n" + "=" * 80)
print("INSPECTING SUBJECTS")
print("=" * 80)


for subject in subjects:

    subject_path = os.path.join(
        ROOT,
        subject,
    )

    print("\n" + "=" * 80)
    print(f"SUBJECT: {subject}")
    print("=" * 80)

    # --------------------------------------------------------------
    # Find ALL sessions
    # --------------------------------------------------------------

    sessions = sorted(
        [
            name
            for name in os.listdir(
                subject_path
            )
            if os.path.isdir(
                os.path.join(
                    subject_path,
                    name,
                )
            )
            and name.lower().startswith(
                "session_"
            )
        ],
        key=natural_session_key,
    )

    if not sessions:

        print("No Session_* directories found.")

        subjects_without_mprage += 1

        continue

    print(
        "Sessions found:",
        ", ".join(sessions),
    )

    subject_candidates = []

    # --------------------------------------------------------------
    # Inspect every session
    # --------------------------------------------------------------

    for session in sessions:

        session_path = os.path.join(
            subject_path,
            session,
        )

        series_candidates = sorted(
            [
                name
                for name in os.listdir(
                    session_path
                )
                if os.path.isdir(
                    os.path.join(
                        session_path,
                        name,
                    )
                )
                and "mprage_5e"
                in name.lower()
            ]
        )

        print(
            f"\n  Session: {session}"
        )

        if not series_candidates:

            print(
                "    MPRAGE 5e: NOT FOUND"
            )

            continue

        print(
            "    MPRAGE 5e candidates:",
            len(series_candidates),
        )

        # ----------------------------------------------------------
        # Validate every candidate
        # ----------------------------------------------------------

        for series in series_candidates:

            series_path = os.path.join(
                session_path,
                series,
            )

            print(
                f"\n    Series: {series}"
            )

            result = validate_candidate(
                series_path
            )

            result["subject"] = subject
            result["session"] = session
            result["series"] = series

            all_candidates.append(
                result
            )

            if result["valid"]:

                valid_candidates_count += 1

                subject_candidates.append(
                    result
                )

                print(
                    "      STATUS: PASS"
                )

                print(
                    "      Files:",
                    result["file_count"],
                )

                print(
                    "      Series Number:",
                    result["series_number"],
                )

                print(
                    "      Echo Times:",
                    [
                        round(
                            result["echo_times"][e],
                            3,
                        )
                        for e in sorted(
                            EXPECTED_ECHO_NUMBERS
                        )
                    ],
                )

            else:

                invalid_candidates_count += 1

                print(
                    "      STATUS: FAIL"
                )

                print(
                    "      Reason:",
                    result["reason"],
                )

    # --------------------------------------------------------------
    # Select ONE candidate for subject
    # --------------------------------------------------------------

    if not subject_candidates:

        subjects_without_mprage += 1

        print(
            "\n  FINAL SUBJECT STATUS: "
            "NO VALID 5-ECHO MPRAGE"
        )

        continue

    subjects_with_mprage += 1

    # --------------------------------------------------------------
    # Earliest session first
    # --------------------------------------------------------------

    subject_candidates.sort(
        key=lambda item: (
            natural_session_key(
                item["session"]
            ),
            (
                item["series_number"]
                if item["series_number"]
                is not None
                else float("inf")
            ),
            item["series"].lower(),
        )
    )

    selected = subject_candidates[0]

    selected["selection_status"] = "SELECTED"

    selected_candidates.append(
        selected
    )

    print(
        "\n  FINAL SELECTION:"
    )

    print(
        "    Session:",
        selected["session"],
    )

    print(
        "    Series:",
        selected["series"],
    )

    print(
        "    Series Number:",
        selected["series_number"],
    )


# ======================================================================
# SAVE MANIFEST
# ======================================================================

os.makedirs(
    OUTPUT_DIR,
    exist_ok=True,
)


fieldnames = [
    "subject",
    "session",
    "series",
    "series_path",
    "selection_status",
    "valid",
    "reason",
    "file_count",
    "series_number",
    "study_uid",
    "series_uid",
    "rows",
    "columns",
    "slice_thickness",
    "pixel_spacing",
    "corrupt_files",
    "echo_1_files",
    "echo_2_files",
    "echo_3_files",
    "echo_4_files",
    "echo_5_files",
    "echo_1_te_ms",
    "echo_2_te_ms",
    "echo_3_te_ms",
    "echo_4_te_ms",
    "echo_5_te_ms",
]


with open(
    MANIFEST_PATH,
    "w",
    newline="",
    encoding="utf-8",
) as csv_file:

    writer = csv.DictWriter(
        csv_file,
        fieldnames=fieldnames,
    )

    writer.writeheader()

    # --------------------------------------------------------------
    # Write ALL inspected candidates
    # --------------------------------------------------------------

    selected_keys = {
        (
            item["subject"],
            item["session"],
            item["series"],
        )
        for item in selected_candidates
    }

    for item in all_candidates:

        key = (
            item["subject"],
            item["session"],
            item["series"],
        )

        selection_status = (
            "SELECTED"
            if key in selected_keys
            else (
                "VALID_NOT_SELECTED"
                if item["valid"]
                else "INVALID"
            )
        )

        writer.writerow(
            {
                "subject": item.get(
                    "subject",
                    "",
                ),
                "session": item.get(
                    "session",
                    "",
                ),
                "series": item.get(
                    "series",
                    "",
                ),
                "series_path": item.get(
                    "series_path",
                    "",
                ),
                "selection_status": (
                    selection_status
                ),
                "valid": item.get(
                    "valid",
                    False,
                ),
                "reason": item.get(
                    "reason",
                    "",
                ),
                "file_count": item.get(
                    "file_count",
                    "",
                ),
                "series_number": item.get(
                    "series_number",
                    "",
                ),
                "study_uid": item.get(
                    "study_uid",
                    "",
                ),
                "series_uid": item.get(
                    "series_uid",
                    "",
                ),
                "rows": item.get(
                    "rows",
                    "",
                ),
                "columns": item.get(
                    "columns",
                    "",
                ),
                "slice_thickness": item.get(
                    "slice_thickness",
                    "",
                ),
                "pixel_spacing": item.get(
                    "pixel_spacing",
                    "",
                ),
                "corrupt_files": item.get(
                    "corrupt_files",
                    "",
                ),
                "echo_1_files": item.get(
                    "slice_counts",
                    {},
                ).get(1, ""),
                "echo_2_files": item.get(
                    "slice_counts",
                    {},
                ).get(2, ""),
                "echo_3_files": item.get(
                    "slice_counts",
                    {},
                ).get(3, ""),
                "echo_4_files": item.get(
                    "slice_counts",
                    {},
                ).get(4, ""),
                "echo_5_files": item.get(
                    "slice_counts",
                    {},
                ).get(5, ""),
                "echo_1_te_ms": item.get(
                    "echo_times",
                    {},
                ).get(1, ""),
                "echo_2_te_ms": item.get(
                    "echo_times",
                    {},
                ).get(2, ""),
                "echo_3_te_ms": item.get(
                    "echo_times",
                    {},
                ).get(3, ""),
                "echo_4_te_ms": item.get(
                    "echo_times",
                    {},
                ).get(4, ""),
                "echo_5_te_ms": item.get(
                    "echo_times",
                    {},
                ).get(5, ""),
            }
        )


# ======================================================================
# FINAL SUMMARY
# ======================================================================

print("\n" + "=" * 80)
print("MPRAGE INSPECTION SUMMARY")
print("=" * 80)

print(
    "Total subjects detected       :",
    len(subjects),
)

print(
    "Subjects with valid MPRAGE    :",
    subjects_with_mprage,
)

print(
    "Subjects without valid MPRAGE :",
    subjects_without_mprage,
)

print(
    "Total MPRAGE candidates       :",
    len(all_candidates),
)

print(
    "Valid MPRAGE candidates       :",
    valid_candidates_count,
)

print(
    "Invalid MPRAGE candidates     :",
    invalid_candidates_count,
)

print(
    "Selected acquisitions         :",
    len(selected_candidates),
)

print(
    "Expected one per selected subject:",
    len(selected_candidates),
)

print(
    "\nSelection manifest:"
)

print(
    MANIFEST_PATH
)

print("\n" + "=" * 80)
print("CHECK COMPLETED")
print("=" * 80)