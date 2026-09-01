# # import os
# # import glob
# # import collections

# # import numpy as np
# # import pydicom
# # import nibabel as nib


# # # ================================================================
# # # COBRE A00028408
# # # 5-ECHO MPRAGE DICOM -> NIFTI CONVERSION
# # # ================================================================

# # print("=" * 70)
# # print("COBRE A00028408 - 5-ECHO MPRAGE DICOM -> NIFTI")
# # print("=" * 70)


# # # ----------------------------------------------------------------
# # # Paths
# # # ----------------------------------------------------------------

# # DICOM_DIR = (
# #     r"temp_folder\human\dicom\triotim\vcalhoun"
# #     r"\cobre_07325\A00028408\Session_1\mprage_5e_0003"
# # )

# # OUTPUT_DIR = (
# #     r"temp_folder\A00028408\mprage_5e"
# # )

# # os.makedirs(OUTPUT_DIR, exist_ok=True)


# # # ----------------------------------------------------------------
# # # Basic information
# # # ----------------------------------------------------------------

# # SUBJECT_ID = "A00028408"

# # EXPECTED_ECHOES = {
# #     "1": 1.64,
# #     "2": 3.50,
# #     "3": 5.36,
# #     "4": 7.22,
# #     "5": 9.08,
# # }

# # EXPECTED_SLICES_PER_ECHO = 192
# # EXPECTED_TOTAL_FILES = 960


# # # ================================================================
# # # CHECK INPUT DIRECTORY
# # # ================================================================

# # print("\n" + "-" * 70)
# # print("CHECKING INPUT")
# # print("-" * 70)

# # if not os.path.isdir(DICOM_DIR):
# #     raise FileNotFoundError(
# #         f"DICOM directory not found:\n{DICOM_DIR}"
# #     )

# # print("DICOM directory found:")
# # print(DICOM_DIR)


# # # ================================================================
# # # FIND DICOM FILES
# # # ================================================================

# # dicom_files = sorted(
# #     glob.glob(
# #         os.path.join(DICOM_DIR, "*.dcm")
# #     )
# # )

# # print("\nDICOM files found:", len(dicom_files))

# # if len(dicom_files) != EXPECTED_TOTAL_FILES:
# #     raise RuntimeError(
# #         f"Expected {EXPECTED_TOTAL_FILES} DICOM files, "
# #         f"but found {len(dicom_files)}."
# #     )


# # # ================================================================
# # # READ DICOM FILES
# # # ================================================================

# # print("\nReading DICOM files...")

# # datasets = []

# # for index, path in enumerate(dicom_files, start=1):

# #     try:
# #         ds = pydicom.dcmread(
# #             path,
# #             stop_before_pixels=False
# #         )

# #         datasets.append(ds)

# #     except Exception as e:

# #         raise RuntimeError(
# #             f"Could not read DICOM file:\n{path}\n"
# #             f"Error: {e}"
# #         )

# #     if index % 100 == 0:
# #         print(
# #             f"  Read {index}/{len(dicom_files)} files..."
# #         )

# # print("All DICOM files loaded successfully.")


# # # ================================================================
# # # VERIFY BASIC DICOM INFORMATION
# # # ================================================================

# # print("\n" + "-" * 70)
# # print("DICOM SERIES VERIFICATION")
# # print("-" * 70)

# # first = datasets[0]

# # series_uids = {
# #     str(getattr(ds, "SeriesInstanceUID", ""))
# #     for ds in datasets
# # }

# # study_uids = {
# #     str(getattr(ds, "StudyInstanceUID", ""))
# #     for ds in datasets
# # }

# # print(
# #     "Unique SeriesInstanceUID:",
# #     len(series_uids)
# # )

# # print(
# #     "Unique StudyInstanceUID :",
# #     len(study_uids)
# # )

# # if len(series_uids) != 1:
# #     raise RuntimeError(
# #         "Multiple SeriesInstanceUID values detected."
# #     )

# # if len(study_uids) != 1:
# #     raise RuntimeError(
# #         "Multiple StudyInstanceUID values detected."
# #     )


# # # ================================================================
# # # PRINT MPRAGE METADATA
# # # ================================================================

# # print("\n" + "-" * 70)
# # print("MPRAGE METADATA")
# # print("-" * 70)

# # metadata_fields = [
# #     "Modality",
# #     "Manufacturer",
# #     "ManufacturerModelName",
# #     "SeriesDescription",
# #     "SeriesNumber",
# #     "SequenceName",
# #     "ScanningSequence",
# #     "SequenceVariant",
# #     "ScanOptions",
# #     "MRAcquisitionType",
# #     "RepetitionTime",
# #     "InversionTime",
# #     "FlipAngle",
# #     "Rows",
# #     "Columns",
# #     "SliceThickness",
# #     "PixelSpacing",
# # ]

# # for field in metadata_fields:

# #     print(
# #         f"{field:<24}:",
# #         getattr(first, field, "N/A")
# #     )


# # # ================================================================
# # # VERIFY EXPECTED IMAGE SIZE
# # # ================================================================

# # print("\n" + "-" * 70)
# # print("IMAGE SIZE VERIFICATION")
# # print("-" * 70)

# # rows_values = {
# #     int(getattr(ds, "Rows"))
# #     for ds in datasets
# # }

# # columns_values = {
# #     int(getattr(ds, "Columns"))
# #     for ds in datasets
# # }

# # print("Rows values   :", rows_values)
# # print("Columns values:", columns_values)

# # if rows_values != {256}:
# #     raise RuntimeError(
# #         f"Unexpected Rows values: {rows_values}"
# #     )

# # if columns_values != {256}:
# #     raise RuntimeError(
# #         f"Unexpected Columns values: {columns_values}"
# #     )

# # print("Image matrix: 256 x 256")


# # # ================================================================
# # # GROUP DICOM FILES BY ECHO
# # # ================================================================

# # print("\n" + "-" * 70)
# # print("GROUPING DICOM FILES BY ECHO")
# # print("-" * 70)

# # echo_groups = collections.defaultdict(list)

# # for ds in datasets:

# #     echo_number = getattr(
# #         ds,
# #         "EchoNumbers",
# #         None
# #     )

# #     if echo_number is None:
# #         raise RuntimeError(
# #             "A DICOM file does not contain EchoNumbers."
# #         )

# #     echo_number = str(echo_number)

# #     echo_groups[echo_number].append(ds)


# # print(
# #     "Echo groups:",
# #     {
# #         key: len(value)
# #         for key, value in sorted(
# #             echo_groups.items(),
# #             key=lambda x: int(x[0])
# #         )
# #     }
# # )


# # # ================================================================
# # # VERIFY EXACTLY FIVE ECHOES
# # # ================================================================

# # expected_echo_numbers = set(
# #     EXPECTED_ECHOES.keys()
# # )

# # actual_echo_numbers = set(
# #     echo_groups.keys()
# # )

# # if actual_echo_numbers != expected_echo_numbers:

# #     raise RuntimeError(
# #         "Unexpected echo numbers.\n"
# #         f"Expected: {sorted(expected_echo_numbers)}\n"
# #         f"Found   : {sorted(actual_echo_numbers)}"
# #     )


# # for echo_number in sorted(
# #     echo_groups.keys(),
# #     key=lambda x: int(x)
# # ):

# #     count = len(
# #         echo_groups[echo_number]
# #     )

# #     if count != EXPECTED_SLICES_PER_ECHO:

# #         raise RuntimeError(
# #             f"Echo {echo_number} contains "
# #             f"{count} images instead of "
# #             f"{EXPECTED_SLICES_PER_ECHO}."
# #         )


# # print("\nVerified:")
# # print("  Number of echoes       : 5")
# # print("  Slices per echo        : 192")
# # print("  Total DICOM images     : 960")


# # # ================================================================
# # # VERIFY ECHO TIMES
# # # ================================================================

# # print("\n" + "-" * 70)
# # print("ECHO TIME VERIFICATION")
# # print("-" * 70)

# # for echo_number in sorted(
# #     echo_groups.keys(),
# #     key=lambda x: int(x)
# # ):

# #     group = echo_groups[echo_number]

# #     echo_times = sorted(
# #         {
# #             round(
# #                 float(
# #                     getattr(
# #                         ds,
# #                         "EchoTime"
# #                     )
# #                 ),
# #                 5
# #             )
# #             for ds in group
# #         }
# #     )

# #     expected_te = EXPECTED_ECHOES[
# #         echo_number
# #     ]

# #     print(
# #         f"Echo {echo_number}: "
# #         f"TE={echo_times} ms "
# #         f"(expected {expected_te} ms)"
# #     )

# #     if len(echo_times) != 1:

# #         raise RuntimeError(
# #             f"Echo {echo_number} contains "
# #             "multiple EchoTime values."
# #         )

# #     if abs(
# #         echo_times[0] - expected_te
# #     ) > 0.01:

# #         raise RuntimeError(
# #             f"Unexpected EchoTime for "
# #             f"echo {echo_number}."
# #         )


# # print("Echo times verified successfully.")


# # # ================================================================
# # # IMAGE ORIENTATION
# # # ================================================================

# # print("\n" + "-" * 70)
# # print("IMAGE ORIENTATION")
# # print("-" * 70)

# # orientation = np.asarray(
# #     first.ImageOrientationPatient,
# #     dtype=np.float64
# # )

# # if orientation.size != 6:
# #     raise RuntimeError(
# #         "ImageOrientationPatient must contain 6 values."
# #     )

# # row_direction = orientation[:3]
# # column_direction = orientation[3:]

# # print(
# #     "DICOM row direction    :",
# #     row_direction
# # )

# # print(
# #     "DICOM column direction :",
# #     column_direction
# # )


# # # ----------------------------------------------------------------
# # # Normalize direction vectors
# # # ----------------------------------------------------------------

# # row_direction = (
# #     row_direction /
# #     np.linalg.norm(row_direction)
# # )

# # column_direction = (
# #     column_direction /
# #     np.linalg.norm(column_direction)
# # )


# # # ----------------------------------------------------------------
# # # Calculate slice direction
# # # ----------------------------------------------------------------

# # slice_direction = np.cross(
# #     row_direction,
# #     column_direction
# # )

# # slice_direction = (
# #     slice_direction /
# #     np.linalg.norm(slice_direction)
# # )

# # print(
# #     "Slice direction        :",
# #     slice_direction
# # )


# # # ================================================================
# # # CHECK PIXEL SPACING
# # # ================================================================

# # pixel_spacing = np.asarray(
# #     first.PixelSpacing,
# #     dtype=np.float64
# # )

# # if pixel_spacing.size != 2:
# #     raise RuntimeError(
# #         "PixelSpacing must contain 2 values."
# #     )

# # row_spacing = float(
# #     pixel_spacing[0]
# # )

# # column_spacing = float(
# #     pixel_spacing[1]
# # )

# # print("\nPixel spacing:")
# # print("  Row spacing    :", row_spacing, "mm")
# # print("  Column spacing :", column_spacing, "mm")


# # # ================================================================
# # # PROCESS EACH ECHO
# # # ================================================================

# # print("\n" + "=" * 70)
# # print("CONVERTING FIVE ECHO VOLUMES")
# # print("=" * 70)


# # converted_files = []


# # for echo_number in sorted(
# #     echo_groups.keys(),
# #     key=lambda x: int(x)
# # ):

# #     print("\n" + "-" * 70)
# #     print(
# #         f"PROCESSING ECHO {echo_number}"
# #     )
# #     print("-" * 70)

# #     group = echo_groups[
# #         echo_number
# #     ]

# #     echo_time = float(
# #         group[0].EchoTime
# #     )

# #     print(
# #         "Echo number:",
# #         echo_number
# #     )

# #     print(
# #         "Echo time  :",
# #         echo_time,
# #         "ms"
# #     )

# #     print(
# #         "DICOM slices:",
# #         len(group)
# #     )


# #     # ============================================================
# #     # SORT SLICES SPATIALLY
# #     # ============================================================

# #     print("\nSorting slices spatially...")

# #     def slice_coordinate(ds):

# #         position = np.asarray(
# #             ds.ImagePositionPatient,
# #             dtype=np.float64
# #         )

# #         return float(
# #             np.dot(
# #                 position,
# #                 slice_direction
# #             )
# #         )


# #     group = sorted(
# #         group,
# #         key=slice_coordinate
# #     )


# #     # ============================================================
# #     # VERIFY UNIQUE SPATIAL POSITIONS
# #     # ============================================================

# #     spatial_positions = []

# #     for ds in group:

# #         position = tuple(
# #             round(
# #                 float(value),
# #                 5
# #             )
# #             for value
# #             in ds.ImagePositionPatient
# #         )

# #         spatial_positions.append(
# #             position
# #         )


# #     unique_positions = set(
# #         spatial_positions
# #     )

# #     print(
# #         "Unique spatial positions:",
# #         len(unique_positions)
# #     )

# #     if len(unique_positions) != 192:

