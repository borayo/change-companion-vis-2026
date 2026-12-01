"""Portable, standard-library launcher for the archived D3 app. AI-assisted: Codex."""
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from pathlib import Path
from functools import partial
import argparse,webbrowser
parser=argparse.ArgumentParser();parser.add_argument('--port',type=int,default=4173);parser.add_argument('--no-browser',action='store_true');args=parser.parse_args()
root=Path(__file__).resolve().parent/'dist';url=f'http://127.0.0.1:{args.port}'
try:server=ThreadingHTTPServer(('127.0.0.1',args.port),partial(SimpleHTTPRequestHandler,directory=str(root)))
except OSError as e:raise SystemExit(f'{e}\nTry: python3 run.py --port 4174')
print(f'Change Companion: {url}\nPress Ctrl+C to stop.',flush=True)
if not args.no_browser:webbrowser.open(url)
try:server.serve_forever()
except KeyboardInterrupt:server.server_close()
