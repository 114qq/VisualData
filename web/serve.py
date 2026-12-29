"""Serve one exported static directory on loopback. No upload or file APIs."""
import argparse
import gzip
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import mimetypes
from pathlib import Path
from urllib.parse import urlsplit

TYPES = {".wasm": "application/wasm", ".js": "text/javascript", ".json": "application/json",
         ".pck": "application/octet-stream", ".html": "text/html; charset=utf-8", ".css": "text/css"}


def server(directory, port=0):
    assets = {}
    for path in Path(directory).iterdir():
        if path.is_file() and not path.is_symlink() and path.suffix in (*TYPES, ".png"):
            data = path.read_bytes()
            content_type = TYPES.get(path.suffix, mimetypes.guess_type(path.name)[0])
            assets["/" + path.name] = data, gzip.compress(data, compresslevel=6, mtime=0), content_type
    if not {"/index.html", "/index.wasm", "/index.pck"} <= assets.keys():
        raise ValueError("Expected an exported VisualData web directory")

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            pass

        def do_GET(self):
            key = urlsplit(self.path).path
            entry = assets.get("/index.html" if key == "/" else key)
            if not entry:
                self.send_error(404)
                return
            data, compressed, mime = entry
            self.send_response(200)
            if "gzip" in self.headers.get("Accept-Encoding", ""):
                data = compressed
                self.send_header("Content-Encoding", "gzip")
            self.send_header("Vary", "Accept-Encoding")
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.server.deliveries.append((key, len(data), len(entry[0])))
            self.wfile.write(data)

    instance = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    instance.deliveries = []
    return instance


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    parser.add_argument("--port", default=8096, type=int)
    args = parser.parse_args()
    with server(args.directory, args.port) as http:
        print(f"VisualData http://127.0.0.1:{http.server_port}/", flush=True)
        http.serve_forever()
