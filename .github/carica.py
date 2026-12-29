#!/usr/bin/env python3
"""Carica una cartella sul server FTP, solo in FTPS e solo dopo aver controllato con chi si sta parlando.

Uso: python3 .github/carica.py CARTELLA_LOCALE /percorso/sul/server/

Legge FTP_SERVER, FTP_USERNAME e FTP_PASSWORD dall'ambiente.
- Il certificato deve essere valido e intestato al server indicato oppure ad Aruba (gli hosting condivisi presentano
  il loro); da lì in poi ogni collegamento accetta solo quella chiave. Il controllo non si può spegnere.
- La cartella sul server deve già contenere la pagina dell'app: se il percorso è sbagliato non si carica niente.
- Si caricano solo i file cambiati. L'elenco di ciò che è già sul server sta in .ftp-deploy-sync-state.json; i file che
  non sono in quell'elenco non si toccano mai.
"""
import base64, hashlib, json, os, re, ssl, subprocess, sys, tempfile, time
from ftplib import FTP_TLS
from pathlib import Path
from urllib.parse import quote

STATO = '.ftp-deploy-sync-state.json'
PAGINE = ('index.html', 'index.php')
GRUPPO = 100          # file per ogni collegamento
OSPITANTE = 'aruba.it'


def esci(testo):
    print(f'::error::{testo}')
    sys.exit(1)


def nome_valido(nome, atteso):
    """Il nome del certificato vale per il server atteso (anche con l'asterisco, un livello solo)."""
    nome, atteso = nome.lower(), atteso.lower()
    return nome == atteso or (nome.startswith('*.') and atteso.partition('.')[2] == nome[2:])


def chiave_del_server(host, porta, certificati=None):
    """Controlla il certificato e ne restituisce la chiave, nel formato di curl --pinnedpubkey."""
    regole = ssl.create_default_context(cafile=certificati)
    regole.verify_flags &= ~getattr(ssl, 'VERIFY_X509_STRICT', 0)  # le stesse regole di curl e openssl, su ogni versione di Python
    regole.check_hostname = False  # il nome si controlla qui sotto; la catena deve essere valida comunque
    ftp = FTP_TLS(context=regole, timeout=30)
    try:
        ftp.connect(host, porta)
        ftp.auth()
        cert, der = ftp.sock.getpeercert(), ftp.sock.getpeercert(binary_form=True)
    except (OSError, EOFError, ssl.SSLError) as e:
        esci(f'Il server FTP non risponde o il suo certificato non è valido: non carico niente. ({type(e).__name__})')
    finally:
        ftp.close()
    nomi = [v for t, v in cert.get('subjectAltName', ()) if t == 'DNS']
    di_aruba = any(n.lower() == OSPITANTE or n.lower().endswith('.' + OSPITANTE) for n in nomi)
    if not di_aruba and not any(nome_valido(n, host) for n in nomi):
        esci('Il certificato del server FTP non è né del server indicato né di Aruba: non carico niente.')
    pem = subprocess.run(['openssl', 'x509', '-inform', 'der', '-pubkey', '-noout'], input=der, capture_output=True, check=True).stdout
    pub = subprocess.run(['openssl', 'pkey', '-pubin', '-outform', 'der'], input=pem, capture_output=True, check=True).stdout
    return 'sha256//' + base64.b64encode(hashlib.sha256(pub).digest()).decode()


def tra_virgolette(testo):
    return '"' + testo.replace('\\', '\\\\').replace('"', '\\"') + '"'


class Server:
    def __init__(self, host, porta, utente, password, chiave):
        self.base = f'ftp://{host}:{porta}'
        # le credenziali passano a curl dall'ingresso, mai dalla riga di comando
        self.comune = '\n'.join(['silent', 'show-error', 'globoff', 'ssl-reqd', 'insecure', f'pinnedpubkey = {tra_virgolette(chiave)}',
                                 'connect-timeout = 30', f'user = {tra_virgolette(utente + ":" + password)}']) + '\n'

    def curl(self, righe, prova=False, testo=True):
        r = subprocess.run(['curl', '-q', '-K', '-'], input=(self.comune + '\n'.join(righe) + '\n').encode(), capture_output=True)
        if r.returncode and not prova:
            esci(f'FTP: {r.stderr.decode(errors="replace").strip()[:300]} (codice {r.returncode})')
        return r.returncode, r.stdout.decode(errors='replace') if testo else r.stdout

    def url(self, percorso):
        return f'url = {tra_virgolette(self.base + quote(percorso))}'

    def elenca(self, cartella):
        codice, testo = self.curl([self.url(cartella), 'list-only', 'max-time = 60'], prova=True)
        return [] if codice else [r.strip().rsplit('/', 1)[-1] for r in testo.splitlines() if r.strip()]

    def leggi(self, percorso):
        codice, testo = self.curl([self.url(percorso), 'max-time = 120'], prova=True)
        return None if codice else testo

    def carica(self, coppie):
        righe = ['ftp-create-dirs', 'fail-early', 'max-time = 900', 'speed-limit = 200', 'speed-time = 90']
        for locale, remoto in coppie:
            righe += [f'upload-file = {tra_virgolette(str(locale))}', self.url(remoto)]
        for tentativo in range(4):
            codice, _ = self.curl(righe, prova=tentativo < 3)
            if not codice:
                return
            print(f'Collegamento interrotto (codice {codice}): riprovo.')
            time.sleep(5 * (tentativo + 1))

    def togli(self, percorso):
        self.curl([self.url('/'), 'list-only', 'max-time = 60', 'output = "/dev/null"', f'quote = {tra_virgolette("DELE " + percorso.lstrip("/"))}'], prova=True)


