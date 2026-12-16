import re
from pathlib import Path

home = Path.home()
fuente = home / ".claude" / "reglas-codigo.md"
destino = home / ".codex" / "AGENTS.md"
inicio, fin = "<!-- reglas-codigo:start -->", "<!-- reglas-codigo:end -->"

bloque = f"{inicio}\n{fuente.read_text(encoding='utf-8').strip()}\n{fin}"
actual = destino.read_text(encoding="utf-8") if destino.exists() else ""
patron = re.compile(re.escape(inicio) + r".*?" + re.escape(fin), re.S)
nuevo = patron.sub(lambda _: bloque, actual) if patron.search(actual) else f"{bloque}\n\n{actual}".rstrip() + "\n"
if nuevo != actual:
    destino.write_text(nuevo, encoding="utf-8")
    print(f"Reglas copiadas a {destino}")
else:
    print("Sin cambios: las reglas ya estaban al dia")