# #         raise RuntimeError(
# #             f"Echo {echo_number} does not contain "
# #             "192 unique spatial positions."
# #         )


# #     # ============================================================
# #     # CALCULATE SLICE SPACING
# #     # ============================================================

# #     positions = np.asarray(
# #         [
# #             ds.ImagePositionPatient
# #             for ds in group
# #         ],
# #         dtype=np.float64
# #     )


# #     differences = np.diff(
# #         positions,
# #         axis=0
# #     )


# #     distances = np.linalg.norm(
# #         differences,
# #         axis=1
# #     )


# #     if len(distances) == 0:

# #         raise RuntimeError(
# #             "Unable to calculate slice spacing."
# #         )


# #     slice_spacing = float(
# #         np.median(distances)
# #     )


# #     print(
# #         "Calculated slice spacing:",
# #         slice_spacing,
# #         "mm"
# #     )


# #     # ----------------------------------------------------------------
# #     # Check slice spacing consistency
# #     # ----------------------------------------------------------------

# #     spacing_deviation = float(
# #         np.max(
# #             np.abs(
# #                 distances -
# #                 slice_spacing
# #             )
# #         )
# #     )


# #     print(
# #         "Maximum slice spacing deviation:",
# #         spacing_deviation,
# #         "mm"
# #     )


# #     if spacing_deviation > 0.05:

# #         raise RuntimeError(
# #             "Slice spacing is not sufficiently consistent."
# #         )


# #     # ============================================================
# #     # LOAD PIXEL DATA
# #     # ============================================================

# #     print("\nLoading pixel data...")

# #     slices = []

# #     for index, ds in enumerate(
# #         group,
# #         start=1
# #     ):

# #         pixel_array = ds.pixel_array

# #         if pixel_array.shape != (
# #             256,
# #             256
# #         ):

# #             raise RuntimeError(
# #                 f"Unexpected slice shape "
# #                 f"for echo {echo_number}: "
# #                 f"{pixel_array.shape}"
# #             )


# #         # --------------------------------------------------------
# #         # Apply rescale slope/intercept if present
# #         # --------------------------------------------------------

# #         slope = float(
# #             getattr(
# #                 ds,
# #                 "RescaleSlope",
# #                 1.0
# #             )
# #         )

# #         intercept = float(
# #             getattr(
# #                 ds,
# #                 "RescaleIntercept",
# #                 0.0
# #             )
# #         )


# #         pixel_array = (
# #             pixel_array.astype(
# #                 np.float32
# #             )
# #             * slope
# #             + intercept
# #         )


# #         slices.append(
# #             pixel_array
# #         )


# #     # ============================================================
# #     # CREATE 3D VOLUME
# #     # ============================================================

# #     volume = np.stack(
# #         slices,
# #         axis=2
# #     )


# #     print(
# #         "Volume shape:",
# #         volume.shape
# #     )


# #     if volume.shape != (
# #         256,
# #         256,
# #         192
# #     ):

# #         raise RuntimeError(
# #             f"Unexpected volume shape: "
# #             f"{volume.shape}"
# #         )


# #     # ============================================================
# #     # INTENSITY STATISTICS
# #     # ============================================================

# #     print("\nVolume intensity statistics:")

# #     print(
# #         "Minimum:",
# #         float(np.min(volume))
# #     )

# #     print(
# #         "Maximum:",
# #         float(np.max(volume))
# #     )

# #     print(
# #         "Mean   :",
# #         float(np.mean(volume))
# #     )

# #     print(
# #         "Std    :",
# #         float(np.std(volume))
# #     )

# #     nonzero = volume[
# #         volume != 0
# #     ]

# #     if len(nonzero) > 0:

# #         print(
# #             "Non-zero voxels:",
# #             len(nonzero)
# #         )

# #         print(
# #             "Non-zero mean:",
# #             float(np.mean(nonzero))
# #         )

# #         print(
# #             "Non-zero std :",
# #             float(np.std(nonzero))
# #         )


# #     # ============================================================
# #     # CONSTRUCT DICOM LPS AFFINE
# #     # ============================================================

# #     first_position = np.asarray(
# #         group[0].ImagePositionPatient,
# #         dtype=np.float64
# #     )


# #     # DICOM pixel array:
# #     #
# #     # axis 0 = rows
# #     # axis 1 = columns
# #     # axis 2 = slices
# #     #
# #     # DICOM:
# #     # ImageOrientationPatient first vector
# #     #     = direction of increasing columns
# #     #
# #     # ImageOrientationPatient second vector
# #     #     = direction of increasing rows
# #     #
# #     # Therefore:
# #     #
# #     # NIfTI axis 0 -> DICOM rows
# #     # NIfTI axis 1 -> DICOM columns
# #     # NIfTI axis 2 -> slices

# #     lps_affine = np.eye(4)

# #     lps_affine[:3, 0] = (
# #         column_direction *
# #         row_spacing
# #     )

# #     lps_affine[:3, 1] = (
# #         row_direction *
# #         column_spacing
# #     )

# #     lps_affine[:3, 2] = (
# #         slice_direction *
# #         slice_spacing
# #     )

# #     lps_affine[:3, 3] = (
# #         first_position
# #     )


# #     # ============================================================
# #     # CONVERT DICOM LPS -> NIFTI RAS
# #     # ============================================================

# #     lps_to_ras = np.diag(
# #         [
# #             -1.0,
# #             -1.0,
# #              1.0,
# #              1.0
# #         ]
# #     )


# #     ras_affine = (
# #         lps_to_ras @
# #         lps_affine
# #     )


# #     print("\nNIfTI RAS affine:")
# #     print(ras_affine)


# #     # ============================================================
# #     # CREATE NIFTI IMAGE
# #     # ============================================================

# #     nii = nib.Nifti1Image(
# #         volume,
# #         ras_affine
# #     )


# #     # ----------------------------------------------------------------
# #     # Set NIfTI header
# #     # ----------------------------------------------------------------

# #     nii.header.set_xyzt_units(
# #         "mm"
# #     )

# #     nii.header["descrip"] = (
# #         f"COBRE {SUBJECT_ID} "
# #         f"5-echo MPRAGE "
# #         f"Echo {echo_number} "
# #         f"TE={echo_time}ms"
# #     )


# #     # ============================================================
# #     # SAVE NIFTI
# #     # ============================================================

# #     output_path = os.path.join(
# #         OUTPUT_DIR,
# #         f"{SUBJECT_ID}_echo{echo_number}.nii.gz"
# #     )


# #     print("\nSaving NIfTI:")
# #     print(output_path)


# #     nib.save(
# #         nii,
# #         output_path
# #     )


# #     # ============================================================
# #     # RELOAD AND VERIFY
# #     # ============================================================

# #     print("\nVerifying saved NIfTI...")

# #     check = nib.load(
# #         output_path
# #     )


# #     print(
# #         "NIfTI shape:",
# #         check.shape
# #     )

# #     print(
# #         "Voxel size:",
# #         check.header.get_zooms()[:3]
# #     )

# #     print(
# #         "NIfTI data type:",
# #         check.get_data_dtype()
# #     )


# #     check_data = check.get_fdata(
# #         dtype=np.float32
# #     )


# #     print(
# #         "Minimum intensity:",
# #         float(check_data.min())
# #     )

# #     print(
# #         "Maximum intensity:",
# #         float(check_data.max())
# #     )

# #     print(
# #         "Mean intensity:",
# #         float(check_data.mean())
# #     )


# #     # ============================================================
# #     # VERIFY GEOMETRY
# #     # ============================================================

# #     if check.shape != (
# #         256,
# #         256,
# #         192
# #     ):

# #         raise RuntimeError(
# #             f"Saved NIfTI has incorrect shape: "
# #             f"{check.shape}"
# #         )


# #     voxel_size = check.header.get_zooms()[:3]


# #     if not np.allclose(
# #         voxel_size,
# #         (
# #             row_spacing,
# #             column_spacing,
# #             slice_spacing
# #         ),
# #         atol=0.01
# #     ):

# #         raise RuntimeError(
# #             "Saved NIfTI voxel size does not match "
# #             "DICOM geometry."
# #         )


# #     if not np.all(
# #         np.isfinite(
# #             check_data
# #         )
# #     ):

# #         raise RuntimeError(
# #             "NIfTI contains NaN or infinite values."
# #         )


# #     # ============================================================
# #     # VERIFY VOXEL COUNT
# #     # ============================================================

# #     expected_voxels = (
# #         256 *
# #         256 *
# #         192
# #     )

# #     actual_voxels = int(
# #         np.prod(
# #             check.shape
# #         )
# #     )


# #     print(
# #         "Expected voxel count:",
# #         expected_voxels
# #     )

# #     print(
# #         "Actual voxel count  :",
# #         actual_voxels
# #     )


# #     if actual_voxels != expected_voxels:

# #         raise RuntimeError(
# #             "Voxel count verification failed."
# #         )


# #     print(
# #         "\nEcho",
# #         echo_number,
# #         "conversion verification: PASSED"
# #     )


# #     converted_files.append(
# #         output_path
# #     )


# # # ================================================================
# # # FINAL VERIFICATION
# # # ================================================================

# # print("\n" + "=" * 70)
# # print("FINAL MPRAGE CONVERSION VERIFICATION")
# # print("=" * 70)


# # print(
# #     "Expected echo volumes:",
# #     len(EXPECTED_ECHOES)
# # )

# # print(
# #     "Converted echo volumes:",
# #     len(converted_files)
# # )


# # if len(converted_files) != 5:

# #     raise RuntimeError(
# #         "Not all five echo volumes were converted."
# #     )


# # # ----------------------------------------------------------------
# # # Verify every output file
# # # ----------------------------------------------------------------

# # for path in converted_files:

# #     if not os.path.exists(path):

# #         raise RuntimeError(
# #             f"Expected output file does not exist:\n"
# #             f"{path}"
# #         )

# #     img = nib.load(path)

# #     print(
# #         "\n",
# #         os.path.basename(path)
# #     )

# #     print(
# #         "  Shape      :",
# #         img.shape
# #     )

# #     print(
# #         "  Voxel size :",
# #         img.header.get_zooms()[:3]
# #     )


# # # ================================================================
# # # FINAL STATUS
# # # ================================================================

# # print("\n" + "=" * 70)
# # print("MPRAGE 5-ECHO DICOM -> NIFTI COMPLETED SUCCESSFULLY")
# # print("=" * 70)

# # print("\nSubject:")
# # print(SUBJECT_ID)

# # print("\nInput:")
# # print(DICOM_DIR)

# # print("\nOutput:")
# # print(OUTPUT_DIR)

# # print("\nGenerated NIfTI volumes:")

# # for path in converted_files:
# #     print(
# #         "  ",
# #         os.path.basename(path)
# #     )


# # print("\nAcquisition:")
# # print("  Echoes              : 5")
# # print("  Slices per echo     : 192")
# # print("  Matrix              : 256 x 256")
# # print("  Total DICOM files   : 960")
# # print("  Acquisition type    : 3D")
# # print("  Slice thickness     : 1 mm")

# # print("\nEcho times:")
# # for echo, te in EXPECTED_ECHOES.items():
# #     print(
# #         f"  Echo {echo}: {te} ms"
# #     )


# # print("\nIMPORTANT:")
# # print(
# #     "The five echo volumes have been kept separate."
# # )

# # print(
# #     "Do NOT run BET, intensity normalization, "
# #     "or MNI registration yet."
# # )

# # print(
# #     "The next step is to inspect and compare "
# #     "the five converted NIfTI volumes."
# # )

# # print("=" * 70)

# # src\convert_mprage_5e.py
# import os
# import glob
# import argparse
# import collections

# import numpy as np
# import pydicom
# import nibabel as nib


# # ================================================================
# # COBRE MPRAGE 5-ECHO DICOM -> NIFTI CONVERSION
# #
# # Purpose:
# #   Automatically discover valid COBRE 5-echo MPRAGE series and
# #   convert each echo into a separate 3-D NIfTI volume.
# #
# # Important:
# #   - No hardcoded subject IDs
# #   - No hardcoded ZIP name
# #   - No hardcoded Session_1
# #   - No hardcoded MPRAGE series number
# #   - No hardcoded EchoTimes
# #   - No hardcoded 192 slices
# #   - No processed files are written to temp_folder
# #   - Multiple MPRAGE candidates are NOT automatically selected
# #   - Existing valid output files are preserved
# #
# # Input:
# #   temp_folder\...\cobre_xxxxx\Axxxxxxx\...
# #
# # Output:
# #   processed_data\smri\mprage_5e\<SUBJECT>_echo<N>.nii.gz
# #
# # Usage:
# #
# #   python src\convert_mprage_5e.py
# #
# #   OR:
# #
# #   python src\convert_mprage_5e.py --root "path\to\cobre_dataset"
# #
# # ================================================================


# print("=" * 80)
# print("COBRE MPRAGE 5-ECHO DICOM -> NIFTI CONVERSION")
# print("=" * 80)


