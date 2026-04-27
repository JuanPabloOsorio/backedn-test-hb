"""HTTP server application for property REST API using Python standard library."""

import logging
from dotenv import load_dotenv

from app.infrastructure.api.http_server import PropertyHTTPServer


logger = logging.getLogger(__name__)


def main(host: str = "localhost", port: int = 8000) -> None:
    """
    Main entry point for the HTTP server.

    Args:
        host: Server host (default: localhost)
        port: Server port (default: 8000)
    """
    # Load environment variables from .env file
    load_dotenv()

    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )

    server = PropertyHTTPServer(host=host, port=port)
    server.start()


if __name__ == "__main__":
    main()
