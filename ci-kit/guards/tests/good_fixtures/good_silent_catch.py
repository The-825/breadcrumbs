import json
import logging


def load_cache(path):
    try:
        with open(path, encoding="utf-8") as handle:
            return json.load(handle)
    except FileNotFoundError:  # silent-ok: first run, no cache yet
        return {}


def send_all(messages, send):
    failed = []
    for message in messages:
        try:
            send(message)
        except OSError as error:
            logging.warning("not sent: %s", error)
            failed.append(message)
    return failed
