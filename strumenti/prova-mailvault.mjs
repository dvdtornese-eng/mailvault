import fs from 'node:fs';
import vm from 'node:vm';
import crypto from 'node:crypto';

const html = fs.readFileSync('sito/index.html', 'utf8');
const source = fs.readFileSync('sito/mailvault.js', 'utf8');
// la pagina non ha script scritti dentro (la CSP del sito li ferma) e chiede sempre la versione giusta del file
if (/<script(?![^>]*\bsrc=)[^>]*>/i.test(html)) throw new Error('Nella pagina c\'è uno script scritto dentro.');
const versione = crypto.createHash('sha256').update(source).digest('hex').slice(0, 10);
if (!html.includes(`src="./mailvault.js?v=${versione}"`)) throw new Error(`In sito/index.html serve mailvault.js?v=${versione}`);
if (/innerHTML\s*=\s*s\b/.test(source)) throw new Error('L\'HTML di un messaggio non va scritto nella pagina.');
if (/https:\/\/[^'"]*\.js\b/.test(source)) throw new Error('Le librerie stanno in sito/vendor/.');
// Google si contatta solo da gmailConnect(), cioè quando si preme il pulsante per collegare Gmail
const chiamate = source.split(/\r?\n/).filter(r => r.includes('googleScript(') && !r.startsWith('function googleScript('));
if (chiamate.length !== 1 || !chiamate[0].startsWith('function gmailConnect(')) throw new Error('googleScript() si chiama solo da gmailConnect().');
const ids = new Set([...(html + source).matchAll(/\bid="([^"]+)"/g)].map(x => x[1]));
const refs = [...new Set([...source.matchAll(/\$\([\'"]([^\'"]+)[\'"]\)/g)].map(x => x[1]))];
const missing = refs.filter(x => !ids.has(x));
if (missing.length) throw new Error('Riferimenti DOM senza elemento: ' + missing.join(', '));

const needed = ['function b64(', 'function text(', 'function qp(', 'function dec(', 'function split(', 'function hdr(', 'function param(', 'function parts(', 'function strip(', 'function parsePart(', 'function parse(', 'function splitMbox('];
const lines = source.split(/\r?\n/);
const selected = needed.map(prefix => {
  const line = lines.find(x => x.trimStart().startsWith(prefix));
  if (!line) throw new Error('Funzione richiesta assente: ' + prefix);
  return line;
});
const context = {
  Blob, TextEncoder, TextDecoder, atob, crypto: crypto.webcrypto,
  DOMParser: class { parseFromString(s) { return { body: { textContent: s.replace(/<[^>]*>/g, '') } }; } },
  console
};
vm.runInNewContext(selected.join('\n') + '\nglobalThis.__parse=parse; globalThis.__splitMbox=splitMbox;', context);

const eml = [
  'From: archivio@example.com',
  'To: test@example.com',
  'Subject: =?UTF-8?Q?Caff=C3=A8_di_prova?=',
  'Date: Sun, 15 Nov 2026 09:00:00 +0100',
  'Message-ID: <mailvault-test-1@example.com>',
  'MIME-Version: 1.0',
  'Content-Type: multipart/mixed; boundary="mv-boundary"',
  '',
  '--mv-boundary',
  'Content-Type: text/plain; charset=UTF-8',
  'Content-Transfer-Encoding: quoted-printable',
  '',
  'Caff=C3=A8 e perch=C3=A9: testo con accenti.',
  '--mv-boundary',
  'Content-Type: application/pdf; name="documento.pdf"',
  'Content-Disposition: attachment; filename="documento.pdf"',
  'Content-Transfer-Encoding: base64',
  '',
  'SGVsbG8gTWFpbFZhdWx0IQ==',
  '--mv-boundary--',
  ''
].join('\r\n');

const parsed = context.__parse(eml);
if (parsed.subject !== 'Caffè di prova') throw new Error('Decodifica encoded-word errata: ' + parsed.subject);
if (!parsed.plain.includes('Caffè e perché')) throw new Error('Decodifica quoted-printable errata: ' + parsed.plain);
if (parsed.attachments.length !== 1) throw new Error('Allegato MIME non rilevato.');
const attachmentText = await parsed.attachments[0].blob.text();
if (attachmentText !== 'Hello MailVault!') throw new Error('Contenuto allegato alterato: ' + attachmentText);

const mbox = [
  'From sender@example.com Sun Nov 15 09:00:00 2026',
  'From: sender@example.com',
  'Subject: Primo',
  'Message-ID: <one@example.com>',
  '',
  'Corpo uno',
  'From sender@example.com Sun Nov 15 09:01:00 2026',
  'From: sender@example.com',
  'Subject: Secondo',
  'Message-ID: <two@example.com>',
  '',
  'Corpo due'
].join('\n');
const split = context.__splitMbox(mbox);
if (split.length !== 2) throw new Error('MBOX: attesi 2 messaggi, trovati ' + split.length);

console.log('MailVault: controlli DOM, quoted-printable UTF-8, encoded-word, allegato MIME base64 e split MBOX superati.');
