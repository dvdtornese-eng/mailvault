# MailVault — archivio locale della posta

Webapp statica Tornil. Email, allegati e indici vengono elaborati nel browser e conservati in IndexedDB. Il server distribuisce soltanto i file dell'app.

## Prima versione
- Importazione locale di EML singoli/multipli e MBOX.
- Lettura delle intestazioni e delle strutture MIME comuni; estrazione allegati.
- Ricerca messaggi, anteprima testo, collegamento email/allegati.
- Esportazione EML singolo, MBOX, allegati in cartelle per categoria e indice CSV.
- Connettore Gmail OAuth 2.0 con scope read-only.

## Configurazione Gmail
Serve un progetto Google Cloud con Gmail API abilitata e OAuth Client ID di tipo Web application. Aggiungere https://www.tornil.it alle origini JavaScript autorizzate. Configurare la schermata di consenso OAuth e gli utenti di test se necessario. Inserire il Client ID in Impostazioni. Lo scope richiesto è gmail.readonly; non vengono richieste password né segreti client.

## Limiti iniziali
- Gmail importa al massimo i primi 100 messaggi; paginazione e sincronizzazione incrementale sono da completare.
- Il parser MIME copre le strutture comuni, ma non è ancora un parser RFC completo; charset rari, firme S/MIME e messaggi anomali richiedono test.
- MBOX usa il delimitatore standard From; archivi non conformi vanno verificati.
- Per più messaggi l'esportazione consigliata è MBOX; l'esportazione cartelle allegati usa File System Access API, soprattutto Chrome/Edge desktop.
- I browser non consentono socket IMAP diretti: IMAP e Microsoft 365/Exchange richiedono un companion locale da sviluppare.
- PST non viene prodotto direttamente; per Exchange serve un convertitore o una procedura Microsoft dedicata.
- IndexedDB può essere cancellato dal browser: esportare copie periodiche.

## Sicurezza
- Nessun endpoint Tornil riceve contenuti email, allegati, token o credenziali.
- Gmail OAuth usa sola lettura.
- L'app non cancella mai email dal provider.
