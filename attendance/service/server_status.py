"""Report stable changes to the local Arma server's Steam query status."""
import asyncio
import os
import socket

HEADER = b"\xff" * 4
INFO = HEADER + b"TSource Engine Query\0"


def probe(host, port):
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as udp:
        udp.settimeout(3)
        udp.connect((host, port))
        try:
            udp.send(INFO)
            data = udp.recv(65535)
            if len(data) == 9 and data.startswith(HEADER + b"A"):
                udp.send(INFO + data[5:])
                data = udp.recv(65535)
        except (TimeoutError, ConnectionResetError, ConnectionRefusedError):
            return False
    # Require an A2S_INFO reply with the four terminated string fields.
    if not data.startswith(HEADER + b"I") or data[6:].count(b"\0") < 4:
        raise ValueError("Unexpected Steam query reply")
    return True


class Status:
    def __init__(self):
        self.current = self.last = None
        self.count = 0

    def sample(self, up):
        self.count = self.count + 1 if self.last == up else 1
        self.last = up
        if self.count < (2 if up else 3) or self.current == up:
            return None
        initial = self.current is None
        self.current = up
        message = "Arma server is up." if up else "Arma server is down."
        print(f"Server status: {message}" + (" Initial check; no post." if initial else ""), flush=True)
        return None if initial else message


async def watch(client, guild_id, channel_id):
    host = os.getenv("TAE_ARMA_QUERY_HOST", "127.0.0.1")
    try:
        port = int(os.getenv("TAE_ARMA_QUERY_PORT", "2303"))
        if not 1 <= port <= 65535:
            raise ValueError
    except ValueError:
        print("Server status disabled: invalid TAE_ARMA_QUERY_PORT.", flush=True)
        return
    status = Status()
    print(f"Monitoring Arma server status at {host}:{port}.", flush=True)
    while not client.is_closed():
        try:
            await client.wait_until_ready()
            up = await asyncio.to_thread(probe, host, port)
            channel = client.get_channel(channel_id)
            if not channel or channel.guild.id != guild_id:
                raise ValueError("Announcements channel unavailable")
            message = status.sample(up)
            if message:
                await channel.send(message)
        except Exception as error:
            status.count = 0
            print(f"Server status check or post failed: {error}", flush=True)
        await asyncio.sleep(30)