# # ================================================================
# # COMMAND-LINE ARGUMENTS
# # ================================================================

# parser = argparse.ArgumentParser(
#     description=(
#         "Automatically discover and convert COBRE "
#         "5-echo MPRAGE DICOM series to separate NIfTI volumes."
#     )
# )

# parser.add_argument(
#     "--root",
#     type=str,
#     default=None,
#     help=(
#         "Root directory containing COBRE subject folders. "
#         "If omitted, the current cobre_07325 dataset is used."
#     )
# )

# args = parser.parse_args()


# # ================================================================
# # INPUT ROOT
# # ================================================================

# if args.root:

#     INPUT_ROOT = os.path.abspath(
#         args.root
#     )

# else:

#     INPUT_ROOT = os.path.abspath(
#         os.path.join(
#             "temp_folder",
#             "human",
#             "dicom",
#             "triotim",
#             "vcalhoun",
#             "cobre_07325"
#         )
#     )


# # ================================================================
# # OUTPUT DIRECTORY
# # ================================================================

# # IMPORTANT:
# # All processed files go under processed_data.
# # Nothing generated by this script is saved in temp_folder.

# OUTPUT_ROOT = os.path.abspath(
#     os.path.join(
#         "processed_data",
#         "smri",
#         "mprage_5e"
#     )
# )

# os.makedirs(
#     OUTPUT_ROOT,
#     exist_ok=True
# )


# print("\nInput dataset:")
# print(INPUT_ROOT)

# print("\nProcessed output directory:")
# print(OUTPUT_ROOT)


# # ================================================================
# # VERIFY INPUT ROOT
# # ================================================================

# if not os.path.isdir(INPUT_ROOT):

#     raise FileNotFoundError(
#         "\nInput dataset not found:\n"
#         f"{INPUT_ROOT}\n\n"
#         "Use --root to specify the extracted COBRE dataset."
#     )


# # ================================================================
# # DISCOVER SUBJECTS
# # ================================================================

# subjects = sorted(
#     [
#         name
#         for name in os.listdir(INPUT_ROOT)
#         if os.path.isdir(
#             os.path.join(
#                 INPUT_ROOT,
#                 name
#             )
#         )
#         and name.upper().startswith("A")
#     ]
# )


# print(
#     "\nSubjects detected:",
#     len(subjects)
# )


# if not subjects:

#     raise RuntimeError(
#         "No COBRE subject directories were detected."
#     )


# for subject in subjects:

#     print(
#         "  ",
#         subject
#     )


# # ================================================================
# # HELPER FUNCTIONS
# # ================================================================

# def get_dicom_files(series_path):

#     """
#     Return files directly inside a series directory.

#     The function does not assume the extension is .dcm because
#     DICOM files may sometimes have no extension.
#     """

#     files = [
#         path
#         for path in glob.glob(
#             os.path.join(
#                 series_path,
#                 "*"
#             )
#         )
#         if os.path.isfile(path)
#     ]

#     return sorted(files)


# def is_mprage_series(series_name):

#     """
#     Detect MPRAGE 5e series by directory name.
#     """

#     name = series_name.lower()

#     return (
#         "mprage_5e" in name
#     )


# def read_metadata(dicom_path):

#     """
#     Read DICOM metadata without loading pixel data.
#     """

#     return pydicom.dcmread(
#         dicom_path,
#         stop_before_pixels=True
#     )


# def safe_float(value):

#     """
#     Convert a DICOM value to float.
#     """

#     return float(value)


# def spatial_coordinate(ds, slice_direction):

#     """
#     Calculate scalar position along the slice direction.
#     """

#     position = np.asarray(
#         ds.ImagePositionPatient,
#         dtype=np.float64
#     )

#     return float(
#         np.dot(
#             position,
#             slice_direction
#         )
#     )


# def normalize_vector(vector):

#     """
#     Normalize a vector.
#     """

#     vector = np.asarray(
#         vector,
#         dtype=np.float64
#     )

#     norm = np.linalg.norm(vector)

#     if norm == 0:

#         raise RuntimeError(
#             "Encountered zero-length direction vector."
#         )

#     return vector / norm


# # ================================================================
# # DISCOVER MPRAGE CANDIDATES
# # ================================================================

# print("\n" + "=" * 80)
# print("DISCOVERING MPRAGE 5e SERIES")
# print("=" * 80)


# candidates = []

# subjects_without_mprage = []
# subjects_with_multiple_mprage = []


# for subject in subjects:

#     subject_path = os.path.join(
#         INPUT_ROOT,
#         subject
#     )

#     subject_candidates = []


#     # ------------------------------------------------------------
#     # Discover all directories recursively
#     # ------------------------------------------------------------

#     for current_root, dirs, files in os.walk(
#         subject_path
#     ):

#         for directory in sorted(dirs):

#             if not is_mprage_series(
#                 directory
#             ):
#                 continue


#             series_path = os.path.join(
#                 current_root,
#                 directory
#             )


#             dicom_files = get_dicom_files(
#                 series_path
#             )


#             if not dicom_files:

#                 continue


#             # ----------------------------------------------------
#             # Try reading first DICOM
#             # ----------------------------------------------------

#             try:

#                 ds = read_metadata(
#                     dicom_files[0]
#                 )

#             except Exception as e:

#                 print(
#                     "\nWARNING: Could not read candidate:"
#                 )

#                 print(
#                     series_path
#                 )

#                 print(
#                     "Reason:",
#                     e
#                 )

#                 continue


#             # ----------------------------------------------------
#             # Determine session
#             # ----------------------------------------------------

#             relative_path = os.path.relpath(
#                 series_path,
#                 subject_path
#             )

#             path_parts = relative_path.split(
#                 os.sep
#             )


#             session_name = (
#                 path_parts[0]
#                 if path_parts
#                 else "UNKNOWN"
#             )


#             candidate = {
#                 "subject": subject,
#                 "session": session_name,
#                 "series": directory,
#                 "path": series_path,
#                 "files": dicom_files,
#                 "metadata": ds
#             }


#             subject_candidates.append(
#                 candidate
#             )


#     # ------------------------------------------------------------
#     # Classify subject
#     # ------------------------------------------------------------

#     if len(subject_candidates) == 0:

#         subjects_without_mprage.append(
#             subject
#         )

#         print(
#             "\n" + "-" * 80
#         )

#         print(
#             "Subject:",
#             subject
#         )

#         print(
#             "MPRAGE candidates: 0"
#         )


#     elif len(subject_candidates) > 1:

#         subjects_with_multiple_mprage.append(
#             subject
#         )

#         print(
#             "\n" + "-" * 80
#         )

#         print(
#             "Subject:",
#             subject
#         )

#         print(
#             "MPRAGE candidates:",
#             len(subject_candidates)
#         )

#         print(
#             "STATUS: REVIEW - Multiple MPRAGE candidates found."
#         )


#         for candidate in subject_candidates:

#             print(
#                 "  Candidate:",
#                 candidate["session"],
#                 "->",
#                 candidate["series"],
#                 "| Files:",
#                 len(candidate["files"])
#             )


#     else:

#         candidate = subject_candidates[0]

#         candidates.append(
#             candidate
#         )

#         ds = candidate["metadata"]


#         print(
#             "\n" + "-" * 80
#         )

#         print(
#             "Subject:",
#             subject
#         )

#         print(
#             "MPRAGE candidates: 1"
#         )

#         print(
#             "  Session :",
#             candidate["session"]
#         )

#         print(
#             "  Series  :",
#             candidate["series"]
#         )

#         print(
#             "  Files   :",
#             len(candidate["files"])
#         )

#         print(
#             "  Description:",
#             getattr(
#                 ds,
#                 "SeriesDescription",
#                 "N/A"
#             )
#         )

#         print(
#             "  Protocol:",
#             getattr(
#                 ds,
#                 "ProtocolName",
#                 "N/A"
#             )
#         )

#         print(
#             "  Series number:",
#             getattr(
#                 ds,
#                 "SeriesNumber",
#                 "N/A"
#             )
#         )

#         print(
#             "  Dimensions:",
#             getattr(
#                 ds,
#                 "Rows",
#                 "N/A"
#             ),
#             "x",
#             getattr(
#                 ds,
#                 "Columns",
#                 "N/A"
#             )
#         )


# # ================================================================
# # DISCOVERY SUMMARY
# # ================================================================

# print("\n" + "=" * 80)
# print("MPRAGE DISCOVERY SUMMARY")
# print("=" * 80)

# print(
#     "Total subjects:",
#     len(subjects)
# )

# print(
#     "Subjects with exactly one MPRAGE candidate:",
#     len(candidates)
# )

# print(
#     "Subjects with multiple MPRAGE candidates:",
#     len(subjects_with_multiple_mprage)
# )

# print(
#     "Subjects without MPRAGE:",
#     len(subjects_without_mprage)
# )


# if subjects_with_multiple_mprage:

#     print(
#         "\nSubjects requiring review:"
#     )

#     for subject in subjects_with_multiple_mprage:

#         print(
#             "  ",
#             subject
#         )


# if subjects_without_mprage:

#     print(
#         "\nSubjects without MPRAGE:"
#     )

#     for subject in subjects_without_mprage:

#         print(
#             "  ",
#             subject
#         )


# # ================================================================
# # CONVERSION COUNTERS
# # ================================================================

# successful_subjects = []
# skipped_subjects = []
# failed_subjects = []
# review_subjects = []

# total_echo_volumes = 0


# # Subjects with multiple candidates are intentionally skipped.
# for subject in subjects_with_multiple_mprage:

#     review_subjects.append(
#         subject
#     )


# # ================================================================
# # PROCESS EACH UNIQUE MPRAGE CANDIDATE
# # ================================================================

# print("\n" + "=" * 80)
# print("STARTING MPRAGE 5-ECHO CONVERSION")
# print("=" * 80)


# for candidate in candidates:

#     subject = candidate["subject"]
#     session = candidate["session"]
#     series = candidate["series"]
#     series_path = candidate["path"]

#     dicom_files = candidate["files"]


#     print("\n" + "=" * 80)
#     print(
#         "SUBJECT:",
#         subject
#     )
#     print(
#         "SESSION:",
#         session
#     )
#     print(
#         "SERIES:",
#         series
#     )
#     print("=" * 80)


#     print(
#         "DICOM directory:"
#     )

#     print(
#         series_path
#     )

#     print(
#         "\nDICOM files:",
#         len(dicom_files)
#     )


#     # ============================================================
#     # CHECK EXISTING OUTPUTS FIRST
#     # ============================================================

#     expected_output_pattern = os.path.join(
#         OUTPUT_ROOT,
#         f"{subject}_echo*.nii.gz"
#     )

#     existing_outputs = sorted(
#         glob.glob(
#             expected_output_pattern
#         )
#     )


#     if len(existing_outputs) == 5:

#         print(
#             "\nFive output NIfTI files already exist."
#         )

#         print(
#             "Existing files will NOT be overwritten."
#         )


#         valid_existing = True


#         for path in existing_outputs:

#             try:

#                 img = nib.load(
#                     path
#                 )

#                 if img.shape != (
#                     256,
#                     256,
#                     192
#                 ):

#                     valid_existing = False

#                     print(
#                         "Invalid existing output:",
#                         os.path.basename(path)
#                     )

#                     break


#                 data = img.get_fdata(
#                     dtype=np.float32
#                 )


#                 if not np.all(
#                     np.isfinite(data)
#                 ):

#                     valid_existing = False

#                     print(
#                         "Existing output contains "
#                         "NaN/Inf:",
#                         os.path.basename(path)
#                     )

#                     break


#             except Exception:

#                 valid_existing = False

#                 break


#         if valid_existing:

#             print(
#                 "Existing outputs verified."
#             )

#             print(
#                 "STATUS: SKIPPED"
#             )

#             skipped_subjects.append(
#                 subject
#             )

#             total_echo_volumes += 5

#             continue


#     # ============================================================
#     # READ ALL DICOM METADATA + PIXELS
#     # ============================================================

#     print(
#         "\nReading DICOM files..."
#     )


#     datasets = []


#     for index, path in enumerate(
#         dicom_files,
#         start=1
#     ):

#         try:

#             ds = pydicom.dcmread(
#                 path,
#                 stop_before_pixels=False
#             )

#             datasets.append(
#                 ds
#             )


#         except Exception as e:

#             print(
#                 "\nERROR reading DICOM:"
#             )

#             print(
#                 path
#             )

#             print(
#                 "Reason:",
#                 e
#             )

#             failed_subjects.append(
#                 subject
#             )

#             datasets = []

#             break


#         if index % 100 == 0:

#             print(
#                 f"  Read {index}/{len(dicom_files)} files..."
#             )


#     if not datasets:

#         continue


#     print(
#         "All DICOM files loaded successfully."
#     )


#     # ============================================================
#     # BASIC DICOM VERIFICATION
#     # ============================================================

#     print(
#         "\n" + "-" * 70
#     )

