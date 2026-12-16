// PreToolUse hook (matcher: Read)
// Pide confirmacion antes de leer completo un archivo pesado, para no meter
// decenas de miles de tokens al contexto por accidente.
// Si Claude pide solo un tramo (offset / limit / pages), lo deja pasar.
const fs = require('fs');

const MAX_KB = 150; // ~ 40.000 tokens de texto. Cambia este numero para ajustar.
const SKIP_EXT = new Set(['.png', '.jpg', '.jpeg', '.gif', '.webp', '.bmp']); // las imagenes no cuestan igual

let raw = '';
process.stdin.on('data', (d) => (raw += d)).on('end', () => {
  try {
    const ev = JSON.parse(raw.replace(/^﻿/, ''));
    if (ev.tool_name !== 'Read') return;
    const input = ev.tool_input || {};
    const p = input.file_path;
    if (!p) return;
    if (input.limit || input.offset || input.pages) return; // lectura parcial: ok
    const ext = (p.match(/\.[^.\\/]+$/) || [''])[0].toLowerCase();
    if (SKIP_EXT.has(ext)) return;
    const size = fs.statSync(p).size;
    if (size <= MAX_KB * 1024) return;
    const kb = Math.round(size / 1024);
    process.stdout.write(
      JSON.stringify({
        hookSpecificOutput: {
          hookEventName: 'PreToolUse',
          permissionDecision: 'ask',
          permissionDecisionReason:
            `Archivo pesado (${kb} KB, limite ${MAX_KB} KB): ${p}. ` +
            `Leerlo completo puede costar muchos tokens. Mejor leer un tramo (offset/limit) o buscar con Grep.`,
        },
      })
    );
  } catch (e) {
    // Ante cualquier error el hook no bloquea nada.
  }
});
