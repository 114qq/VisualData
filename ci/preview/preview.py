"""Local preview helper. Never listen on a LAN address."""
from contextlib import contextmanager
import errno
from http.client import HTTPConnection, HTTPException
from pathlib import Path
import socket
import sys
import webbrowser

from serve import server

ROOT = Path(__file__).resolve().parent
PORT = 8105


def port_conflict(exc):
    # Windows can report WSAEACCES for an exclusive listener.
    return exc.errno == errno.EADDRINUSE or getattr(exc, "winerror", None) == 10013


def probe(directory, port):
    """Reuse only a matching preview. An unrecognized listener keeps its port."""
    expected = (directory / "INVENTORY.json").read_bytes()
    # A connect timeout need not mean the port is taken on Windows.
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        try:
            sock.bind(("127.0.0.1", port))
        except OSError as exc:
            if not port_conflict(exc):
                raise
        else:
            return "free"
    client = HTTPConnection("127.0.0.1", port, timeout=2)
    try:
        client.request("GET", "/INVENTORY.json")
        with client.getresponse() as response:
            if response.status == 200 and response.read(len(expected) + 1) == expected:
                return "same"
    except (OSError, HTTPException):
        pass
    finally:
        client.close()
    return "busy"


@contextmanager
def preview_server(directory, port):
    status = probe(directory, port)
    if status == "same":
        yield port, None
        return
    try:
        http = server(directory, port if status == "free" else 0)
    except OSError as exc:
        # Another program may bind during asset compression.
        if status != "free" or not port_conflict(exc):
            raise
        http = server(directory, 0)
    with http:
        yield http.server_port, http


def launch(directory, port, interactive):
    with preview_server(directory, port) as (actual_port, http):
        url = f"http://127.0.0.1:{actual_port}/"
        print(url, flush=True)
        if interactive:
            webbrowser.open(url)
        if http is not None:
            try:
                http.serve_forever()
            except KeyboardInterrupt:
                pass


if __name__ == "__main__":
    launch(ROOT / "Web", PORT, "--background" not in sys.argv)