#     print(
#         "DICOM SERIES VERIFICATION"
#     )

#     print(
#         "-" * 70
#     )


#     series_uids = {
#         str(
#             getattr(
#                 ds,
#                 "SeriesInstanceUID",
#                 ""
#             )
#         )
#         for ds in datasets
#     }


#     study_uids = {
#         str(
#             getattr(
#                 ds,
#                 "StudyInstanceUID",
#                 ""
#             )
#         )
#         for ds in datasets
#     }


#     print(
#         "Unique SeriesInstanceUID:",
#         len(series_uids)
#     )

#     print(
#         "Unique StudyInstanceUID :",
#         len(study_uids)
#     )


#     if len(series_uids) != 1:

#         print(
#             "ERROR: Multiple SeriesInstanceUID values."
#         )

#         failed_subjects.append(
#             subject
#         )

#         continue


#     if len(study_uids) != 1:

#         print(
#             "ERROR: Multiple StudyInstanceUID values."
#         )

#         failed_subjects.append(
#             subject
#         )

#         continue


#     # ============================================================
#     # IMAGE MATRIX VERIFICATION
#     # ============================================================

#     rows_values = {
#         int(
#             getattr(
#                 ds,
#                 "Rows"
#             )
#         )
#         for ds in datasets
#     }


#     columns_values = {
#         int(
#             getattr(
#                 ds,
#                 "Columns"
#             )
#         )
#         for ds in datasets
#     }


#     print(
#         "\nRows values:",
#         rows_values
#     )

#     print(
#         "Columns values:",
#         columns_values
#     )


#     if len(rows_values) != 1:

#         print(
#             "ERROR: Inconsistent Rows values."
#         )

#         failed_subjects.append(
#             subject
#         )

#         continue


#     if len(columns_values) != 1:

#         print(
#             "ERROR: Inconsistent Columns values."
#         )

#         failed_subjects.append(
#             subject
#         )

#         continue


#     rows = next(
#         iter(rows_values)
#     )

#     columns = next(
#         iter(columns_values)
#     )


#     print(
#         "Image matrix:",
#         rows,
#         "x",
#         columns
#     )


#     # ============================================================
#     # IMAGE ORIENTATION
#     # ============================================================

#     first = datasets[0]


#     if not hasattr(
#         first,
#         "ImageOrientationPatient"
#     ):

#         print(
#             "ERROR: ImageOrientationPatient missing."
#         )

#         failed_subjects.append(
#             subject
#         )

#         continue


#     orientation = np.asarray(
#         first.ImageOrientationPatient,
#         dtype=np.float64
#     )


#     if orientation.size != 6:

#         print(
#             "ERROR: Invalid ImageOrientationPatient."
#         )

#         failed_subjects.append(
#             subject
#         )

#         continue


#     # DICOM:
#     #
#     # First vector  = direction of increasing columns
#     # Second vector = direction of increasing rows
#     #
#     # Pixel array:
#     # axis 0 = rows
#     # axis 1 = columns
#     #
#     # Therefore:
#     # volume axis 0 uses row direction
#     # volume axis 1 uses column direction

#     column_direction = normalize_vector(
#         orientation[:3]
#     )

#     row_direction = normalize_vector(
#         orientation[3:]
#     )


#     # Slice direction
#     slice_direction = normalize_vector(
#         np.cross(
#             column_direction,
#             row_direction
#         )
#     )


#     print(
#         "\nDICOM column direction:",
#         column_direction
#     )

#     print(
#         "DICOM row direction   :",
#         row_direction
#     )

#     print(
#         "Slice direction       :",
#         slice_direction
#     )


#     # ============================================================
#     # PIXEL SPACING
#     # ============================================================

#     if not hasattr(
#         first,
#         "PixelSpacing"
#     ):

#         print(
#             "ERROR: PixelSpacing missing."
#         )

#         failed_subjects.append(
#             subject
#         )

#         continue


#     pixel_spacing = np.asarray(
#         first.PixelSpacing,
#         dtype=np.float64
#     )


#     if pixel_spacing.size != 2:

#         print(
#             "ERROR: Invalid PixelSpacing."
#         )

#         failed_subjects.append(
#             subject
#         )

#         continue


#     row_spacing = float(
#         pixel_spacing[0]
#     )

#     column_spacing = float(
#         pixel_spacing[1]
#     )


#     print(
#         "\nPixel spacing:"
#     )

#     print(
#         "  Row spacing   :",
#         row_spacing,
#         "mm"
#     )

#     print(
#         "  Column spacing:",
#         column_spacing,
#         "mm"
#     )


#     # ============================================================
#     # GROUP BY ECHO
#     # ============================================================

#     print(
#         "\n" + "-" * 70
#     )

#     print(
#         "GROUPING DICOM FILES BY ECHO"
#     )

#     print(
#         "-" * 70
#     )


#     echo_groups = collections.defaultdict(
#         list
#     )


#     for ds in datasets:

#         if not hasattr(
#             ds,
#             "EchoNumbers"
#         ):

#             print(
#                 "ERROR: EchoNumbers missing."
#             )

#             failed_subjects.append(
#                 subject
#             )

#             echo_groups = None

#             break


#         echo_number = str(
#             ds.EchoNumbers
#         )


#         echo_groups[
#             echo_number
#         ].append(
#             ds
#         )


#     if echo_groups is None:

#         continue


#     echo_summary = {
#         key: len(value)
#         for key, value in sorted(
#             echo_groups.items(),
#             key=lambda x: int(x[0])
#         )
#     }


#     print(
#         "Echo groups:",
#         echo_summary
#     )


#     # ============================================================
#     # DETERMINE ECHO COUNT
#     # ============================================================

#     echo_numbers = sorted(
#         echo_groups.keys(),
#         key=lambda x: int(x)
#     )


#     if len(echo_numbers) != 5:

#         print(
#             "\nERROR: Expected exactly 5 echoes."
#         )

#         print(
#             "Detected echoes:",
#             echo_numbers
#         )

#         failed_subjects.append(
#             subject
#         )

#         continue


#     # Require echo numbers 1-5.
#     if set(echo_numbers) != {
#         "1",
#         "2",
#         "3",
#         "4",
#         "5"
#     }:

#         print(
#             "\nERROR: Echo numbers are not exactly 1-5."
#         )

#         print(
#             "Detected:",
#             echo_numbers
#         )

#         failed_subjects.append(
#             subject
#         )

#         continue


#     # ============================================================
#     # VERIFY SAME NUMBER OF SLICES PER ECHO
#     # ============================================================

#     echo_slice_counts = {
#         echo: len(
#             echo_groups[echo]
#         )
#         for echo in echo_numbers
#     }


#     print(
#         "\nSlices per echo:",
#         echo_slice_counts
#     )


#     slice_counts = set(
#         echo_slice_counts.values()
#     )


#     if len(slice_counts) != 1:

#         print(
#             "ERROR: Echoes do not contain the same "
#             "number of slices."
#         )

#         failed_subjects.append(
#             subject
#         )

#         continue


#     slices_per_echo = next(
#         iter(slice_counts)
#     )


#     if slices_per_echo < 2:

#         print(
#             "ERROR: Too few slices detected."
#         )

#         failed_subjects.append(
#             subject
#         )

#         continue


#     total_expected_files = (
#         slices_per_echo * 5
#     )


#     if len(datasets) != total_expected_files:

#         print(
#             "ERROR: Total DICOM count does not match "
#             "echo count × slices."
#         )

#         failed_subjects.append(
#             subject
#         )

#         continue


#     print(
#         "\nDetected acquisition:"
#     )

#     print(
#         "  Echoes:",
#         len(echo_numbers)
#     )

#     print(
#         "  Slices per echo:",
#         slices_per_echo
#     )

#     print(
#         "  Total DICOM images:",
#         len(datasets)
#     )


#     # ============================================================
#     # VERIFY ECHO TIMES
#     # ============================================================

#     print(
#         "\n" + "-" * 70
#     )

#     print(
#         "ECHO TIME VERIFICATION"
#     )

#     print(
#         "-" * 70
#     )


#     echo_times = {}


#     for echo_number in echo_numbers:

#         group = echo_groups[
#             echo_number
#         ]


#         values = sorted(
#             {
#                 round(
#                     safe_float(
#                         ds.EchoTime
#                     ),
#                     5
#                 )
#                 for ds in group
#                 if hasattr(
#                     ds,
#                     "EchoTime"
#                 )
#             }
#         )


#         if len(values) != 1:

#             print(
#                 f"ERROR: Echo {echo_number} "
#                 "does not have one consistent EchoTime."
#             )

#             print(
#                 "Values:",
#                 values
#             )

#             failed_subjects.append(
#                 subject
#             )

#             echo_times = None

#             break


#         echo_times[
#             echo_number
#         ] = values[0]


#         print(
#             f"Echo {echo_number}: "
#             f"TE={values[0]} ms | "
#             f"Slices={len(group)}"
#         )


#     if echo_times is None:

#         continue


#     # ------------------------------------------------------------
#     # Verify echo times are strictly increasing
#     # ------------------------------------------------------------

#     te_values = [
#         echo_times[echo]
#         for echo in echo_numbers
#     ]


#     if not all(
#         te_values[index] <
#         te_values[index + 1]
#         for index in range(
#             len(te_values) - 1
#         )
#     ):

#         print(
#             "ERROR: Echo times are not strictly increasing."
#         )

#         failed_subjects.append(
#             subject
#         )

#         continue


#     print(
#         "Echo times verified."
#     )


#     # ============================================================
#     # VERIFY ORIENTATION/SPACING ACROSS ALL ECHOES
#     # ============================================================

#     print(
#         "\n" + "-" * 70
#     )

#     print(
#         "CROSS-ECHO GEOMETRY VERIFICATION"
#     )

#     print(
#         "-" * 70
#     )


#     reference_positions = None


#     geometry_failed = False


#     for echo_number in echo_numbers:

#         group = echo_groups[
#             echo_number
#         ]


#         # --------------------------------------------------------
#         # Verify all slices have required geometry
#         # --------------------------------------------------------

#         for ds in group:

#             required_tags = [
#                 "ImagePositionPatient",
#                 "ImageOrientationPatient",
#                 "PixelSpacing"
#             ]


#             for tag in required_tags:

#                 if not hasattr(
#                     ds,
#                     tag
#                 ):

#                     print(
#                         f"ERROR: Echo {echo_number} "
#                         f"is missing {tag}."
#                     )

#                     geometry_failed = True

#                     break


#             if geometry_failed:

#                 break


#         if geometry_failed:

#             break


#         # --------------------------------------------------------
#         # Verify slice positions
#         # --------------------------------------------------------

#         positions = []


#         for ds in group:

#             position = np.asarray(
#                 ds.ImagePositionPatient,
#                 dtype=np.float64
#             )


#             positions.append(
#                 position
#             )


#         # Sort by spatial position
#         sorted_positions = sorted(
#             positions,
#             key=lambda position:
#                 float(
#                     np.dot(
#                         position,
#                         slice_direction
#                     )
#                 )
#         )


#         sorted_positions = np.asarray(
#             sorted_positions,
#             dtype=np.float64
#         )


#         # --------------------------------------------------------
#         # Verify unique spatial positions
#         # --------------------------------------------------------

#         rounded_positions = {
#             tuple(
#                 np.round(
#                     position,
#                     5
#                 )
#             )
#             for position in sorted_positions
#         }


#         if len(
#             rounded_positions
#         ) != slices_per_echo:

#             print(
#                 f"ERROR: Echo {echo_number} "
#                 "contains duplicate spatial positions."
#             )

#             geometry_failed = True

#             break


#         # --------------------------------------------------------
#         # Compare geometry between echoes
#         # --------------------------------------------------------

#         if reference_positions is None:

#             reference_positions = (
#                 sorted_positions
#             )

#         else:

#             if not np.allclose(
#                 sorted_positions,
#                 reference_positions,
#                 atol=0.01
#             ):

#                 print(
#                     f"ERROR: Echo {echo_number} "
#                     "does not have the same spatial geometry "
#                     "as Echo 1."
#                 )

#                 geometry_failed = True

#                 break


#     if geometry_failed:

#         failed_subjects.append(
#             subject
#         )

#         continue


#     print(
#         "Cross-echo spatial geometry: PASS"
#     )


#     # ============================================================
#     # PROCESS EACH ECHO
#     # ============================================================

#     subject_success = True

#     subject_output_files = []


#     for echo_number in echo_numbers:

#         print(
#             "\n" + "-" * 70
#         )

#         print(
#             f"PROCESSING ECHO {echo_number}"
#         )

#         print(
#             "-" * 70
#         )


#         group = echo_groups[
#             echo_number
#         ]


#         echo_time = echo_times[
#             echo_number
#         ]


#         # ========================================================
#         # SORT DICOM SLICES SPATIALLY
#         # ========================================================

#         group = sorted(
#             group,
#             key=lambda ds:
#                 spatial_coordinate(
#                     ds,
#                     slice_direction
#                 )
#         )


