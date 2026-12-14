"""
Servidor local para visualizar o site no navegador.

Como usar:
1. Deixe este arquivo na MESMA pasta do "index.html".
2. Abra o Terminal / Prompt de Comando nessa pasta e rode:
       python3 iniciar-servidor.py        (no Windows: python iniciar-servidor.py)
3. O navegador abre em http://localhost:8000
4. Para encerrar, pressione Ctrl + C no terminal.

Segurança: o servidor escuta somente em 127.0.0.1 (apenas o seu computador),
serve apenas arquivos da pasta do site e envia os mesmos cabeçalhos de segurança
recomendados para a hospedagem.
"""
import http.server
import os
import socketserver
import threading
import webbrowser

PORT = 8000
HOST = "127.0.0.1"
ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)

HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=(), payment=(), usb=()",
    "Cross-Origin-Opener-Policy": "same-origin",
    "Cache-Control": "no-store",
}
BLOCKED = (".py", ".b64", "build.py", "template.html", "privacidade-template.html")


class Handler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        for k, v in HEADERS.items():
            self.send_header(k, v)
        super().end_headers()

    def do_GET(self):
        path = self.path.split("?", 1)[0].lower()
        if path.endswith(BLOCKED) or "/." in path:
            self.send_error(404)
            return
        super().do_GET()

    def list_directory(self, path):
        self.send_error(404)

    def log_message(self, fmt, *args):
        pass


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True


if __name__ == "__main__":
    url = "http://localhost:%d" % PORT
    with Server((HOST, PORT), Handler) as httpd:
        print("Servidor rodando em", url)
        print("Parar: Ctrl + C")
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServidor encerrado.")
