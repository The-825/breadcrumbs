import json
from contextlib import suppress


def load_settings(path):
    try:
        with open(path, encoding="utf-8") as handle:
            return json.load(handle)
    except ValueError:  # silent-ok:
        return {}


def send_all(messages, send):
    for message in messages:
        try:
            send(message)
        except OSError:
            continue


def close(handle):
    with suppress(OSError):
        handle.close()
