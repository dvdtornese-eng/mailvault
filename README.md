# MailVault

Archivio locale della posta nel browser, con un ponte IMAP di sola lettura per Mac.

- `sito/`: la pagina
- `bridge/`: il ponte locale per Mac (Python, senza dipendenze)
- `strumenti/`: prove

## Compilare e provare

```bash
node strumenti/prova-mailvault.mjs
python3 strumenti/prova-ponte.py
```

## Controlli e pubblicazione

Ogni push su `main` che tocca `sito/` esegue i controlli (`.github/workflows/verifica.yml`) e poi pubblica su Aruba, nella cartella
`_privato/apps/mailvault/` del sito. Per pubblicare servono i Secrets `FTP_SERVER`, `FTP_USERNAME` e `FTP_PASSWORD`: finché mancano,
il flusso controlla soltanto. Dopo il caricamento il flusso rilegge dal server la versione pubblicata.

Se una pubblicazione va male: si legge il passo in errore in Actions, si corregge e si fa un nuovo push. Per tornare
indietro si annulla il commit con `git revert`.

## Licenza

Il codice proprio di questa app non ha ancora una licenza: si può leggere, ma tutti i diritti sono riservati.

**Script della pagina.** Sta in `sito/mailvault.js`: quando cambia, in `sito/index.html` si aggiorna anche `?v=` (il valore giusto
lo dice `node strumenti/prova-mailvault.mjs`). `sito/vendor/msal-browser.min.js` è la libreria di accesso di Microsoft, versione
2.39.0, con la sua licenza MIT accanto.
