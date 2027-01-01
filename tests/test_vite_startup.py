"""The dev server URL is found however the output is split into writes."""

import sys
from pathlib import Path

import pytest

from superdoc_benchmark.superdoc import server

# Stands in for `npm run dev`. Prints everything in one write, as Vite sometimes does.
FAKE_NPM = f"""#!{sys.executable}
import http.server
import os

httpd = http.server.HTTPServer(("127.0.0.1", 0), http.server.SimpleHTTPRequestHandler)
url = f"http://127.0.0.1:{{httpd.server_port}}/"
os.write(1, f"\\n  VITE ready\\n\\n  \\u279c  Local:   {{url}}\\n".encode())
httpd.serve_forever()
"""


def test_finds_url_when_output_arrives_in_one_write(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    npm = tmp_path / "npm"
    npm.write_text(FAKE_NPM, encoding="utf-8")
    npm.chmod(0o755)
    monkeypatch.setenv("PATH", str(tmp_path), prepend=":")
    monkeypatch.setattr(server, "ensure_node_modules", lambda: None)
    monkeypatch.setattr(server, "get_workspace_path", lambda: tmp_path)

    with server.ViteServer(timeout_s=10) as vite:
        assert server.is_url_reachable(vite.url)
