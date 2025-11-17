import json
import os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from maze_solver import run_and_export

WEB_DIR = Path(__file__).resolve().parent / "web"


class MazeHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(WEB_DIR), **kwargs)

    def do_POST(self):
        if self.path == "/run-solver":
            dfs_path, bfs_path, visited, generated_at = run_and_export()
            payload = {
                "dfsPathLength": len(dfs_path),
                "bfsPathLength": len(bfs_path),
                "bfsVisited": visited,
                "generatedAt": generated_at,
            }
            body = json.dumps(payload).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_error(404, "Not found")


def run_server(port=None, serve_forever=True):
    run_and_export()
    if port is None:
        port = int(os.getenv("PORT", "8000"))
    server = ThreadingHTTPServer(("0.0.0.0", port), MazeHandler)
    print(f"Serving maze UI on http://localhost:{port} (Ctrl+C to quit)")
    if serve_forever:
        try:
            server.serve_forever()
        finally:
            server.server_close()
    return server


if __name__ == "__main__":
    run_server()
