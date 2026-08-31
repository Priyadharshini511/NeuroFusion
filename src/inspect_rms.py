from pathlib import Path
import pydicom


RMS_FOLDER = Path(
    "temp_folder/human/dicom/triotim/vcalhoun/"
    "cobre_07325/A00000300/Session_2/mprage_5e_RMS_0003"
)

print("=" * 70)
print("COBRE MPRAGE RMS SERIES VERIFICATION")
print("=" * 70)

dicom_files = sorted(RMS_FOLDER.glob("*.dcm"))

print(f"\nNumber of DICOM files: {len(dicom_files)}")

echo_times = set()
image_types = set()
series_uids = set()
instance_numbers = []

for file in dicom_files:
    ds = pydicom.dcmread(file, stop_before_pixels=True)

    if hasattr(ds, "EchoTime"):
        echo_times.add(float(ds.EchoTime))

    if hasattr(ds, "ImageType"):
        image_types.add(str(ds.ImageType))

    if hasattr(ds, "SeriesInstanceUID"):
        series_uids.add(str(ds.SeriesInstanceUID))

    if hasattr(ds, "InstanceNumber"):
        instance_numbers.append(int(ds.InstanceNumber))


print("\n" + "-" * 70)
print("SERIES INFORMATION")
print("-" * 70)

print("Series Description:")
print(getattr(ds, "SeriesDescription", "Not available"))

print("\nProtocol Name:")
print(getattr(ds, "ProtocolName", "Not available"))

print("\nUnique Echo Times:")
print(sorted(echo_times))

print("\nUnique Image Types:")
for image_type in image_types:
    print(image_type)

print("\nNumber of SeriesInstanceUIDs:")
print(len(series_uids))

print("\nInstance Number Range:")
if instance_numbers:
    print(min(instance_numbers), "to", max(instance_numbers))

print("\nRows:", getattr(ds, "Rows", "Not available"))
print("Columns:", getattr(ds, "Columns", "Not available"))
print("Pixel Spacing:", getattr(ds, "PixelSpacing", "Not available"))
print("Slice Thickness:", getattr(ds, "SliceThickness", "Not available"))
print("TR:", getattr(ds, "RepetitionTime", "Not available"))
print("Flip Angle:", getattr(ds, "FlipAngle", "Not available"))
print("Manufacturer:", getattr(ds, "Manufacturer", "Not available"))

print("\n" + "=" * 70)
print("RMS verification completed.")
print("=" * 70)