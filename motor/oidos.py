"""Los "oídos" del agente: un servidor MCP local con una sola herramienta, listen, que le entrega audio al modelo.

    python3 oidos.py CARPETA      (solo lee archivos dentro de CARPETA; no abre puertos)

Sirve con modelos que aceptan audio. Se probó con GPT-6.3 Astra en Codex; componer.py lo conecta solo.
"""
import base64, json, subprocess, sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
TOOL = {"name": "listen",
        "description": f"Hear a sound or video file under {ROOT}. Returns the audio itself. Use start and seconds to focus on a passage (max 60 s).",
        "inputSchema": {"type": "object", "required": ["path"], "properties": {
            "path": {"type": "string", "description": "path inside the folder"},
            "start": {"type": "number", "default": 0}, "seconds": {"type": "number", "default": 60}}},
        "annotations": {"readOnlyHint": True, "destructiveHint": False, "openWorldHint": False}}


def listen(a):
    p = (ROOT / a["path"]).resolve()
    if not p.is_relative_to(ROOT) or not p.is_file():
        raise ValueError(f"not a file under {ROOT}")
    start, seconds = max(0., float(a.get("start") or 0)), min(60., max(.1, float(a.get("seconds") or 60)))
    r = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-ss", str(start), "-t", str(seconds), "-i", str(p), "-map", "0:a:0",
                        "-ac", "2", "-ar", "24000", "-c:a", "libmp3lame", "-b:a", "128k", "-f", "mp3", "-"], capture_output=True)
    if r.returncode or not r.stdout:
        raise ValueError(r.stderr.decode()[-400:] or "no audio")
    return [{"type": "text", "text": f"{p.name}, from {start}s, up to {seconds}s"},
            {"type": "audio", "data": base64.b64encode(r.stdout).decode(), "mimeType": "audio/mpeg"}]


for line in sys.stdin:
    if not line.strip():
        continue
    m = json.loads(line)
    if m.get("id") is None:
        continue
    reply = {"jsonrpc": "2.0", "id": m["id"]}
    method, params = m.get("method"), m.get("params") or {}
    if method == "initialize":
        reply["result"] = {"protocolVersion": params.get("protocolVersion", "2025-06-18"), "capabilities": {"tools": {}},
                           "serverInfo": {"name": "oidos", "version": "1"}}
    elif method == "tools/list":
        reply["result"] = {"tools": [TOOL]}
    elif method == "tools/call":
        try:
            reply["result"] = {"content": listen(params.get("arguments") or {})}
        except Exception as e:
            reply["result"] = {"content": [{"type": "text", "text": f"error: {e}"}], "isError": True}
    elif method == "ping":
        reply["result"] = {}
    else:
        reply["error"] = {"code": -32601, "message": "unknown method"}
    print(json.dumps(reply), flush=True)
