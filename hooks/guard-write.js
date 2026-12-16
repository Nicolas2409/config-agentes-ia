// PreToolUse hook (matcher: Write|Bash|PowerShell)
// Pide confirmacion antes de:
//   - sobrescribir un archivo que ya existe con la herramienta Write
//   - borrar o mover archivos desde la terminal (rm, del, Remove-Item, mv, ...)
//   - redirigir salida con ">" sobre un archivo que ya existe
// No pregunta si todo ocurre en carpetas temporales / scratchpad.
const fs = require('fs');

const TEMP_HINT = /(\\temp\\|\/tmp\/|scratchpad|\$env:temp|%temp%|appdata\\local\\temp)/i;
const DELETE_CMD = /(^|[\s;&|(`])(rm|rmdir|rd|del|erase|mv|move|ri|Remove-Item|Move-Item)(\s|$)/i;
const REDIRECT = /(?<![0-9&>])>(?!>|&)\s*("[^"]+"|'[^']+'|[^\s;|&]+)/g;

function ask(reason) {
  process.stdout.write(
    JSON.stringify({
      hookSpecificOutput: {
        hookEventName: 'PreToolUse',
        permissionDecision: 'ask',
        permissionDecisionReason: reason,
      },
    })
  );
}

let raw = '';
process.stdin.on('data', (d) => (raw += d)).on('end', () => {
  try {
    const ev = JSON.parse(raw.replace(/^﻿/, ''));
    const input = ev.tool_input || {};

    if (ev.tool_name === 'Write') {
      const p = input.file_path;
      if (p && !TEMP_HINT.test(p) && fs.existsSync(p)) {
        ask(`Write va a SOBREESCRIBIR un archivo existente: ${p}`);
      }
      return;
    }

    if (ev.tool_name === 'Bash' || ev.tool_name === 'PowerShell') {
      const cmd = input.command || '';
      if (!cmd || TEMP_HINT.test(cmd)) return;
      if (DELETE_CMD.test(cmd)) {
        ask(`Este comando borra o mueve archivos: ${cmd.slice(0, 300)}`);
        return;
      }
      let m;
      REDIRECT.lastIndex = 0;
      while ((m = REDIRECT.exec(cmd))) {
        const target = m[1].replace(/^["']|["']$/g, '');
        if (/^(\/dev\/null|nul|\$null)$/i.test(target)) continue;
        if (fs.existsSync(target)) {
          ask(`Este comando sobreescribe un archivo existente con ">": ${target}`);
          return;
        }
      }
    }
  } catch (e) {
    // Ante cualquier error el hook no bloquea nada.
  }
});
