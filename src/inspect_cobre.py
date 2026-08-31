from pathlib import Path

DATA_ROOT = Path("temp_folder/human")

print("=" * 70)
print("COBRE DATA STRUCTURE INSPECTION")
print("=" * 70)

if not DATA_ROOT.exists():
    print(f"\nERROR: Folder not found:")
    print(DATA_ROOT.resolve())
    exit()

print(f"\nRoot folder:")
print(DATA_ROOT.resolve())

print("\nTop-level folders:")

for item in DATA_ROOT.iterdir():
    if item.is_dir():
        print(f"  [FOLDER] {item.name}")
    else:
        print(f"  [FILE]   {item.name}")

# ---------------------------------------------------------
# Inspect DICOM folder
# ---------------------------------------------------------

DICOM_ROOT = DATA_ROOT / "dicom"

print("\n" + "-" * 70)
print("DICOM STRUCTURE")
print("-" * 70)

if not DICOM_ROOT.exists():
    print("DICOM folder not found.")
    exit()

print(f"DICOM path: {DICOM_ROOT.resolve()}")

# Find folders several levels deep
folders = [p for p in DICOM_ROOT.rglob("*") if p.is_dir()]

print(f"\nTotal folders found inside DICOM: {len(folders)}")

# Show folder structure
for folder in folders:
    relative = folder.relative_to(DICOM_ROOT)
    depth = len(relative.parts)

    indent = "  " * depth
    print(f"{indent}{folder.name}")

print("\n" + "=" * 70)
print("Inspection completed.")
print("=" * 70)