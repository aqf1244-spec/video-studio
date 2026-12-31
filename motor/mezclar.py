"""Une la imagen y el audio con volumen para redes (-14 LUFS, pico máximo -1 dBTP). Solo necesita ffmpeg.

    python3 mezclar.py imagen.mp4 audio.wav final.mp4
"""
import re, subprocess, sys
from pathlib import Path

if len(sys.argv) != 4:
    sys.exit(__doc__)
video, audio, out = sys.argv[1:]
if Path(out).exists():
    sys.exit(f"{out} ya existe. Usa otro nombre para no pisar una versión anterior.")


def measure(path):
    log = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-map", "0:a:0", "-af", "ebur128=peak=true",
                          "-f", "null", "-"], capture_output=True, check=True).stderr.decode()
    end = log[log.rfind("Integrated loudness"):]
    return [float(re.search(k + r":\s+(-?[\d.]+|-inf)", end)[1]) for k in ("I", "Peak")]


length = lambda path: float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]))
gain = -14 - measure(audio)[0]
if gain == float("inf"):
    sys.exit("El audio está en silencio.")
if abs(length(video) - length(audio)) > .05:
    print(f"OJO: el video dura {length(video):.2f} s y el audio {length(audio):.2f} s")
subprocess.run(["ffmpeg", "-n", "-v", "error", "-i", video, "-i", audio, "-map", "0:v", "-map", "1:a", "-t", str(length(video)),
                "-c:v", "copy", "-af", f"volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.708:level=false,aresample=48000",
                "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out], check=True)
print(out, "| %.1f LUFS, pico %.1f dBTP" % tuple(measure(out)))
