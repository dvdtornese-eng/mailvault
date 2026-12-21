#!/usr/bin/env python3
"""Prova del ponte locale: risponde solo a richieste rivolte a questo computer e dalle origini ammesse.
    python3 strumenti/prova-ponte.py
"""
import http.client, sys, threading
from http.server import ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "bridge"))
import mailvault_bridge as ponte

server = ThreadingHTTPServer(("127.0.0.1", 0), ponte.Handler)
porta = server.server_address[1]
ponte.ALLOWED_HOSTS = {"127.0.0.1:%d" % porta, "localhost:%d" % porta}
threading.Thread(target=server.serve_forever, daemon=True).start()

# metodo, host, origine, codice atteso (400: ammessa, ma nessuna casella è collegata)
CASI = [
    ("GET", "127.0.0.1:%d" % porta, "https://www.tornil.it", 400),
    ("GET", "localhost:%d" % porta, None, 400),
    ("GET", "sito-estraneo.example:%d" % porta, None, 403),
    ("POST", "sito-estraneo.example:%d" % porta, None, 403),
    ("OPTIONS", "sito-estraneo.example:%d" % porta, "https://www.tornil.it", 403),
    ("GET", "127.0.0.1:%d" % porta, "https://sito-estraneo.example", 403),
    ("OPTIONS", "127.0.0.1:%d" % porta, "https://www.tornil.it", 204),
]
errori = 0
for metodo, host, origine, atteso in CASI:
    c = http.client.HTTPConnection("127.0.0.1", porta, timeout=5)
    intestazioni = {"Host": host, **({"Origin": origine} if origine else {})}
    c.request(metodo, "/api/status", headers=intestazioni)
    codice = c.getresponse().status
    ok = codice == atteso
    errori += not ok
    print("  %s  %s host=%s origine=%s: %d" % ("ok" if ok else "KO", metodo, host.split(":")[0], origine, codice))
server.shutdown()
sys.exit(1 if errori else 0)
