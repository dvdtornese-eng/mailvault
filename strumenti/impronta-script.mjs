// L'impronta dello script scritto dentro sito/index.html, da mettere nel catalogo del sito (campo «csp» di mailvault).
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';

const pagina = readFileSync(new URL('../sito/index.html', import.meta.url), 'utf8');
for (const [, codice] of pagina.matchAll(/<script>([\s\S]*?)<\/script>/g)) {
  console.log(`'sha256-${createHash('sha256').update(codice).digest('base64')}'`);
}
