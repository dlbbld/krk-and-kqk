#!/usr/bin/env python3
"""Local HTTPS proxy for a reviewer run: CONNECT only, to an allow-list of the model provider's hosts.

The reviewer CLI and every command it starts run in a system sandbox whose only network exit is this
proxy's port on the loopback interface. The proxy therefore decides which hosts they can reach, and it
records every request, allowed or refused, one JSON line each. It never sees request contents (TLS).

usage: allow_proxy.py <port> <log file> <host suffix> [<host suffix> ...]
"""
import asyncio, json, sys, time

PORT, LOG, SUFFIXES = int(sys.argv[1]), sys.argv[2], [s.lower().lstrip('.') for s in sys.argv[3:]]


def record(**fields):
    with open(LOG, 'a') as log:
        log.write(json.dumps({'time': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), **fields}) + '\n')


def allowed(host, port):
    host = host.lower().rstrip('.')
    return port == 443 and any(host == s or host.endswith('.' + s) for s in SUFFIXES)


async def pump(reader, writer):
    try:
        while data := await reader.read(65536):
            writer.write(data)
            await writer.drain()
    except Exception:
        pass
    finally:
        try:
            writer.close()
        except Exception:
            pass


async def serve(reader, writer):
    try:
        head = await asyncio.wait_for(reader.readuntil(b'\r\n\r\n'), 20)
        method, target, _ = head.split(b'\r\n', 1)[0].decode('latin-1').split(' ', 2)
    except Exception:
        writer.close()
        return
    if method.upper() != 'CONNECT':
        record(verdict='refused', reason='not CONNECT', method=method, target=target[:200])
        writer.write(b'HTTP/1.1 403 Forbidden\r\nConnection: close\r\n\r\n')
        await writer.drain(); writer.close()
        return
    host, _, port = target.rpartition(':')
    try:
        port = int(port)
    except ValueError:
        port = -1
    if not allowed(host, port):
        record(verdict='refused', host=host, port=port)
        writer.write(b'HTTP/1.1 403 Forbidden\r\nConnection: close\r\n\r\n')
        await writer.drain(); writer.close()
        return
    try:
        up_reader, up_writer = await asyncio.wait_for(asyncio.open_connection(host, port), 20)
    except Exception as error:
        record(verdict='allowed, upstream failed', host=host, port=port, error=type(error).__name__)
        writer.write(b'HTTP/1.1 502 Bad Gateway\r\nConnection: close\r\n\r\n')
        await writer.drain(); writer.close()
        return
    record(verdict='allowed', host=host, port=port)
    writer.write(b'HTTP/1.1 200 Connection established\r\n\r\n')
    await writer.drain()
    await asyncio.gather(pump(reader, up_writer), pump(up_reader, writer))


async def main():
    server = await asyncio.start_server(serve, '127.0.0.1', PORT)
    record(verdict='started', port=PORT, allow=SUFFIXES)
    async with server:
        await server.serve_forever()


asyncio.run(main())