#         # ========================================================
#         # CALCULATE SLICE SPACING
#         # ========================================================

#         positions = np.asarray(
#             [
#                 ds.ImagePositionPatient
#                 for ds in group
#             ],
#             dtype=np.float64
#         )


#         coordinates = np.asarray(
#             [
#                 np.dot(
#                     position,
#                     slice_direction
#                 )
#                 for position in positions
#             ],
#             dtype=np.float64
#         )


#         differences = np.diff(
#             coordinates
#         )


#         if len(differences) == 0:

#             print(
#                 "ERROR: Cannot calculate slice spacing."
#             )

#             subject_success = False

#             break


#         slice_spacing = float(
#             np.median(
#                 np.abs(
#                     differences
#                 )
#             )
#         )


#         spacing_deviation = float(
#             np.max(
#                 np.abs(
#                     np.abs(
#                         differences
#                     )
#                     -
#                     slice_spacing
#                 )
#             )
#         )


#         print(
#             "Echo time:",
#             echo_time,
#             "ms"
#         )

#         print(
#             "Slices:",
#             len(group)
#         )

#         print(
#             "Calculated slice spacing:",
#             slice_spacing,
#             "mm"
#         )

#         print(
#             "Maximum spacing deviation:",
#             spacing_deviation,
#             "mm"
#         )


#         if slice_spacing <= 0:

#             print(
#                 "ERROR: Invalid slice spacing."
#             )

#             subject_success = False

#             break


#         # --------------------------------------------------------
#         # We allow a small tolerance for DICOM geometry.
#         # --------------------------------------------------------

#         if spacing_deviation > 0.05:

#             print(
#                 "ERROR: Slice spacing is inconsistent."
#             )

#             subject_success = False

#             break


#         # ========================================================
#         # LOAD PIXELS
#         # ========================================================

#         slices = []


#         for index, ds in enumerate(
#             group,
#             start=1
#         ):

#             try:

#                 pixel_array = ds.pixel_array


#             except Exception as e:

#                 print(
#                     "\nERROR reading pixel data:"
#                 )

#                 print(
#                     "Echo:",
#                     echo_number
#                 )

#                 print(
#                     "Slice:",
#                     index
#                 )

#                 print(
#                     "Reason:",
#                     e
#                 )

#                 subject_success = False

#                 break


#             if pixel_array.shape != (
#                 rows,
#                 columns
#             ):

#                 print(
#                     "ERROR: Unexpected pixel shape:"
#                 )

#                 print(
#                     pixel_array.shape
#                 )

#                 subject_success = False

#                 break


#             # ----------------------------------------------------
#             # Apply DICOM rescale
#             # ----------------------------------------------------

#             slope = float(
#                 getattr(
#                     ds,
#                     "RescaleSlope",
#                     1.0
#                 )
#             )


#             intercept = float(
#                 getattr(
#                     ds,
#                     "RescaleIntercept",
#                     0.0
#                 )
#             )


#             pixel_array = (
#                 pixel_array.astype(
#                     np.float32
#                 )
#                 * slope
#                 + intercept
#             )


#             slices.append(
#                 pixel_array
#             )


#         if not subject_success:

#             break


#         # ========================================================
#         # CREATE 3-D VOLUME
#         # ========================================================

#         volume = np.stack(
#             slices,
#             axis=2
#         )


#         print(
#             "Volume shape:",
#             volume.shape
#         )


#         expected_shape = (
#             rows,
#             columns,
#             slices_per_echo
#         )


#         if volume.shape != expected_shape:

#             print(
#                 "ERROR: Unexpected volume shape."
#             )

#             subject_success = False

#             break


#         # ========================================================
#         # INTENSITY STATISTICS
#         # ========================================================

#         print(
#             "\nIntensity statistics:"
#         )


#         print(
#             "  Minimum:",
#             float(
#                 volume.min()
#             )
#         )


#         print(
#             "  Maximum:",
#             float(
#                 volume.max()
#             )
#         )


#         print(
#             "  Mean:",
#             float(
#                 volume.mean()
#             )
#         )


#         print(
#             "  Std:",
#             float(
#                 volume.std()
#             )
#         )


#         nonzero = volume[
#             volume != 0
#         ]


#         if len(nonzero) > 0:

#             print(
#                 "  Non-zero voxels:",
#                 len(nonzero)
#             )

#             print(
#                 "  Non-zero mean:",
#                 float(
#                     nonzero.mean()
#                 )
#             )

#             print(
#                 "  Non-zero std:",
#                 float(
#                     nonzero.std()
#                 )
#             )


#         # ========================================================
#         # CONSTRUCT CORRECT DICOM LPS AFFINE
#         # ========================================================

#         first_position = np.asarray(
#             group[0].ImagePositionPatient,
#             dtype=np.float64
#         )


#         # DICOM ImageOrientationPatient:
#         #
#         # orientation[:3]
#         #     = direction of increasing columns
#         #
#         # orientation[3:]
#         #     = direction of increasing rows
#         #
#         # Numpy pixel_array:
#         #
#         # axis 0 = rows
#         # axis 1 = columns
#         #
#         # Therefore:
#         #
#         # NIfTI axis 0 = row direction
#         # NIfTI axis 1 = column direction
#         # NIfTI axis 2 = slice direction
#         #
#         # --------------------------------------------------------
#         # This is deliberately kept explicit to avoid the
#         # row/column swap present in the old script.
#         # --------------------------------------------------------

#         lps_affine = np.eye(
#             4,
#             dtype=np.float64
#         )


#         lps_affine[:3, 0] = (
#             row_direction *
#             row_spacing
#         )


#         lps_affine[:3, 1] = (
#             column_direction *
#             column_spacing
#         )


#         lps_affine[:3, 2] = (
#             slice_direction *
#             slice_spacing
#         )


#         lps_affine[:3, 3] = (
#             first_position
#         )


#         # ========================================================
#         # DICOM LPS -> NIFTI RAS
#         # ========================================================

#         lps_to_ras = np.diag(
#             [
#                 -1.0,
#                 -1.0,
#                  1.0,
#                  1.0
#             ]
#         )


#         ras_affine = (
#             lps_to_ras
#             @
#             lps_affine
#         )


#         print(
#             "\nNIfTI RAS affine:"
#         )

#         print(
#             ras_affine
#         )


#         # ========================================================
#         # CREATE NIFTI
#         # ========================================================

#         nii = nib.Nifti1Image(
#             volume,
#             ras_affine
#         )


#         # --------------------------------------------------------
#         # Header
#         # --------------------------------------------------------

#         nii.header.set_xyzt_units(
#             "mm"
#         )


#         nii.header["descrip"] = (
#             f"COBRE 5-echo MPRAGE "
#             f"Subject={subject} "
#             f"Echo={echo_number} "
#             f"TE={echo_time:.5f}ms"
#         )


#         # ========================================================
#         # OUTPUT PATH
#         # ========================================================

#         output_path = os.path.join(
#             OUTPUT_ROOT,
#             f"{subject}_echo{echo_number}.nii.gz"
#         )


#         # --------------------------------------------------------
#         # Never overwrite an existing file blindly.
#         # --------------------------------------------------------

#         if os.path.exists(
#             output_path
#         ):

#             print(
#                 "\nOutput already exists:"
#             )

#             print(
#                 output_path
#             )

#             print(
#                 "It will NOT be overwritten."
#             )

#             # Verify existing file instead.
#             try:

#                 existing = nib.load(
#                     output_path
#                 )

#                 existing_data = existing.get_fdata(
#                     dtype=np.float32
#                 )


#                 if (
#                     existing.shape ==
#                     volume.shape
#                     and
#                     np.all(
#                         np.isfinite(
#                             existing_data
#                         )
#                     )
#                 ):

#                     print(
#                         "Existing file verification: PASS"
#                     )

#                     subject_output_files.append(
#                         output_path
#                     )

#                     continue


#                 else:

#                     print(
#                         "Existing file is invalid."
#                     )

#                     print(
#                         "Manual review required."
#                     )

#                     subject_success = False

#                     break


#             except Exception as e:

#                 print(
#                     "Could not verify existing file:",
#                     e
#                 )

#                 subject_success = False

#                 break


#         # ========================================================
#         # SAVE NIFTI
#         # ========================================================

#         print(
#             "\nSaving NIfTI:"
#         )

#         print(
#             output_path
#         )


#         nib.save(
#             nii,
#             output_path
#         )


#         # ========================================================
#         # RELOAD + VERIFY
#         # ========================================================

#         print(
#             "\nReloading saved NIfTI..."
#         )


#         check = nib.load(
#             output_path
#         )


#         check_data = check.get_fdata(
#             dtype=np.float32
#         )


#         print(
#             "Saved shape:",
#             check.shape
#         )


#         print(
#             "Saved voxel size:",
#             check.header.get_zooms()[:3]
#         )


#         print(
#             "Saved data type:",
#             check.get_data_dtype()
#         )


#         # --------------------------------------------------------
#         # Verify shape
#         # --------------------------------------------------------

#         if check.shape != volume.shape:

#             print(
#                 "ERROR: Saved NIfTI shape mismatch."
#             )

#             subject_success = False

#             break


#         # --------------------------------------------------------
#         # Verify voxel size
#         # --------------------------------------------------------

#         voxel_size = check.header.get_zooms()[:3]


#         expected_voxel_size = (
#             row_spacing,
#             column_spacing,
#             slice_spacing
#         )


#         if not np.allclose(
#             voxel_size,
#             expected_voxel_size,
#             atol=0.01
#         ):

#             print(
#                 "ERROR: Saved NIfTI voxel size mismatch."
#             )

#             print(
#                 "Expected:",
#                 expected_voxel_size
#             )

#             print(
#                 "Found:",
#                 voxel_size
#             )

#             subject_success = False

#             break


#         # --------------------------------------------------------
#         # Verify finite values
#         # --------------------------------------------------------

#         if not np.all(
#             np.isfinite(
#                 check_data
#             )
#         ):

#             print(
#                 "ERROR: Saved NIfTI contains NaN/Inf."
#             )

#             subject_success = False

#             break


#         # --------------------------------------------------------
#         # Verify voxel count
#         # --------------------------------------------------------

#         expected_voxels = int(
#             np.prod(
#                 volume.shape
#             )
#         )


#         actual_voxels = int(
#             np.prod(
#                 check.shape
#             )
#         )


#         if (
#             actual_voxels !=
#             expected_voxels
#         ):

#             print(
#                 "ERROR: Voxel count mismatch."
#             )

#             subject_success = False

#             break


#         # --------------------------------------------------------
#         # Verify finite affine
#         # --------------------------------------------------------

#         if not np.all(
#             np.isfinite(
#                 check.affine
#             )
#         ):

#             print(
#                 "ERROR: NIfTI affine contains "
#                 "NaN/Inf."
#             )

#             subject_success = False

#             break


#         print(
#             "\nEcho",
#             echo_number,
#             "conversion verification: PASSED"
#         )


#         subject_output_files.append(
#             output_path
#         )


#     # ============================================================
#     # SUBJECT FINAL STATUS
#     # ============================================================

#     if not subject_success:

#         print(
#             "\nSTATUS: FAILED"
#         )


#         # Remove only files created by this current incomplete
#         # subject conversion.
#         #
#         # We do NOT touch unrelated existing processed files.

#         for path in subject_output_files:

#             try:

#                 if os.path.exists(
#                     path
#                 ):

#                     os.remove(
#                         path
#                     )

#                     print(
#                         "Removed incomplete output:",
#                         os.path.basename(path)
#                     )

#             except Exception as e:

#                 print(
#                     "WARNING: Could not remove incomplete output:",
#                     path,
#                     e
#                 )


#         failed_subjects.append(
#             subject
#         )

#         continue


#     # ============================================================
#     # VERIFY ALL FIVE OUTPUTS
#     # ============================================================

#     if len(
#         subject_output_files
#     ) != 5:

#         print(
#             "\nERROR: Expected five output NIfTIs."
#         )

#         failed_subjects.append(
#             subject
#         )

#         continue


#     # ------------------------------------------------------------
#     # Final file verification
#     # ------------------------------------------------------------

#     all_outputs_valid = True


#     for path in subject_output_files:

#         if not os.path.exists(
#             path
#         ):

#             print(
#                 "Missing output:",
#                 path
#             )

#             all_outputs_valid = False

#             break


#         try:

#             img = nib.load(
#                 path
#             )


#             data = img.get_fdata(
#                 dtype=np.float32
#             )


#             if img.shape != (
#                 rows,
#                 columns,
#                 slices_per_echo
#             ):

#                 all_outputs_valid = False

#                 break


#             if not np.all(
#                 np.isfinite(
#                     data
#                 )
#             ):

#                 all_outputs_valid = False

#                 break


#         except Exception:

#             all_outputs_valid = False

#             break


#     if not all_outputs_valid:

#         print(
#             "\nERROR: Final subject verification failed."
#         )