def da_caricare(cartella):
    trovati = {}
    for f in sorted(cartella.rglob('*')):
        nome = f.relative_to(cartella).as_posix()
        if not f.is_file() or re.search(r'(^|/)(\.git[^/]*|node_modules)(/|$)', nome) or nome == STATO:
            continue
        if f.is_symlink() or re.search(r'[\x00-\x1f]', nome):
            esci(f'Nome o collegamento non ammesso: {nome!r}')
        trovati[nome] = hashlib.sha256(f.read_bytes()).hexdigest()
    return trovati


def main():
    if len(sys.argv) != 3:
        esci('Uso: carica.py CARTELLA_LOCALE /percorso/sul/server/')
    cartella, dest = Path(sys.argv[1]), '/' + sys.argv[2].strip('/') + '/'
    try:
        server, utente, password = (os.environ[k] for k in ('FTP_SERVER', 'FTP_USERNAME', 'FTP_PASSWORD'))
    except KeyError as e:
        esci(f'Manca {e.args[0]}.')
    if re.search(r'[\r\n]', utente + password):
        esci('Utente o password FTP con un a capo dentro: riscrivi i Secrets.')
    host, _, porta = re.sub(r'^ftps?://', '', server.strip()).strip('/').partition(':')
    porta = int(porta or 21)

    locali = da_caricare(cartella)
    if not any(p in locali for p in PAGINE):
        esci(f'In {cartella} manca la pagina dell\'app: non carico niente.')
    s = Server(host, porta, utente, password, chiave_del_server(host, porta, os.environ.get('CERTIFICATI_DI_PROVA')))
    if not any(p in s.elenca(dest) for p in PAGINE):
        esci(f'Sul server non trovo {dest} con dentro la pagina dell\'app: controlla percorso, utente e password.')

    try:
        noti = {v['name']: v.get('hash') for v in json.loads(s.leggi(dest + STATO) or '{}').get('data', []) if v.get('type') == 'file'}
    except (ValueError, AttributeError, KeyError, TypeError):
        noti = {}
    # prima i pezzi, per ultime le pagine che li nominano
    nuovi = sorted((n for n, h in locali.items() if noti.get(n) != h), key=lambda n: (n.endswith(('.html', '.php')), n in PAGINE, n))
    vecchi = [n for n in noti if n not in locali and '..' not in n.split('/') and not n.startswith('/') and not re.search(r'[\x00-\x1f]', n)]
    print(f'{len(locali)} file, {len(nuovi)} da caricare, {len(vecchi)} da togliere.', flush=True)
    for i in range(0, len(nuovi), GRUPPO):
        s.carica([(cartella / n, dest + n) for n in nuovi[i:i + GRUPPO]])
        print(f'Caricati {min(i + GRUPPO, len(nuovi))} di {len(nuovi)}.', flush=True)
    for n in vecchi:
        s.togli(dest + n)

    dati = [{'type': 'file', 'name': n, 'size': (cartella / n).stat().st_size, 'hash': h} for n, h in locali.items()]
    with tempfile.NamedTemporaryFile('w', suffix='.json') as f:
        json.dump({'description': 'File già caricati: serve a caricare solo quelli cambiati.', 'version': '1.0.0',
                   'generatedTime': int(time.time() * 1000), 'data': dati}, f)
        f.flush()
        s.carica([(f.name, dest + STATO)])

    # si rilegge dal server la versione appena pubblicata
    if 'versione.txt' in locali:
        attesa = (cartella / 'versione.txt').read_text().strip()
        letta = (s.leggi(dest + 'versione.txt') or '').strip()
        if letta != attesa:
            esci(f'Sul server c\'è la versione «{letta[:60]}», attesa {attesa}.')
        print(f'Versione sul server: {letta}.')


if __name__ == '__main__':
    main()
