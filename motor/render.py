"""Renderiza un video hecho en Blender. Cada toma queda en su propia carpeta: VIDEO/out/TOMA.

    python3 render.py VIDEO --take prueba1 --fmt 4x5 --stills 1,60 --scale 40 --samples 16
    python3 render.py VIDEO --take borrador1 --fmt 4x5 --scale 40 --samples 16
    python3 render.py VIDEO --take final1 --fmt 4x5
    python3 render.py VIDEO --take final2 --fmt 4x5 --range 200 260 --base final1   (rehace solo esos cuadros)
"""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from fractions import Fraction

FORMATS = ("16x9", "9x16", "4x5", "1x1")


def positive(value):
    n = int(value)
    if n < 1:
        raise argparse.ArgumentTypeError("must be positive")
    return n


def options():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("film", type=Path)
    p.add_argument("--take", required=True, help="nombre nuevo para esta toma, dentro de VIDEO/out")
    p.add_argument("--fmt", choices=FORMATS, help="formato que recibe build(); sin esto, 16x9")
    p.add_argument("--blend", type=Path, help="renderiza un .blend propio en vez de scene.py")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--stills", help="cuadros sueltos separados por coma; arma también hoja.png")
    mode.add_argument("--range", nargs=2, type=int, metavar=("START", "END"), help="tramo de cuadros, incluye los dos extremos")
    mode.add_argument("--build-only", action="store_true")
    p.add_argument("--scale", type=int, default=100, help="porcentaje del tamaño, de 1 a 100")
    p.add_argument("--samples", type=positive, help="muestras de Cycles: 16 para borrador, 64 o más para el final")
    p.add_argument("--device", default="AUTO",
                   choices=["AUTO", "CPU", "OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"], help="AUTO usa la GPU si Blender encuentra una")
    p.add_argument("--base", help="toma terminada que aporta los cuadros fuera de --range")
    p.add_argument("--threads", type=positive, default=2)
    a = p.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", a.take):
        p.error("usa un nombre de toma simple, sin espacios")
    if not 1 <= a.scale <= 100:
        p.error("--scale va de 1 a 100")
    if a.blend and (a.fmt or a.build_only):
        p.error("un .blend guardado ya trae su formato y su cámara")
    if a.base and not a.range:
        p.error("--base necesita --range")
    if a.stills is not None:
        try:
            a.stills = [int(i) for i in a.stills.split(",")]
        except ValueError:
            p.error("escribe los cuadros así: --stills 1,24,48")
    return a


def main():
    a = options()
    blender = shutil.which(os.environ.get("BLENDER_BIN", "blender"))
    if not blender:
        sys.exit("No encuentro Blender. Instálalo o indica su ruta en BLENDER_BIN.")
    root = a.film.resolve()
    source = (a.blend or (root / "scene.py")).resolve()
    if not root.is_dir() or not source.is_file():
        sys.exit(f"Falta la carpeta del video o el archivo {source}")
    if not (a.stills or a.build_only) and not all(shutil.which(x) for x in ("ffmpeg", "ffprobe")):
        sys.exit("Falta FFmpeg (con ffprobe) para armar el video.")
    out = root / "out" / a.take
    base = root / "out" / a.base if a.base else None
    if base and not (base / "render.json").is_file():
        sys.exit(f"No encuentro la toma base {base}")
    try:
        out.mkdir(parents=True, exist_ok=False)
    except FileExistsError:
        sys.exit(f"La toma {out} ya existe. Usa otro nombre en --take para no pisarla.")
    if not a.blend:
        shutil.copy2(source, out / "scene.py")
    cmd = [blender, "-b", "--factory-startup", "--disable-autoexec", "-t", str(a.threads),
           "--python-exit-code", "1", "-P", str(Path(__file__).with_name("blender_job.py").resolve()),
           "--", json.dumps(vars(a), default=str), str(root), str(source), str(out)]
    if subprocess.run(cmd).returncode:
        if not list(out.glob("frames/*.png")):
            shutil.rmtree(out)  # nada útil quedó en esta toma: el nombre se puede volver a usar
        sys.exit("Blender falló. El error está más arriba.")
    info = json.loads((out / "render.json").read_text())
    if a.build_only or a.stills:
        pngs = sorted(out.glob("frames/*.png"))
        if len(pngs) > 1 and shutil.which("ffmpeg"):
            inputs = [x for png in pngs for x in ("-i", str(png))]
            small = "".join(f"[{i}]scale=480:-2[s{i}];" for i in range(len(pngs)))
            row = "".join(f"[s{i}]" for i in range(len(pngs)))
            subprocess.run(["ffmpeg", "-v", "error", *inputs, "-filter_complex", f"{small}{row}hstack=inputs={len(pngs)}",
                            "-frames:v", "1", str(out / "hoja.png")], check=True)
        print(out)
        return
    start, end = info["range"]
    if base:
        old = json.loads((base / "render.json").read_text())
        if old["size"] != info["size"] or old["fps"] != info["fps"]:
            sys.exit("La toma base tiene otro tamaño u otra velocidad de cuadros.")
        start, end = old["range"]
        for i in range(start, end + 1):
            name = f"frames/{i:06d}.png"
            if not (out / name).exists():
                shutil.copy2(base / name, out / name)
        (out / "render.json").write_text(json.dumps({**info, "range": [start, end], "base": a.base}, indent=2) + "\n")
    n = end - start + 1
    fps = info["fps"]
    movie = out / "picture.silent.mp4"
    subprocess.run(["ffmpeg", "-n", "-v", "error", "-framerate", fps, "-start_number", str(start),
                    "-i", str(out / "frames/%06d.png"), "-frames:v", str(n), "-an",
                    "-c:v", "libx264", "-threads", str(a.threads), "-crf", "16",
                    "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(movie)], check=True)
    probe = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames",
                                     "-show_entries", "stream=nb_read_frames,avg_frame_rate,width,height",
                                     "-of", "json", str(movie)])
    v = json.loads(probe)["streams"][0]
    if (int(v["nb_read_frames"]) != n or Fraction(v["avg_frame_rate"]) != Fraction(fps)
            or [v["width"], v["height"]] != info["size"]):
        sys.exit(f"El video no coincide con lo que renderizó Blender: {v}")
    print(f"{movie} | {n} cuadros a {fps} por segundo")


if __name__ == "__main__":
    main()