#         failed_subjects.append(
#             subject
#         )

#         continue


#     print(
#         "\n" + "=" * 70
#     )

#     print(
#         f"SUBJECT {subject} COMPLETED SUCCESSFULLY"
#     )

#     print(
#         "=" * 70
#     )


#     print(
#         "Generated five echo volumes:"
#     )


#     for path in subject_output_files:

#         print(
#             "  ",
#             os.path.basename(path)
#         )


#     successful_subjects.append(
#         subject
#     )


#     total_echo_volumes += 5


# # ================================================================
# # FINAL SUMMARY
# # ================================================================

# print("\n" + "=" * 80)
# print("MPRAGE 5-ECHO CONVERSION SUMMARY")
# print("=" * 80)


# print(
#     "Total subjects detected:",
#     len(subjects)
# )


# print(
#     "Subjects with exactly one candidate:",
#     len(candidates)
# )


# print(
#     "Subjects requiring review:",
#     len(review_subjects)
# )


# print(
#     "Subjects successfully processed:",
#     len(successful_subjects)
# )


# print(
#     "Subjects skipped:",
#     len(skipped_subjects)
# )


# print(
#     "Subjects failed:",
#     len(failed_subjects)
# )


# print(
#     "Total echo volumes generated/verified:",
#     total_echo_volumes
# )


# # ================================================================
# # SUCCESSFUL
# # ================================================================

# if successful_subjects:

#     print(
#         "\nSuccessful subjects:"
#     )

#     for subject in successful_subjects:

#         print(
#             "  ",
#             subject
#         )


# # ================================================================
# # SKIPPED
# # ================================================================

# if skipped_subjects:

#     print(
#         "\nSkipped subjects:"
#     )

#     for subject in skipped_subjects:

#         print(
#             "  ",
#             subject
#         )


# # ================================================================
# # REVIEW
# # ================================================================

# if review_subjects:

#     print(
#         "\nSubjects requiring manual review:"
#     )

#     for subject in review_subjects:

#         print(
#             "  ",
#             subject
#         )


# # ================================================================
# # FAILED
# # ================================================================

# if failed_subjects:

#     print(
#         "\nFailed subjects:"
#     )

#     for subject in failed_subjects:

#         print(
#             "  ",
#             subject
#         )


# # ================================================================
# # OUTPUT CHECK
# # ================================================================

# print(
#     "\n" + "=" * 80
# )

# print(
#     "CHECKING PROCESSED OUTPUT DIRECTORY"
# )

# print(
#     "=" * 80
# )


# all_output_files = sorted(
#     glob.glob(
#         os.path.join(
#             OUTPUT_ROOT,
#             "A*_echo*.nii.gz"
#         )
#     )
# )


# print(
#     "Echo NIfTI files currently present:",
#     len(all_output_files)
# )


# for path in all_output_files:

#     try:

#         img = nib.load(
#             path
#         )

#         print(
#             f"  {os.path.basename(path)} "
#             f"-> shape={img.shape}, "
#             f"voxel_size={img.header.get_zooms()[:3]}"
#         )

#     except Exception as e:

#         print(
#             f"  {os.path.basename(path)} "
#             f"-> ERROR: {e}"
#         )


# # ================================================================
# # FINAL STATUS
# # ================================================================

# print(
#     "\n" + "=" * 80
# )


# if failed_subjects:

#     print(
#         "STATUS: COMPLETED WITH FAILURES/REVIEW"
#     )

#     print(
#         "Do NOT proceed to later preprocessing for failed "
#         "or review subjects."
#     )

# else:

#     print(
#         "STATUS: MPRAGE 5-ECHO CONVERSION COMPLETED"
#     )


# print(
#     "\nProcessed files are located ONLY under:"
# )

# print(
#     OUTPUT_ROOT
# )


# print(
#     "\nRaw DICOM input remains under:"
# )

# print(
#     INPUT_ROOT
# )


# print(
#     "\nIMPORTANT:"
# )

# print(
#     "No processed files were intentionally written "
#     "to temp_folder."
# )

# print(
#     "The five echo volumes remain separate."
# )

# print(
#     "Do NOT run BET, intensity normalization, "
#     "or MNI registration yet."
# )

# print(
#     "The next step after verification is "
#     "echo comparison/quality inspection."
# )

# print(
#     "=" * 80
# )


# src\convert_mprage_5e.py

"""
======================================================================
COBRE MPRAGE 5-ECHO DICOM -> NIFTI CONVERSION
======================================================================

Purpose
-------
Convert ONLY the MPRAGE series selected by:

    src\check_mprage_sessions.py

The selection manifest is:

    processed_data\smri\mprage_selection\
        mprage_selection_manifest.csv

This script does NOT select sessions or MPRAGE series.

Pipeline
--------
    Raw COBRE DICOM
          |
          v
    check_mprage_sessions.py
          |
          v
    mprage_selection_manifest.csv
          |
          v
    THIS SCRIPT
          |
          v
    5 separate NIfTI echoes
          |
          v
    processed_data\smri\mprage_5e

Important
---------
- Generic: no hardcoded subject ID.
- Generic: no hardcoded ZIP name.
- Generic: no hardcoded session.
- Generic: no hardcoded series number.
- Uses the selection manifest.
- Converts exactly ONE selected MPRAGE per subject.
- Preserves all 5 echoes separately.
- Does NOT average echoes.
- Does NOT modify raw DICOM files.
- Does NOT write processed files into temp_folder.
- Existing valid NIfTI outputs are preserved.
- Invalid/incomplete outputs are not silently accepted.
- DICOM LPS -> NIfTI RAS affine is constructed explicitly.

Expected data
-------------
- Echoes 1,2,3,4,5
- Complete DICOM series
- Consistent geometry
- 256 x 256 matrix
- 192 slices per echo
- 1 mm in-plane spacing
- Valid ImagePositionPatient
- Valid ImageOrientationPatient
- Consistent spatial geometry across echoes

Usage
-----
Default:

    python src\convert_mprage_5e.py

Custom manifest:

    python src\convert_mprage_5e.py --manifest "path\to\manifest.csv"

Custom output:

    python src\convert_mprage_5e.py --output "path\to\output"

======================================================================
"""

import os
import csv
import argparse
from collections import defaultdict

import numpy as np
import pydicom
import nibabel as nib


# ======================================================================
# CONSTANTS
# ======================================================================

EXPECTED_ECHO_NUMBERS = {1, 2, 3, 4, 5}

EXPECTED_ROWS = 256
EXPECTED_COLUMNS = 256
EXPECTED_SLICES_PER_ECHO = 192

EXPECTED_PIXEL_SPACING = 1.0

SLICE_SPACING_TOLERANCE = 0.05
GEOMETRY_TOLERANCE = 0.01


# ======================================================================
# COMMAND-LINE ARGUMENTS
# ======================================================================

parser = argparse.ArgumentParser(
    description=(
        "Convert MPRAGE 5-echo DICOM series selected by "
        "check_mprage_sessions.py into separate NIfTI volumes."
    )
)

parser.add_argument(
    "--manifest",
    type=str,
    default=None,
    help=(
        "Path to mprage_selection_manifest.csv. "
        "If omitted, the standard project location is used."
    ),
)

parser.add_argument(
    "--output",
    type=str,
    default=None,
    help=(
        "Output directory for converted NIfTI files. "
        "If omitted, processed_data/smri/mprage_5e is used."
    ),
)

args = parser.parse_args()


# ======================================================================
# PATHS
# ======================================================================

if args.manifest is not None:

    MANIFEST_PATH = os.path.abspath(
        args.manifest
    )

else:

    MANIFEST_PATH = os.path.abspath(
        os.path.join(
            "processed_data",
            "smri",
            "mprage_selection",
            "mprage_selection_manifest.csv",
        )
    )


if args.output is not None:

    OUTPUT_ROOT = os.path.abspath(
        args.output
    )

else:

    OUTPUT_ROOT = os.path.abspath(
        os.path.join(
            "processed_data",
            "smri",
            "mprage_5e",
        )
    )


# ======================================================================
# HEADER
# ======================================================================

print("=" * 80)
print("COBRE MPRAGE 5-ECHO DICOM -> NIFTI CONVERSION")
print("=" * 80)

print("\nSelection manifest:")
print(MANIFEST_PATH)

print("\nNIfTI output directory:")
print(OUTPUT_ROOT)


# ======================================================================
# CHECK MANIFEST
# ======================================================================

if not os.path.isfile(MANIFEST_PATH):

    raise FileNotFoundError(
        "\nSelection manifest not found:\n"
        f"{MANIFEST_PATH}\n\n"
        "Run check_mprage_sessions.py first."
    )


# ======================================================================
# LOAD SELECTION MANIFEST
# ======================================================================

print("\n" + "=" * 80)
print("LOADING MPRAGE SELECTION MANIFEST")
print("=" * 80)


selected_rows = []

with open(
    MANIFEST_PATH,
    "r",
    newline="",
    encoding="utf-8",
) as csv_file:

    reader = csv.DictReader(csv_file)

    required_columns = {
        "subject",
        "session",
        "series",
        "series_path",
        "selection_status",
    }

    missing_columns = (
        required_columns
        - set(reader.fieldnames or [])
    )

    if missing_columns:

        raise RuntimeError(
            "\nManifest is missing required columns:\n"
            + ", ".join(
                sorted(missing_columns)
            )
        )

    for row in reader:

        if (
            row.get("selection_status", "")
            .strip()
            .upper()
            == "SELECTED"
        ):

            selected_rows.append(row)


if not selected_rows:

    raise RuntimeError(
        "\nNo SELECTED MPRAGE acquisitions were found "
        "in the manifest."
    )


# ======================================================================
# ENSURE ONE SELECTION PER SUBJECT
# ======================================================================

selected_by_subject = {}

for row in selected_rows:

    subject = row["subject"].strip()

    if subject in selected_by_subject:

        raise RuntimeError(
            "\nMore than one SELECTED MPRAGE was found "
            f"for subject {subject}.\n\n"
            "The selection manifest must contain exactly "
            "one selected acquisition per subject."
        )

    selected_by_subject[subject] = row


selected_rows = sorted(
    selected_rows,
    key=lambda row: row["subject"].strip(),
)


print(
    "\nSelected subjects:",
    len(selected_rows),
)


for row in selected_rows:

    print(
        f"  {row['subject']} | "
        f"{row['session']} | "
        f"{row['series']}"
    )


# ======================================================================
# CREATE OUTPUT DIRECTORY
# ======================================================================

os.makedirs(
    OUTPUT_ROOT,
    exist_ok=True,
)


# ======================================================================
# HELPER FUNCTIONS
# ======================================================================

def get_dicom_files(series_path):
    """
    Return all files directly inside a DICOM series directory.

    DICOM files are not required to have a .dcm extension.
    """

    if not os.path.isdir(series_path):

        return []

    files = []

    for name in os.listdir(series_path):

        path = os.path.join(
            series_path,
            name,
        )

        if os.path.isfile(path):

            files.append(path)

    return sorted(files)


def normalize_vector(vector):
    """
    Normalize a 3-D vector.
    """

    vector = np.asarray(
        vector,
        dtype=np.float64,
    )

    norm = np.linalg.norm(vector)

    if norm == 0:

        raise RuntimeError(
            "Encountered zero-length direction vector."
        )

    return vector / norm


def spatial_coordinate(
    ds,
    slice_direction,
):
    """
    Calculate scalar slice position along slice direction.
    """

    position = np.asarray(
        ds.ImagePositionPatient,
        dtype=np.float64,
    )

    return float(
        np.dot(
            position,
            slice_direction,
        )
    )


def read_dicom(path):
    """
    Read a DICOM including pixel data.
    """

    return pydicom.dcmread(
        path,
        stop_before_pixels=False,
    )


def verify_existing_nifti(
    path,
    expected_shape,
):
    """
    Verify an existing NIfTI before allowing it to be skipped.
    """

    try:

        img = nib.load(path)

        data = img.get_fdata(
            dtype=np.float32
        )

        if img.shape != expected_shape:

            return False

        if not np.all(
            np.isfinite(data)
        ):

            return False

        if not np.all(
            np.isfinite(img.affine)
        ):

            return False

        voxel_size = img.header.get_zooms()[:3]

        if not np.all(
            np.isfinite(voxel_size)
        ):

            return False

        return True

    except Exception:

        return False


# ======================================================================
# PROCESSING COUNTERS
# ======================================================================

successful_subjects = []
skipped_subjects = []
failed_subjects = []

total_echo_volumes = 0


# ======================================================================
# PROCESS SELECTED SUBJECTS
# ======================================================================

print("\n" + "=" * 80)
print("STARTING CONVERSION")
print("=" * 80)


