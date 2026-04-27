#!/usr/bin/env python3
"""
Start the backend HTTP server (app.main), start a static HTTP server for the front-end on port 9000,
and open the UI in the default browser at http://localhost:9000.

Usage: python start_server.py
"""

from pathlib import Path
import subprocess
import sys
import time
import webbrowser
import urllib.request

ROOT = Path(__file__).resolve().parent
APP_CWD = str(ROOT)  # run module from this directory so "app" package is importable
FRONT_DIR = ROOT / "front"
INDEX_PATH = FRONT_DIR / "index.html"
BACKEND_CMD = [sys.executable, "-m", "app.main"]
STATIC_PORT = 9000
STATIC_CMD = [sys.executable, "-m", "http.server", str(STATIC_PORT), "--directory", "front"]


def probe(url: str, timeout: float = 1.0) -> bool:
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            return resp.status == 200
    except Exception:
        return False


def main():
    if not INDEX_PATH.exists():
        print(f"Error: index.html not found at {INDEX_PATH}")
        sys.exit(1)

    backend_proc = None
    static_proc = None

    def shutdown(signum=None, frame=None):
        print("\nShutting down servers...")
        for p in (backend_proc, static_proc):
            if p and p.poll() is None:
                try:
                    p.terminate()
                except Exception:
                    pass
        # wait briefly
        for p in (backend_proc, static_proc):
            if p:
                try:
                    p.wait(timeout=5)
                except Exception:
                    try:
                        p.kill()
                    except Exception:
                        pass
        print("All servers stopped.")
        sys.exit(0)

    # register signal handlers so Ctrl+C in this process stops children
    import signal
    signal.signal(signal.SIGINT, shutdown)
    signal.signal(signal.SIGTERM, shutdown)

    try:
        print("Starting backend server...")
        backend_proc = subprocess.Popen(BACKEND_CMD, cwd=APP_CWD)
        print(f"Backend started (pid={backend_proc.pid})")

        print(f"Starting static server on port {STATIC_PORT}...")
        static_proc = subprocess.Popen(STATIC_CMD, cwd=APP_CWD)
        print(f"Static server started (pid={static_proc.pid})")

        backend_url = "http://localhost:8000/properties"
        static_url = f"http://localhost:{STATIC_PORT}"

        # wait for backend
        timeout_seconds = 15
        start = time.time()
        while time.time() - start < timeout_seconds:
            if probe(backend_url, timeout=1.0):
                print("Backend is responding.")
                break
            time.sleep(0.5)
        else:
            print(f"Warning: Backend did not respond within {timeout_seconds} seconds.")

        # wait for static server
        start = time.time()
        while time.time() - start < 5:
            if probe(static_url, timeout=1.0):
                print("Static server is responding.")
                break
            time.sleep(0.2)
        else:
            print("Warning: Static server did not start/respond quickly.")

        print(f"Opening browser at {static_url}")
        try:
            opened = webbrowser.open(static_url)
            if not opened:
                print("webbrowser.open returned False, attempting fallback to xdg-open...")
                try:
                    subprocess.run(["xdg-open", static_url], check=True)
                except Exception as e:
                    print(f"Failed to open URL with xdg-open: {e}")
        except Exception as e:
            print(f"webbrowser.open raised an exception: {e}. Attempting fallback to xdg-open...")
            try:
                subprocess.run(["xdg-open", static_url], check=True)
            except Exception as e2:
                print(f"Failed to open URL with xdg-open: {e2}")

        print("Servers running. Press Ctrl+C to stop.")

        # keep the parent process alive while children run
        while True:
            time.sleep(1)

    except KeyboardInterrupt:
        shutdown()
    finally:
        shutdown()


if __name__ == '__main__':
    main()
