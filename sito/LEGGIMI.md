# MailVault — archivio locale della posta

MailVault è una webapp statica di Tornil. I messaggi importati, gli allegati e gli indici vengono elaborati nel browser e conservati in IndexedDB sul dispositivo. Il server Tornil distribuisce l'applicazione: non riceve il contenuto dell'archivio.

## Funzioni disponibili

- Importazione di file EML e archivi MBOX.
- Ricerca, ordinamento, anteprima dei messaggi e collegamento agli allegati.
- Esportazione in EML, MBOX e CSV; esportazione degli allegati in cartelle per categoria sui browser desktop compatibili.
- Gmail tramite Google OAuth 2.0 con scope gmail.readonly; l'importazione segue la paginazione dell'API e recupera messaggi e allegati.
- Microsoft 365 / Exchange Online tramite Microsoft Graph OAuth con permessi delegati User.Read e Mail.Read.
- Procedura guidata di collegamento: riconoscimento dei domini Gmail, Microsoft, iCloud, Yahoo, Aruba, Libero, Virgilio e Fastmail; ricerca automatica dei parametri IMAP tramite Mozilla Thunderbird ISPDB quando disponibile; inserimento assistito dei dati solo quando la scoperta automatica fallisce.\n- IMAP tramite MailVault Bridge locale per macOS: connessione TLS, lettura in sola lettura e importazione delle cartelle selezionate.

## Procedura guidata per gli utenti

Per l'attivazione iniziale dei provider da parte dell'amministratore, seguire [CONFIGURAZIONE-OAUTH.md](./CONFIGURAZIONE-OAUTH.md).\n\nNella panoramica inserire l’indirizzo email e premere Continua. MailVault riconosce il provider e propone il login ufficiale Google/Microsoft oppure cerca i parametri IMAP per i provider compatibili. Per gli account generici, quando Mozilla Thunderbird ISPDB pubblica una configurazione leggibile dal browser, MailVault la usa; altrimenti mostra i soli campi necessari e non inventa host o porte.\n\nGmail e Microsoft richiedono comunque una registrazione OAuth dell’applicazione Tornil eseguita una sola volta dall’amministratore. I Client ID sono identificativi pubblici, ma devono essere creati e autorizzati nei rispettivi portali. L’utente finale non deve crearli né conoscerli. Per renderli disponibili a tutti gli utenti, impostare nelle GitHub Actions Variables del repository `GOOGLE_OAUTH_CLIENT_ID`, `MS_OAUTH_CLIENT_ID` e, facoltativamente, `MS_OAUTH_TENANT` (predefinito `common`). Il workflow genera `provider-config.js` durante la pubblicazione. I Client ID non sono password e non vanno confusi con client secret: MailVault non deve contenere alcun client secret. La configurazione tecnica locale resta disponibile in Impostazioni → Configurazione tecnica provider come fallback.\n\n## Configurazione Gmail

Serve un progetto Google Cloud con Gmail API abilitata e un OAuth Client ID di tipo Web application. Aggiungere https://www.tornil.it alle origini JavaScript autorizzate, configurare la schermata di consenso e gli utenti di test se l'app è in modalità Testing. Inserire il Client ID in Impostazioni. Non inserire un client secret nell'app browser: il flusso usa il client ID pubblico e lo scope gmail.readonly.

Il servizio di accesso di Google si carica solo quando si preme “Continua con Google” o “Collega Gmail”: aprire MailVault non contatta Google. Se il browser blocca la finestra, il messaggio lo dice: basta premere di nuovo il pulsante.

## Configurazione Microsoft 365

Registrare un'applicazione in Microsoft Entra come Single-page application (SPA), aggiungendo come redirect URI https://www.tornil.it/apps/mailvault/. Concedere i permessi delegati User.Read e Mail.Read e usare l'Application (client) ID nella sezione Microsoft. L'accesso è in sola lettura.

## IMAP e MailVault Bridge per macOS\n\nLa procedura guidata riconosce automaticamente alcuni provider noti (tra cui Aruba, Libero, Virgilio, Yahoo, iCloud e Fastmail) e tenta la scoperta standard Mozilla ISPDB per gli altri domini. La disponibilità dell’autoconfigurazione dipende dal provider e dalle policy CORS del servizio.

Per IMAP installare e avviare MailVault Bridge.app sul Mac. Il bridge ascolta esclusivamente su 127.0.0.1:8765; dalla sezione IMAP inserire host, porta 993, indirizzo email completo e password o app password del provider. Il bridge usa IMAP TLS e seleziona le cartelle in sola lettura. La password resta in memoria durante la connessione e non viene salvata su disco.

La prima versione non supporta IMAP OAuth/XOAUTH2 né STARTTLS sulla porta 143. Microsoft 365 va collegato tramite Graph, non tramite IMAP.

## Limiti da tenere presenti

- Il parser MIME gestisce le strutture comuni, ma non è ancora un parser RFC completo: charset rari, firme S/MIME e messaggi anomali richiedono verifiche.
- MBOX usa il delimitatore standard From; archivi non conformi vanno controllati.
- L'esportazione in cartelle usa la File System Access API ed è destinata soprattutto a Chrome/Edge desktop. Se non disponibile, usare l'esportazione MBOX.
- PST non viene generato direttamente.
- IndexedDB è locale al browser, non è cifrato da MailVault e può essere cancellato dal browser o dal dispositivo: proteggere l'accesso al dispositivo ed esportare periodicamente copie indipendenti, conservandole in modo protetto.
- Il bridge macOS è una beta tecnica non firmata/notarizzata da Apple; il suo avvio richiede la conferma di macOS descritta in bridge/INSTALLAZIONE_MAC.md.

## Sicurezza e conservazione

- MailVault non invia messaggi, allegati o credenziali ai server Tornil.
- Gmail e Microsoft Graph richiedono permessi di sola lettura.
- Il bridge IMAP si collega in TLS e usa comandi di lettura (SELECT in sola lettura e BODY.PEEK).
- L'app non cancella né modifica email sul provider.
- Non eliminare la casella sorgente dopo l'importazione senza aver prima verificato l'archivio, gli allegati e almeno un backup indipendente.