for row in selected_rows:

    subject = row["subject"].strip()
    session = row["session"].strip()
    series = row["series"].strip()

    series_path = os.path.abspath(
        row["series_path"].strip()
    )

    print("\n" + "=" * 80)
    print(f"SUBJECT : {subject}")
    print(f"SESSION : {session}")
    print(f"SERIES  : {series}")
    print("=" * 80)

    print("\nSelected DICOM directory:")
    print(series_path)

    # ------------------------------------------------------------------
    # Verify selected DICOM directory
    # ------------------------------------------------------------------

    if not os.path.isdir(series_path):

        print(
            "\nERROR: Selected DICOM directory does not exist."
        )

        failed_subjects.append(subject)

        continue

    dicom_files = get_dicom_files(
        series_path
    )

    print(
        "\nDICOM files found:",
        len(dicom_files),
    )

    if not dicom_files:

        print(
            "ERROR: No DICOM files found."
        )

        failed_subjects.append(subject)

        continue

    # ==================================================================
    # CHECK EXISTING OUTPUTS
    # ==================================================================

    expected_output_paths = [
        os.path.join(
            OUTPUT_ROOT,
            f"{subject}_echo{echo}.nii.gz",
        )
        for echo in range(1, 6)
    ]

    all_existing = all(
        os.path.exists(path)
        for path in expected_output_paths
    )

    if all_existing:

        print(
            "\nAll five NIfTI outputs already exist."
        )

        existing_valid = all(
            verify_existing_nifti(
                path,
                (
                    EXPECTED_ROWS,
                    EXPECTED_COLUMNS,
                    EXPECTED_SLICES_PER_ECHO,
                ),
            )
            for path in expected_output_paths
        )

        if existing_valid:

            print(
                "Existing outputs verified: PASS"
            )

            print(
                "STATUS: SKIPPED"
            )

            skipped_subjects.append(
                subject
            )

            total_echo_volumes += 5

            continue

        print(
            "Existing outputs are invalid/incomplete."
        )

        print(
            "They will be regenerated."
        )

    # ==================================================================
    # READ DICOM FILES
    # ==================================================================

    print(
        "\nReading DICOM files..."
    )

    datasets = []

    read_failed = False

    for index, path in enumerate(
        dicom_files,
        start=1,
    ):

        try:

            ds = read_dicom(path)

            datasets.append(ds)

        except Exception as e:

            print(
                "\nERROR reading DICOM:"
            )

            print(path)

            print(
                "Reason:",
                e,
            )

            read_failed = True

            break

        if index % 100 == 0:

            print(
                f"  Read {index}/{len(dicom_files)} files..."
            )

    if read_failed:

        failed_subjects.append(subject)

        continue

    if not datasets:

        print(
            "ERROR: No DICOM datasets loaded."
        )

        failed_subjects.append(subject)

        continue

    print(
        "All DICOM files loaded successfully."
    )

    # ==================================================================
    # BASIC SERIES VALIDATION
    # ==================================================================

    print(
        "\n" + "-" * 70
    )

    print(
        "DICOM SERIES VERIFICATION"
    )

    print(
        "-" * 70
    )

    series_uids = {
        str(
            getattr(
                ds,
                "SeriesInstanceUID",
                "",
            )
        )
        for ds in datasets
    }

    study_uids = {
        str(
            getattr(
                ds,
                "StudyInstanceUID",
                "",
            )
        )
        for ds in datasets
    }

    if len(series_uids) != 1:

        print(
            "ERROR: Multiple SeriesInstanceUID values."
        )

        failed_subjects.append(subject)

        continue

    if len(study_uids) != 1:

        print(
            "ERROR: Multiple StudyInstanceUID values."
        )

        failed_subjects.append(subject)

        continue

    print(
        "Unique SeriesInstanceUID: 1"
    )

    print(
        "Unique StudyInstanceUID : 1"
    )

    # ==================================================================
    # MATRIX VALIDATION
    # ==================================================================

    rows_values = {
        int(
            getattr(
                ds,
                "Rows",
            )
        )
        for ds in datasets
    }

    columns_values = {
        int(
            getattr(
                ds,
                "Columns",
            )
        )
        for ds in datasets
    }

    print(
        "\nRows values:",
        rows_values,
    )

    print(
        "Columns values:",
        columns_values,
    )

    if rows_values != {
        EXPECTED_ROWS
    }:

        print(
            "ERROR: Expected 256 rows."
        )

        failed_subjects.append(subject)

        continue

    if columns_values != {
        EXPECTED_COLUMNS
    }:

        print(
            "ERROR: Expected 256 columns."
        )

        failed_subjects.append(subject)

        continue

    rows = EXPECTED_ROWS
    columns = EXPECTED_COLUMNS

    # ==================================================================
    # ORIENTATION
    # ==================================================================

    first = datasets[0]

    if not hasattr(
        first,
        "ImageOrientationPatient",
    ):

        print(
            "ERROR: ImageOrientationPatient missing."
        )

        failed_subjects.append(subject)

        continue

    orientation = np.asarray(
        first.ImageOrientationPatient,
        dtype=np.float64,
    )

    if orientation.size != 6:

        print(
            "ERROR: Invalid ImageOrientationPatient."
        )

        failed_subjects.append(subject)

        continue

    column_direction = normalize_vector(
        orientation[:3]
    )

    row_direction = normalize_vector(
        orientation[3:]
    )

    slice_direction = normalize_vector(
        np.cross(
            column_direction,
            row_direction,
        )
    )

    # ==================================================================
    # PIXEL SPACING
    # ==================================================================

    if not hasattr(
        first,
        "PixelSpacing",
    ):

        print(
            "ERROR: PixelSpacing missing."
        )

        failed_subjects.append(subject)

        continue

    pixel_spacing = np.asarray(
        first.PixelSpacing,
        dtype=np.float64,
    )

    if pixel_spacing.size != 2:

        print(
            "ERROR: Invalid PixelSpacing."
        )

        failed_subjects.append(subject)

        continue

    row_spacing = float(
        pixel_spacing[0]
    )

    column_spacing = float(
        pixel_spacing[1]
    )

    print(
        "\nPixel spacing:",
        row_spacing,
        "x",
        column_spacing,
        "mm",
    )

    if not np.isclose(
        row_spacing,
        EXPECTED_PIXEL_SPACING,
        atol=GEOMETRY_TOLERANCE,
    ):

        print(
            "ERROR: Row spacing is not 1 mm."
        )

        failed_subjects.append(subject)

        continue

    if not np.isclose(
        column_spacing,
        EXPECTED_PIXEL_SPACING,
        atol=GEOMETRY_TOLERANCE,
    ):

        print(
            "ERROR: Column spacing is not 1 mm."
        )

        failed_subjects.append(subject)

        continue

    # ==================================================================
    # GROUP BY ECHO
    # ==================================================================

    print(
        "\n" + "-" * 70
    )

    print(
        "GROUPING DICOM FILES BY ECHO"
    )

    print(
        "-" * 70
    )

    echo_groups = defaultdict(list)

    echo_group_failed = False

    for ds in datasets:

        if not hasattr(
            ds,
            "EchoNumbers",
        ):

            print(
                "ERROR: EchoNumbers missing."
            )

            echo_group_failed = True

            break

        try:

            echo_number = int(
                ds.EchoNumbers
            )

        except Exception:

            print(
                "ERROR: Invalid EchoNumbers value."
            )

            echo_group_failed = True

            break

        echo_groups[
            echo_number
        ].append(ds)

    if echo_group_failed:

        failed_subjects.append(subject)

        continue

    found_echo_numbers = set(
        echo_groups.keys()
    )

    print(
        "Echo numbers:",
        sorted(found_echo_numbers),
    )

    if (
        found_echo_numbers
        != EXPECTED_ECHO_NUMBERS
    ):

        print(
            "ERROR: Expected exactly echoes 1-5."
        )

        failed_subjects.append(subject)

        continue

    # ==================================================================
    # SLICE COUNT
    # ==================================================================

    echo_slice_counts = {
        echo: len(
            echo_groups[echo]
        )
        for echo in sorted(
            EXPECTED_ECHO_NUMBERS
        )
    }

    print(
        "Slices per echo:",
        echo_slice_counts,
    )

    if any(
        count
        != EXPECTED_SLICES_PER_ECHO
        for count in echo_slice_counts.values()
    ):

        print(
            "ERROR: Expected 192 slices per echo."
        )

        failed_subjects.append(subject)

        continue

    if len(datasets) != (
        EXPECTED_SLICES_PER_ECHO * 5
    ):

        print(
            "ERROR: Expected 960 DICOM files."
        )

        failed_subjects.append(subject)

        continue

    # ==================================================================
    # ECHO TIME VALIDATION
    # ==================================================================

    echo_times = {}

    echo_time_failed = False

    print(
        "\n" + "-" * 70
    )

    print(
        "ECHO TIME VERIFICATION"
    )

    print(
        "-" * 70
    )

    for echo_number in sorted(
        EXPECTED_ECHO_NUMBERS
    ):

        values = []

        for ds in echo_groups[
            echo_number
        ]:

            if not hasattr(
                ds,
                "EchoTime",
            ):

                print(
                    f"ERROR: Echo {echo_number} "
                    "has no EchoTime."
                )

                echo_time_failed = True

                break

            try:

                values.append(
                    float(ds.EchoTime)
                )

            except Exception:

                print(
                    f"ERROR: Echo {echo_number} "
                    "contains invalid EchoTime."
                )

                echo_time_failed = True

                break

        if echo_time_failed:

            break

        rounded_values = {
            round(
                value,
                5,
            )
            for value in values
        }

        if len(rounded_values) != 1:

            print(
                f"ERROR: Echo {echo_number} "
                "has inconsistent EchoTime values."
            )

            print(
                "Values:",
                sorted(rounded_values),
            )

            echo_time_failed = True

            break

        echo_times[
            echo_number
        ] = float(
            next(
                iter(rounded_values)
            )
        )

        print(
            f"Echo {echo_number}: "
            f"TE={echo_times[echo_number]:.5f} ms"
        )

    if echo_time_failed:

        failed_subjects.append(subject)

        continue

    te_values = [
        echo_times[echo]
        for echo in sorted(
            EXPECTED_ECHO_NUMBERS
        )
    ]

    if not all(
        te_values[i]
        <
        te_values[i + 1]
        for i in range(
            len(te_values) - 1
        )
    ):

        print(
            "ERROR: Echo times are not strictly increasing."
        )

        failed_subjects.append(subject)

        continue

    # ==================================================================
    # CROSS-ECHO GEOMETRY VALIDATION
    # ==================================================================

    print(
        "\n" + "-" * 70
    )

    print(
        "CROSS-ECHO GEOMETRY VERIFICATION"
    )

    print(
        "-" * 70
    )

    reference_positions = None

    geometry_failed = False

    for echo_number in sorted(
        EXPECTED_ECHO_NUMBERS
    ):

        group = echo_groups[
            echo_number
        ]

        positions = []

        for ds in group:

            required_tags = [
                "ImagePositionPatient",
                "ImageOrientationPatient",
                "PixelSpacing",
            ]

            for tag in required_tags:

                if not hasattr(
                    ds,
                    tag,
                ):

                    print(
                        f"ERROR: Echo {echo_number} "
                        f"missing {tag}."
                    )

                    geometry_failed = True

                    break

            if geometry_failed:

                break

            position = np.asarray(
                ds.ImagePositionPatient,
                dtype=np.float64,
            )

            if position.size != 3:

                print(
                    f"ERROR: Echo {echo_number} "
                    "has invalid ImagePositionPatient."
                )

                geometry_failed = True

                break

            positions.append(position)

        if geometry_failed:

            break

        # --------------------------------------------------------------
        # Sort spatially
        # --------------------------------------------------------------

        positions = sorted(
            positions,
            key=lambda position: float(
                np.dot(
                    position,
                    slice_direction,
                )
            ),
        )

        positions = np.asarray(
            positions,
            dtype=np.float64,
        )

        # --------------------------------------------------------------
        # Check duplicate slice positions
        # --------------------------------------------------------------

        rounded_positions = {
            tuple(
                np.round(
                    position,
                    5,
                )
            )
            for position in positions
        }

        if len(rounded_positions) != (
            EXPECTED_SLICES_PER_ECHO
        ):

            print(
                f"ERROR: Echo {echo_number} "
                "contains duplicate slice positions."
            )

            geometry_failed = True

            break

        # --------------------------------------------------------------
        # Cross-echo comparison
        # --------------------------------------------------------------

        if reference_positions is None:

            reference_positions = positions

        else:

            if not np.allclose(
                positions,
                reference_positions,
                atol=GEOMETRY_TOLERANCE,
            ):

                print(
                    f"ERROR: Echo {echo_number} "
                    "does not match Echo 1 spatial geometry."
                )

                geometry_failed = True

                break

    if geometry_failed:

        failed_subjects.append(subject)

        continue

    print(
        "Cross-echo spatial geometry: PASS"
    )

    # ==================================================================
    # PROCESS ECHOES
    # ==================================================================

    subject_success = True

    subject_output_files = []

    for echo_number in sorted(
        EXPECTED_ECHO_NUMBERS
    ):

        print(
            "\n" + "-" * 70
        )

        print(
            f"PROCESSING ECHO {echo_number}"
        )

        print(
            "-" * 70
        )

        group = sorted(
            echo_groups[echo_number],
            key=lambda ds: spatial_coordinate(
                ds,
                slice_direction,
            ),
        )

        # --------------------------------------------------------------
        # Calculate slice spacing
        # --------------------------------------------------------------

        positions = np.asarray(
            [
                ds.ImagePositionPatient
                for ds in group
            ],
            dtype=np.float64,
        )

        coordinates = np.asarray(
            [
                np.dot(
                    position,
                    slice_direction,
                )
                for position in positions
            ],
            dtype=np.float64,
        )

        differences = np.diff(
            coordinates
        )

        if len(differences) == 0:

            print(
                "ERROR: Cannot calculate slice spacing."
            )

            subject_success = False

            break

        slice_spacing = float(
            np.median(
                np.abs(
                    differences
                )
            )
        )

        spacing_deviation = float(
            np.max(
                np.abs(
                    np.abs(
                        differences
                    )
                    - slice_spacing
                )
            )
        )

        print(
            "Calculated slice spacing:",
            slice_spacing,
            "mm",
        )

        print(
            "Maximum spacing deviation:",
            spacing_deviation,
            "mm",
        )

        if slice_spacing <= 0:

            print(
                "ERROR: Invalid slice spacing."
            )

            subject_success = False

            break

        if (
            spacing_deviation
            > SLICE_SPACING_TOLERANCE
        ):

            print(
                "ERROR: Slice spacing is inconsistent."
            )

            subject_success = False

            break

        # --------------------------------------------------------------
        # Load pixels
        # --------------------------------------------------------------

        slices = []

        for index, ds in enumerate(
            group,
            start=1,
        ):

            try:

                pixel_array = ds.pixel_array

            except Exception as e:

                print(
                    "\nERROR reading pixel data:"
                )

                print(
                    "Echo:",
                    echo_number,
                )

                print(
                    "Slice:",
                    index,
                )

                print(
                    "Reason:",
                    e,
                )

                subject_success = False

                break

            if pixel_array.shape != (
                rows,
                columns,
            ):

                print(
                    "ERROR: Unexpected pixel shape:",
                    pixel_array.shape,
                )

                subject_success = False

                break

            # ----------------------------------------------------------
            # DICOM rescale
            # ----------------------------------------------------------

            slope = float(
                getattr(
                    ds,
                    "RescaleSlope",
                    1.0,
                )
            )

            intercept = float(
                getattr(
                    ds,
                    "RescaleIntercept",
                    0.0,
                )
            )

            pixel_array = (
                pixel_array.astype(
                    np.float32
                )
                * slope
                + intercept
            )

            if not np.all(
                np.isfinite(pixel_array)
            ):

                print(
                    "ERROR: Pixel data contains NaN/Inf."
                )

                subject_success = False

                break

            slices.append(
                pixel_array
            )

        if not subject_success:

            break

        # --------------------------------------------------------------
        # Create 3-D volume
        # --------------------------------------------------------------

        volume = np.stack(
            slices,
            axis=2,
        )

        expected_shape = (
            rows,
            columns,
            EXPECTED_SLICES_PER_ECHO,
        )

        if volume.shape != expected_shape:

            print(
                "ERROR: Unexpected volume shape:",
                volume.shape,
            )

            subject_success = False

            break

        print(
            "Volume shape:",
            volume.shape,
        )

        print(
            "Echo time:",
            echo_times[echo_number],
            "ms",
        )

        print(
            "Intensity min:",
            float(volume.min()),
        )

        print(
            "Intensity max:",
            float(volume.max()),
        )

        print(
            "Intensity mean:",
            float(volume.mean()),
        )

        print(
            "Intensity std:",
            float(volume.std()),
        )

        # ==================================================================
        # DICOM LPS -> NIFTI RAS AFFINE
        # ==================================================================

        first_position = np.asarray(
            group[0].ImagePositionPatient,
            dtype=np.float64,
        )

        lps_affine = np.eye(
            4,
            dtype=np.float64,
        )

        # Pixel array:
        #   axis 0 = rows
        #   axis 1 = columns
        #   axis 2 = slices
        #
        # DICOM:
        #   ImageOrientationPatient[:3]
        #       = direction of increasing columns
        #
        #   ImageOrientationPatient[3:]
        #       = direction of increasing rows
        #
        # Therefore the affine for the numpy volume is:
        #   axis 0 -> row direction
        #   axis 1 -> column direction
        #   axis 2 -> slice direction

        lps_affine[:3, 0] = (
            row_direction
            * row_spacing
        )

        lps_affine[:3, 1] = (
            column_direction
            * column_spacing
        )

        lps_affine[:3, 2] = (
            slice_direction
            * slice_spacing
        )

        lps_affine[:3, 3] = (
            first_position
        )

        # DICOM LPS -> NIfTI RAS

        lps_to_ras = np.diag(
            [
                -1.0,
                -1.0,
                 1.0,
                 1.0,
            ]
        )

        ras_affine = (
            lps_to_ras
            @
            lps_affine
        )

        if not np.all(
            np.isfinite(ras_affine)
        ):

            print(
                "ERROR: NIfTI affine contains NaN/Inf."
            )

            subject_success = False

            break

        # ==================================================================
        # CREATE NIFTI
        # ==================================================================

        nii = nib.Nifti1Image(
            volume,
            ras_affine,
        )

        nii.header.set_xyzt_units(
            "mm"
        )

        nii.header["descrip"] = (
            f"COBRE 5-echo MPRAGE "
            f"Subject={subject} "
            f"Session={session} "
            f"Echo={echo_number} "
            f"TE={echo_times[echo_number]:.5f}ms"
        )

        output_path = os.path.join(
            OUTPUT_ROOT,
            f"{subject}_echo{echo_number}.nii.gz",
        )

        # ==================================================================
        # EXISTING INDIVIDUAL OUTPUT
        # ==================================================================

        if os.path.exists(
            output_path
        ):

            print(
                "\nOutput already exists:"
            )

            print(
                output_path
            )

            if verify_existing_nifti(
                output_path,
                volume.shape,
            ):

                print(
                    "Existing file verification: PASS"
                )

                subject_output_files.append(
                    output_path
                )

                continue

            print(
                "Existing file is invalid."
            )

            print(
                "It will be replaced."
            )

            try:

                os.remove(
                    output_path
                )

            except Exception as e:

                print(
                    "ERROR: Could not remove invalid "
                    "existing output:",
                    e,
                )

                subject_success = False

                break

        # ==================================================================
        # SAVE
        # ==================================================================

        print(
            "\nSaving NIfTI:"
        )

        print(
            output_path
        )

        try:

            nib.save(
                nii,
                output_path,
            )

        except Exception as e:

            print(
                "ERROR saving NIfTI:",
                e,
            )

            subject_success = False

            break

        # ==================================================================
        # RELOAD + VERIFY
        # ==================================================================

        try:

            check = nib.load(
                output_path
            )

            check_data = check.get_fdata(
                dtype=np.float32
            )

        except Exception as e:

            print(
                "ERROR reloading saved NIfTI:",
                e,
            )

            subject_success = False

            break

        if check.shape != volume.shape:

            print(
                "ERROR: Saved NIfTI shape mismatch."
            )

            subject_success = False

            break

        voxel_size = (
            check.header
            .get_zooms()[:3]
        )

        expected_voxel_size = (
            row_spacing,
            column_spacing,
            slice_spacing,
        )

        if not np.allclose(
            voxel_size,
            expected_voxel_size,
            atol=0.01,
        ):

            print(
                "ERROR: Saved NIfTI voxel size mismatch."
            )

            print(
                "Expected:",
                expected_voxel_size,
            )

            print(
                "Found:",
                voxel_size,
            )

            subject_success = False

            break

        if not np.all(
            np.isfinite(check_data)
        ):

            print(
                "ERROR: Saved NIfTI contains NaN/Inf."
            )

            subject_success = False

            break

        if not np.all(
            np.isfinite(check.affine)
        ):

            print(
                "ERROR: Saved NIfTI affine contains NaN/Inf."
            )

            subject_success = False

            break

        actual_voxels = int(
            np.prod(
                check.shape
            )
        )

        expected_voxels = int(
            np.prod(
                volume.shape
            )
        )

        if actual_voxels != expected_voxels:

            print(
                "ERROR: Voxel count mismatch."
            )

            subject_success = False

            break

        print(
            f"Echo {echo_number} conversion verification: PASS"
        )

        subject_output_files.append(
            output_path
        )

    # ==================================================================
    # SUBJECT FAILURE
    # ==================================================================

    if not subject_success:

        print(
            "\nSTATUS: FAILED"
        )

        # Remove only outputs created/accepted during this subject
        # conversion. Unrelated subjects are never touched.

        for path in subject_output_files:

            try:

                if os.path.exists(path):

                    os.remove(path)

                    print(
                        "Removed incomplete output:",
                        os.path.basename(path),
                    )

            except Exception as e:

                print(
                    "WARNING: Could not remove incomplete output:",
                    path,
                    e,
                )

        failed_subjects.append(
            subject
        )

        continue

    # ==================================================================
    # FINAL SUBJECT VERIFICATION
    # ==================================================================

    if len(subject_output_files) != 5:

        print(
            "\nERROR: Expected exactly five output NIfTIs."
        )

        failed_subjects.append(
            subject
        )

        continue

    final_valid = True

    for path in subject_output_files:

        if not verify_existing_nifti(
            path,
            (
                EXPECTED_ROWS,
                EXPECTED_COLUMNS,
                EXPECTED_SLICES_PER_ECHO,
            ),
        ):

            print(
                "ERROR: Final output verification failed:",
                path,
            )

            final_valid = False

            break

    if not final_valid:

        failed_subjects.append(
            subject
        )

        continue

    # ==================================================================
    # SUCCESS
    # ==================================================================

    print(
        "\n" + "=" * 70
    )

    print(
        f"SUBJECT {subject} COMPLETED SUCCESSFULLY"
    )

    print(
        "=" * 70
    )

    for path in subject_output_files:

        print(
            "  ",
            os.path.basename(path),
        )

    successful_subjects.append(
        subject
    )

    total_echo_volumes += 5


