#!/usr/bin/env python3
"""MailVault local IMAP bridge. Read-only, loopback-only, no credential persistence."""
import base64, hmac, imaplib, json, os, re, secrets, ssl, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

HOST, PORT = "127.0.0.1", 8765
ALLOWED_ORIGINS = {"https://www.tornil.it", "https://tornil.it"}
# Solo richieste rivolte davvero a questo computer: un sito che facesse puntare il proprio nome a 127.0.0.1
# (DNS rebinding) arriverebbe con un altro Host e viene rifiutato.
ALLOWED_HOSTS = {"127.0.0.1:%d" % PORT, "localhost:%d" % PORT}
_lock = threading.RLock()
_conn = None
_mailbox = None
_account = None
# Chi collega la casella riceve una chiave e la rimanda a ogni richiesta: un altro programma del computer non legge la posta.
_key = None

def clean_mailbox(value):
    return value.strip().strip('"')

def quoted_mailbox(name):
    """Il nome tra virgolette, come vuole IMAP: senza, una cartella con uno spazio («Posta inviata») dà errore."""
    return '"' + name.replace('\\', '\\\\').replace('"', '\\"') + '"'

def tls_context():
    """Verifica il certificato del server di posta: imaplib da solo non lo fa e la password si potrebbe intercettare."""
    ctx = ssl.create_default_context()
    # il Python di python.org su Mac può non avere un elenco di autorità: si usa quello del sistema
    if not ctx.cert_store_stats().get("x509_ca") and os.path.exists("/etc/ssl/cert.pem"):
        ctx.load_verify_locations("/etc/ssl/cert.pem")
    return ctx

def connect_imap(data):
    global _conn, _mailbox, _account, _key
    host = str(data.get("host", "")).strip()
    user = str(data.get("username", "")).strip()
    password = str(data.get("password", ""))
    port = int(data.get("port") or 993)
    if not host or not user or not password:
        raise ValueError("Server, username e password/app password sono obbligatori.")
    if port != 993:
        raise ValueError("Per questa versione è supportata solo IMAP su TLS (porta 993).")
    with _lock:
        disconnect()
        c = imaplib.IMAP4_SSL(host, port, ssl_context=tls_context())
        c.login(user, password)
        typ, _ = c.select("INBOX", readonly=True)
        if typ != "OK":
            c.logout()
            raise RuntimeError("Accesso IMAP riuscito, ma INBOX non è leggibile.")
        _conn, _mailbox, _account, _key = c, "INBOX", user, secrets.token_urlsafe(32)
        key = _key
    return {"connected": True, "key": key, "account": user, "server": host, "mailbox": "INBOX"}

def disconnect():
    global _conn, _mailbox, _account, _key
    with _lock:
        if _conn:
            try: _conn.logout()
            except Exception: pass
        _conn, _mailbox, _account, _key = None, None, None, None

def require_connection():
    if _conn is None:
        raise RuntimeError("Nessun account IMAP collegato.")

def select_box(name):
    global _mailbox
    require_connection()
    name = clean_mailbox(name or "INBOX")
    typ, _ = _conn.select(quoted_mailbox(name), readonly=True)
    if typ != "OK":
        raise RuntimeError("Cartella IMAP non accessibile: " + name)
    _mailbox = name

