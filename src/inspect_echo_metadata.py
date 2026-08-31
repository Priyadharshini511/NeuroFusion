from pathlib import Path
import json

JSON_FOLDER = Path("processed_data/smri")

json_files = sorted(JSON_FOLDER.glob("*_e*.json"))

print("=" * 70)
print("COBRE MPRAGE ECHO METADATA")
print("=" * 70)

for json_file in json_files:

    with open(json_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    print("\n" + "-" * 70)
    print("File:", json_file.name)

    print("SeriesDescription:", data.get("SeriesDescription", "Not available"))
    print("ProtocolName:", data.get("ProtocolName", "Not available"))
    print("EchoTime:", data.get("EchoTime", "Not available"))
    print("RepetitionTime:", data.get("RepetitionTime", "Not available"))
    print("FlipAngle:", data.get("FlipAngle", "Not available"))
    print("MagneticFieldStrength:", data.get("MagneticFieldStrength", "Not available"))
    print("Manufacturer:", data.get("Manufacturer", "Not available"))

print("\n" + "=" * 70)
print("Metadata inspection completed.")
print("=" * 70)