"""HTTP local do ARA 110, só em 127.0.0.1:1100."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import core
from .web import PAGINA

PORTA_PADRAO = 1100


def fazer_handler():
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _enviar(self, codigo, corpo, tipo="application/json; charset=utf-8"):
            dados = corpo.encode("utf-8") if isinstance(corpo, str) else corpo
            self.send_response(codigo)
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(len(dados)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(dados)

        def do_GET(self):
            if self.path == "/":
                self._enviar(200, PAGINA, "text/html; charset=utf-8")
            elif self.path == "/api/health":
                self._enviar(200, json.dumps(
                    {"ok": True, "agente": "ara110", "nome": "JavaScript Essencial",
                     "versao": core.VERSAO, "porta": PORTA_PADRAO}, ensure_ascii=False))
            elif self.path == "/api/demo":
                self._enviar(200, json.dumps({"ok": True, "demo": core.demo()},
                                             ensure_ascii=False))
            else:
                self._enviar(404, json.dumps({"ok": False, "erro": "rota não encontrada"},
                                             ensure_ascii=False))

        def do_POST(self):
            if self.path != "/api/executar":
                self._enviar(404, json.dumps({"ok": False, "erro": "rota não encontrada"},
                                             ensure_ascii=False))
                return
            try:
                tamanho = int(self.headers.get("Content-Length", 0))
                if tamanho > 128 * 1024:
                    raise core.ErroJS("corpo grande demais")
                corpo = json.loads(self.rfile.read(tamanho) or b"{}")
                passos = corpo.get("passos") if isinstance(corpo, dict) else corpo
                resultado = core.executar_passos(passos)
                self._enviar(200, json.dumps({"ok": True, "resultado": resultado},
                                             ensure_ascii=False))
            except (ValueError, core.ErroJS) as e:
                self._enviar(400, json.dumps({"ok": False, "erro": str(e)},
                                             ensure_ascii=False))

    return Handler


def criar_servidor(porta=PORTA_PADRAO):
    return ThreadingHTTPServer(("127.0.0.1", porta), fazer_handler())


def servir(porta=PORTA_PADRAO):
    servidor = criar_servidor(porta)
    print(f"ARA 110 · JavaScript Essencial em http://127.0.0.1:{porta}/ (Ctrl+C para parar)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
