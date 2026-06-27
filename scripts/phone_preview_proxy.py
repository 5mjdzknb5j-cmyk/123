#!/usr/bin/env python3
"""Expose the localhost Vite server to phones on the same Wi-Fi."""

from __future__ import annotations

import socket
import threading

LISTEN_HOST = "0.0.0.0"
LISTEN_PORT = 5175
TARGET_HOST = "127.0.0.1"
TARGET_PORT = 5174
BUFFER_SIZE = 64 * 1024


def pipe(src: socket.socket, dst: socket.socket) -> None:
    try:
        while True:
            data = src.recv(BUFFER_SIZE)
            if not data:
                break
            dst.sendall(data)
    except OSError:
        pass
    finally:
        for sock in (src, dst):
            try:
                sock.close()
            except OSError:
                pass


def handle(client: socket.socket) -> None:
    try:
        target = socket.create_connection((TARGET_HOST, TARGET_PORT), timeout=5)
    except OSError:
        client.close()
        return

    threading.Thread(target=pipe, args=(client, target), daemon=True).start()
    threading.Thread(target=pipe, args=(target, client), daemon=True).start()


def main() -> None:
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((LISTEN_HOST, LISTEN_PORT))
    server.listen(128)
    print(
        f"fanshifu phone preview proxy: {LISTEN_HOST}:{LISTEN_PORT} -> {TARGET_HOST}:{TARGET_PORT}",
        flush=True,
    )

    while True:
        client, _ = server.accept()
        threading.Thread(target=handle, args=(client,), daemon=True).start()


if __name__ == "__main__":
    main()
