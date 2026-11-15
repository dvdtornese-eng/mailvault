# Installare MailVault Bridge su macOS (Apple Silicon e Intel)

Questa prima confezione crea una vera icona `MailVault Bridge.app` che apre il servizio nel Terminale. Non richiede Docker, Homebrew o librerie Python aggiuntive.

## 1. Scarica i file

1. Apri il repository Tornil: https://github.com/dvdtornese-eng/tornil
2. Premi **Code → Download ZIP**.
3. Estrai lo ZIP.
4. Apri la cartella `tools/mailvault-bridge`.

## 2. Verifica Python 3

Apri Terminale e digita:

```bash
python3 --version
```

Se il comando non viene trovato, installa Python 3 dal sito ufficiale https://www.python.org/downloads/macos/ e ripeti il controllo. Sono supportati i Mac Apple Silicon (M1/M2/M3/M4) e Intel con macOS 12 o successivo.

## 3. Crea l'applicazione

Nel Terminale, entra nella cartella estratta `tools/mailvault-bridge`. Un modo semplice: scrivi `cd ` (con uno spazio), trascina la cartella MailVault Bridge nella finestra del Terminale e premi Invio.

Poi esegui:

```bash
chmod +x build_macos_app.sh
./build_macos_app.sh
```

L'applicazione viene creata dentro la cartella `build`:

`build/MailVault Bridge.app`

Spostala in Applicazioni se vuoi tenerla nel Dock.

## 4. Primo avvio

L'app non è ancora firmata e notarizzata da Apple. Al primo avvio:
1. Fai clic destro su **MailVault Bridge.app**.
2. Scegli **Apri**.
3. Conferma nuovamente **Apri** se macOS mostra l'avviso.
4. Si apre Terminale con il messaggio che indica l'indirizzo locale `127.0.0.1:8765`.

Lascia Terminale aperto durante l'importazione. Per fermare il servizio premi Ctrl+C nella finestra del Terminale.

## 5. Collega la casella in Tornil

Apri Tornil → Applicazioni → MailVault → Collega account → IMAP.

Esempio per Aruba (verifica sempre i parametri correnti del tuo provider):

- Server: `imaps.aruba.it`
- Porta: `993`
- Username: indirizzo email completo
- Password: password della casella o app password, se prevista

Premi **Collega casella**, seleziona la cartella e poi **Importa messaggi**.

## Privacy e limiti della beta

- Il bridge ascolta soltanto su `127.0.0.1`, non sulla rete Wi-Fi.
- Usa TLS per collegarsi al server IMAP e seleziona le cartelle in sola lettura.
- Non salva la password su disco e non modifica o cancella i messaggi originali.
- I messaggi importati vengono conservati nell'archivio locale del browser.
- La prima versione supporta IMAP TLS su porta 993 e password/app password; non supporta ancora OAuth IMAP.
- Microsoft 365/Exchange Online va collegato dalla sezione Microsoft Graph OAuth di MailVault, non tramite questa schermata IMAP.
- Non cancellare la casella sorgente dopo l'importazione senza aver verificato esportazione, allegati e un backup indipendente.

Questa app è una beta tecnica non firmata/notarizzata. L'importazione completa di archivi molto grandi e la compatibilità con ogni server IMAP devono ancora essere collaudate.
