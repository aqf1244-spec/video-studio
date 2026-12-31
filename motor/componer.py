"""Le pasa el encargo de la música a GPT-6.3 Astra en Codex, con la herramienta para escuchar conectada.

    python3 componer.py VIDEO/encargo-musica.md [--modelo gpt-6.3-astra] [--esfuerzo high]

Necesita Codex instalado y con sesión iniciada. El modelo solo puede escribir dentro de la carpeta del encargo.
"""
import argparse, json, shutil, subprocess, sys
from pathlib import Path

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("encargo", type=Path)
p.add_argument("--modelo", default="gpt-6.3-astra")
p.add_argument("--esfuerzo", default="high")
a = p.parse_args()
codex = shutil.which("codex") or sys.exit("No encuentro Codex. Instálalo e inicia sesión, o busca música con licencia.")
brief = a.encargo.resolve()
work = brief.parent
ears = Path(__file__).with_name("oidos.py").resolve()
sys.exit(subprocess.run(
    [codex, "exec", "--ignore-user-config", "--skip-git-repo-check", "-m", a.modelo, "-s", "workspace-write", "-C", str(work),
     "-c", f"model_reasoning_effort={json.dumps(a.esfuerzo)}", "-c", 'approval_policy="never"',
     "-c", f"mcp_servers.oidos.command={json.dumps(sys.executable)}",
     "-c", f"mcp_servers.oidos.args={json.dumps(['-I', str(ears), str(work)])}",
     "-o", str(work / "notas-musica.md"), "-"], input=brief.read_text(encoding="utf-8"), text=True, encoding="utf-8").returncode)
