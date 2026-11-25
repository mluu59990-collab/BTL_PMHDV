"""Đọc SQL test và nối Gateway với BE trong kiểm thử HTTP."""

import httpx


def statements(path):
    delimiter, buffer = ";", ""
    for line in path.read_text().splitlines():
        if line.strip().upper().startswith("DELIMITER "):
            delimiter = line.strip().split()[1]
            continue
        if not line.strip() or line.lstrip().startswith("--"):
            continue
        buffer += line + "\n"
        if buffer.rstrip().endswith(delimiter):
            statement = buffer.rstrip()[: -len(delimiter)].strip()
            buffer = ""
            if not statement.upper().startswith("USE "):
                yield statement
    if buffer.strip():
        raise ValueError(f"SQL chưa kết thúc: {path}")


class Stream(httpx.AsyncByteStream):
    def __init__(self, body):
        self.body = body

    async def __aiter__(self):
        yield self.body


class BackendTransport(httpx.AsyncBaseTransport):
    def __init__(self, backend):
        self.backend = backend

    async def handle_async_request(self, request):
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=self.backend)) as client:
            response = await client.send(request)
            return httpx.Response(
                response.status_code, headers=response.headers, stream=Stream(response.content)
            )
