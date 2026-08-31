import os
import glob
import pydicom

ROOT = r"temp_folder\human\dicom\triotim\vcalhoun\cobre_07325"

SUBJECTS = [
    "A00002198",
    "A00003150",
    "A00004087",
    "A00007409",
    "A00010150",
]


def get_mprage_series(subject, session):
    session_path = os.path.join(ROOT, subject, session)

    if not os.path.isdir(session_path):
        return None

    for series in os.listdir(session_path):
        if "mprage_5e_RMS" in series:
            return os.path.join(session_path, series)

    return None


def read_sample(series_path):
    files = glob.glob(os.path.join(series_path, "*"))

    if not files:
        return None

    # Read first, middle and last DICOM
    indices = [0, len(files) // 2, len(files) - 1]

    results = []

    for i in indices:
        ds = pydicom.dcmread(files[i], stop_before_pixels=True)

        results.append({
            "file": os.path.basename(files[i]),
            "instance": getattr(ds, "InstanceNumber", "N/A"),
            "rows": getattr(ds, "Rows", "N/A"),
            "columns": getattr(ds, "Columns", "N/A"),
            "series_number": getattr(ds, "SeriesNumber", "N/A"),
            "acquisition_number": getattr(ds, "AcquisitionNumber", "N/A"),
            "study_uid": getattr(ds, "StudyInstanceUID", "N/A"),
            "series_uid": getattr(ds, "SeriesInstanceUID", "N/A"),
        })

    return results


print("=" * 80)
print("MPRAGE SESSION COMPARISON")
print("=" * 80)

for subject in SUBJECTS:

    print("\n" + "=" * 20, subject, "=" * 20)

    for session in ["Session_1", "Session_2"]:

        series_path = get_mprage_series(subject, session)

        if series_path is None:
            print(f"\n{session}: MISSING")
            continue

        files = glob.glob(os.path.join(series_path, "*"))

        print(f"\n{session}")
        print("-" * 60)
        print("Series:", os.path.basename(series_path))
        print("Number of DICOM files:", len(files))

        samples = read_sample(series_path)

        for sample in samples:
            print(
                f"Instance={sample['instance']} | "
                f"Rows={sample['rows']} | "
                f"Columns={sample['columns']} | "
                f"SeriesNumber={sample['series_number']} | "
                f"AcquisitionNumber={sample['acquisition_number']}"
            )
            print("Study UID :", sample["study_uid"])
            print("Series UID:", sample["series_uid"])

print("\n" + "=" * 80)
print("COMPARISON COMPLETED")
print("=" * 80)