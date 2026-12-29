"""Local preview helper. Never listen on a LAN address."""
from pathlib import Path
from http.client import HTTPConnection
import sys
import webbrowser

from serve import server

ROOT = Path(__file__).resolve().parent
PORT = 8105
URL = f"http://127.0.0.1:{PORT}/"


def running():
    client = HTTPConnection("127.0.0.1", PORT, timeout=3)
    try:
        client.request("GET", "/INVENTORY.json")
        response = client.getresponse()
        return response.status == 200 and response.read(65536) == (ROOT / "Web/INVENTORY.json").read_bytes()
    except OSError:
        return False
    finally:
        client.close()


if __name__ == "__main__":
    interactive = "--background" not in sys.argv
    if running():
        if interactive:
            webbrowser.open(URL)
        sys.exit(0)
    with server(ROOT / "Web", PORT) as http:
        print(URL, flush=True)
        if interactive:
            webbrowser.open(URL)
        try:
            http.serve_forever()
        except KeyboardInterrupt:
            pass
