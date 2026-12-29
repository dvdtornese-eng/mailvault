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

**Attenzione allo script della pagina.** Il sito fa eseguire lo script scritto dentro `sito/index.html` solo se la sua impronta
SHA-256 è quella indicata nel catalogo del sito (`apps/apps.json`, voce `mailvault`, campo `csp`). Se cambi lo script, aggiorna
anche l'impronta lì, altrimenti il browser lo blocca e la pagina resta ferma. L'impronta giusta la dice
`node strumenti/impronta-script.mjs`.
