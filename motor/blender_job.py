"""Blender side of render.py. Only run local, reviewed film sources."""
import json
from pathlib import Path
from fractions import Fraction
import runpy
import sys

import bpy

config, film, src, dest = sys.argv[sys.argv.index("--") + 1:]
a, root, source, out = json.loads(config), Path(film), Path(src), Path(dest)
if a["blend"]:
    bpy.ops.wm.open_mainfile(filepath=src, load_ui=False, use_scripts=False)
else:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sys.path.insert(0, str(root))
    build = runpy.run_path(src)["build"]
    build(bpy.context.scene, root, a["fmt"] or "16x9")
s = bpy.context.scene
r = s.render
if not s.camera and not (s.sequence_editor and r.use_sequencer):
    raise ValueError("Set an active camera or an edited sequence.")
start, end = a["range"] or [s.frame_start, s.frame_end]
stills = a["stills"]
if not s.frame_start <= start <= end <= s.frame_end or any(
        not start <= n <= end for n in stills or []):
    raise ValueError(f"Requested frames outside {s.frame_start}..{s.frame_end}")
if not a["blend"]:
    s.frame_set(s.frame_start)
    r.filepath = "//frames/"
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "scene.blend"), relative_remap=True)

# Keep preview overrides out of the editable scene.
r.threads_mode = "FIXED"
r.threads = a["threads"]
r.resolution_percentage = a["scale"]
size = [int(n * a["scale"] / 100) for n in (r.resolution_x, r.resolution_y)]
if any(n < 2 or n % 2 for n in size) and not (stills or a["build_only"]):
    raise ValueError(f"H.264 needs even dimensions. Choose another scale for {size}.")
if r.engine != "CYCLES":
    if a["samples"] or a["device"] != "AUTO":
        raise ValueError("--samples and --device are Cycles overrides only.")
else:
    if a["samples"]:
        s.cycles.samples = a["samples"]
    device = a["device"]
    if device == "AUTO":
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for device in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI", "CPU"):
            if device == "CPU":
                print("No encontré una GPU: el render va a ser lento.")
                break
            try:
                prefs.compute_device_type = device
                prefs.refresh_devices()
            except TypeError:  # this Blender build does not offer that backend
                continue
            if any(d.type == device for d in prefs.devices):
                break
    if device == "CPU":
        s.cycles.device = "CPU"
    elif device:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = device
        prefs.refresh_devices()
        if not any(d.type == device for d in prefs.devices):
            raise RuntimeError(f"No {device} device detected by Blender.")
        for d in prefs.devices:
            d.use = d.type == device
        s.cycles.device = "GPU"
        if device == "OPTIX" and s.cycles.use_denoising:
            s.cycles.denoiser = "OPTIX"
        print("Cycles", device, [d.name for d in prefs.devices if d.use])

fps = Fraction(r.fps, 1) / Fraction(str(round(r.fps_base, 6)))
meta = {"blender": bpy.app.version_string, "engine": r.engine, "source": src,
        "fps": str(fps), "range": [start, end], "size": size, "settings": a}
(out / "render.json").write_text(json.dumps(meta, indent=2) + "\n")
if not a["build_only"]:
    frames = out / "frames"
    frames.mkdir()
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    r.image_settings.color_depth = "8"
    r.image_settings.compression = 15
    r.use_file_extension = True
    r.filepath = str(frames / "######")
    r.use_overwrite = False
    s.frame_start, s.frame_end, s.frame_step = start, end, 1
    if stills:
        for frame in sorted(set(stills)):
            s.frame_set(frame)
            r.filepath = str(frames / f"{frame:06d}.png")
            bpy.ops.render.render(write_still=True)
    else:
        bpy.ops.render.render(animation=True)
    for frame in stills or range(start, end + 1):
        if not (frames / f"{frame:06d}.png").is_file():
            raise RuntimeError(f"Blender did not write frame {frame}")
