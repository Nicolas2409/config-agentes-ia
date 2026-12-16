# Reglas de código (todas las IAs y agentes)

Aplican a toda tarea que escriba o cambie código, scripts o páginas web: sesión principal, subagentes, Codex, opencode o cualquier otro agente. Si delegas código a otro agente, pásale este archivo: `$HOME\.claude\reglas-codigo.md`.

## 1. Control de versiones
- Todo proyecto de código tiene git local. Si no lo tiene, haz `git init` con un `.gitignore` y un primer commit antes de cambiar nada. Nunca hagas push ni crees remotos sin pedirlo al usuario.
- Haz un commit antes de cada ronda de cambios de un agente y otro al terminarla. Revisa el diff de la ronda antes de darla por buena.
- Las explicaciones de por qué se hizo un cambio van en el mensaje del commit, no en el código.

## 2. Archivos
- Edita el archivo original. Está prohibido crear copias de versión dentro del proyecto (`*_old*`, `*_v2*`, `*backup*`, `*copia*`, `*.bak`, `*final*`): para conservar algo, usa un commit.
- Los temporales, borradores y pruebas sueltas van fuera del proyecto (scratchpad o `%TEMP%`).
- Al terminar, cada archivo del proyecto debe estar en uso (un import, un enlace, un script o el README). Borra lo que ya no se use: git lo conserva.
- Respeta la separación de carpetas del proyecto (por ejemplo `backend/` y `frontend/`); dos agentes nunca editan los mismos archivos.

## 3. Comentarios
- Sin comentarios por defecto: el código debe leerse solo, con buenos nombres y funciones cortas.
- Prohibido:
  - Comentarios que repiten lo que hace el código.
  - Historia o bitácora: "antes era", "corregido", "v2", fechas, nombres de modelos o agentes.
  - Código comentado.
  - Bloques de más de 2 líneas y docstrings largos.
- Permitido solo: un comentario corto (**máximo 2 líneas**) que explique un *por qué* no evidente (una restricción externa, una rareza de un protocolo o librería, un número mágico).
- Las explicaciones largas van al README o al CONTRACT.

## 4. Permisos y alcance de los agentes
- Ningún agente de código corre sin sandbox ni con acceso total (`danger-full-access`, `--dangerously-*`, `--yolo`, auto-aprobar todo).
- Codex:
  - Devs con `-s workspace-write -C <carpeta exacta del proyecto>`, nunca con una carpeta padre.
  - Testers y revisores con `-s read-only`.
- Ningún agente escribe fuera de la carpeta del proyecto, ni toca secretos, ni archivos del usuario ajenos a la tarea.
- Secretos siempre fuera del proyecto (archivos `.env` locales ignorados por git o carpetas aparte). Nunca en código, logs ni chat.

## 5. Verificación
- Nada se da por terminado sin correr el verificador y pegar su resultado:
  ```powershell
  python "$HOME\.claude\scripts\verificar.py" <carpeta del proyecto>
  ```
  Revisa archivos sin uso, comentarios prohibidos, copias de versión, secretos y corre las pruebas que encuentre.
- Además, ejecuta lo construido de verdad: la app, la página en un navegador o el script con datos reales de prueba. Leer el código no cuenta como prueba.
- Todo bug encontrado deja una prueba automática que lo reproduce.
- Las deudas conocidas que no se arreglan van a `PENDIENTES.md` en la raíz del proyecto, nunca solo al chat.

## 6. Cambios pequeños
- Un cambio por ronda, con su verificación. No agregues funciones ni refactors que no se pidieron.
- Si una corrección se repite dos veces, conviértela en un chequeo automático (prueba, linter o regla del verificador) en vez de solo escribirla de nuevo.
