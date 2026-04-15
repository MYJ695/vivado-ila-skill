"""Utilities for checking hw_server connectivity."""

from __future__ import annotations

import socket
from typing import Tuple


def is_hw_server_running(host: str = "localhost", port: int = 3121, timeout: float = 2.0) -> bool:
    """Return True when hw_server is reachable on the target host and port."""
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except (ConnectionRefusedError, socket.timeout, OSError):
        return False


def parse_server_url(url: str) -> Tuple[str, int]:
    """Parse a host:port pair, defaulting the port to 3121."""
    if ":" in url:
        host, port_str = url.rsplit(":", 1)
        return host, int(port_str)
    return url, 3121


def check_hw_server(url: str = "localhost:3121") -> None:
    """Raise a helpful error if hw_server is not reachable."""
    host, port = parse_server_url(url)
    if not is_hw_server_running(host, port):
        raise RuntimeError(
            f"hw_server not reachable at {url}.\n\n"
            "To start hw_server:\n"
            "  Windows: run 'hw_server' from Vivado's bin directory or open Hardware Manager.\n"
            "  Linux:   run 'hw_server &' from a Vivado environment.\n\n"
            "Also confirm the board is powered and the USB-JTAG cable is connected."
        )
