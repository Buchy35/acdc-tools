import shutil
from pathlib import Path

# ==========================
# USER SETTINGS
# ==========================

# Folder containing raw TIFFs
input_folder = Path("/Users/cole/Desktop/WORMS-5")

# Destination Cell-ACDC experiment folder
experiment_folder = Path("/Users/cole/Desktop/cellacdc-5")

# ==========================
# Collect TIFF files
# ==========================

tif_files = sorted(input_folder.glob("*.tif"))

if not tif_files:
    raise ValueError("No TIFF files found in input folder.")

print(f"Found {len(tif_files)} TIFF files")

# ==========================
# Build Cell-ACDC structure
# ==========================

for i, tif in enumerate(tif_files, start=1):

    pos_folder = experiment_folder / f"Position_{i}" / "Images"
    pos_folder.mkdir(parents=True, exist_ok=True)

    destination = pos_folder / tif.name

    shutil.copy2(tif, destination)

    print(f"Created {destination}")

print("\nDone.")
print(f"Cell-ACDC experiment created at:\n{experiment_folder}")