#!/usr/bin/env python3
import json
import os
import re
import socket
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ENV_FILE = Path.home() / "repos/dotfiles/.env"
MAX_BYTES = 50 * 1024 * 1024
PHOTO_SIDE = 1280


# IPv6 routes to Telegram intermittently blackhole on this network and urllib waits out the whole timeout
_getaddrinfo = socket.getaddrinfo
socket.getaddrinfo = lambda host, port, family=0, *args, **kwargs: _getaddrinfo(host, port, socket.AF_INET, *args, **kwargs)

def load_env() -> None:
    for line in ENV_FILE.read_text().splitlines():
        key, sep, value = line.partition("=")
        if sep and key.startswith("TELEGRAM_"):
            os.environ.setdefault(key.strip(), value.strip().strip("\"'"))


def survives_as_photo(data: bytes) -> bool:
    # Telegram turns photos into JPEGs of at most 1280 px; an embedded thumbnail has its own, smaller frame header
    frames = re.findall(rb"\xff[\xc0-\xc2]\x00\x11\x08(..)(..)", data, re.S) if data.startswith(b"\xff\xd8") else []
    sides = [int.from_bytes(side, "big") for frame in frames for side in frame]
    return bool(sides) and max(sides) <= PHOTO_SIDE


def read_file(path: Path) -> bytes:
    if not path.is_file():
        sys.exit(f"no such file: {path}")
    size = path.stat().st_size
    if size > MAX_BYTES:
        sys.exit(f"{path.name} has {size / 1024 / 1024:.1f} MB, a Telegram bot can send at most 50 MB")
    return path.read_bytes()


def form(params: dict, field: str, name: str, data: bytes) -> tuple[bytes, str]:
    boundary = os.urandom(16).hex()
    start = f"--{boundary}\r\nContent-Disposition: form-data; name="
    fields = "".join(f'{start}"{key}"\r\n\r\n{value}\r\n' for key, value in params.items())
    head = f'{fields}{start}"{field}"; filename="{name.replace(chr(34), "%22")}"\r\n\r\n'
    return head.encode() + data + f"\r\n--{boundary}--\r\n".encode(), f"multipart/form-data; boundary={boundary}"


def send(method: str, body: bytes, timeout: int, **headers) -> None:
    url = f"https://api.telegram.org/bot{os.environ['TELEGRAM_BOT_TOKEN']}/{method}"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, body, headers), timeout=timeout) as resp:
            print("sent", json.load(resp)["result"]["message_id"])
    except urllib.error.HTTPError as e:
        sys.exit(e.read().decode())


def send_text(params: dict, text: str) -> None:
    params |= {"text": text.strip(), "link_preview_options": json.dumps({"is_disabled": True})}
    send("sendMessage", urllib.parse.urlencode(params).encode(), 30)


def send_file(params: dict, path: Path, caption: str) -> None:
    data = read_file(path)
    kind = "photo" if survives_as_photo(data) else "document"
    body, content_type = form(params | {"caption": caption}, kind, path.name, data)
    send(f"send{kind.capitalize()}", body, 600, **{"Content-Type": content_type})


def main() -> None:
    args = sys.argv[1:]
    load_env()
    params = {"chat_id": os.environ["TELEGRAM_CHAT_ID"], "parse_mode": "HTML"}
    if os.environ.get("TELEGRAM_THREAD_ID"):
        params["message_thread_id"] = os.environ["TELEGRAM_THREAD_ID"]
    if args == ["--file"]:
        sys.exit("usage: send.py --file <path> [caption]")
    if args[:1] == ["--file"]:
        send_file(params, Path(args[1]), " ".join(args[2:]))
    else:
        send_text(params, " ".join(args) or sys.stdin.read())


if __name__ == "__main__":
    main()
