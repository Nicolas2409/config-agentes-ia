# Configuración de agentes de IA

Reglas de código y herramientas compartidas por Claude Code y Codex. Este repositorio vive dentro de `~/.claude` y solo versiona los archivos listados en `.gitignore`; credenciales, historial y sesiones quedan fuera.

| Archivo | Qué hace |
|---|---|
| `CLAUDE.md` | Reglas globales de Claude Code; importa `reglas-codigo.md` |
| `reglas-codigo.md` | Reglas de código para todas las IAs (fuente única) |
| `scripts/verificar.py` | Verificador: git, archivos sin uso, comentarios, copias, secretos y pruebas |
| `scripts/sincronizar_reglas.py` | Copia `reglas-codigo.md` a `~/.codex/AGENTS.md` |
| `skills/web-pages-crew/SKILL.md` | Flujo de equipo para páginas web |
| `hooks/guard-*.js` | Piden confirmación antes de sobrescribir, borrar o leer archivos pesados (solo Claude Code) |
| `instalar.ps1` | Sincroniza las reglas con Codex y registra los hooks en `settings.json` |

## Instalar en otro PC
Requiere git, Python y Node. **Ojo:** si ese PC ya tiene un `CLAUDE.md` propio, se reemplaza; cópialo antes si lo quieres conservar.
```powershell
cd $HOME\.claude
git init
git remote add origin https://github.com/Nicolas2409/config-agentes-ia.git
git fetch origin
git checkout -f -B main origin/main
.\instalar.ps1
```

## Actualizar
En el PC donde cambies algo: `git add -A; git commit -m "..."; git push`. En los demás:
```powershell
cd $HOME\.claude; git pull; .\instalar.ps1
```

## Usar el verificador
```powershell
python "$HOME\.claude\scripts\verificar.py" <carpeta del proyecto>
```
Si las pruebas usan un entorno de Python fuera de la carpeta, indícalo con `$env:VERIFICAR_PYTHON`.
