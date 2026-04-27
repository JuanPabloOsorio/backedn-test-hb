"""HTTP server for property REST API using Python standard library."""

import signal
import sys
import threading
from http.server import HTTPServer
from typing import Optional

from app.infrastructure.api.routes.property import PropertyRequestHandler


class PropertyHTTPServer:
    """HTTP server for property REST API."""

    def __init__(self, host: str = "localhost", port: int = 8000) -> None:
        """
        Initialize the HTTP server.

        Args:
            host: Server host (default: localhost)
            port: Server port (default: 8000)
        """
        self.host = host
        self.port = port
        self.server: Optional[HTTPServer] = None

    def start(self) -> None:
        """Start the HTTP server with shutdown handling."""
        # Create HTTP server
        self.server = HTTPServer((self.host, self.port), PropertyRequestHandler)

        # Register signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)

        print(f"Server listening on http://{self.host}:{self.port}")
        print("Press Ctrl+C to shutdown")

        try:
            self.server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            self._shutdown()

    def _shutdown(self) -> None:
        """Shutdown the server gracefully."""
        if self.server:
            print("\nServer shutting down...")
            self.server.shutdown()
            self.server.server_close()
            print("Server stopped.")

    def _signal_handler(self, signum: int, frame) -> None:
        """Handle signals for graceful shutdown."""
        # Shutdown in a separate thread to avoid deadlock
        threading.Thread(target=self._shutdown, daemon=True).start()
        sys.exit(0)
