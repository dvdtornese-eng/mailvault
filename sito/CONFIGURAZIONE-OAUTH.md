# Attivazione OAuth di MailVault (una sola volta per Tornil)

Questa configurazione viene eseguita dall'amministratore del progetto. Gli utenti finali **non devono creare Client ID, Client Secret o account sviluppatore**: nella procedura guidata inseriscono soltanto l'indirizzo email e autorizzano l'accesso.

## 1. Google Gmail

Apri [Google Cloud Console - Credentials](https://console.cloud.google.com/apis/credentials).

1. Seleziona o crea un progetto Google Cloud dedicato a Tornil.
2. In **APIs & Services → Library**, abilita **Gmail API**.
3. In **Google Auth Platform → Branding**, configura nome applicazione, email di supporto e dominio verificato `tornil.it`.
4. In **Audience**, imposta l'app come External se deve essere usata da account Google personali e aggiungi il tuo account tra i Test users finché l'app è in test.
5. In **Data Access**, dichiara lo scope usato da MailVault: `https://www.googleapis.com/auth/gmail.readonly`.
6. In **Google Auth Platform → Clients → Create client**, scegli **Web application**.
7. In **Authorized JavaScript origins**, inserisci esattamente:
   - `https://www.tornil.it`
8. Crea il client e copia il valore **Client ID**. Per il flusso JavaScript attuale non serve un Client Secret e non va inserito nel sito.

**Nota verifica Google:** `gmail.readonly` è uno scope Gmail ristretto. Per consentire l'uso a utenti esterni ai Test users, Google può richiedere la verifica OAuth dell'app e la documentazione prevista dalle proprie policy. Non è un errore di MailVault: è una condizione imposta da Google. Consulta [Gmail API scopes e verifica](https://developers.google.com/workspace/gmail/api/auth/scopes).

## 2. Microsoft Outlook / Microsoft 365

Apri [Microsoft Entra - App registrations](https://entra.microsoft.com/#view/Microsoft_AAD_RegisteredApps/ApplicationsListBlade).

1. Seleziona **New registration**.
2. Dai un nome, ad esempio `Tornil MailVault`.
3. Per supportare sia account aziendali/scolastici sia Outlook.com/Hotmail personali, seleziona **Accounts in any organizational directory and personal Microsoft accounts**.
4. In **Redirect URI**, scegli la piattaforma **Single-page application (SPA)** e inserisci esattamente:
   - `https://www.tornil.it/apps/mailvault/`
5. In **API permissions → Add a permission → Microsoft Graph → Delegated permissions**, aggiungi:
   - `User.Read`
   - `Mail.Read`
6. Salva. Se il tenant aziendale impedisce il consenso dell'utente, un amministratore Microsoft 365 dovrà concedere il consenso richiesto.
7. Dalla pagina **Overview**, copia **Application (client) ID**. Non creare né distribuire un Client Secret: l'app è una SPA pubblica.

## 3. Inserisci gli identificativi una sola volta in GitHub

Apri [mailvault → Settings → Secrets and variables → Actions → Variables](https://github.com/dvdtornese-eng/mailvault/settings/variables/actions).

Crea queste **Repository variables** (non Secrets):

| Nome variabile | Valore |
|---|---|
| `GOOGLE_OAUTH_CLIENT_ID` | Client ID Web creato in Google Cloud |
| `MS_OAUTH_CLIENT_ID` | Application (client) ID Microsoft Entra |
| `MS_OAUTH_TENANT` | `common` |

Gli ID client sono identificativi pubblici. Non inserire password, token, chiavi private o Client Secret. MailVault non ne ha bisogno.

## 4. Pubblica e verifica

1. Dopo aver salvato le variabili, avvia il workflow **Pubblica su Aruba** da [GitHub Actions](https://github.com/dvdtornese-eng/mailvault/actions) con **Run workflow**, oppure effettua un normale commit.
2. Attendi che tutti i passaggi, incluso il caricamento FTP e il controllo HTTP, risultino verdi.
3. Apri MailVault, aggiorna la pagina e prova prima Gmail, poi Outlook.
4. Per Google in modalità Testing, l'account che prova deve essere tra i Test users. Per il pubblico generale completa l'eventuale verifica Google prima di annunciare il collegamento Gmail a tutti.

## Cosa vede l'utente finale

- Gmail: inserisce l'indirizzo e sceglie **Continua con Google**.
- Outlook: inserisce l'indirizzo e sceglie **Continua con Microsoft**.
- Altri provider: MailVault tenta il riconoscimento automatico e la configurazione IMAP. Se il provider non offre OAuth o non pubblica i parametri, viene proposta la procedura assistita e può essere necessaria una password specifica per app.

I token OAuth sono usati dal browser per leggere la posta autorizzata. I messaggi importati restano nell'archivio locale IndexedDB del browser; l'app non li cifra e l'utente deve proteggere il dispositivo e i backup.
