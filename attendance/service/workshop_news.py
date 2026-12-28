"""Announce published TAE releases, never local builds or Git releases."""
import asyncio
import html
import re
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from math import ceil
from urllib.error import HTTPError
from urllib.request import urlopen

URL = "https://steamcommunity.com/sharedfiles/filedetails/changelog/3690951630"
BASELINE = (1, 3, 6, 14)
POLL_SECONDS = 5 * 60
MAX_BACKOFF_SECONDS = 60 * 60
MAX_RETRY_AFTER_SECONDS = 24 * 60 * 60


def releases(page):
    found = {}
    for body in re.findall(r'<p id="[0-9]+">(.*?)</p>', page, re.S):
        body = re.sub(r"<br\s*/?>", "\n", body, flags=re.I)
        text = html.unescape(re.sub(r"<[^>]*>", "", body)).strip()
        title, _, notes = text.partition("\n")
        match = re.fullmatch(r"The Ashen Enclave AUX \| v([0-9]+(?:\.[0-9]+){3})", title.strip())
        if match and notes.strip():
            version = tuple(map(int, match[1].split(".")))
            found.setdefault(version, notes.strip())
    if not found:
        raise ValueError("No recognizable Workshop releases")
    return sorted((v, notes) for v, notes in found.items() if v > BASELINE)


def fetch():
    with urlopen(URL, timeout=20) as response:
        return releases(response.read(2_000_000).decode("utf-8"))


def _retry_after_seconds(value):
    """Retry-After can be a number of seconds or an HTTP date."""
    if not value:
        return 0
    value = value.strip()
    try:
        if re.fullmatch(r"[0-9]+", value):
            seconds = int(value)
        else:
            deadline = parsedate_to_datetime(value)
            if deadline.tzinfo is None:
                deadline = deadline.replace(tzinfo=timezone.utc)
            seconds = ceil((deadline - datetime.now(timezone.utc)).total_seconds())
    except (TypeError, ValueError, OverflowError):
        return 0
    # A broken header must not put the watcher to sleep indefinitely.
    return max(0, min(seconds, MAX_RETRY_AFTER_SECONDS))


def message(version, notes):
    title = "**The Ashen Enclave AUX | v" + version + "**"
    link = f"\n\n[Full Workshop change history](<{URL}>)"
    body = f"{title}\n\n{notes}{link}"
    if len(body.encode("utf-16-le")) > 4000:
        return title + "\n\nUpdate live. See the full patch notes below." + link
    return body


def record(path, version, message_id=None):
    # Reserve before sending: an ambiguous Discord timeout must not double-post.
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS workshop_news "
                   "(version TEXT PRIMARY KEY, message_id TEXT)")
        if message_id is None:
            return db.execute("INSERT OR IGNORE INTO workshop_news(version) VALUES (?)",
                              (version,)).rowcount == 1
        db.execute("UPDATE workshop_news SET message_id=? WHERE version=?",
                   (str(message_id), version))


async def watch(client, path, guild_id, channel_id):
    await client.wait_until_ready()
    print("Workshop announcements enabled for releases after v1.3.6.14.", flush=True)
    interval = POLL_SECONDS
    while not client.is_closed():
        try:
            channel = client.get_channel(channel_id)
            if not channel or channel.guild.id != guild_id:
                raise ValueError("Announcements channel unavailable")
            permissions = channel.permissions_for(channel.guild.me)
            if not permissions.view_channel or not permissions.send_messages:
                raise PermissionError("Cannot post announcements")
            try:
                updates = await asyncio.to_thread(fetch)
            except HTTPError as error:
                with error:
                    if error.code != 429:
                        raise
                    requested = _retry_after_seconds((error.headers or {}).get("Retry-After"))
                interval = min(interval * 2, MAX_BACKOFF_SECONDS)
                delay = max(interval, requested)
                print(f"Workshop: Steam rate limited (HTTP 429). Retrying in {delay} seconds.", flush=True)
                await asyncio.sleep(delay)
                continue
            if interval != POLL_SECONDS:
                print("Workshop: Steam check succeeded. Resuming 5-minute polling.", flush=True)
                interval = POLL_SECONDS
            for number, notes in updates:
                version = ".".join(map(str, number))
                if not await asyncio.to_thread(record, path, version):
                    continue
                try:
                    sent = await channel.send(message(version, notes))
                    await asyncio.to_thread(record, path, version, sent.id)
                except Exception:
                    print(f"Workshop v{version} reserved; check announcements manually before retrying.", flush=True)
                    raise
                print(f"Posted Workshop v{version} announcement.", flush=True)
        except Exception as error:
            print(f"Workshop announcement check failed: {type(error).__name__}: {error}", flush=True)
        await asyncio.sleep(interval)
