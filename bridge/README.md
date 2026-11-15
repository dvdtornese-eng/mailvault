# MailVault Bridge (macOS)

Piccolo servizio locale per importare caselle IMAP in MailVault. Usa soltanto IMAP su TLS/993, seleziona le cartelle in modalità **readonly** e scarica i messaggi con `BODY.PEEK[]` (non marca i messaggi come letti). Password e contenuti non vengono scritti su disco né inviati a Tornil.

## Requisiti

- macOS con Python 3 installato (`python3 --version`)
- Server IMAP raggiungibile e IMAP abilitato per la casella
- Password/app password del provider

## Avvio

Da Terminale, nella cartella del progetto:

```bash
python3 tools/mailvault-bridge/mailvault_bridge.py
```

Lascia il Terminale aperto durante l'importazione. Il bridge ascolta esclusivamente su `127.0.0.1:8765`; non è esposto alla rete locale.

In MailVault inserisci server IMAP, porta 993, username e password/app password, quindi premi **Collega casella** e **Importa messaggi**.

Esempio Aruba:
- Server: `imaps.aruba.it`
- Porta: `993`
- Sicurezza: TLS implicito
- Username: indirizzo email completo

I parametri effettivi vanno sempre verificati con il provider della casella.

## Limiti di questa versione

- Solo IMAP TLS su porta 993; non supporta IMAP STARTTLS su 143.
- Autenticazione IMAP username/password o app password. Non implementa ancora OAuth XOAUTH2.
- Exchange Online / Microsoft 365 richiede un connettore Microsoft Graph OAuth separato; non inserire qui la password Microsoft.
- Importazione in blocchi da 50 messaggi, cartella per cartella. L'archivio locale cresce progressivamente e resta nel browser.
- Non modifica, sposta o cancella i messaggi sul server.

## Sicurezza

Il servizio è pensato per essere avviato solo sul computer dell'utente. Non configurare port forwarding e non cambiare l'indirizzo di bind da `127.0.0.1`. Usa una app password se il provider la supporta e chiudi il bridge con Ctrl+C quando hai terminato. Questa è una versione beta tecnica: prima di archiviare o cancellare la casella sorgente, verifica un backup indipendente e prova l'importazione con un campione.

Il bridge non è un prodotto firmato/notarizzato e non è ancora un'app macOS installabile con doppio clic.


## Installazione macOS con doppio clic

Per creare `MailVault Bridge.app` (Apple Silicon e Intel, macOS 12+), segui la [guida passo passo](INSTALLAZIONE_MAC.md). Lo script `build_macos_app.sh` crea il bundle senza Docker e senza dipendenze Python aggiuntive. La prima versione non è firmata/notarizzata da Apple: al primo avvio usa clic destro → Apri.

