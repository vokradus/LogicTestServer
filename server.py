import os
import urllib.parse
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

# Папка, куда скрипты будут сохранять результаты работы
STORAGE_DIR = os.path.abspath("./server_storage")
os.makedirs(STORAGE_DIR, exist_ok=True)

class Server:
    port = 8000

    def __init__(self, port=8000):
        self.port = port

    def run(self):
        server_address = ('', self.port)
        httpd = ThreadingHTTPServer(server_address, AutomationFileHandler)
        print(f"🤖 Автоматический файловый сервер запущен на порту {self.port}...")
        print(f"Директория хранения: {STORAGE_DIR}")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nСервер остановлен.")

class AutomationFileHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        """Отправка файла клиенту по запросу /download?filename=..."""
        parsed_url = urllib.parse.urlparse(self.path)

        if parsed_url.path == '/download':
            params = urllib.parse.parse_qs(parsed_url.query)
            filename = params.get('filename', [None])[0]

            if not filename:
                self.send_error(400, "Missing 'filename' parameter")
                return

            filepath = os.path.join(STORAGE_DIR, os.path.basename(filename))

            if os.path.exists(filepath) and os.path.isfile(filepath):
                self.send_response(200)
                self.send_header("Content-Type", "application/octet-stream")
                self.send_header("Content-Length", str(os.path.getsize(filepath)))
                self.end_headers()

                with open(filepath, 'rb') as f:
                    self.wfile.write(f.read())
            else:
                self.send_error(404, "File not found")
        else:
            self.send_error(404, "Unknown endpoint")

    def do_POST(self):
        """Прием файла от клиента по запросу /upload?filename=..."""
        parsed_url = urllib.parse.urlparse(self.path)

        if parsed_url.path == '/upload':
            params = urllib.parse.parse_qs(parsed_url.query)
            filename = params.get('filename', [None])[0]

            if not filename:
                self.send_error(400, "Missing 'filename' parameter")
                return

            # Безопасное имя файла (без путей типа ../../)
            filepath = os.path.join(STORAGE_DIR, os.path.basename(filename))

            # Читаем длину содержимого
            content_length = int(self.headers.get('Content-Length', 0))
            if content_length == 0:
                self.send_error(400, "Content-Length is zero or missing")
                return

            # Читаем бинарные данные напрямую в файл (потоком, чтобы сэкономить ОЗУ)
            try:
                with open(filepath, 'wb') as f:
                    remaining = content_length
                    buffer_size = 64 * 1024  # 64 KB чанки
                    while remaining > 0:
                        chunk = self.rfile.read(min(remaining, buffer_size))
                        if not chunk:
                            break
                        f.write(chunk)
                        remaining -= len(chunk)

                self.send_response(200)
                self.end_headers()
                self.wfile.write(b"OK")
            except Exception as e:
                self.send_error(500, f"Server error: {e}")
        else:
            self.send_error(404, "Unknown endpoint")


def run(port=8000):
    server_address = ('', port)
    httpd = HTTPServer(server_address, AutomationFileHandler)
    print(f"🤖 Автоматический файловый сервер запущен на порту {port}...")
    print(f"Директория хранения: {STORAGE_DIR}")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nСервер остановлен.")
