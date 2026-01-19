class HTTPRequest:
    def __init__(self, method, uri, version, headers, body=b""):
        self.method = method
        self.uri = uri
        self.version = version
        self.headers = headers
        self.body = body

    def to_bytes(self):
        lines = [f"{self.method} {self.uri} {self.version}"]
        for key, val in self.headers.items():
            lines.append(f"{key}: {val}")
        return ("\r\n".join(lines) + "\r\n\r\n").encode() + self.body


class HTTPRequestParser:
    @staticmethod
    def parse(sock) -> HTTPRequest:
        data = b""
        while b"\r\n\r\n" not in data:
            chunk = sock.recv(4096)
            if not chunk:
                break
            data += chunk

        head, rest = data.split(b"\r\n\r\n", 1)
        lines = head.decode("utf-8").split("\r\n")

        method, uri, version = lines[0].split()

        headers = {}
        for line in lines[1:]:
            key, val = line.split(":", 1)
            headers[key.strip()] = val.strip()

        body = b""
        if "Content-Length" in headers:
            length = int(headers["Content-Length"])
            while len(rest) < length:
                chunk = sock.recv(4096)
                rest += chunk

            body += rest[:length]

        return HTTPRequest(method, uri, version, headers, body)
