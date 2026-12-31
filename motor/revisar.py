"""Revisa un video terminado y arma hojas de cuadros para mirarlo. Solo necesita ffmpeg.

    python3 revisar.py video.mp4 [--tira 4.2 --tira 9.0]

Escribe junto al video: NOMBRE.hoja-NN.png (un cuadro cada 0,5 s) y NOMBRE.tira-T.png
(12 cuadros seguidos desde el segundo T, para mirar un corte o un movimiento rápido).
"""
import argparse, json, re, subprocess, sys
from fractions import Fraction
from pathlib import Path

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("video", type=Path)
p.add_argument("--tira", type=float, action="append", default=[])
a = p.parse_args()
v, base = str(a.video), a.video.with_suffix("")
run = lambda *c: subprocess.run(c, capture_output=True)
info = json.loads(run("ffprobe", "-v", "error", "-count_packets", "-show_streams", "-of", "json", v).stdout or b"{}")
streams = info.get("streams") or sys.exit(f"No pude leer {v}")
s = next(x for x in streams if x["codec_type"] == "video")
fps, total = Fraction(s["avg_frame_rate"]), int(s["nb_read_packets"])
fail = []

W, H = 48, 60
r = run("ffmpeg", "-v", "error", "-i", v, "-vf", f"scale={W}:{H}:flags=area,format=gray", "-f", "rawvideo", "-")
if r.stderr.strip():
    fail.append("errores al decodificar: " + r.stderr.decode(errors="replace")[:200])
size = W * H
f = [r.stdout[i:i + size] for i in range(0, len(r.stdout), size)]
if len(f) != total:
    fail.append(f"se leyeron {len(f)} cuadros de {total}")
diff = lambda x, y: sum(abs(m - n) for m, n in zip(x, y)) / size
d = [diff(f[i], f[i + 1]) for i in range(len(f) - 1)]
# Un parpadeo es un cuadro distinto a sus dos vecinos, cuando los vecinos se parecen entre sí.
flash = [i for i in range(1, len(f) - 1)
         if min(d[i - 1], d[i]) > 6 and diff(f[i - 1], f[i + 1]) < .45 * min(d[i - 1], d[i])]
if flash:
    fail.append("posibles parpadeos en los segundos " + ", ".join(f"{float(i / fps):.2f}" for i in flash[:12]))
print(f"{s['width']}x{s['height']}, {float(fps):g} cuadros/s, {total} cuadros, {float(total / fps):.2f} s")

if any(x["codec_type"] == "audio" for x in streams):
    log = run("ffmpeg", "-hide_banner", "-nostats", "-i", v, "-map", "0:a:0", "-af", "ebur128=peak=true", "-f", "null", "-").stderr.decode()
    end = log[log.rfind("Integrated loudness"):]
    lufs, peak = (float(re.search(k + r":\s+(-?[\d.]+|-inf)", end)[1]) for k in ("I", "Peak"))
    print(f"audio {lufs} LUFS (ideal -14), pico {peak} dBTP (máximo -1)")
    if abs(lufs + 14) > .7 or peak > -1:
        fail.append("volumen fuera de lo recomendado")
else:
    print("sin audio")

rows = min(5, max(1, -(-int(total / fps * 2) // 6)))
vf = f"scale=270:-2,tile=6x{rows}"
run("ffmpeg", "-y", "-v", "error", "-i", v, "-vf", "fps=2:round=up:start_time=0," + vf, f"{base}.hoja-%02d.png")
for t in a.tira:
    run("ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", v, "-vf", "scale=320:-2,tile=6x2", "-frames:v", "1", f"{base}.tira-{t:g}.png")
for x in sorted(a.video.parent.glob(a.video.stem + ".hoja-*.png")) + sorted(a.video.parent.glob(a.video.stem + ".tira-*.png")):
    print(x)
for x in fail:
    print("REVISAR:", x)
print("Los números no ven el diseño: abre las hojas y míralas.")
sys.exit(bool(fail))
