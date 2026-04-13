# acdc_batch_segmentation_fixed.py
import os
import subprocess
import tifffile
import tempfile

# ===========================
# 1) Automatically find TIFFs
# ===========================
experiment_root = "/Users/cole/Desktop/cellacdc-5.5"

zstack_paths = []

for root, dirs, files in os.walk(experiment_root):
    if os.path.basename(root) == "Images":  # respect Cell-ACDC structure
        for file in files:
            if file.lower().endswith(".tif"):
                zstack_paths.append(os.path.join(root, file))

print(f"Found {len(zstack_paths)} TIFF files.")

# ===========================
# 2) Base workflow sections
# ===========================
base_config = {
    'workflow': {'type': 'segmentation and/or tracking'},
    'initialization': {
        'user_ch_name': '',
        'segm_endname': 'segm_c0.npz',
        'model_name': 'cellpose_v3',
        'tracker_name': '',
        'do_tracking': 'False',
        'do_postprocess': 'False',
        'do_save': 'True',
        'image_channel_tracker': 'None',
        'isSegm3D': 'True',
        'use_ROI': 'False',
        'second_channel_name': 'None',
        'use3DdataFor2Dsegm': 'False'
    },
    'init_segmentation_model_params': {
        'model_type': 'cyto3',
        'gpu': 'True',
        'device': 'None',
        'denoise_before_segmentation': 'False',
        'denoise_model_type': 'one-click',
        'denoise_mode': 'denoise'
    },
    'segmentation_model_params': {
        'diameter': '9.0',
        'flow_threshold': '0.4',
        'cellprob_threshold': '0.0',
        'stitch_threshold': '0.0',
        'min_size': '15',
        'anisotropy': '0.0',
        'normalize': 'True',
        'resample': 'True',
        'segment_3D_volume': 'False',
        'denoise_normalize': 'False',
        'rescale_intensity_low_val_perc': '0.0',
        'rescale_intensity_high_val_perc': '100.0',
        'sharpen': '0',
        'low_percentile': '1.0',
        'high_percentile': '99.0',
        'title_norm': '0',
        'norm3D': 'False'
    },
    'standard_postprocess_features': {
        'min_solidity': '0.5',
        'min_area': '10',
        'max_elongation': '3.0',
        'min_obj_no_zslices': '1'
    }
}

# ===========================
# 3) Loop through all z-stacks
# ===========================
for path in zstack_paths:
    # Read Z dimension
    img = tifffile.imread(path)
    if img.ndim == 3:
        zsize = img.shape[0]  # (Z, Y, X)
    elif img.ndim == 2:
        zsize = 1
    else:
        raise ValueError(f"Unsupported image shape: {img.shape}")

    # Prepare metadata section manually
    metadata_lines = f"[metadata]\nSizeT = 1\nSizeZ = {zsize}\n\n"

    # Temporary workflow filename
    tmp_ini = os.path.join(
    tempfile.gettempdir(),
    f"acdc_workflow_{os.path.basename(path).replace('.tif','')}.ini"
)
    with open(tmp_ini, 'w') as f:
        # Paths section
        f.write("[paths_to_segment]\n")
        f.write(f"paths = {path}\n")
        f.write("stop_frame_numbers = 1\n\n")

        # Metadata section
        f.write(metadata_lines)

        # Write all other sections
        for section, params in base_config.items():
            f.write(f"[{section}]\n")
            for key, val in params.items():
                f.write(f"{key} = {val}\n")
            f.write("\n")

    # Run Cell-ACDC CLI
    print(f"Running segmentation on {path} (Z={zsize})...")
    subprocess.run(["acdc", "-p", tmp_ini])