---
name: web-pages-crew
description: Usar SIEMPRE, sin que el usuario lo pida, al crear una pagina web nueva (dashboard web, pagina para la universidad o clases, sitio, landing, prototipo HTML), o al continuar/ampliar de forma sustancial una pagina ya iniciada (vistas o funciones nuevas, rediseno). Elige el tamano del equipo segun el proyecto (solo dev + validador, o devs backend/frontend + validador Opus, o crew completo con testers), con git, verificador automatico y respaldo si un modelo no esta disponible. No usar para cambios minimos, Excel, correos ni codigo sin interfaz web.
---

# Crew para paginas web

Estructura que el usuario quiere en todo trabajo de paginas web. No preguntes si usarla: aplicala. Encima de todo rigen las reglas de codigo de `$HOME\.claude\reglas-codigo.md` (git, archivos, comentarios, permisos, verificacion); pasale esa ruta a cada agente.

## Tamano del equipo

Elige el nivel al escribir el contrato y dilo al usuario en una linea.

| Nivel | Cuando | Equipo |
|---|---|---|
| Pequeno | Una pagina o menos de ~500 lineas | 1 dev (todo el proyecto) + validador Opus |
| Mediano | Backend y frontend, hasta ~3.000 lineas | dev backend + dev frontend + validador Opus |
| Grande | Mas de eso, o varios servicios | devs + 2 testers + validador Opus |

Cada traspaso entre agentes pierde contexto: no subas de nivel por si acaso.

## Roles y modelos

| Rol | Modelo principal | Como se lanza |
|---|---|---|
| Supervisor | la sesion principal (Opus, o Sonnet con asesor Opus) | tu mismo |
| Dev(s) | Codex `gpt-6.1-sol` | `codex exec -s workspace-write` |
| Testers (solo nivel grande) | Codex `gpt-6.1-sol` | `codex exec -s read-only` |
| Validador final | Opus | Agent tool, `model: "opus"` |
| Apoyo mecanico | Haiku | Agent tool, `model: "haiku"`, solo lectura y mapeo |

Si eres Sonnet con asesor: consulta al asesor antes de cerrar el contrato y antes de dar el trabajo por terminado.

## Cadena de respaldo

1. **Sol disponible:** como en la tabla.
2. **Sol no disponible:** devs y testers -> Sonnet (Agent tool, `model: "sonnet"`).

No se usa opencode/DeepSeek con `--auto`: aprueba todo sin sandbox y rompe la regla de permisos. Solo vuelve a la cadena si se configura con permisos limitados a la carpeta del proyecto.

Un modelo no esta disponible si da error de limite de uso, de modelo inexistente, de autenticacion o no responde. Si cambias de modelo, avisa al usuario en una linea cual usaste y por que.

## Flujo

1. **Preparar.** Si el proyecto no tiene git, `git init` + `.gitignore` + primer commit. Si la pagina ya existe, pide a Haiku un mapa corto (estructura, entrada, datos, dependencias) y lee `CONTRACT.md` y `PENDIENTES.md`.
2. **Contrato.** Escribe o actualiza `CONTRACT.md` con: objetivo, vistas, datos y su formato, endpoints, diseno, reparto de carpetas (`backend/` y `frontend/`; dos agentes nunca tocan los mismos archivos), criterios de aceptacion y nivel del equipo. Copia solo los criterios VITALES (1-6) de abajo; los importantes se verifican, no se copian. Si faltan datos clave, pregunta lo minimo.
3. **Commit y devs.** Commit antes de lanzar. Devs en paralelo y en segundo plano, cada uno con el contrato, la ruta de las reglas de codigo y `-C` apuntando a la carpeta exacta del proyecto.
4. **Diff y verificador.** Cuando terminen, revisa `git diff` y corre `python "$HOME\.claude\scripts\verificar.py" <proyecto>`. Cada ERROR vuelve al dev que corresponda. Esto reemplaza la antigua revision mecanica con Haiku.
5. **Probar de verdad.** Abre la pagina en el navegador integrado: escritorio y movil, consola sin errores, flujos principales con datos reales. En nivel grande lo hacen los testers; en los demas, el supervisor. Cada bug encontrado deja una prueba automatica. Maximo 2 rondas de correccion, con commit al final de cada una.
6. **Validador final (Opus).** Revisa de forma independiente contrato, datos, capturas, diff y salida del verificador. Responde APROBADO o RECHAZADO con motivos; rechaza si falta un criterio VITAL. Si rechaza, corrige y vuelve a validar.
7. **Cierre.** Lo que no se arreglo va a `PENDIENTES.md`. Commit final. Resumen corto al usuario: que se construyo, donde, que se probo y que queda pendiente.

## Criterios minimos

Vitales (si falta uno, no se entrega):
1. Datos confidenciales fuera de lo publico: la pagina es privada por defecto; no subir a GitHub publico ni a hosting abierto sin preguntar quien la va a ver.
2. Cero secretos en el codigo ni en archivos versionados.
3. Las cifras cuadran con la fuente: totales verificados contra el dato original; nunca datos inventados presentados como reales; fecha de ultima actualizacion visible.
4. Entradas del usuario validadas y escapadas (evitar XSS).
5. Probada en un navegador real: consola sin errores, escritorio y movil.
6. Commit antes de cambios grandes y no sobrescribir archivos del usuario sin avisar.

Importantes (corregir o justificar en `PENDIENTES.md`):
7. Estados de carga, vacio y error visibles.
8. Accesibilidad basica: contraste minimo 4,5; campos con etiqueta; uso con teclado.
9. Formato de Colombia: numeros 1.234,56; fechas DD/MM; moneda (COP o USD) indicada.
10. Rendimiento: datos pequenos, imagenes optimizadas, sin librerias pesadas innecesarias.
11. Dependencias minimas y con versiones fijas; si es para clase, que funcione sin internet.
12. Alcance: no agregar funciones que no se pidieron.
13. Sin analiticas ni rastreadores salvo que se pidan.
14. README corto: como abrirla, como actualizar los datos, donde esta cada cosa y como correr el verificador.

## Comandos

Codex, prompt por stdin y en UTF-8 para no danar las tildes:
```powershell
$OutputEncoding = [Text.UTF8Encoding]::new()
$prompt | codex exec -m gpt-6.1-sol -s workspace-write --skip-git-repo-check -C <carpeta exacta del proyecto> -
```
Testers: `-s read-only` (el supervisor guarda su informe). Acepta imagenes con `-i`. Nunca `--dangerously-bypass-approvals-and-sandbox` ni `-s danger-full-access`.

Si el proyecto tiene pruebas en Python con un entorno fuera de la carpeta, pasalo al verificador con la variable `VERIFICAR_PYTHON`.

## Trampas conocidas (Windows)

- Python: comprueba primero que exista (`python --version`); en algunos PCs solo hay accesos directos de la Microsoft Store. El sandbox de Codex bloquea `py.exe` y puede bloquear Python en general: los scripts de los testers los corre el supervisor.
- Edge sin interfaz: `--window-size=375` NO da un viewport real de 375 en Windows; para movil usa el navegador integrado con `resize_window`.
- git en carpetas de OneDrive: usa `git config core.autocrlf false` en el repo para que git no cambie los finales de linea de archivos ya escritos.
- Los modelos y flags de arriba se verificaron hace semanas. Si un comando falla por modelo inexistente, revisa los modelos vigentes antes de asumir que no hay disponibilidad.