class Handler(BaseHTTPRequestHandler):
    server_version = "MailVaultBridge/1.0"
    def log_message(self, fmt, *args):
        print("[MailVault]", fmt % args)
    def send_headers(self, status=200):
        self.send_response(status)
        origin = self.headers_in.get("Origin", "")
        if origin in ALLOWED_ORIGINS:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Vary", "Origin")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type, X-MailVault-Key")
            self.send_header("Access-Control-Allow-Private-Network", "true")
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
    def _json(self, status, obj):
        self.send_headers(status); self.wfile.write(json.dumps(obj, ensure_ascii=False).encode())
    def _host_estraneo(self):
        if self.headers.get("Host", "").strip().lower() in ALLOWED_HOSTS:
            return False
        self._json(403, {"error": "Host non autorizzato."})
        return True
    def _senza_chiave(self):
        given = self.headers.get("X-MailVault-Key", "")
        if _key is None or hmac.compare_digest(given.encode("utf-8", "replace"), _key.encode()):
            return False
        self._json(403, {"error": "Casella collegata da un'altra finestra: collegala di nuovo da qui."})
        return True
    def do_OPTIONS(self):
        self.headers_in = self.headers
        if self._host_estraneo(): return
        self.send_headers(204)
    def do_POST(self):
        self.headers_in = self.headers
        if self._host_estraneo(): return
        origin = self.headers.get("Origin", "")
        if origin and origin not in ALLOWED_ORIGINS:
            self._json(403, {"error": "Origine non autorizzata."}); return
        try:
            n = int(self.headers.get("Content-Length", "0"))
            data = json.loads(self.rfile.read(n) or b"{}")
            if self.path == "/api/connect":
                self._json(200, connect_imap(data)); return
            if self.path == "/api/disconnect":
                if self._senza_chiave(): return
                disconnect(); self._json(200, {"connected": False}); return
            self._json(404, {"error": "Endpoint non trovato"})
        except Exception as e:
            self._json(400, {"error": str(e)})
    def do_GET(self):
        self.headers_in = self.headers
        if self._host_estraneo(): return
        origin = self.headers.get("Origin", "")
        if origin and origin not in ALLOWED_ORIGINS:
            self._json(403, {"error": "Origine non autorizzata."}); return
        try:
            u = urlparse(self.path); q = parse_qs(u.query)
            with _lock:
                if self._senza_chiave(): return
                require_connection()
                if u.path == "/api/status":
                    self._json(200, {"connected": True, "account": _account, "mailbox": _mailbox}); return
                if u.path == "/api/folders":
                    typ, rows = _conn.list()
                    if typ != "OK": raise RuntimeError("Impossibile leggere l'elenco cartelle.")
                    out = []
                    for row in rows or []:
                        raw = row.decode("utf-8", "replace") if isinstance(row, bytes) else str(row)
                        m = re.search(r'\(([^)]*)\)\s+(?:"([^"]*)"|([^ ]+))\s+(.+)$', raw)
                        if m:
                            flags, delim, delim2, name = m.groups()
                            if "\\Noselect" not in flags:
                                out.append({"name": name.strip('"'), "delimiter": delim or delim2 or "/"})
                    self._json(200, {"folders": out}); return
                if u.path == "/api/messages":
                    box = q.get("folder", ["INBOX"])[0]
                    offset = max(0, int(q.get("offset", ["0"])[0]))
                    limit = min(200, max(1, int(q.get("limit", ["50"])[0])))
                    select_box(box)
                    typ, data = _conn.uid("search", None, "ALL")
                    ids = (data[0].split() if data and data[0] else [])
                    ids = list(reversed(ids))
                    batch = ids[offset:offset+limit]
                    result = []
                    for uid in batch:
                        typ, rows = _conn.uid("fetch", uid, "(BODY.PEEK[HEADER.FIELDS (DATE FROM TO SUBJECT MESSAGE-ID)] RFC822.SIZE)")
                        if typ != "OK": continue
                        raw = b" ".join(x[1] if isinstance(x, tuple) and isinstance(x[1], bytes) else x if isinstance(x, bytes) else b"" for x in rows)
                        header = raw.decode("utf-8", "replace")
                        def field(k):
                            m = re.search(r"(?im)^"+k+r":\s*(.*(?:\r?\n[ \t].*)*)", header)
                            return re.sub(r"\r?\n[ \t]+", " ", m.group(1)).strip() if m else ""
                        size_m = re.search(r"RFC822.SIZE\s+(\d+)", str(rows))
                        result.append({"uid": uid.decode(), "date": field("Date"), "from": field("From"), "to": field("To"), "subject": field("Subject"), "messageId": field("Message-ID"), "size": int(size_m.group(1)) if size_m else 0})
                    self._json(200, {"folder": box, "total": len(ids), "offset": offset, "messages": result}); return
                if u.path == "/api/message":
                    box = q.get("folder", ["INBOX"])[0]; uid = q.get("uid", [""])[0]
                    if not uid.isdigit(): raise ValueError("UID non valido.")
                    select_box(box)
                    typ, rows = _conn.uid("fetch", uid.encode(), "(BODY.PEEK[])")
                    if typ != "OK": raise RuntimeError("Messaggio non trovato.")
                    raw = next((x[1] for x in rows if isinstance(x, tuple) and isinstance(x[1], bytes)), None)
                    if raw is None: raise RuntimeError("Contenuto del messaggio non disponibile.")
                    self.send_response(200)
                    origin = self.headers.get("Origin", "")
                    if origin in ALLOWED_ORIGINS:
                        self.send_header("Access-Control-Allow-Origin", origin)
                        self.send_header("Vary", "Origin")
                    self.send_header("Content-Type", "message/rfc822")
                    self.send_header("Content-Length", str(len(raw)))
                    self.send_header("Cache-Control", "no-store")
                    self.end_headers(); self.wfile.write(raw); return
                self._json(404, {"error": "Endpoint non trovato"})
        except Exception as e:
            self._json(400, {"error": str(e)})

if __name__ == "__main__":
    print("MailVault IMAP Bridge — solo lettura")
    print("In ascolto su http://127.0.0.1:%d" % PORT)
    print("Non chiudere questa finestra mentre importi la posta.")
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
