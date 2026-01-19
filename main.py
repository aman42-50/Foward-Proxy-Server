import socket
import sys
import threading

from client_session import ClientSession


class ProxyServer:
    def __init__(self, host="127.0.0.1", port=8989, max_conn=10):
        self.host = host
        self.port = port
        self.max_conn = max_conn

    def start(self):
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.bind((self.host, self.port))

        sock.listen(self.max_conn)

        print(f"[*] Proxy listening on {self.host}:{self.port}")

        while True:
            try:
                conn, addr = sock.accept()
                thread = threading.Thread(
                    target=ClientSession(client_socket=conn, client_addr=addr).run,
                    daemon=True,
                )
                thread.start()

            except KeyboardInterrupt:
                sock.close()
                print("\n[*] Proxy shutdown")
                sys.exit(1)


if __name__ == "__main__":
    server = ProxyServer()
    server.start()
