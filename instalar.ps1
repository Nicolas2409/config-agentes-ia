$ErrorActionPreference = 'Stop'
$claude = Join-Path $HOME '.claude'

foreach ($cmd in 'git', 'python', 'node') {
    if (-not (Get-Command $cmd -ErrorAction SilentlyContinue)) { throw "Falta $cmd en este PC: instálalo y vuelve a correr el script." }
}

New-Item -ItemType Directory -Force (Join-Path $HOME '.codex') | Out-Null
python (Join-Path $claude 'scripts\sincronizar_reglas.py')

$hooks = @'
import json, sys
from pathlib import Path
claude = Path.home() / ".claude"
ruta = claude / "settings.json"
datos = json.loads(ruta.read_text(encoding="utf-8-sig")) if ruta.exists() else {}
pre = datos.setdefault("hooks", {}).setdefault("PreToolUse", [])
deseados = {"Read": "guard-read.js", "Write|Bash|PowerShell": "guard-write.js"}
cambio = False
for matcher, script in deseados.items():
    if any(script in h.get("command", "") for g in pre for h in g.get("hooks", [])):
        continue
    comando = f'node "{claude / "hooks" / script}"'
    pre.append({"matcher": matcher, "hooks": [{"type": "command", "command": comando, "timeout": 5}]})
    cambio = True
if cambio:
    if ruta.exists():
        ruta.with_suffix(".json.antes-de-instalar").write_text(ruta.read_text(encoding="utf-8-sig"), encoding="utf-8")
    ruta.write_text(json.dumps(datos, indent=2, ensure_ascii=False), encoding="utf-8")
    print("Hooks de proteccion agregados a settings.json")
else:
    print("Hooks de proteccion ya estaban en settings.json")
'@
$hooks | python -

Write-Host 'Listo. Abre una sesion nueva de Claude Code y de Codex para que tomen las reglas.'
