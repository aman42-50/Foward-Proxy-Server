from urllib.parse import urlsplit


class RequestNormalizer:
    HOP_BY_HOP = {
        "proxy-connection",
        "connection",
        "keep-alive",
        "te",
        "trailers",
        "transfer-encoding",
        "upgrade",
    }

    @staticmethod
    def normalize(request, client_addr):
        parts = urlsplit(request.uri)
        path = parts.path or "/"
        if parts.query:
            path += "?" + parts.query

        request.uri = path

        new_headers = {}

        for key, val in request.headers.items():
            if key.lower() not in RequestNormalizer.HOP_BY_HOP:
                new_headers[key] = val

        if "Host" not in new_headers:
            new_headers["Host"] = parts.hostname

        new_headers["Via"] = "1.1 toy-proxy"
        new_headers["X-Forwarded-For"] = client_addr[0]

        request.headers = new_headers
        return request