# ======================================================================
# FINAL SUMMARY
# ======================================================================

print("\n" + "=" * 80)
print("MPRAGE 5-ECHO CONVERSION SUMMARY")
print("=" * 80)

print(
    "Subjects selected in manifest :",
    len(selected_rows),
)

print(
    "Subjects successfully processed:",
    len(successful_subjects),
)

print(
    "Subjects skipped              :",
    len(skipped_subjects),
)

print(
    "Subjects failed               :",
    len(failed_subjects),
)

print(
    "Total echo volumes verified   :",
    total_echo_volumes,
)


# ======================================================================
# SUCCESSFUL SUBJECTS
# ======================================================================

if successful_subjects:

    print(
        "\nSuccessful subjects:"
    )

    for subject in successful_subjects:

        print(
            "  ",
            subject,
        )


# ======================================================================
# SKIPPED SUBJECTS
# ======================================================================

if skipped_subjects:

    print(
        "\nSkipped subjects:"
    )

    for subject in skipped_subjects:

        print(
            "  ",
            subject,
        )


# ======================================================================
# FAILED SUBJECTS
# ======================================================================

if failed_subjects:

    print(
        "\nFailed subjects:"
    )

    for subject in failed_subjects:

        print(
            "  ",
            subject,
        )


# ======================================================================
# OUTPUT DIRECTORY CHECK
# ======================================================================

print(
    "\n" + "=" * 80
)

print(
    "CHECKING CONVERTED OUTPUTS"
)

print(
    "=" * 80
)


output_files = sorted(
    [
        os.path.join(
            OUTPUT_ROOT,
            name,
        )
        for name in os.listdir(
            OUTPUT_ROOT
        )
        if name.endswith(
            ".nii.gz"
        )
        and "_echo" in name
    ]
)


print(
    "NIfTI echo files currently present:",
    len(output_files),
)


# ======================================================================
# FINAL STATUS
# ======================================================================

print(
    "\n" + "=" * 80
)

if failed_subjects:

    print(
        "STATUS: CONVERSION COMPLETED WITH FAILURES"
    )

    print(
        "Do NOT proceed to later preprocessing "
        "for failed subjects."
    )

else:

    print(
        "STATUS: MPRAGE 5-ECHO CONVERSION COMPLETED"
    )

print(
    "=" * 80
)

print(
    "\nSelection manifest used:"
)

print(
    MANIFEST_PATH
)

print(
    "\nProcessed NIfTI files are located under:"
)

print(
    OUTPUT_ROOT
)

print(
    "\nRaw DICOM files were not modified."
)

print(
    "All five echoes remain separate."
)

print(
    "Do NOT start later preprocessing until "
    "conversion QC is verified."
)

print(
    "=" * 80
)