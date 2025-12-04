import json
import os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs

from maze_solver import solve_maze, export_json, DEFAULT_ROWS, DEFAULT_COLS, DEFAULT_WALL_PROBABILITY
import cell_parser

WEB_DIR = Path(__file__).resolve().parent / "web"


class MazeHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(WEB_DIR), **kwargs)

    def do_POST(self):
        if self.path.startswith("/run-solver"):
            # Parse query parameters
            parsed = urlparse(self.path)
            params = parse_qs(parsed.query)
            
            # Get maze dimensions and wall probability
            rows = int(params.get('rows', [DEFAULT_ROWS])[0])
            cols = int(params.get('cols', [DEFAULT_COLS])[0])
            wall_prob = float(params.get('wall_prob', [DEFAULT_WALL_PROBABILITY])[0])
            
            # Parse start and end positions
            start_input = params.get('start', ['TL'])[0]
            end_input = params.get('end', ['BR'])[0]
            
            try:
                start_pos = cell_parser.parse_cell_input(start_input, rows, cols)
                end_pos = cell_parser.parse_cell_input(end_input, rows, cols)
                cell_parser.validate_start_end(start_pos, end_pos)
                
                dfs_path, bfs_path, visited = solve_maze(
                    rows=rows,
                    cols=cols,
                    wall_probability=wall_prob,
                    start_pos=start_pos,
                    end_pos=end_pos,
                )
                generated_at = export_json(dfs_path, bfs_path, visited)
                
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
            except ValueError as e:
                error_payload = {"error": str(e)}
                body = json.dumps(error_payload).encode()
                self.send_response(400)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
        else:
            self.send_error(404, "Not found")


def run_server(port=None, serve_forever=True):
    # Generate initial maze with default settings
    dfs_path, bfs_path, visited = solve_maze()
    export_json(dfs_path, bfs_path, visited)
    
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
