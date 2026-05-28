"""Resolve a Bluesky handle to a DID."""

from __future__ import annotations

import argparse
import sys

from atproto.exceptions import AtProtocolError

from bsky_scripts.actors import normalize_handle, resolve_actor
from bsky_scripts.cli_utils import configure_stdio, read_stdin_lines
from bsky_scripts.client import get_client


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Resolve a Bluesky handle to a DID (stdout only, for piping).",
    )
    parser.add_argument(
        "handle",
        nargs="?",
        help="Handle to resolve (e.g. user.bsky.social). Read from stdin if omitted.",
    )
    args = parser.parse_args(argv)
    configure_stdio()

    handle = args.handle
    if not handle:
        lines = read_stdin_lines()
        if len(lines) != 1:
            print(
                "Provide one handle as an argument or on stdin.",
                file=sys.stderr,
            )
            return 1
        handle = lines[0]

    handle = normalize_handle(handle)
    if not handle:
        print("Handle cannot be empty.", file=sys.stderr)
        return 1

    try:
        client = get_client()
        did = resolve_actor(client, handle)
    except AtProtocolError as exc:
        print(f"Bluesky API error: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:  # noqa: BLE001
        print(exc, file=sys.stderr)
        return 1

    print(did)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
