import socket

from http_request import HTTPRequest, HTTPRequestParser
from request_normalizer import RequestNormalizer


class ClientSession:
    def __init__(self, client_socket, client_addr):
        self.client_socket = client_socket
        self.client_addr = client_addr
        self.keep_alive = True

    def run(self):
        try:
            while self.keep_alive:
                request = HTTPRequestParser().parse(self.client_socket)
                print(f"[*] Request received from client: {request.to_bytes()}")

                if not request:
                    break

                self.handle_http_forward(request)

        except Exception as e:
            print(f"[!] Error {self.client_addr}: {e}")

        finally:
            self.client_socket.close()

    def handle_http_forward(self, request: HTTPRequest):
        request = RequestNormalizer().normalize(request, self.client_addr)

        host_port = request.headers.get("Host")

        if not host_port:
            raise ValueError("Host missing in request header")

        if ":" in host_port:
            host, port = host_port.split(":")
            port = int(port)
        else:
            host, port = host_port, 80

        target = socket.create_connection((host, port), 10)

        print(f"[*] Fowarding request: {request.to_bytes()}")
        target.sendall(request.to_bytes())

        self.relay_response(target)

        target.close()

    def relay_response(self, target):
        buffer = b""
        while True:
            data = target.recv(4096)
            if not data:
                self.keep_alive = False
                break

            print(f"[*] Relaying back to client: {data}")
            self.client_socket.sendall(data)
            buffer += data

            if b"\r\n\r\n" in buffer:
                if b"Content-Length:" in buffer:
                    try:
                        head = buffer.split(b"\r\n\r\n", 1)[0]
                        for line in head.split(b"\r\n"):
                            if line.startswith(b"Content-Length"):
                                con_len = int(line.split(b":", 1)[1].strip())
                                body = buffer.split(b"\r\n\r\n", 1)[1]
                                if len(body) >= con_len:
                                    return
                    except Exception:
                        return
                else:
                    return
