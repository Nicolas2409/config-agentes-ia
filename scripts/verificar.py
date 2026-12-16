import os
import re
import subprocess
import sys
from pathlib import Path

IGNORAR_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build", ".pytest_cache", ".ruff_cache"}
TEXTO = {".py", ".js", ".mjs", ".ts", ".tsx", ".jsx", ".html", ".css", ".ps1", ".bat", ".sql", ".json", ".md", ".env", ".toml", ".yml", ".yaml", ".txt"}
CODIGO = {".py", ".js", ".mjs", ".ts", ".tsx", ".jsx", ".html", ".css", ".ps1", ".sql"}
SIEMPRE_EN_USO = {"readme.md", "contract.md", "pendientes.md", "agents.md", "claude.md", ".gitignore", "requirements.txt",
                  "package.json", "package-lock.json", "pyproject.toml", "__init__.py", "__main__.py", "index.html", "license"}
COPIA = re.compile(r"(_old|_v\d+|backup|copia|\.bak$|_final|\(\d\)|- copy)", re.I)
BITACORA = re.compile(r"\b(antes era|antes se|corregid[oa]|arreglad[oa]|fixed|fix:|versi[oó]n anterior|v\d\b|sonnet|opus|haiku|claude|codex|gpt|deepseek|chatgpt)\b", re.I)
CODIGO_COMENTADO = re.compile(r"^\s*(#|//)\s*(import |from \w+ import|def |class |return\b|const |let |var |function |if \(|for \(|print\(|console\.)")
SECRETO = re.compile(r"(-----BEGIN [A-Z ]*PRIVATE KEY|sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|"
                     r"(password|passwd|pwd|secret|api_?key|token|pin)\w*['\"]?\s*[:=]\s*['\"][^'\"\s]{6,}['\"])", re.I)
SECRETO_ENV = re.compile(r"^\s*\w*(PASSWORD|SECRET|API_?KEY|TOKEN|PIN)\w*\s*=\s*\S{4,}", re.I)

errores, avisos = [], []


def archivos(raiz):
    for p in sorted(raiz.rglob("*")):
        if p.is_file() and not any(parte in IGNORAR_DIRS for parte in p.relative_to(raiz).parts):
            yield p


def ignorado_por_git(raiz, rutas):
    if not (raiz / ".git").exists() or not rutas:
        return set()
    r = subprocess.run(["git", "-C", str(raiz), "check-ignore", "--stdin"], input="\n".join(rutas),
                       capture_output=True, text=True)
    return set(r.stdout.split("\n")) - {""}


def comentarios(rel, lineas, ext):
    marca = "#" if ext in {".py", ".ps1"} else "//" if ext in {".js", ".mjs", ".ts", ".tsx", ".jsx"} else None
    bloque = 0
    for n, linea in enumerate(lineas, 1):
        s = linea.strip()
        es = bool(marca) and s.startswith(marca) and not s.startswith("#!") and not s.startswith("#requires")
        texto_comentario = s if es else ""
        if not es and ext in {".js", ".css", ".html", ".mjs", ".ts"}:
            m = re.search(r"/\*(.*?)(\*/|$)|<!--(.*?)(-->|$)", s)
            if m:
                texto_comentario = m.group(0)
        if es:
            bloque += 1
            if bloque == 3:
                errores.append(f"{rel}:{n - 2} bloque de comentarios de mas de 2 lineas")
            if CODIGO_COMENTADO.match(linea):
                errores.append(f"{rel}:{n} codigo comentado")
        else:
            bloque = 0
        if texto_comentario and BITACORA.search(texto_comentario):
            errores.append(f"{rel}:{n} comentario de historia o bitacora: {texto_comentario[:80]}")
    if ext == ".py":
        for m in re.finditer(r'"""(.*?)"""', "\n".join(lineas), re.S):
            if m.group(1).count("\n") >= 3:
                n = "\n".join(lineas)[: m.start()].count("\n") + 1
                errores.append(f"{rel}:{n} docstring largo (mas de 2 lineas)")


def main():
    raiz = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    if not raiz.is_dir():
        sys.exit(f"No existe la carpeta {raiz}")
    if not (raiz / ".git").exists():
        errores.append("el proyecto no tiene git (regla 1: git init + primer commit)")

    todos = list(archivos(raiz))
    rels = [p.relative_to(raiz).as_posix() for p in todos]
    ignorados = ignorado_por_git(raiz, rels)
    contenido = {}
    for p, rel in zip(todos, rels):
        if p.suffix.lower() in TEXTO or p.name.startswith(".env"):
            try:
                contenido[rel] = p.read_text(encoding="utf-8-sig", errors="replace")
            except OSError:
                pass

    for p, rel in zip(todos, rels):
        if COPIA.search(p.stem) or COPIA.search(p.name):
            errores.append(f"{rel} parece una copia de version (usa git, no copias)")
        if p.stat().st_size > 500_000:
            avisos.append(f"{rel} pesa {p.stat().st_size // 1024} KB")
        texto = contenido.get(rel)
        if texto is None:
            continue
        ext = p.suffix.lower()
        if ext in CODIGO:
            comentarios(rel, texto.splitlines(), ext)
        if rel not in ignorados and "example" not in p.name.lower():
            for n, linea in enumerate(texto.splitlines(), 1):
                m = SECRETO.search(linea) or (SECRETO_ENV.search(linea) if ".env" in p.name else None)
                if m and not re.search(r"(os\.getenv|environ|process\.env|\$env:|<|\{|example|xxx|changeme|tu_|your_)", linea, re.I):
                    errores.append(f"{rel}:{n} posible secreto: {m.group(0)[:30]}...")

    for p, rel in zip(todos, rels):
        if rel in ignorados or p.name.lower() in SIEMPRE_EN_USO or p.name.startswith("test_") or "/tests/" in f"/{rel}":
            continue
        nombres = {p.name, p.stem} if p.suffix.lower() in {".py"} else {p.name}
        usado = any(otro != rel and any(re.search(rf"(?<![\w-]){re.escape(n)}(?![\w-])", t) for n in nombres)
                    for otro, t in contenido.items())
        if not usado:
            avisos.append(f"{rel} no aparece referenciado en ningun otro archivo (si ya no se usa, borralo)")

    pruebas = [d for d in ("tests", "backend/tests", "test") if (raiz / d).is_dir()]
    candidatos = [os.environ.get("VERIFICAR_PYTHON", ""), raiz / ".venv/Scripts/python.exe", raiz / "venv/Scripts/python.exe"]
    py = next((str(c) for c in candidatos if c and Path(c).exists()), sys.executable)
    for d in pruebas:
        base = raiz / d
        r = subprocess.run([py, "-m", "unittest", "discover", "-s", base.name], cwd=base.parent,
                           capture_output=True, text=True)
        resumen = (r.stderr.strip().splitlines() or ["sin salida"])[-1]
        if r.returncode:
            errores.append(f"pruebas {d} fallan: {resumen} (python: {py})")
        else:
            print(f"OK     pruebas {d}: {resumen}")
    if not pruebas:
        avisos.append("no se encontraron pruebas automaticas (carpeta tests/)")

    for a in avisos:
        print(f"AVISO  {a}")
    for e in errores:
        print(f"ERROR  {e}")
    print(f"\n{len(errores)} errores, {len(avisos)} avisos en {len(todos)} archivos de {raiz}")
    sys.exit(1 if errores else 0)


if __name__ == "__main__":
    main()
