# MailVault — archivio locale della posta

MailVault è una webapp statica di Tornil. I messaggi importati, gli allegati e gli indici vengono elaborati nel browser e conservati in IndexedDB sul dispositivo. Il server Tornil distribuisce l'applicazione: non riceve il contenuto dell'archivio.

## Funzioni disponibili

- Importazione di file EML e archivi MBOX.
- Ricerca, ordinamento, anteprima dei messaggi e collegamento agli allegati.
- Esportazione in EML, MBOX e CSV; esportazione degli allegati in cartelle per categoria sui browser desktop compatibili.
- Gmail tramite Google OAuth 2.0 con scope gmail.readonly; l'importazione segue la paginazione dell'API e recupera messaggi e allegati.
- Microsoft 365 / Exchange Online tramite Microsoft Graph OAuth con permessi delegati User.Read e Mail.Read.
- IMAP tramite MailVault Bridge locale per macOS: connessione TLS alla porta 993, lettura in sola lettura e importazione delle cartelle selezionate.

## Configurazione Gmail

Serve un progetto Google Cloud con Gmail API abilitata e un OAuth Client ID di tipo Web application. Aggiungere https://www.tornil.it alle origini JavaScript autorizzate, configurare la schermata di consenso e gli utenti di test se l'app è in modalità Testing. Inserire il Client ID in Impostazioni. Non inserire un client secret nell'app browser: il flusso usa il client ID pubblico e lo scope gmail.readonly.

Se il popup non parte al primo clic perché il servizio Google non è ancora caricato, attendere il messaggio “Servizio Google pronto” e premere di nuovo Configura.

## Configurazione Microsoft 365

Registrare un'applicazione in Microsoft Entra come Single-page application (SPA), aggiungendo come redirect URI https://www.tornil.it/apps/mailvault/. Concedere i permessi delegati User.Read e Mail.Read e usare l'Application (client) ID nella sezione Microsoft. L'accesso è in sola lettura.

## IMAP e MailVault Bridge per macOS

Per IMAP installare e avviare MailVault Bridge.app sul Mac. Il bridge ascolta esclusivamente su 127.0.0.1:8765; dalla sezione IMAP inserire host, porta 993, indirizzo email completo e password o app password del provider. Il bridge usa IMAP TLS e seleziona le cartelle in sola lettura. La password resta in memoria durante la connessione e non viene salvata su disco.

La prima versione non supporta IMAP OAuth/XOAUTH2 né STARTTLS sulla porta 143. Microsoft 365 va collegato tramite Graph, non tramite IMAP.

## Limiti da tenere presenti

- Il parser MIME gestisce le strutture comuni, ma non è ancora un parser RFC completo: charset rari, firme S/MIME e messaggi anomali richiedono verifiche.
- MBOX usa il delimitatore standard From; archivi non conformi vanno controllati.
- L'esportazione in cartelle usa la File System Access API ed è destinata soprattutto a Chrome/Edge desktop. Se non disponibile, usare l'esportazione MBOX.
- PST non viene generato direttamente.
- IndexedDB è locale al browser, non è cifrato da MailVault e può essere cancellato dal browser o dal dispositivo: proteggere l'accesso al dispositivo ed esportare periodicamente copie indipendenti, conservandole in modo protetto.
- Il bridge macOS è una beta tecnica non firmata/notarizzata da Apple; il suo avvio richiede la conferma di macOS descritta in tools/mailvault-bridge/INSTALLAZIONE_MAC.md.

## Sicurezza e conservazione

- MailVault non invia messaggi, allegati o credenziali ai server Tornil.
- Gmail e Microsoft Graph richiedono permessi di sola lettura.
- Il bridge IMAP si collega in TLS e usa comandi di lettura (SELECT in sola lettura e BODY.PEEK).
- L'app non cancella né modifica email sul provider.
- Non eliminare la casella sorgente dopo l'importazione senza aver prima verificato l'archivio, gli allegati e almeno un backup indipendente.
